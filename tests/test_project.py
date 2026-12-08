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
