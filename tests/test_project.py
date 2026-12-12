import pytest
from sklearn.dummy import DummyClassifier

from industrial.config import settings
from industrial.data import load_data, split
from industrial.features import EXCLUDED, FEATURES, TARGET
from industrial.model import preprocessing
from industrial.predictor import predict, validate
from industrial.registry import save_version


@pytest.fixture(scope="module")
def data_frame():
    return load_data(settings())


def test_loader_returns_both_label_classes(data_frame):
    assert set(data_frame[TARGET]) == {0, 1}


@pytest.mark.parametrize("column", [*EXCLUDED, TARGET])
def test_target_identifiers_and_failure_flags_are_not_features(column):
    assert column not in FEATURES


@pytest.mark.parametrize("rpm", [0, -1])
def test_predictor_rejects_nonpositive_speed(rpm):
    with pytest.raises(ValueError):
        validate(("M", 298.1, 308.6, rpm, 42.8, 0))


@pytest.mark.parametrize("product_type", ["X", "", None])
def test_predictor_rejects_invalid_product_type(product_type):
    with pytest.raises(ValueError):
        validate((product_type, 298.1, 308.6, 1551, 42.8, 0))


@pytest.mark.parametrize(
    "values",
    [
        ("M", 308.6, 298.1, 1551, 42.8, 0),
    ],
)
def test_process_temperature_must_not_be_below_air_temperature(values):
    with pytest.raises(ValueError):
        validate(values)


@pytest.mark.parametrize("wear", [-1, -10])
def test_tool_wear_cannot_be_negative(wear):
    with pytest.raises(ValueError):
        validate(("M", 298.1, 308.6, 1551, 42.8, wear))


def test_validate_returns_dataframe():
    frame = validate(("M", 298.1, 308.6, 1551, 42.8, 0))

    assert list(frame.columns) == FEATURES
    assert len(frame) == 1


def test_split_is_disjoint_and_covers_the_dataset(data_frame):
    parts = split(data_frame, settings())
    identifiers = [set(part["UDI"]) for part in parts]

    assert [len(part) for part in parts] == [6000, 2000, 2000]
    assert all(set(part[TARGET]) == {0, 1} for part in parts)
    assert set.union(*identifiers) == set(data_frame["UDI"])
    assert sum(map(len, identifiers)) == len(data_frame)


def test_predict_loads_saved_model_and_returns_score(tmp_path, monkeypatch, data_frame):
    sample = data_frame.groupby(TARGET).head(1)
    preprocessor = preprocessing()
    inputs = preprocessor.fit_transform(sample[FEATURES])
    model = DummyClassifier(strategy="prior").fit(inputs, sample[TARGET])
    bundle = {
        "kind": "dummy",
        "model": model,
        "preprocessor": preprocessor,
        "threshold": 0.5,
    }
    version = save_version(
        tmp_path, bundle, {"data_sha256": "test-fixture", "metrics": {}}
    )
    monkeypatch.setenv("REGISTRY", str(tmp_path))
    monkeypatch.setenv("MODEL_VERSION", version)

    result = predict("M", 298.1, 308.6, 1551, 42.8, 0)

    assert result.startswith(f"{version} | Failure score: ")
    score = float(result.split("Failure score: ", 1)[1].split(" | ", 1)[0])
    assert 0 <= score <= 1


def test_predict_reports_missing_model(tmp_path, monkeypatch):
    monkeypatch.setenv("REGISTRY", str(tmp_path))
    monkeypatch.setenv("MODEL_VERSION", "v9999")

    result = predict("M", 298.1, 308.6, 1551, 42.8, 0)

    assert result.startswith("Model unavailable")
