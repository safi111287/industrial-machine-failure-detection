import hashlib
import io
import json
import urllib.request
import zipfile

import pandas as pd

from industrial.config import location, settings
from industrial.features import EXCLUDED, FEATURES, TARGET


def fingerprint(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_data(cfg):
    path = location(cfg, "data_path")
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(cfg["source"], timeout=60) as response:
            archive = zipfile.ZipFile(io.BytesIO(response.read()))
        path.write_bytes(archive.read("ai4i2020.csv"))
    if fingerprint(path) != cfg["expected_sha256"]:
        raise ValueError(
            "Dataset fingerprint mismatch; verify source before proceeding."
        )
    frame = pd.read_csv(path)
    if set(frame.columns) != set(FEATURES + EXCLUDED + [TARGET]):
        raise ValueError("Unexpected dataset columns")
    if frame.isna().any().any() or set(frame[TARGET]) != {0, 1}:
        raise ValueError("Invalid labels or missing data")
    if not frame["UDI"].is_monotonic_increasing or not frame["UDI"].is_unique:
        raise ValueError("Invalid row ordering")
    return frame


def split(frame, cfg):
    from industrial.split import split as split_dataset

    return split_dataset(frame, cfg)


def main():
    cfg = settings()
    frame = load_data(cfg)
    out = location(cfg, "reports")
    out.mkdir(parents=True, exist_ok=True)
    info = {
        "sha256": fingerprint(location(cfg, "data_path")),
        "shape": list(frame.shape),
        "missing": int(frame.isna().sum().sum()),
        "first_rows": frame.head(2).to_dict("records"),
    }
    (out / "data_check.json").write_text(json.dumps(info, indent=2))
    print(json.dumps(info, indent=2))


if __name__ == "__main__":
    main()
