from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)


def metrics(y, scores, threshold):
    pred = (scores >= threshold).astype(int)
    return {
        "f1": f1_score(y, pred, zero_division=0),
        "precision": precision_score(y, pred, zero_division=0),
        "recall": recall_score(y, pred, zero_division=0),
        "macro_f1": f1_score(y, pred, average="macro", zero_division=0),
        "accuracy": accuracy_score(y, pred),
        "confusion": confusion_matrix(y, pred, labels=[0, 1]).tolist(),
    }


def choose_threshold(y, scores, cfg):
    candidates = [(t, metrics(y, scores, t)) for t in cfg["thresholds"]]
    return max(candidates, key=lambda pair: (pair[1]["f1"], pair[1]["recall"]))
