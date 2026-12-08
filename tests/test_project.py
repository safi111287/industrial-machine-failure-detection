import pytest

from industrial.config import settings
from industrial.data import load_data
from industrial.features import EXCLUDED, FEATURES, TARGET
from industrial.predictor import validate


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