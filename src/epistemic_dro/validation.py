"""Validation-adequacy math for decision-level model validation.

A validation finding is only as strong as the test that produced it. The
functions here convert a standard error into the three quantities a validation
report needs:

- the minimum detectable effect (MDE) at a declared power;
- the power of the design at the effect that was actually observed;
- the sample multiple needed to detect that observed effect at the declared
  power.

All three are design diagnostics, not estimates of the true effect. They assume
the normal approximation used by the project's bootstrap intervals. A different
noise model would change the numbers, so the assumptions travel with the result.
"""

from __future__ import annotations

import math
from statistics import NormalDist

from epistemic_dro.bootstrap import minimum_detectable_effect

__all__ = [
    "power_at_effect",
    "required_observations",
    "standardized_effect",
]


def _check_effect(effect: float, standard_error: float) -> None:
    if not math.isfinite(float(effect)):
        raise ValueError("effect must be finite")
    if not math.isfinite(float(standard_error)) or standard_error <= 0.0:
        raise ValueError("standard_error must be finite and positive")


def power_at_effect(
    effect: float,
    standard_error: float,
    *,
    alpha: float = 0.05,
) -> float:
    """Power of a one-sided test at the observed effect.

    The test is ``H0: effect <= 0`` against ``H1: effect > 0`` at one-sided
    level ``alpha``. The sign of ``effect`` is ignored because a negative effect
    is tested in the opposite direction with the same power. The result is a
    normal-approximation diagnostic, not a guarantee.
    """
    _check_effect(effect, standard_error)
    if not 0.0 < alpha < 0.5:
        raise ValueError("alpha must lie in (0, 0.5)")
    critical = NormalDist().inv_cdf(1.0 - alpha)
    return float(NormalDist().cdf(abs(float(effect)) / float(standard_error) - critical))


def required_observations(
    effect: float,
    standard_error: float,
    *,
    n: int,
    alpha: float = 0.05,
    power: float = 0.80,
) -> float:
    """Sample size needed to detect ``effect`` at the declared power.

    The standard error is assumed to scale as ``1 / sqrt(n)``. The result is a
    multiple of the current sample, not a new estimate of the effect. It returns
    ``inf`` when the observed effect is exactly zero.
    """
    _check_effect(effect, standard_error)
    if not isinstance(n, (int,)) or n < 2:
        raise ValueError("n must be an integer of at least 2")
    if not 0.0 < power < 1.0:
        raise ValueError("power must lie in (0, 1)")
    if float(effect) == 0.0:
        return float("inf")
    mde = minimum_detectable_effect(float(standard_error), alpha=alpha, power=power)
    return float(n) * (mde / abs(float(effect))) ** 2


def standardized_effect(effect: float, standard_error: float) -> float:
    """Observed effect in standard-error units (a design diagnostic)."""
    _check_effect(effect, standard_error)
    return float(effect) / float(standard_error)
