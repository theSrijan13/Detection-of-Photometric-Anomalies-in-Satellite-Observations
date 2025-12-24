# detector.py

import pandas as pd
import numpy as np
import json
from pathlib import Path
from typing import Tuple, List, Dict
from config import ERA_TIME_WINDOWS

class PhotometricChangeDetector:

    def __init__(self):
        self.era_time_windows = ERA_TIME_WINDOWS


    def run(self, input_json_path: str, output_json_path: str) -> None:
        with open(input_json_path, "r") as f:
            era_files = json.load(f)

        output = {}

        for era, csv_files in era_files.items():
            print(f"[INFO] Processing {era} ({len(csv_files)} satellites)")
            era_anomalies = []

            for csv_path in csv_files:
                df = self._load_and_prepare(csv_path)
                ref_df, cur_df = self._split_reference_current(df, era)

                if ref_df.empty or cur_df.empty:
                    continue

                norad_id = int(df["norad_id"].iloc[0])

                # Build reference model
                ref_model = self._build_reference_model(ref_df)
                if ref_model.empty:
                    continue

                # Score deviations
                scored_cur = self._score_deviations(cur_df, ref_model)
                if scored_cur.empty:
                    continue

                # Detect anomaly segments
                anomaly_segments = self._detect_anomaly_segments(scored_cur)

                if anomaly_segments:
                    era_anomalies.append({
                        "norad_id": norad_id,
                        "anomalies": anomaly_segments
                    })

            output[era] = era_anomalies

        with open(output_json_path, "w") as f:
            json.dump(output, f, indent=2)

    def _load_and_prepare(self, csv_path: str) -> pd.DataFrame:

        df = pd.read_csv(csv_path)

        # Parse timestamp column
        df["timestamp"] = pd.to_datetime(df["timestamp"],format="%Y-%m-%dT%H:%M:%S.%fZ", utc=True, errors="coerce")


        # Sort to ensure temporal order
        df = df.sort_values("timestamp").reset_index(drop=True)

        return df

    def _split_reference_current(
        self, df: pd.DataFrame, era: str
    ) -> Tuple[pd.DataFrame, pd.DataFrame]:

        if era not in self.era_time_windows:
            raise ValueError(f"Unknown era: {era}")

        times = self.era_time_windows[era]

        ref_start = pd.to_datetime(times["ref_start"], utc=True)
        ref_end   = pd.to_datetime(times["ref_end"], utc=True)
        cur_start = pd.to_datetime(times["cur_start"], utc=True)
        cur_end   = pd.to_datetime(times["cur_end"], utc=True)

        reference_df = df[
            (df["timestamp"] >= ref_start) &
            (df["timestamp"] < ref_end)
        ]

        current_df = df[
            (df["timestamp"] >= cur_start) &
            (df["timestamp"] <= cur_end)
        ]

        return reference_df, current_df
    
    def _mask_glint_region(self, df: pd.DataFrame, glint_deg: float = 5.0) -> pd.DataFrame:
        return df[np.abs(df["equatorial_phase"]) > glint_deg]
    
    def _build_reference_model(self, ref_df: pd.DataFrame, bin_width: float = 2.0) -> pd.DataFrame:

        # 1. Remove glint-dominated region
        ref_df = self._mask_glint_region(ref_df).copy()

        if ref_df.empty:
            return pd.DataFrame()

        # 2. Define SEPA bins
        sepa_min = ref_df["equatorial_phase"].min()
        sepa_max = ref_df["equatorial_phase"].max()

        bins = np.arange(sepa_min, sepa_max + bin_width, bin_width)
        ref_df["sepa_bin"] = pd.cut(ref_df["equatorial_phase"], bins=bins)

        # 3. Aggregate robust statistics per bin
        grouped = ref_df.groupby("sepa_bin", observed=True)

        ref_model = grouped["magnitude"].agg(
            median_magnitude="median",
            mad=lambda x: np.median(np.abs(x - np.median(x)))
        ).reset_index()

        # 4. Convert MAD to robust std estimate
        ref_model["robust_std"] = 1.4826 * ref_model["mad"]

        # 5. Bin centers (for plotting & lookup)
        ref_model["sepa_bin_center"] = ref_model["sepa_bin"].apply(
            lambda x: x.mid
        )

        return ref_model[[
            "sepa_bin_center",
            "median_magnitude",
            "robust_std"
        ]]
        
    def _interpolate_reference(self, ref_model: pd.DataFrame, sepa_values: np.ndarray):
        mu = np.interp(
            sepa_values,
            ref_model["sepa_bin_center"],
            ref_model["median_magnitude"]
        )

        sigma_ref = np.interp(
            sepa_values,
            ref_model["sepa_bin_center"],
            ref_model["robust_std"]
        )

        return mu, sigma_ref
    
    def _score_deviations(
        self,
        cur_df: pd.DataFrame,
        ref_model: pd.DataFrame
    ) -> pd.DataFrame:
        # Remove glint-affected region
        cur_df = self._mask_glint_region(cur_df).copy()

        if cur_df.empty or ref_model.empty:
            return pd.DataFrame()

        # Interpolate reference expectations
        mu, sigma_ref = self._interpolate_reference(
            ref_model,
            cur_df["equatorial_phase"].values
        )

        sigma_obs = cur_df["magnitude_unc"].values
        sigma_total = np.sqrt(sigma_ref**2 + sigma_obs**2)

        # Avoid division by zero
        sigma_total[sigma_total == 0] = np.nan

        deviation_score = np.abs(cur_df["magnitude"].values - mu) / sigma_total

        cur_df["expected_magnitude"] = mu
        cur_df["deviation_score"] = deviation_score

        return cur_df.dropna(subset=["deviation_score"])
    
    def _detect_anomaly_segments(
        self,
        scored_df: pd.DataFrame,
        threshold: float = 3.0,
        min_points: int = 3
    ) -> list:

        anomalies = []

        # Keep only significant deviations
        df = scored_df[scored_df["deviation_score"] >= threshold]

        if df.empty:
            return anomalies

        # Ensure temporal order
        df = df.sort_values("timestamp")

        # Identify segment breaks
        segment_id = (df["timestamp"].diff().dt.total_seconds() > 60).cumsum()
        df["segment_id"] = segment_id

        for _, seg in df.groupby("segment_id"):
            if len(seg) < min_points:
                continue

            anomalies.append({
                "equatorial_phase": [
                    float(seg["equatorial_phase"].min()),
                    float(seg["equatorial_phase"].max())
                ],
                "timestamp": [
                    seg["timestamp"].min().strftime("%Y-%m-%d %H:%M:%S"),
                    seg["timestamp"].max().strftime("%Y-%m-%d %H:%M:%S")
                ],
                "mean_deviation_score": float(seg["deviation_score"].mean())
            })

        return anomalies





