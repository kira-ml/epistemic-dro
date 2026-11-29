from __future__ import annotations

import numpy as np
import pytest

from epistemic_dro.bootstrap import (
    BLOCK_GRID,
    block_bootstrap_ci,
    minimum_detectable_effect,
    moving_block_indices,
    stationary_bootstrap_indices,
)


def test_stationary_bootstrap_shape_and_range() -> None:
    indices = stationary_bootstrap_indices(50, 6.0, np.random.default_rng(0))
    assert indices.shape == (50,)
    assert indices.dtype == np.int64
    assert indices.min() >= 0
    assert indices.max() < 50


def test_stationary_bootstrap_is_seeded() -> None:
    first = stationary_bootstrap_indices(80, 6.0, np.random.default_rng(7))
    second = stationary_bootstrap_indices(80, 6.0, np.random.default_rng(7))
    assert np.array_equal(first, second)


def test_stationary_bootstrap_rejects_bad_mean_block() -> None:
    with pytest.raises(ValueError):
        stationary_bootstrap_indices(10, 0.5)


def test_moving_block_of_full_length_is_contiguous() -> None:
    indices = moving_block_indices(20, 20, np.random.default_rng(1))
    assert np.array_equal(indices, np.arange(20))


def test_moving_block_preserves_runs() -> None:
    indices = moving_block_indices(30, 5, np.random.default_rng(2))
    assert indices.shape == (30,)
    # Every position except a block boundary continues the previous index.
    breaks = np.flatnonzero(np.diff(indices) != 1)
    assert breaks.size <= 6


def test_moving_block_rejects_oversized_block() -> None:
    with pytest.raises(ValueError):
        moving_block_indices(10, 11)


def test_block_bootstrap_ci_of_a_constant_is_degenerate() -> None:
    values = np.full(40, 0.05)
    result = block_bootstrap_ci(values, np.mean, reps=200, mean_block=4)
    assert result["estimate"] == pytest.approx(0.05)
    assert result["low"] == pytest.approx(0.05)
    assert result["high"] == pytest.approx(0.05)
    assert result["se"] == pytest.approx(0.0, abs=1e-12)


def test_block_bootstrap_ci_brackets_the_estimate() -> None:
    rng = np.random.default_rng(3)
    values = 0.01 + 0.04 * rng.standard_normal(120)
    result = block_bootstrap_ci(values, np.mean, reps=400, mean_block=6, seed=5)
    assert result["low"] <= result["estimate"] <= result["high"]
    assert result["se"] > 0.0


def test_block_bootstrap_ci_requires_enough_data() -> None:
    with pytest.raises(ValueError):
        block_bootstrap_ci(np.array([1.0, 2.0]), np.mean)


def test_block_bootstrap_ci_rejects_unknown_scheme() -> None:
    with pytest.raises(ValueError):
        block_bootstrap_ci(np.arange(10, dtype=float), np.mean, reps=10, scheme="jackknife")


def test_mde_matches_the_normal_formula() -> None:
    from statistics import NormalDist

    expected = (NormalDist().inv_cdf(0.90) + NormalDist().inv_cdf(0.80)) * 0.02
    assert minimum_detectable_effect(0.02) == pytest.approx(expected)


def test_mde_rejects_invalid_inputs() -> None:
    with pytest.raises(ValueError):
        minimum_detectable_effect(-1.0)
    with pytest.raises(ValueError):
        minimum_detectable_effect(0.01, alpha=0.7)


def test_block_grid_includes_the_iid_reference() -> None:
    assert BLOCK_GRID[0] == 1
    assert 6 in BLOCK_GRID
