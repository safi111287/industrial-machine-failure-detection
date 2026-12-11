# Gradio Demo Examples

The two valid examples below come from the AI4I 2020 dataset. They were tested locally at `http://127.0.0.1:7860/` using Random Forest model version `v0001`.

| Case | Product type | Air temperature (K) | Process temperature (K) | Rotational speed (rpm) | Torque (Nm) | Tool wear (min) | Reference label | Failure score | App recommendation |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Normal record | M | 298.1 | 308.6 | 1551 | 42.8 | 0 | 0 | 0.0000 | Routine: follow normal procedure |
| Failure record | L | 298.9 | 309.1 | 2861 | 4.6 | 143 | 1 | 0.9597 | High: review record |

These examples demonstrate the app's output. The held-out test results are reported separately in `reports/final.json`.

## Invalid Input Check

Use the failure example above and change only the rotational speed to `-1 rpm`.

Observed response:

> Invalid input: Measurements must be finite and positive; wear may be zero.

The app rejected the input without returning a failure score.