# v0001

## Intended use
Human inspection prioritization only.

## Model
forest; threshold 0.3.

## Data
AI4I synthetic dataset; SHA-256 dc6630cd9b1f0f853922fad78a1b6436570d3f1ec863f1dd5c4340ac56bc8a8e.

## Results
{"selected": "forest", "seed": 42, "threshold": 0.3, "validation": {"kind": "forest", "seed": 42, "threshold": 0.3, "f1": 0.6, "precision": 0.5454545454545454, "recall": 0.6666666666666666, "macro_f1": 0.7948717948717949, "accuracy": 0.98, "confusion": [[1930, 25], [15, 30]]}, "checkpoint": false, "test": {"f1": 0.6428571428571429, "precision": 0.6, "recall": 0.6923076923076923, "macro_f1": 0.8175981322048738, "accuracy": 0.985, "confusion": [[1943, 18], [12, 27]]}, "cpu_seconds": 0.013579899998148903, "meets_targets": false}

## Limits
Not a future forecast or calibrated probability; synthetic labels, rare failures and domain shift.
