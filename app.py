import gradio as gr
from yaml import YAMLError

MODEL_UNAVAILABLE = (
    "Model unavailable or invalid. Check MODEL_VERSION, project settings, and registry files."
)


def run_prediction(*values):
    try:
        from industrial.predictor import predict
    except ModuleNotFoundError as exc:
        if exc.name in {"industrial", "industrial.predictor"}:
            return "Model unavailable. The team predictor has not been added to this checkout."
        raise

    try:
        return predict(*values)
    except (OSError, ValueError, KeyError, TypeError, RuntimeError, YAMLError):
        return MODEL_UNAVAILABLE


def build_app():
    return gr.Interface(
        fn=run_prediction,
        inputs=[
            gr.Dropdown(choices=["L", "M", "H"], value="M", label="Product type"),
            gr.Number(label="Air temperature (K)"),
            gr.Number(label="Process temperature (K)"),
            gr.Number(label="Rotational speed (rpm)"),
            gr.Number(label="Torque (Nm)"),
            gr.Number(label="Tool wear (min)"),
        ],
        outputs=gr.Textbox(label="Failure score and inspection recommendation"),
        title="Industrial Machine Failure Detection",
        description=(
            "Enter the readings for one operating record. This classroom prototype uses "
            "synthetic data to flag records for inspection. Its score is not a calibrated "
            "probability or a forecast of a future failure."
        ),
    )


app = build_app()

if __name__ == "__main__":
    app.launch()
