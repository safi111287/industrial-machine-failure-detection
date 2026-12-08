# Gradio demo examples

Choose one known normal record and one known failure record for demonstration.
Fill the input values with the reference labels. Then run the app and record its
actual response; an incorrect answer is still an observation.

| Case | Type | Air temperature (K) | Process temperature (K) | Speed (rpm) | Torque (Nm) | Tool wear (min) | Reference label | Actual app response |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Normal | M | 298.1 | 308.6 | 1551 | 42.8 | 0 | 0 | Pending |
| Failure | L | 298.9 | 309.1 | 2861 | 4.6 | 143 | 1 | Pending |

Record the tested app version and deployment URL (or local start line) when ready.