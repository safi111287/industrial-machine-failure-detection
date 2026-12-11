# Industrial Machine Failure Detection: technical report

## Summary

The project is **feasible with conditions** as an educational prototype for prioritizing inspections on simulated operating records. The selected Random Forest detected 27 of 39 failures on the held-out test set, with precision of 0.6000, recall of 0.6923 and failure-class F1 of 0.6429; it exceeded the majority baseline's zero validation F1 but missed the project's F1 target of 0.70. Before considering real use, the team needs representative equipment data and evidence that the system can meet the agreed targets without increasing missed failures or inspection workload beyond what maintenance staff can accept.

## Problem and capstone link

Maintenance engineers and reliability technicians decide which operating records deserve a closer look. Reviewing every record takes staff time, while overlooking a serious condition could delay inspection. This project tests whether a lightweight classifier can use the measurements already available at review time to recommend either routine handling or further inspection.

The decision supported is review priority. The prototype does not stop equipment, order a repair or forecast when something will fail. A high score prompts a person to review the record. A false alarm takes up inspection capacity; a missed failure can leave a record that deserved attention in the routine queue. These consequences make precision and recall easier to interpret than accuracy alone.

This is an independent feasibility study that could inform a future predictive-maintenance capstone. No manufacturing sponsor or approved production system is assumed. A prospective sponsor would need to define its equipment population, inspection workflow, tolerable false-alarm workload and the costs of failures that the model misses.

## Data availability and quality

We used the public AI4I 2020 Predictive Maintenance Dataset from the UCI Machine Learning Repository under CC BY 4.0. The loader retrieves the official ZIP if the CSV is missing, verifies the raw file against the configured SHA-256, and validates the column set, binary labels and UDI order. The verified file has **10,000 rows and 14 columns**, with no missing cells or exact duplicate rows: **9,661 non-failures** and **339 failures**. The checked raw fingerprint and sample rows are in [data_check.json](reports/data_check.json); [DATA.md](DATA.md) documents the source, column decisions and training-row fingerprint.

The outcome `Machine failure` is a simulator label for the current observation. It is not an independently diagnosed event or an indication of time remaining before failure. In 27 rows, the logical OR of the five failure-mode flags differs from the recorded target. We retained the supplied target rather than relabeling these records, and we excluded those flags from the model. The discrepancy matters when interpreting the cause of an error; this project evaluates the binary label, not failure-mode diagnosis.

There are no identifying personal fields or confidential sponsor records in the dataset. The larger limitation is coverage: the simulator does not establish how the model handles sensor noise, different equipment, repair history or new operating regimes. Failures are rare, and the full-dataset majority class alone accounts for 96.61% of records. That imbalance makes an accuracy-only comparison misleading.

## Approach and why

We used fixed, contiguous partitions in UDI order. Keeping adjacent observations together avoids spreading near neighbours across partitions in the way a random row split can. UDI represents the dataset's order; we do not treat it as a verified record of dates, sites or machines. The test partition has a noticeably lower failure prevalence than training, which is one reason we report the class counts alongside the metrics.

| Partition | UDI range | Rows | Non-failures | Failures |
| --- | --- | ---: | ---: | ---: |
| Train | 1–6,000 | 6,000 | 5,745 | 255 |
| Validation | 6,001–8,000 | 2,000 | 1,955 | 45 |
| Test | 8,001–10,000 | 2,000 | 1,961 | 39 |

The inputs are product type, air temperature, process temperature, rotational speed, torque and tool wear. Each can be entered at inspection review. We excluded `UDI` and `Product ID` to prevent identifier shortcuts, the five failure-mode flags because they carry outcome information, and the target column itself because it supplies the answer. Training data alone was used to fit the one-hot encoding for type and the standardization for numeric features.

The majority baseline always predicts no failure and shows what accuracy can hide. Logistic Regression gives an interpretable linear reference. Random Forest uses 150 trees to model interactions between measurements. Both classical classifiers use balanced class weights. The PyTorch MLP provides a comparison with a nonlinear neural model: it has two 64-unit ReLU layers and one output logit, uses Adam with a learning rate of 0.001, and trains for 40 epochs with batches of up to 128. Its binary cross-entropy loss weights the failure class based on the training counts. Its sigmoid output is used as a score.

The comparison used the same fixed rows and seeds 42, 43 and 44. For the learned models, the threshold was selected on validation using failure-class F1, with higher recall breaking threshold ties. Mean validation F1 selected the family, with a preference for the simpler family within 0.02 of the best mean. That margin is a selection rule, not a confidence interval. The chosen family’s seed-42 model was then evaluated on the held-out test rows.

## Baseline and final results

All validation metrics below treat failure as the positive class. The F1 range shows variation across the three seeds on the same fixed validation rows; it does not show variability across sites or new time periods.

| Approach | Mean failure F1 | Mean precision | Mean recall | F1 range |
| --- | ---: | ---: | ---: | ---: |
| Majority baseline | 0.0000 | 0.0000 | 0.0000 | 0.0000–0.0000 |
| Logistic Regression | 0.3774 | 0.3279 | 0.4444 | 0.3774–0.3774 |
| Random Forest | 0.6231 | 0.5547 | 0.7111 | 0.6000–0.6538 |
| PyTorch MLP | 0.5181 | 0.4936 | 0.5556 | 0.4821–0.5778 |

