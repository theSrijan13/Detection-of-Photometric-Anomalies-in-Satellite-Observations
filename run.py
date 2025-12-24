# # run.py
# from detector import PhotometricChangeDetector
# from config import ERA_TIME_WINDOWS
# import matplotlib.pyplot as plt
# from pathlib import Path
# import json

# def main():
#     detector = PhotometricChangeDetector()

#     # Sanity check on one CSV
#     df = detector._load_and_prepare("data/era2/3.csv")
#     ref_df, cur_df = detector._split_reference_current(df, "era2")

#     print("Reference rows:", len(ref_df))
#     print("Current rows:", len(cur_df))
#     print(
#         "SEPA range (reference):",
#         ref_df["equatorial_phase"].min(),
#         ref_df["equatorial_phase"].max()
#     )
#     print("CSV time range:")
#     print(df["timestamp"].min(), "→", df["timestamp"].max())
    
#     ref_model = detector._build_reference_model(ref_df)

#     print(ref_model.head())
#     print("Bins:", len(ref_model))


#     plt.figure(figsize=(8, 4))
#     plt.scatter(
#         ref_df["equatorial_phase"],
#         ref_df["magnitude"],
#         s=5,
#         alpha=0.3,
#         label="Reference data"
#     )

#     plt.plot(
#         ref_model["sepa_bin_center"],
#         ref_model["median_magnitude"],
#         color="red",
#         label="Reference median"
#     )

#     plt.fill_between(
#         ref_model["sepa_bin_center"],
#         ref_model["median_magnitude"] - 2 * ref_model["robust_std"],
#         ref_model["median_magnitude"] + 2 * ref_model["robust_std"],
#         color="red",
#         alpha=0.2,
#         label="Normal envelope"
#     )

#     plt.gca().invert_yaxis()
#     plt.xlabel("Equatorial Phase Angle (deg)")
#     plt.ylabel("Magnitude")
#     plt.legend()
#     plt.title("Reference Photometric Model")
#     plt.show()

#     if not cur_df.empty:
#         scored_cur = detector._score_deviations(cur_df, ref_model)

#         print("\nDeviation score summary:")
#         print(scored_cur["deviation_score"].describe())
#         print("Max deviation score:",scored_cur["deviation_score"].max())


#         anomaly_segments = detector._detect_anomaly_segments(scored_cur)

#         print("\nDetected anomaly segments:")
#         for seg in anomaly_segments:
#             print(seg)

#         # Optional: plot current vs reference
#         plt.figure(figsize=(8, 4))
#         plt.scatter(
#             cur_df["equatorial_phase"],
#             cur_df["magnitude"],
#             s=20,
#             color="orange",
#             label="Current data"
#         )
#         plt.plot(
#             ref_model["sepa_bin_center"],
#             ref_model["median_magnitude"],
#             color="red",
#             label="Reference median"
#         )
#         plt.gca().invert_yaxis()
#         plt.xlabel("Equatorial Phase Angle (deg)")
#         plt.ylabel("Magnitude")
#         plt.legend()
#         plt.title("Current vs Reference (Anomaly Check)")
#         plt.show()
#     else:
#         print("\nNo current data available for anomaly detection.")
        
#     data_root = Path("data")
#     input_spec = {}

#     for era in ["era1", "era2", "era3"]:
#         csvs = sorted(str(p) for p in (data_root / era).glob("*.csv"))
#         input_spec[era] = csvs

#     with open("input_files.json", "w") as f:
#         json.dump(input_spec, f, indent=2)

#     print("input_files.json created")

# if __name__ == "__main__":
#     main()

# run.py

# run.py (FINAL, CORRECT)

from detector import PhotometricChangeDetector
import matplotlib.pyplot as plt

def main():
    detector = PhotometricChangeDetector()

    input_json = "input_files.json"
    output_json = "output/all_eras_anomalies.json"

    print("\n[INFO] Running end-to-end detection for all eras\n")
    detector.run(input_json, output_json)

    print(f"\n[INFO] Saved results to {output_json}")
    print("[INFO] End-to-end execution completed.")
    
