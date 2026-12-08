from __future__ import annotations

from statistics import NormalDist

import pytest

from epistemic_dro.bootstrap import minimum_detectable_effect
from epistemic_dro.validation import (
    power_at_effect,
    required_observations,
    standardized_effect,
)


def test_power_at_the_mde_is_the_declared_power() -> None:
    standard_error = 0.01
    mde = minimum_detectable_effect(standard_error, alpha=0.05, power=0.80)
    assert power_at_effect(mde, standard_error, alpha=0.05) == pytest.approx(0.80)


def test_power_is_symmetric_in_the_sign_of_the_effect() -> None:
    positive = power_at_effect(0.02, 0.01, alpha=0.05)
    negative = power_at_effect(-0.02, 0.01, alpha=0.05)
    assert positive == pytest.approx(negative)


def test_power_increases_with_the_effect() -> None:
    small = power_at_effect(0.01, 0.01, alpha=0.05)
    large = power_at_effect(0.03, 0.01, alpha=0.05)
    assert 0.0 <= small < large <= 1.0


def test_required_observations_at_the_mde_is_the_current_sample() -> None:
    standard_error = 0.01
    n = 179
    mde = minimum_detectable_effect(standard_error, alpha=0.05, power=0.80)
    assert required_observations(mde, standard_error, n=n) == pytest.approx(n)


def test_required_observations_scale_with_the_square_of_the_effect() -> None:
    standard_error = 0.01
    n = 179
    mde = minimum_detectable_effect(standard_error, alpha=0.05, power=0.80)
    doubled = required_observations(2.0 * mde, standard_error, n=n)
    assert doubled == pytest.approx(n / 4.0)


def test_required_observations_is_infinite_at_zero_effect() -> None:
    assert required_observations(0.0, 0.01, n=179) == float("inf")


def test_standardized_effect_is_the_effect_in_se_units() -> None:
    assert standardized_effect(0.02, 0.01) == pytest.approx(2.0)


def test_power_matches_the_normal_formula() -> None:
    effect, standard_error = 0.025, 0.01
    expected = NormalDist().cdf(effect / standard_error - NormalDist().inv_cdf(0.95))
    assert power_at_effect(effect, standard_error, alpha=0.05) == pytest.approx(expected)


def test_invalid_inputs_are_rejected() -> None:
    with pytest.raises(ValueError):
        power_at_effect(0.01, 0.0)
    with pytest.raises(ValueError):
        power_at_effect(0.01, 0.01, alpha=0.7)
    with pytest.raises(ValueError):
        required_observations(0.01, 0.01, n=1)
    with pytest.raises(ValueError):
        required_observations(0.01, 0.01, n=179, power=1.0)
    with pytest.raises(ValueError):
        standardized_effect(float("nan"), 0.01)
