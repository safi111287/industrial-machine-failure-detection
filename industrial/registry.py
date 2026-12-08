import importlib.metadata as md
import json

import joblib

from industrial.data import fingerprint


def save_version(root, bundle, metadata):
    root.mkdir(parents=True, exist_ok=True)
    number = (
        max([int(p.name[1:]) for p in root.glob("v[0-9]*") if p.is_dir()] or [0]) + 1
    )
    version = root / f"v{number:04d}"
    version.mkdir()
    model = version / "model.joblib"
    joblib.dump(bundle, model, compress=3)
    metadata = {
        **metadata,
        "version": version.name,
        "model_sha256": fingerprint(model),
        "libraries": {
            n: md.version(n)
            for n in ["torch", "scikit-learn", "numpy", "pandas", "joblib"]
        },
    }
    (version / "metadata.json").write_text(json.dumps(metadata, indent=2))
    (version / "MODEL_CARD.md").write_text(
        f"# {version.name}\n\n## Intended use\nHuman inspection prioritization only.\n\n"
        f"## Model\n{bundle['kind']}; threshold {bundle['threshold']}.\n\n"
        f"## Data\nAI4I synthetic dataset; SHA-256 {metadata['data_sha256']}.\n\n"
        f"## Results\n{json.dumps(metadata['metrics'])}\n\n"
        "## Limits\nNot a future forecast or calibrated probability; synthetic labels, rare failures and domain shift.\n"
    )
    return version.name


def load_version(root, version):
    if not version.startswith("v") or not version[1:].isdigit():
        raise ValueError("Invalid model version")
    folder = root / version
    metadata = json.loads((folder / "metadata.json").read_text())
    path = folder / "model.joblib"
    if fingerprint(path) != metadata["model_sha256"]:
        raise ValueError("Model fingerprint mismatch")
    return joblib.load(path)
