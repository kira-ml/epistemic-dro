from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from epistemic_dro.inference import paired_bootstrap, performance_metrics
from epistemic_dro.metrics import cvar, max_drawdown, sharpe


@pytest.fixture()
def series() -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(11)
    net = 0.006 + 0.04 * rng.standard_normal(180)
    rf = np.full(180, 0.002)
    return net, rf


def test_performance_metrics_matches_the_library(series) -> None:
    net, rf = series
    metrics = performance_metrics(net, rf)
    index = pd.date_range("2000-01-31", periods=len(net), freq="ME")
    net_series = pd.Series(net, index=index)
    rf_series = pd.Series(rf, index=index)
    assert metrics["net_sharpe"] == pytest.approx(sharpe(net_series, rf=rf_series))
    assert metrics["max_drawdown"] == pytest.approx(max_drawdown(net_series))
    assert metrics["cvar95"] == pytest.approx(cvar(net_series, level=0.05))


def test_paired_bootstrap_of_identical_series_is_zero(series) -> None:
    net, rf = series
    result = paired_bootstrap(net, net, rf, reps=200, scheme="block")
    for key in ("sharpe_diff", "mdd_diff", "cvar_diff", "relative_mdd"):
        assert result[f"{key}_point"] == pytest.approx(0.0, abs=1e-12)
        assert result[f"{key}_low"] == pytest.approx(0.0, abs=1e-12)
        assert result[f"{key}_high"] == pytest.approx(0.0, abs=1e-12)


def test_paired_bootstrap_is_seeded(series) -> None:
    net, rf = series
    shifted = net + 0.01
    first = paired_bootstrap(shifted, net, rf, reps=200, scheme="block", seed=3)
    second = paired_bootstrap(shifted, net, rf, reps=200, scheme="block", seed=3)
    assert first["sharpe_diff_mean"] == pytest.approx(second["sharpe_diff_mean"])


def test_paired_bootstrap_detects_a_large_shift(series) -> None:
    net, rf = series
    better = net + 0.02
    result = paired_bootstrap(better, net, rf, reps=400, scheme="block")
    assert result["sharpe_diff_low"] > 0.0
    assert result["mdd_diff_low"] > 0.0


def test_paired_bootstrap_rejects_shape_mismatch(series) -> None:
    net, rf = series
    with pytest.raises(ValueError):
        paired_bootstrap(net[:-1], net, rf)


def test_paired_bootstrap_rejects_unknown_scheme(series) -> None:
    net, rf = series
    with pytest.raises(ValueError):
        paired_bootstrap(net, net, rf, reps=10, scheme="jackknife")
