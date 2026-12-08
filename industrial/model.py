import numpy as np
import torch
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from torch import nn

from industrial.features import FEATURES


def preprocessing():
    return ColumnTransformer(
        [
            (
                "type",
                OneHotEncoder(handle_unknown="error", sparse_output=False),
                ["Type"],
            ),
            ("numeric", StandardScaler(), FEATURES[1:]),
        ]
    )


def network(width, hidden):
    return nn.Sequential(
        nn.Linear(width, hidden),
        nn.ReLU(),
        nn.Linear(hidden, hidden),
        nn.ReLU(),
        nn.Linear(hidden, 1),
    )


def fit_mlp(x, y, cfg, seed):
    torch.set_num_threads(1)
    torch.manual_seed(seed)
    torch.use_deterministic_algorithms(True)
    x = torch.tensor(x, dtype=torch.float32)
    y = torch.tensor(np.asarray(y), dtype=torch.float32).reshape(-1, 1)
    model = network(x.shape[1], cfg["hidden"])
    loss_fn = nn.BCEWithLogitsLoss(pos_weight=(len(y) - y.sum()) / y.sum())
    optimizer = torch.optim.Adam(model.parameters(), lr=cfg["learning_rate"])
    for _ in range(cfg["epochs"]):
        for idx in torch.randperm(len(y)).split(cfg["batch"]):
            optimizer.zero_grad()
            loss_fn(model(x[idx]), y[idx]).backward()
            optimizer.step()
    return model.eval()


def scores(bundle, frame):
    x = bundle["preprocessor"].transform(frame[FEATURES])
    if bundle["kind"] == "mlp":
        with torch.no_grad():
            return (
                torch.sigmoid(bundle["model"](torch.tensor(x, dtype=torch.float32)))
                .numpy()
                .ravel()
            )
    return bundle["model"].predict_proba(x)[:, 1]