def figure_1_reference_model():
    detector = PhotometricChangeDetector()

    # Choose ONE representative satellite (good example)
    df = detector._load_and_prepare("data/era2/3.csv")
    ref_df, _ = detector._split_reference_current(df, "era2")

    ref_model = detector._build_reference_model(ref_df)

    plt.figure(figsize=(8, 4))

    # Reference scatter
    plt.scatter(
        ref_df["equatorial_phase"],
        ref_df["magnitude"],
        s=5,
        alpha=0.3,
        label="Reference observations"
    )

    # Reference median
    plt.plot(
        ref_model["sepa_bin_center"],
        ref_model["median_magnitude"],
        linewidth=2,
        label="Reference median"
    )

    # Envelope
    plt.fill_between(
        ref_model["sepa_bin_center"],
        ref_model["median_magnitude"] - 2 * ref_model["robust_std"],
        ref_model["median_magnitude"] + 2 * ref_model["robust_std"],
        alpha=0.2,
        label="±2σ envelope"
    )

    plt.gca().invert_yaxis()
    plt.xlabel("Equatorial Phase Angle (deg)")
    plt.ylabel("Magnitude")
    plt.title("Figure 1: Reference Photometric Model")
    plt.legend()
    plt.tight_layout()
    plt.savefig("report_figures/figure_1_reference_model.png", dpi=300)
    plt.show()
    
def figure_2_current_vs_reference():
    detector = PhotometricChangeDetector()

    # Choose a satellite WITH anomalies
    df = detector._load_and_prepare("data/era2/24.csv")
    ref_df, cur_df = detector._split_reference_current(df, "era2")

    ref_model = detector._build_reference_model(ref_df)
    scored_cur = detector._score_deviations(cur_df, ref_model)

    plt.figure(figsize=(8, 4))

    # Reference envelope
    plt.plot(
        ref_model["sepa_bin_center"],
        ref_model["median_magnitude"],
        label="Reference median"
    )

    plt.fill_between(
        ref_model["sepa_bin_center"],
        ref_model["median_magnitude"] - 2 * ref_model["robust_std"],
        ref_model["median_magnitude"] + 2 * ref_model["robust_std"],
        alpha=0.2,
        label="Normal envelope"
    )

    # Current observations
    plt.scatter(
        scored_cur["equatorial_phase"],
        scored_cur["magnitude"],
        color="orange",
        s=40,
        label="Current observations"
    )

    plt.gca().invert_yaxis()
    plt.xlabel("Equatorial Phase Angle (deg)")
    plt.ylabel("Magnitude")
    plt.title("Figure 2: Current vs Reference (Anomaly Example)")
    plt.legend()
    plt.tight_layout()
    plt.savefig("report_figures/figure_2_current_vs_reference.png", dpi=300)
    plt.show()

def figure_3_deviation_score():
    detector = PhotometricChangeDetector()

    df = detector._load_and_prepare("data/era2/24.csv")
    ref_df, cur_df = detector._split_reference_current(df, "era2")

    ref_model = detector._build_reference_model(ref_df)
    scored_cur = detector._score_deviations(cur_df, ref_model)

    plt.figure(figsize=(8, 4))

    plt.plot(
        scored_cur["timestamp"],
        scored_cur["deviation_score"],
        marker="o"
    )

    plt.axhline(
        y=3,
        linestyle="--",
        label="Anomaly threshold (3σ)"
    )

    plt.xlabel("Time (UTC)")
    plt.ylabel("Deviation Score")
    plt.title("Figure 3: Deviation Score vs Time")
    plt.legend()
    plt.tight_layout()
    plt.savefig("report_figures/figure_3_deviation_score.png", dpi=300)
    plt.show()


if __name__ == "__main__":
    main()
    figure_1_reference_model()
    figure_2_current_vs_reference()
    figure_3_deviation_score()


