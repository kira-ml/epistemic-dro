"""Paired inference for portfolio comparisons.

Two resampling schemes are supported for the same statistic:

- ``iid``: months drawn independently. This is the scheme used in the published
  v1 analysis. It is retained for comparability, not because it is correct for a
  path-dependent metric.
- ``block``: a stationary bootstrap with a mean block length. The same index
  path is applied to both strategies, so the comparison stays paired and the
  serial dependence that produces drawdowns is retained.

``max_drawdown`` is a path functional. Under an iid resample the losses that
form a drawdown are broken apart, which biases the resampled drawdown toward
zero and narrows its interval. The block scheme is the defensible default for
tail and drawdown comparisons; the iid numbers are reported as a reference.

The statistic definitions mirror ``scripts/analyze_dro_experiment.py`` exactly.
A divergence between the two would be a silent second definition, so the test
suite checks them against ``epistemic_dro.metrics``.
"""

from __future__ import annotations

import math

import numpy as np

from epistemic_dro.bootstrap import stationary_bootstrap_indices

__all__ = ["paired_bootstrap", "performance_metrics"]


def performance_metrics(net: np.ndarray, rf: np.ndarray) -> dict[str, float]:
    """Net Sharpe, max drawdown, and CVaR95 of a monthly net return series.

    Args:
        net: Monthly net returns, decimal.
        rf: Monthly risk-free returns, aligned to ``net``.

    Returns:
        A dict with ``net_sharpe`` (annualized, excess of ``rf``),
        ``max_drawdown`` (negative), and ``cvar95`` (mean of the worst 5%).
    """
    net = np.asarray(net, dtype=float).ravel()
    rf = np.asarray(rf, dtype=float).ravel()
    if net.shape != rf.shape:
        raise ValueError("net and rf must have the same shape")
    if net.size < 3:
        raise ValueError("need at least three observations")

    excess = net - rf
    std = float(np.std(excess, ddof=1))
    sharpe = float(np.mean(excess) / std * math.sqrt(12.0)) if std > 0.0 else float("nan")

    wealth = np.cumprod(1.0 + net)
    drawdown = wealth / np.maximum.accumulate(wealth) - 1.0
    mdd = float(np.min(drawdown))

    tail = max(1, int(math.ceil(0.05 * net.size)))
    cvar = float(np.mean(np.sort(net)[:tail]))
    return {"net_sharpe": sharpe, "max_drawdown": mdd, "cvar95": cvar}


def _relative(candidate: float, baseline: float) -> float:
    if baseline == 0.0:
        return float("nan")
    return float((candidate - baseline) / abs(baseline))


def paired_bootstrap(
    left: np.ndarray,
    right: np.ndarray,
    rf: np.ndarray,
    *,
    reps: int = 2000,
    level: float = 0.90,
    scheme: str = "block",
    mean_block: float = 6.0,
    seed: int = 42,
) -> dict[str, float]:
    """Paired bootstrap of the difference between two return series.

    Positive ``mdd_diff`` and ``cvar_diff`` mean ``left`` has the smaller
    drawdown and the less negative CVaR (i.e. ``left`` is better).

    Args:
        left: Monthly net returns of the candidate.
        right: Monthly net returns of the baseline.
        rf: Monthly risk-free returns, aligned to both.
        reps: Bootstrap repetitions.
        level: Central interval coverage.
        scheme: ``"block"`` (stationary bootstrap) or ``"iid"``.
        mean_block: Mean block length for the block scheme.
        seed: Resampling seed.

    Returns:
        Point estimates and interval bounds for the Sharpe difference, the
        drawdown difference, the CVaR difference, and their relative versions.
    """
    left = np.asarray(left, dtype=float).ravel()
    right = np.asarray(right, dtype=float).ravel()
    rf = np.asarray(rf, dtype=float).ravel()
    if not (left.shape == right.shape == rf.shape):
        raise ValueError("left, right, and rf must have the same shape")
    if scheme not in ("iid", "block"):
        raise ValueError("scheme must be 'iid' or 'block'")
    if not 0.0 < level < 1.0:
        raise ValueError("level must lie strictly between 0 and 1")

    n = left.size
    rng = np.random.default_rng(seed)
    draws = {
        "sharpe_diff": np.empty(reps),
        "mdd_diff": np.empty(reps),
        "cvar_diff": np.empty(reps),
        "relative_mdd": np.empty(reps),
        "relative_cvar": np.empty(reps),
    }
    for repeat in range(reps):
        if scheme == "iid":
            index = rng.integers(0, n, size=n)
        else:
            index = stationary_bootstrap_indices(n, mean_block, rng)
        left_metrics = performance_metrics(left[index], rf[index])
        right_metrics = performance_metrics(right[index], rf[index])
        draws["sharpe_diff"][repeat] = left_metrics["net_sharpe"] - right_metrics["net_sharpe"]
        draws["mdd_diff"][repeat] = left_metrics["max_drawdown"] - right_metrics["max_drawdown"]
        draws["cvar_diff"][repeat] = left_metrics["cvar95"] - right_metrics["cvar95"]
        draws["relative_mdd"][repeat] = _relative(
            left_metrics["max_drawdown"], right_metrics["max_drawdown"]
        )
        draws["relative_cvar"][repeat] = _relative(left_metrics["cvar95"], right_metrics["cvar95"])

    point_left = performance_metrics(left, rf)
    point_right = performance_metrics(right, rf)
    point = {
        "sharpe_diff": point_left["net_sharpe"] - point_right["net_sharpe"],
        "mdd_diff": point_left["max_drawdown"] - point_right["max_drawdown"],
        "cvar_diff": point_left["cvar95"] - point_right["cvar95"],
        "relative_mdd": _relative(point_left["max_drawdown"], point_right["max_drawdown"]),
        "relative_cvar": _relative(point_left["cvar95"], point_right["cvar95"]),
    }

    tail = 100.0 * (1.0 - level) / 2.0
    output: dict[str, float] = {}
    for name, values in draws.items():
        output[f"{name}_point"] = float(point[name])
        output[f"{name}_mean"] = float(np.nanmean(values))
        output[f"{name}_low"] = float(np.nanpercentile(values, tail))
        output[f"{name}_high"] = float(np.nanpercentile(values, 100.0 - tail))
        output[f"{name}_se"] = float(np.nanstd(values, ddof=1))
        output[f"{name}_positive_share"] = float(np.nanmean(values > 0.0))
    output["months"] = float(n)
    output["reps"] = float(reps)
    output["level"] = float(level)
    output["mean_block"] = float(mean_block if scheme == "block" else 1.0)
    return output