The majority baseline reached **97.75% validation accuracy** but missed all 45 validation failures. Random Forest led the MLP by about **0.1050 mean F1**, above the 0.02 tie margin, and was selected. The saved seed-42 version `v0001` used the validation-selected threshold of **0.30**. Its seed-42 validation F1 was **0.6000**.

On the held-out test set, the selected model's failure-class precision was **0.6000**, recall **0.6923**, and F1 **0.6429**. Macro F1 was **0.8176** and accuracy was **98.50%**. Precision and recall met their 0.60 targets, but failure-class F1 was below 0.70, so the overall acceptance criteria were not met.

| Actual class | Predicted no failure | Predicted failure |
| --- | ---: | ---: |
| No failure | 1,943 | 18 |
| Failure | 12 | 27 |

The machine-side timing recorded in `reports/final.json` was about **0.014 seconds** for scoring one record. This is a single CPU measurement without the Gradio request or network overhead. The results, spread, and run settings are recorded in [reports/](reports/), with model details in the [model card](registry/v0001/MODEL_CARD.md).

### Error analysis

1. The ten highest-ranked errors were all false negatives. Their scores ranged from 0.000 to 0.108, far below the decision threshold of 0.30; they account for ten of the twelve missed failures. A small threshold adjustment would not recover these ten records, so the next study should investigate missing predictors or patterns the model did not learn.
2. Nine of the ten reviewed errors involved at least 200 minutes of tool wear, and nine were Type L. These are useful leads for follow-up, but the ten records were selected because they were errors. A future evaluation should compare group recall across all relevant records before concluding that one group performs worse.

## Deployment

The Gradio app reads `MODEL_VERSION` from the environment and defaults to the committed Random Forest `v0001`. Install from `environment.yml` and start it from the repository root with `conda run --no-capture-output -n industrial-failure python app.py`. The model bundle and metadata are under `registry/v0001/`. The app accepts one operating record and displays its score and an inspection recommendation. It validates the six input fields and reports when the selected model version is unavailable.

In local checks, the normal example returned **0.0000 / Routine**, the failure example returned **0.9597 / High**, and a speed of **−1 rpm** returned an input error instead of a score. These are functional checks with dataset examples, separate from model evaluation. The [demo examples](examples/README.md) preserve the inputs and responses. The Windows project environment also passed **21 automated tests**. A public Space deployment is not verified in this project snapshot. For sponsor hosting, confirm Python and dependency compatibility, package the application with the model and metadata, and define how changes, access and monitoring will be handled.

## Technical risks that remain

| Risk and evidence | Likelihood / impact | Action in the first three weeks |
| --- | --- | --- |
| The model may miss conditions requiring inspection: 12 of 39 test failures were missed. | High / high | Agree on the costs of missed failures and false alarms; measure recall and inspection workload on an independent sample. |
| Simulated records may differ from sponsor equipment, sensor noise or operating conditions. | High / high | Obtain real labelled equipment history, confirm units and measurement availability, and hold out machines or sites for evaluation. |
| The failure-mode flags and recorded target disagree in 27 rows. | Observed / medium | Document point-in-time labels and validate ambiguous records with maintenance staff before drawing failure-mode conclusions. |
| High wear and Type L appear often among the reviewed errors, without evidence of a group-level failure rate. | Uncertain / high | Compare recall and false-alarm rates by product type and wear on a representative evaluation set. |
| A model version or dependency mismatch can stop the app from loading. | Medium / medium | Pin the tested environment, ship the model and metadata together, and run startup and missing-model checks after each deployment. |

## Plan for the capstone

In week one, agree on the inspection workflow and decision costs with a sponsor and request timestamped sensor readings, equipment and site identifiers for splitting, and maintenance outcomes with documented labels. In week two, build a time- or equipment-based evaluation and compare the current approach against the majority and a simple rules-based baseline. In week three, run an offline inspection simulation to measure false alarms, missed failures and score stability before proposing a pilot.

We would reconsider the feasibility verdict once an independent, representative evaluation meets the agreed failure-class precision, recall and F1 targets and fits the team's actual inspection capacity. If the failure rate or available measurements differ from this study, the team should re-agree the thresholds and evaluation protocol before testing again.

## Team and sources

| Contributor | Work |
| --- | --- |
| Safaa Alhawasli (`safi111287`) | Repository and dependency setup, Gradio integration, model version configuration and local demonstration. |
| Md Kawsarul Islam (`kawsarbuet`) | Scope, data verification and documentation, feature schema and review of the PyTorch approach. |
| Artemio Lobrin (`Arte8`) | Split verification, model comparison, saved model version and error analysis. |
| Rafael Vieira (`rafaelvieiraCAN`) | Starter automated tests, demo records and app-use instructions. |

- Matzka, S. (2020). [AI4I 2020 Predictive Maintenance Dataset](https://doi.org/10.24432/C5HS5C). UCI Machine Learning Repository, CC BY 4.0.
- [scikit-learn documentation](https://scikit-learn.org/stable/), [PyTorch documentation](https://docs.pytorch.org/docs/stable/) and [Gradio documentation](https://www.gradio.app/docs) for the libraries used in the project.
- OpenAI ChatGPT assisted with code scaffolding, test coverage and documentation. The repository and saved run outputs contain the project implementation and evidence.
