"""Resampling schemes for dependent financial time series.

Monthly portfolio returns are not iid. Volatility clusters, drawdowns are
path-dependent, and the serial dependence is exactly what makes a tail metric
what it is. Resampling months independently therefore destroys the dependence
that produces drawdowns and understates the sampling error of any path
functional.

Two schemes are provided:

- ``stationary_bootstrap`` (Politis & Romano, 1994): blocks of geometrically
  distributed length, mean ``mean_block``. The standard choice for stationary
  weakly dependent data.
- ``moving_block_bootstrap`` (Künsch, 1989): fixed-length overlapping blocks.

Both return integer index arrays so they can drive any paired comparison. The
same index array must be applied to both strategies, otherwise the comparison
is not paired and the interval is for two independent samples.

The block length is a modelling choice, not an estimate. ``BLOCK_GRID`` is the
sensitivity set used in the paper; reporting a single block length as if it were
optimal would be a false precision.
"""

from __future__ import annotations

import math
from statistics import NormalDist

import numpy as np

__all__ = [
    "BLOCK_GRID",
    "DEFAULT_MEAN_BLOCK",
    "block_bootstrap_ci",
    "minimum_detectable_effect",
    "moving_block_indices",
    "stationary_bootstrap_indices",
]

#: Mean block length used as the primary case. Six months is one semester: long
#: enough to retain a typical volatility regime, short enough to leave ~30
#: effective blocks in a 179-month sample.
DEFAULT_MEAN_BLOCK = 6

#: Sensitivity grid. One month is the iid case and is reported only as a
#: reference, not as a valid interval for a path-dependent statistic.
BLOCK_GRID = (1, 3, 6, 12, 24)


def _check_bootstrap_inputs(n: int, mean_block: float) -> None:
    if not isinstance(n, (int, np.integer)) or n < 2:
        raise ValueError("n must be an integer of at least 2")
    if not math.isfinite(mean_block) or mean_block < 1.0:
        raise ValueError("mean_block must be finite and at least 1")


def stationary_bootstrap_indices(
    n: int,
    mean_block: float = DEFAULT_MEAN_BLOCK,
    rng: np.random.Generator | None = None,
) -> np.ndarray:
    """Draw one stationary-bootstrap index path.

    Each block starts at a uniformly drawn index and continues with probability
    ``1 - 1/mean_block``, wrapping at ``n`` (the circular version). The result
    has length ``n`` and can contain repeated indices.
    """
    _check_bootstrap_inputs(n, mean_block)
    generator = np.random.default_rng() if rng is None else rng
    restart = 1.0 / float(mean_block)
    indices = np.empty(n, dtype=np.int64)
    position = int(generator.integers(0, n))
    for step in range(n):
        indices[step] = position
        if generator.random() < restart:
            position = int(generator.integers(0, n))
        else:
            position = (position + 1) % n
    return indices


def moving_block_indices(
    n: int,
    block_length: int,
    rng: np.random.Generator | None = None,
) -> np.ndarray:
    """Draw one moving-block index path of fixed block length.

    Blocks start uniformly in ``[0, n - block_length]`` so no wrap is needed.
    """
    if not isinstance(block_length, (int, np.integer)) or block_length < 1:
        raise ValueError("block_length must be a positive integer")
    _check_bootstrap_inputs(n, float(block_length))
    if block_length > n:
        raise ValueError("block_length cannot exceed n")
    generator = np.random.default_rng() if rng is None else rng
    n_blocks = int(math.ceil(n / block_length))
    starts = generator.integers(0, n - block_length + 1, size=n_blocks)
    indices = np.concatenate([np.arange(start, start + block_length) for start in starts])
    return indices[:n].astype(np.int64)


def block_bootstrap_ci(
    values: np.ndarray,
    statistic,
    *,
    reps: int = 2000,
    mean_block: float = DEFAULT_MEAN_BLOCK,
    level: float = 0.90,
    seed: int = 42,
    scheme: str = "stationary",
) -> dict[str, float]:
    """Percentile bootstrap interval for a scalar statistic of a 1-D series.

    Args:
        values: The series to resample, one observation per period.
        statistic: Callable mapping a resampled 1-D array to a float.
        reps: Bootstrap repetitions.
        mean_block: Mean block length (stationary scheme) or fixed block length
            (moving scheme).
        level: Central coverage level, e.g. ``0.90``.
        seed: Seed for the resampling generator.
        scheme: ``"stationary"`` or ``"moving"``.

    Returns:
        A dict with ``estimate``, ``low``, ``high``, ``se`` and ``reps``. ``se``
        is the bootstrap standard deviation, used for minimum-detectable-effect
        calculations; it is not a confidence interval.
    """
    array = np.asarray(values, dtype=float).ravel()
    if array.size < 4:
        raise ValueError("need at least four observations")
    if not np.isfinite(array).all():
        raise ValueError("values contain non-finite entries")
    if not 0.0 < level < 1.0:
        raise ValueError("level must lie strictly between 0 and 1")
    if scheme not in ("stationary", "moving"):
        raise ValueError("scheme must be 'stationary' or 'moving'")

    rng = np.random.default_rng(seed)
    n = array.size
    draws = np.empty(reps, dtype=float)
    for repeat in range(reps):
        if scheme == "stationary":
            index = stationary_bootstrap_indices(n, mean_block, rng)
        else:
            index = moving_block_indices(n, int(mean_block), rng)
        draws[repeat] = float(statistic(array[index]))

    tail = (1.0 - level) / 2.0
    return {
        "estimate": float(statistic(array)),
        "low": float(np.nanpercentile(draws, 100.0 * tail)),
        "high": float(np.nanpercentile(draws, 100.0 * (1.0 - tail))),
        "se": float(np.nanstd(draws, ddof=1)),
        "reps": float(reps),
    }


def minimum_detectable_effect(
    standard_error: float,
    *,
    alpha: float = 0.10,
    power: float = 0.80,
) -> float:
    """Effect size needed for a one-sided test to reject at ``alpha``.

    For a one-sided lower-bound test ``H0: delta <= 0`` with a normal
    approximation, the effect that is detected with probability ``power`` is

        MDE = (z_{1-alpha} + z_{power}) * SE.

    The result is in the units of the statistic. It is the smallest true effect
    that the design would find, not the smallest effect that matters.
    """
    if not math.isfinite(standard_error) or standard_error < 0.0:
        raise ValueError("standard_error must be finite and non-negative")
    if not 0.0 < alpha < 0.5:
        raise ValueError("alpha must lie in (0, 0.5)")
    if not 0.0 < power < 1.0:
        raise ValueError("power must lie in (0, 1)")
    normal = NormalDist()
    return float((normal.inv_cdf(1.0 - alpha) + normal.inv_cdf(power)) * standard_error)
