import math
import os

import pandas as pd

from industrial.config import location, settings
from industrial.features import FEATURES
from industrial.model import scores
from industrial.registry import load_version


def validate(values):
    if len(values) != 6 or values[0] not in ("L", "M", "H"):
        raise ValueError("Choose product type L, M or H and enter five measurements.")
    try:
        nums = [float(v) for v in values[1:]]
    except (ValueError, TypeError):
        raise ValueError("Enter five numeric measurements.") from None
    if (
        not all(math.isfinite(v) for v in nums)
        or any(v <= 0 for v in nums[:4])
        or nums[4] < 0
    ):
        raise ValueError("Measurements must be finite and positive; wear may be zero.")
    if nums[1] < nums[0]:
        raise ValueError(
            "Process temperature must not be below air temperature for this prototype."
        )
    return pd.DataFrame([[values[0], *nums]], columns=FEATURES)


def predict(*values):
    try:
        frame = validate(values)
    except ValueError as exc:
        return f"Invalid input: {exc}"
    cfg = settings()
    version = os.getenv("MODEL_VERSION", "v0001")
    try:
        bundle = load_version(location(cfg, "registry"), version)
        score = float(scores(bundle, frame)[0])
        priority = (
            "High: review record"
            if score >= bundle["threshold"]
            else "Routine: follow normal procedure"
        )
        return f"{version} | Failure score: {score:.4f} | {priority}. Educational estimate, not a safety decision."
    except (OSError, ValueError, KeyError, RuntimeError):
        return "Model unavailable or invalid. Check MODEL_VERSION and registry files."
