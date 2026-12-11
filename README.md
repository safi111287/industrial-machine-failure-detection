# Industrial Machine Failure Detection

AIGC 5005 group project using the AI4I 2020 dataset to detect machine failures.

## How to Use the App

1. Open the application.
2. Select the product type (L, M, or H).
3. Enter the five machine measurements.
4. Click Predict.
5. Review the returned failure score and recommendation.

## Notes

The example records were selected directly from the verified AI4I 2020 dataset and are intended for application validation during demonstrations.
## Testing

The project includes automated tests covering data loading, feature exclusions, input validation, temperature checks, and tool wear validation.

Appraoch and Why

Train      UDI 1-6000 | rows=6,000 | no failure=5,745 | failure=255
Validation UDI 6001-8000 | rows=2,000 | no failure=1,955 | failure=45
Test       UDI 8001-10000 | rows=2,000 | no failure=1,961 | failure=39
PASS: All rows covered, no overlap, both labels in each partition.

Baseline and classical models
The majority-class baseline always predicts the most common label in the training set, which is no failure. On the validation set, it would correctly classify 1,955 of 2,000 observations, giving 97.75% accuracy while missing all 45 failures. Its failure-class recall and F1 are both zero. Precision is reported as zero because the baseline makes no positive predictions.

Logistic Regression provides a linear reference model. It learns how the six input features contribute to the log-odds of failure and uses balanced class weights to give the rare failure class more influence during training.

Random Forest combines 150 decision trees. Each tree learns rules from the operating measurements, allowing the model to capture nonlinear relationships and interactions, such as combinations of rotational speed and torque. It also uses balanced class weights.
Validation comparison and model selection
The majority baseline, Logistic Regression, Random Forest, and PyTorch MLP will use the same fixed training and validation partitions. Preprocessing is fitted on training data. All four models will be evaluated on the same 2,000 validation observations, with machine failure (1) as the positive class.
Metric	What it measures
Precision	Of the observations flagged as failures, how many actually failed?
Recall	Of the actual failures, how many did the model detect?
F1	How well does the model balance failure-class precision and recall?


For Logistic Regression, Random Forest, and the MLP, the classification threshold is selected on validation by maximizing failure-class F1, with higher recall breaking threshold ties. Model families are compared by mean validation F1 across seeds 42, 43, and 44. The configured selection rule favors the simpler family when its mean is within 0.02 F1 of the best. The selected family’s seed-42 model and validation-selected threshold are then used for the single held-out test evaluation.

Baseline and final results
All four models were evaluated on the same 2,000 validation observations, including 45 failures. Metrics treat machine failure (1) as the positive class. The table reports means across seeds 42, 43, and 44, with the observed F1 range showing variation across runs.
Model	Mean failure F1	Mean failure precision	Mean failure recall	Validation F1 range
Majority baseline	0.0000	0.0000	0.0000	0.0000–0.0000
Logistic Regression	0.3774	0.3279	0.4444	0.3774–0.3774
Random Forest	0.6231	0.5547	0.7111	0.6000–0.6538
PyTorch MLP	0.5181	0.4936	0.5556	0.4821–0.5778


The majority baseline reached 97.75% validation accuracy while missing all 45 failures. Random Forest led the MLP by 0.1050 mean validation F1, exceeding the 0.02 selection margin. The seed-42 Random Forest used a validation-selected threshold of 0.30 and was saved as registry version v0001.

Only the selected Random Forest was evaluated on the held-out test set. It detected 27 of 39 failures, missed 12, and flagged 18 non-failures for inspection. Failure-class precision was 0.6000, recall was 0.6923, and F1 was 0.6429. Precision and recall met their 0.60 targets, while F1 fell short of the 0.70 target.

Error analysis
The ten highest-ranked test errors were all missed failures. Their Random Forest failure scores ranged from 0.000 to 0.108, well below the 0.30 decision threshold. These rows account for 10 of the 12 false negatives. A small reduction in the cutoff would still leave all ten classified as non-failures.
The missed failures often involved high tool wear and Type L products. Nine of the ten rows had at least 200 minutes of tool wear, and nine were Type L. This pattern describes the ten reviewed errors. Estimating whether the model misses failures more often in those groups would require comparing recall across groups on the full test set.
