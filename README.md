---
title: Industrial Machine Failure Detection
emoji: "🏭"
colorFrom: blue
colorTo: indigo
sdk: gradio
sdk_version: "6.5.1"
python_version: "3.13"
app_file: app.py
pinned: false
---

# Industrial Machine Failure Detection

### Live demo: [Try the app on Hugging Face](https://huggingface.co/spaces/SafaaAlhawasli/industrial-machine-failure-detection)
### Record link: [Project demonstration](https://drive.google.com/file/d/1bcOJrGpKFLAWF57Ws9iCFfd1CfaTTdKd/view?usp=drive_link)

This AIGC 5005 feasibility project uses six measurements from a current operating record to flag possible machine failures for manual inspection. It uses the synthetic [AI4I 2020 dataset](https://doi.org/10.24432/C5HS5C). The prototype does not forecast future failures or make safety decisions.

See [project scope](SCOPE.md), [data card](DATA.md) and [technical report](REPORT.md).

## Install and run locally

With Git and Conda available, open a terminal and run:

```powershell
git clone https://github.com/safi111287/industrial-machine-failure-detection.git
cd industrial-machine-failure-detection
conda env create -f environment.yml
conda run --no-capture-output -n industrial-failure python app.py
```

The environment uses Python 3.13 and the versions pinned in the requirements files. The app loads the committed Random Forest model in `registry/v0001/` by default. If you have set `MODEL_VERSION` in your shell or local `.env`, set it to `v0001` to use the submitted model:

```powershell
$env:MODEL_VERSION = "v0001"
```

The app opens at the local URL printed in the terminal. Leave the terminal running while you use the app.

## How to use the app

1. Choose product type `L`, `M` or `H`.
2. Enter air and process temperatures in kelvin, speed in rpm, torque in Nm and tool wear in minutes.
3. Click **Submit**. The app displays the model version, a failure score and an inspection recommendation. Scores of at least `0.30` are flagged for review. The score is not a calibrated probability.
4. Try the [verified demo examples](examples/README.md). To see an input check, enter a negative rotational speed and submit again.

## Verify the data and run the checks

```powershell
conda run -n industrial-failure python -m industrial.data
conda run -n industrial-failure python verify_split.py
conda run -n industrial-failure python -m ruff format --check .
conda run -n industrial-failure python -m ruff check .
conda run -n industrial-failure python -m pytest
```

The data command downloads the official CSV if it is absent, verifies the SHA-256 hash and writes `reports/data_check.json`. Internet access is needed for the first download. The raw CSV stays in the ignored `data/raw/` directory and is not required to start the app with the saved model.

## Reproduce the training run

```powershell
conda run --no-capture-output -n industrial-failure python -m industrial.train
```

Run training in a fresh clone when verifying reproducibility. It fits the models using the fixed split and settings in `configs/base.yaml`, writes a new registry version and regenerates the reports. See `reports/final.json` for the version produced by that run. Keep the submitted `v0001` results and artifacts together; training again is not needed to use the app.

The submitted model's held-out failure-class F1 was **0.6429**, below the **0.70** target. See the [technical report](REPORT.md) for the full comparison and limits.

## Deployment and demonstration

Local Gradio operation was verified using `v0001`. For a public Hugging Face Space, copy `app.py`, `requirements.txt`, this README, `industrial/`, `configs/` and `registry/v0001/`, preserving their paths. Set `MODEL_VERSION` to `v0001`. The Space does not need the raw dataset or a local `.env` file.
