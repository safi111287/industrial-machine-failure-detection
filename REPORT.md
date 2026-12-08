# Industrial Machine Failure Detection: technical report

## Summary
[Team: write the three-sentence feasibility verdict with verified numbers.]

## Problem and capstone link

Unexpected machine failures can cause production downtime, increased maintenance costs and reduced manufacturing efficiency. This project investigates whether machine learning can identify failure risk from six operational and environmental input attributes before an inspection decision is made.

The intended decision-maker is a maintenance supervisor or reliability engineer who would use the predicted failure risk to prioritize equipment for inspection. A high-risk prediction would prompt further assessment rather than automatically trigger a shutdown or replacement. Missed failures could increase downtime, while false alarms could lead to unnecessary inspections and maintenance costs.

The project supports a predictive-maintenance capstone by establishing a reproducible proof of concept for data ingestion, feature selection, model comparison and deployment. A prospective manufacturing sponsor could use the prototype to assess whether a risk-based inspection workflow is feasible. Before operational adoption, the approach would need validation using real equipment records, inspection outcomes and the sponsor's maintenance requirements. The specific sponsor and approved capstone title remain to be confirmed.

## Data availability and quality

The project uses the publicly available AI4I 2020 Predictive Maintenance Dataset from the UCI Machine Learning Repository (dataset 601), distributed under the Creative Commons Attribution 4.0 International (CC BY 4.0) licence. The dataset is synthetic and represents industrial operating conditions rather than direct observations from a particular manufacturing facility.

Dataset source: https://archive.ics.uci.edu/dataset/601/ai4i

DOI: https://doi.org/10.24432/C5HS5C

I verified the dataset loader by executing `python -m industrial.data` in the `industrial-failure` Conda environment. The command completed without visible errors and returned the dataset dimensions, missing-value count, SHA-256 fingerprint and sample records.

| Dataset property | Observed value |
|---|---|
| Records | 10,000 |
| Original columns | 14 |
| Selected input features | 6 |
| Missing values | 0 |
| Target | `Machine failure` |
| Label meaning | 0 = no machine failure; 1 = machine failure |
| Learning task | Binary classification |
| SHA-256 fingerprint | `dc6630cd9b1f0f853922fad78a1b6436570d3f1ec863f1dd5c4340ac56bc8a8e` |
| Class counts and proportions | Pending verification on the local dataset |
| Duplicate records | Pending verification |

The fingerprint provides a reproducible identifier for the loaded dataset and can be compared across team members to confirm that the same file is being used.

The six input attributes were preserved in the exact order defined in `industrial/features.py`:

| Input feature | Description |
|---|---|
| `Type` | Product quality category (L, M or H) |
| `Air temperature [K]` | Ambient air temperature |
| `Process temperature [K]` | Process temperature |
| `Rotational speed [rpm]` | Rotational speed |
| `Torque [Nm]` | Torque |
| `Tool wear [min]` | Accumulated tool wear in minutes |

The dataset is expected to be imbalanced, with failures less frequent than normal operations. Exact local class counts must be recorded before reporting the imbalance ratio. Accuracy alone would be insufficient for assessing performance under imbalance; failure-class precision, recall and F1-score, together with the confusion matrix, would provide more informative evidence.

Although no missing values were observed, the synthetic data may not capture real sensor noise, equipment differences, maintenance history or changes in operating conditions. The dataset also does not by itself establish a future failure prediction horizon. These limitations restrict conclusions about prospective failure forecasting and generalization to actual industrial equipment.

## Approach and why
The AI4I dataset was split in UDI order into 6,000 training rows, 2,000 validation rows, and 2,000 test rows. The partitions are disjoint and contain 255, 45, and 39 failures, respectively. The majority baseline always predicts no failure. Logistic Regression provides a linear reference, while Random Forest captures nonlinear relationships and interactions. All four models, including the PyTorch MLP, use the same partitions. Model selection uses mean failure-class F1 across three validation seeds, with precision and recall reported alongside it. Only the selected model is evaluated on the test set.

### Feature selection and leakage prevention

I verified the canonical feature schema in `industrial/features.py` and preserved the six input names and their order to maintain compatibility across the loader, models, tests and application. The identifier columns `UDI` and `Product ID` were excluded to avoid learning identifier-dependent patterns. The failure-type indicators `TWF`, `HDF`, `PWF`, `OSF` and `RNF` were excluded because they contain information about failure outcomes and could introduce target leakage. The binary target `Machine failure` is not included among the predictors.

### PyTorch Multi-Layer Perceptron (MLP)

A PyTorch MLP is proposed as a nonlinear classification model to investigate interactions among operating conditions such as temperature, rotational speed, torque and tool wear. Unlike a linear classifier, a network with nonlinear hidden layers can represent more complex relationships between these attributes and failure risk. Its performance must be assessed empirically against the team's baseline and other candidate models.

The proposed workflow will encode the categorical `Type` feature and standardize numerical inputs using preprocessing parameters fitted on training data only. The raw six-feature schema will remain unchanged; the network's input dimension will match the transformed feature matrix. A fully connected network with ReLU hidden activations and a single output logit is a suitable initial architecture. Binary cross-entropy with logits and Adam are proposed training settings; the sigmoid transformation will convert logits into failure probabilities for inference.

The MLP will use Art's shared fixed split rather than create independent partitions. Model settings and any classification threshold will be selected using validation data, with the held-out test set reserved for the team's final selected-model evaluation. Failure-class precision, recall, F1-score and confusion matrix analysis will help assess the trade-off between missed failures and unnecessary inspections. Any imbalance treatment will be fitted or applied to training data only.

The final architecture, preprocessing implementation, seed, optimizer settings, training configuration and actual validation results will be added after the shared split is available and the MLP has been implemented and evaluated. No MLP performance results are claimed at this stage.

## Baseline and final results
The four models were compared on the same 2,000 validation observations, including 45 failures. The metrics below treat machine failure (1) as the positive class and are averaged across seeds 42, 43, and 44.

| Model | Mean failure F1 | Mean precision | Mean recall |
|---|---:|---:|---:|
| Majority baseline | 0.0000 | 0.0000 | 0.0000 |
| Logistic Regression | 0.3774 | 0.3279 | 0.4444 |
| Random Forest | 0.6231 | 0.5547 | 0.7111 |
| PyTorch MLP | 0.5181 | 0.4936 | 0.5556 |

The Random Forest had the highest mean validation F1. Only the selected seed-42 model, registered as `v0001`, was evaluated on the held-out test set using its validation-selected threshold of 0.30. It achieved **0.6429 F1**, **0.6000 precision**, and **0.6923 recall**. It detected 27 of 39 failures, missed 12, and raised 18 false alarms. Precision and recall met their targets. F1 fell short of the 0.70 target.

### Error analysis

1. All ten highest-ranked errors were false negatives. Their failure scores ranged from 0.000 to 0.108, well below the 0.30 threshold. These rows account for 10 of the 12 missed failures.
2. Nine of the ten reviewed errors involved at least 200 minutes of tool wear, and nine involved Type L products. This describes the reviewed errors. Comparing recall across groups would require using the full test set.

## Deployment
[Safaa and Rafael: list the shipped version, start instructions, public URL or fallback, and actual app checks.]

## Technical risks that remain
[Team: list risks with evidence, likelihood, impact and near-term mitigations.]

## Plan for the capstone
[Team: propose the next build step, data to request and what evidence would change the verdict.]

## Team and sources
[Team: document each person's actual work and cite the dataset, reference code and AI assistance.]
