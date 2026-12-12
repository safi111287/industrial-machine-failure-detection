# Scope: Industrial Machine Failure Detection

## Team Members
- Safaa Alhawasli — `safi111287`
- Md Kawsarul Islam — `kawsarbuet`
- Artemio Lobrin — `Arte8`
- Rafael Vieira — `rafaelvieiraCAN`

## Problem Statement
Industrial maintenance teams must review equipment operating measurements to identify potential failure conditions. Manual inspection of every operating record can be time-consuming, while missed failures may delay maintenance and disrupt operations. This project investigates whether a lightweight machine learning classifier can identify existing machine failure conditions using operational measurements and help maintenance engineers prioritize inspection requests.

## Decision it supports
The intended users are maintenance engineers and technicians. The model will provide a failure score and an inspection-priority recommendation for each operating record. Records flagged as high priority can be reviewed first by qualified personnel. Missed failures may delay maintenance, while false positives may consume technician time. All maintenance decisions remain under human supervision; the model will not control equipment automatically.

## Task and target
This is a supervised binary classification task. The target variable, `Machine failure`, is defined by the original dataset creator's simulation: `1` indicates failure and `0` indicates no failure. The project detects failure conditions associated with the current operating record; it does not predict when a future failure will occur.

## Data
- **Dataset:** AI4I 2020 Predictive Maintenance Dataset (Matzka, 2020), UCI Machine Learning Repository.
- **Source:** https://doi.org/10.24432/C5HS5C
- **Download:** [Original ZIP](https://archive.ics.uci.edu/static/public/601/ai4i+2020+predictive+maintenance+dataset.zip)
- **Online preview:** [Hugging Face dataset](https://huggingface.co/datasets/TinchoARS/AI4I-2020-Predictive-Maintenance)
- **Licence:** Creative Commons Attribution 4.0 (CC BY 4.0).
- **Size:** 10,000 labelled records and 14 columns: 9,661 non-failures and 339 failures. The CSV contains no missing values.
- **Input features:** Product type, air temperature, process temperature, rotational speed, torque and tool wear.
- **Excluded columns:** UDI and Product ID (identifiers), and the five failure-mode flags (target leakage).
- **Data characteristics:** Public synthetic industrial data with no personal information. The dataset exceeds the minimum requirement of 1,000 labelled tabular records.

**First two rows from the source CSV (model inputs and target):**

| Type | Air temp. (K) | Process temp. (K) | Speed (rpm) | Torque (Nm) | Tool wear (min) | Machine failure |
|---|---:|---:|---:|---:|---:|---:|
| M | 298.1 | 308.6 | 1551 | 42.8 | 0 | 0 |
| L | 298.2 | 308.7 | 1408 | 46.3 | 3 | 0 |

## Success
Compare a majority-class baseline, logistic regression, random forest and a PyTorch multilayer perceptron (MLP). Use fixed contiguous row-order splits of 60% training, 20% validation and 20% testing to reduce leakage between adjacent observations. Verify that both target classes occur in every split. Fit preprocessing and models on training data only, use validation data for model and threshold selection, and evaluate the selected model once on the held-out test set. Report performance variation using contiguous blocks within the development data where feasible.

The proposed acceptance criteria are:

| Metric | Target |
|---|---|
| Failure-class F1-score | >= 0.70 |
| Failure-class precision | >= 0.60 |
| Failure-class recall | >= 0.60 |
| Baseline comparison | Outperform the majority baseline on failure-class F1 |
| CPU inference latency | < 5 seconds per record |

Report a confusion matrix, class-specific precision and recall, macro F1, and accuracy. Prefer a simpler model when performance is comparable. If the acceptance criteria are not met, document the limitations and provide a conditional or negative feasibility recommendation rather than claiming success.

## Deployment
Deploy an educational prototype using Gradio on a free public Hugging Face Space, subject to service availability. The interface will accept the six input features, display a model-estimated failure score and inspection-priority suggestion, and provide clear validation and model error messages. The prototype is intended for demonstration and human decision support, not production use.

## Implementation Plan
| Phase | Planned activities | Expected output |
|---|---|---|
| 1 | Verify dataset access, explore data, examine class imbalance, prepare features and establish fixed splits | Verified dataset, exploratory analysis and baseline |
| 2 | Train and compare candidate models, select hyperparameters and decision threshold using development data | Model comparison and selected classifier |
| 3 | Evaluate held-out test performance, develop Gradio interface, document results and limitations | Final evaluation, demonstration and reproducible documentation |

## Risks
| Risk | Mitigation / fallback |
|---|---|
| Rare failures and class imbalance | Use class weighting where appropriate during training; report failure-class precision, recall and F1. |
| Sequential dependence | Use contiguous splits and report development-block variability where feasible. |
| Target leakage | Exclude identifiers and failure-mode flags; fit preprocessing on training data only. |
| Synthetic labels and domain shift | Restrict conclusions to the simulated dataset; seek real labelled sensor data before any capstone extension or operational use. |
| Dataset download failure | Verify access before committing to implementation; resolve retrieval issues or seek instructor approval for an alternative dataset. |
| Deployment limitations | Retain a reproducible local Gradio demonstration if public hosting is unavailable. |

## Out of scope
Remaining useful life estimation, live sensor integration, automated equipment control, future failure forecasting, production deployment and claims of proven real-world maintenance cost savings are excluded.

## Capstone link
Our capstone project has not yet been finalized. Therefore, our team has selected Industrial Machine Failure Detection as an independent candidate project in accordance with the alternative project guidelines. The proposed solution addresses a realistic industrial maintenance challenge by using publicly available labelled data and supervised machine learning to support inspection prioritization.

The project identifies a specific end user, a practical operational decision, an explicitly defined target variable and measurable success criteria. Its scope is designed to be achievable within the project timeframe. The outcomes may inform a future capstone proposal, particularly if real industrial sensor data and sponsor requirements become available. Any formal capstone adoption remains subject to team and instructor approval.
