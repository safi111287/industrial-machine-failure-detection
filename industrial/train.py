import argparse
import json
import time
import uuid

import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression

from industrial.config import location, settings
from industrial.data import load_data, split, main as data_check
from industrial.evaluate import choose_threshold, metrics
from industrial.features import FEATURES, TARGET
from industrial.model import fit_mlp, preprocessing, scores
from industrial.registry import save_version
from industrial.tracking import record


def train(checkpoint=False):
    data_check()
    cfg = settings()
    out = location(cfg, "reports")
    out.mkdir(parents=True, exist_ok=True)
    tr, va, te = split(load_data(cfg), cfg)
    prep = preprocessing()
    x = prep.fit_transform(tr[FEATURES])
    y = tr[TARGET]
    rows, bundles = [], {}
    run = str(uuid.uuid4())
    kinds = (
        ["majority", "logistic"]
        if checkpoint
        else ["majority", "logistic", "forest", "mlp"]
    )
    for kind in kinds:
        for seed in cfg["seeds"]:
            if kind == "mlp":
                model = fit_mlp(x, y, cfg, seed)
            else:
                model = {
                    "majority": DummyClassifier(strategy="most_frequent"),
                    "logistic": LogisticRegression(
                        C=cfg["logistic_c"],
                        class_weight="balanced",
                        max_iter=1000,
                        random_state=seed,
                    ),
                    "forest": RandomForestClassifier(
                        n_estimators=cfg["forest_trees"],
                        min_samples_leaf=cfg["forest_min_leaf"],
                        class_weight="balanced",
                        random_state=seed,
                        n_jobs=1,
                    ),
                }[kind].fit(x, y)
            bundle = {"kind": kind, "model": model, "preprocessor": prep}
            s = scores(bundle, va)
            threshold, m = (
                (0.5, metrics(va[TARGET], s, 0.5))
                if kind == "majority"
                else choose_threshold(va[TARGET], s, cfg)
            )
            bundle["threshold"] = threshold
            row = {"kind": kind, "seed": seed, "threshold": threshold, **m}
            rows.append(row)
            bundles[kind, seed] = bundle
            record(
                out / "runs.jsonl",
                {
                    "run": run,
                    "stage": "validation",
                    "settings": cfg,
                    "data_sha256": cfg["expected_sha256"],
                    **row,
                },
            )
    table = pd.DataFrame(rows)
    table.to_csv(out / "results.csv", index=False)
    summary = table.groupby("kind")["f1"].agg(["mean", "std", "min", "max"])
    summary.to_csv(out / "spread.csv")
    best = summary["mean"].max()
    selected = next(
        k for k in kinds if summary.loc[k, "mean"] >= best - cfg["tie_margin"]
    )
    bundle = bundles[selected, cfg["seed"]]
    result = {
        "selected": selected,
        "seed": cfg["seed"],
        "threshold": bundle["threshold"],
        "validation": next(
            r for r in rows if r["kind"] == selected and r["seed"] == cfg["seed"]
        ),
        "checkpoint": checkpoint,
    }
    if not checkpoint:
        s = scores(bundle, te)
        m = metrics(te[TARGET], s, bundle["threshold"])
        result["test"] = m
        pred = (s >= bundle["threshold"]).astype(int)
        errors = te[FEATURES + [TARGET]].copy()
        errors["score"] = s
        errors["prediction"] = pred
        errors["wrong"] = pred != te[TARGET].to_numpy()
        errors["confidence_error"] = np.abs(s - te[TARGET].to_numpy())
        errors.sort_values(["wrong", "confidence_error"], ascending=False).head(
            10
        ).to_csv(out / "worst_predictions.csv", index=False)
        start = time.perf_counter()
        scores(bundle, va.iloc[:1])
        result["cpu_seconds"] = time.perf_counter() - start
        result["meets_targets"] = (
            m["f1"] >= cfg["min_f1"]
            and m["precision"] >= cfg["min_precision"]
            and m["recall"] >= cfg["min_recall"]
            and result["cpu_seconds"] < cfg["latency_limit"]
            and m["f1"] > 0
        )
        record(
            out / "runs.jsonl",
            {
                "run": run,
                "stage": "test",
                "settings": cfg,
                "data_sha256": cfg["expected_sha256"],
                **result,
            },
        )
    result["version"] = save_version(
        location(cfg, "registry"),
        bundle,
        {"settings": cfg, "data_sha256": cfg["expected_sha256"], "metrics": result},
    )
    (out / ("checkpoint.json" if checkpoint else "final.json")).write_text(
        json.dumps(result, indent=2)
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--checkpoint", action="store_true")
    train(parser.parse_args().checkpoint)
