from industrial.features import TARGET


def split(frame, cfg):
    a = int(len(frame) * cfg["train_fraction"])
    b = a + int(len(frame) * cfg["validation_fraction"])
    parts = (frame.iloc[:a], frame.iloc[a:b], frame.iloc[b:])
    if any(set(p[TARGET]) != {0, 1} for p in parts):
        raise ValueError("Both classes required in each partition")
    return parts
