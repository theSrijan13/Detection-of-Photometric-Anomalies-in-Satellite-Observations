Photometric Anomaly Detection in Satellite Observations
Overview

This repository contains a Python-based solution for detecting photometric anomalies in satellite observations across multiple temporal eras.
The objective is to identify statistically significant deviations in satellite brightness behavior relative to a robust reference model, while accounting for measurement uncertainty and physical effects such as glinting near zero equatorial phase angle.

The solution emphasizes interpretability, robustness, and statistical rigor, aligning with the goals outlined in the Digantara Data Scientist assignment.

Problem Statement

Given satellite photometric observations across multiple eras, the task is to:

Model normal photometric behavior using historical reference data

Detect deviations from normal behavior in subsequent observations

Quantify the degree of deviation for detected anomalies

Produce results in a structured, machine-readable JSON format

Project Structure
digantara_assignment/
│
├── detector.py
├── config.py
├── run.py
│
├── all_eras_anomalies.json
│
├── report/
│   └── Photometric_Anomaly_Detection_Report.pdf
│
└── figures/ (optional)
    ├── figure_1_reference_model.png
    ├── figure_2_current_vs_reference.png
    └── figure_3_deviation_score.png

Core Methodology
1. Reference Photometric Model

Observations are binned by equatorial phase angle (SEPA)

Median magnitude is computed per bin

Variability is estimated using Median Absolute Deviation (MAD)

Normal element set:
The normal element set is defined as the reference photometric phase behavior captured by the median magnitude–SEPA relationship and its associated variability envelope.

2. Outlier Handling

Robust statistics (median + MAD) are used instead of mean and standard deviation

This ensures resilience to extreme values and sensor-specific noise

3. Glinting Mitigation

Measurements near zero SEPA are excluded

Glinting produces non-physical brightness spikes that can confound change detection

Threshold-based exclusion provides a conservative and interpretable solution

4. Deviation Scoring

Deviations are quantified using a standardized residual (z-score):

	​


Measurement uncertainty and reference variability are propagated in quadrature

5. Anomaly Detection

Anomalies are defined as contiguous segments of sustained deviation

A 3σ threshold is used to ensure statistical significance

Segment-based detection reduces false positives from isolated noise points

Input and Output
Input

JSON files containing satellite photometric observations

Fields include timestamp, equatorial phase angle, magnitude, uncertainty, and sensor metadata

Output

JSON file containing detected anomalies grouped by norad_id

Each anomaly includes:

Equatorial phase angle range

Timestamp range

Mean deviation score

Example:

{
  "norad_id": 16,
  "anomalies": [
    {
      "equatorial_phase": [24.66, 25.07],
      "timestamp": ["2025-11-07 03:32:00", "2025-11-07 03:33:40"],
      "mean_deviation_score": 3.83
    }
  ]
}

How to Run
Requirements

Python 3.9+

numpy

pandas

matplotlib

Execute
python run.py


This will:

Load input data

Run anomaly detection across all eras

Save results to JSON output files

Figures

The report includes the following figures:

Reference Photometric Model – establishes normal behavior

Current vs Reference Comparison – visual confirmation of anomalies

Deviation Score vs Time – statistical justification of detected segments

Assumptions

Measurement uncertainties are reliable

Errors are independent and approximately symmetric

Reference window represents nominal satellite behavior

Glinting effects are localized near zero SEPA

No labeled anomaly data is available (unsupervised detection)

The impact of these assumptions is discussed in the accompanying report.

Notes

norad_id values have been anonymized to protect satellite identities

The approach prioritizes transparency and physical interpretability over black-box models