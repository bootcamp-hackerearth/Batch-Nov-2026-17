import pytest

from models.entities import ModelVersion
from models.train import promote, should_promote
from tests.helpers import T0


def model(version, recall):
    return ModelVersion(version, T0.isoformat(), 0.7, recall, 0.9, 48.0, False)


def test_promotion_needs_strictly_higher_recall():
    """R-07."""
    current = model("v1", 0.80)
    assert should_promote(model("v2", 0.85), current) is True
    assert should_promote(model("v2", 0.80), current) is False      # equal is not higher
    assert should_promote(model("v2", 0.70), current) is False
    assert should_promote(model("v1", 0.50), None) is True          # first model


def test_promote_updates_the_flags():
    current, better = model("v1", 0.80), model("v2", 0.90)
    current.promoted = True
    assert promote(better, current) is True
    assert (current.promoted, better.promoted) == (False, True)
    worse = model("v3", 0.60)
    assert promote(worse, better) is False
    assert better.promoted is True
