"""Decision-reliability diagnostics for portfolio construction.

The object of study in this module is the *decision*, not the forecast. A
forecast can have a positive rank correlation and still produce an unreliable
decision, because the decision depends on the ordering of assets at a boundary
(the cap or the top-k cut) rather than on the average ordering.

Definitions
-----------
Robust score
    ``s_i(kappa) = mu_i - kappa * sigma_i``. This is the worst-case mean of the
    box ambiguity set ``{mu : |mu_i - mu_hat_i| <= kappa * sigma_i}`` for a
    long-only book.

Activation ratio
    ``A = kappa * sd_xs(sigma) / sd_xs(mu)``. The cross-sectional standard
    deviation of the penalty relative to the cross-sectional standard deviation
    of the signal. ``A = 0`` means the penalty cannot change the decision at
    all; ``A = 1`` means it moves the score by as much as one signal standard
    deviation. A box penalty acts *only* through the cross-sectional dispersion
    of ``sigma``, so a reader cannot interpret "DRO versus point estimate"
    without ``A``.

Alignment
    ``corr_xs(mu, sigma)``. A penalty on a symmetric scale estimate is only
    informative about the *sign* of the forecast error if the assets with the
    highest predicted returns have the lowest uncertainty. A near-zero
    alignment means the penalty is a mean-preserving spread of the score, which
    cannot improve a ranking (see ``docs/21_decision_reliability.md``).

Decision divergence
    ``0.5 * sum_i |w_i - v_i|``: the fraction of the book that changes. Two
    portfolios with the same holdings in a different order have divergence
    zero.

Boundary gap
    The standardized gap between the ``k``-th and ``(k+1)``-th score. In a
    cap-active regime the optimizer is a top-``k`` selector, and this gap -- not
    the average IC -- governs how often a resampled forecast flips the selected
    set.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

__all__ = [
    "DecisionStability",
    "activation_ratio",
    "boundary_gap",
    "decision_divergence",
    "decision_stability",
    "penalty_strength",
    "rank_ic",
    "robust_score",
    "selection_overlap",
    "selection_set",
    "signal_uncertainty_alignment",
    "top_k_spread",
]


def _as_series(values, name: str) -> pd.Series:
    if isinstance(values, pd.Series):
        series = values.astype(float)
    else:
        series = pd.Series(np.asarray(values, dtype=float), name=name)
    if series.empty:
        raise ValueError(f"{name} is empty")
    if not np.isfinite(series.to_numpy()).all():
        raise ValueError(f"{name} contains non-finite values")
    return series


def robust_score(mu, sigma, kappa: float) -> pd.Series:
    """Worst-case mean of the box ambiguity set, per asset.

    Args:
        mu: Predicted mean returns.
        sigma: Non-negative uncertainty scale, aligned to ``mu``.
        kappa: Ambiguity radius in units of ``sigma``.
    """
    if not np.isfinite(kappa) or kappa < 0.0:
        raise ValueError("kappa must be finite and non-negative")
    mean = _as_series(mu, "mu")
    scale = _as_series(sigma, "sigma").reindex(mean.index)
    if scale.isna().any():
        raise ValueError("sigma does not cover every mu entry")
    if (scale.to_numpy() < 0.0).any():
        raise ValueError("sigma must be non-negative")
    return (mean - float(kappa) * scale).rename("score")


def activation_ratio(mu, sigma, kappa: float) -> float:
    """Cross-sectional penalty dispersion relative to signal dispersion.

    Returns 0.0 when the signal has no cross-sectional dispersion: the penalty
    cannot reorder assets that the signal does not distinguish.
    """
    mean = _as_series(mu, "mu")
    scale = _as_series(sigma, "sigma").reindex(mean.index)
    if scale.isna().any():
        raise ValueError("sigma does not cover every mu entry")
    signal = float(mean.std(ddof=1))
    if signal <= 0.0:
        return 0.0
    return float(float(kappa) * float(scale.std(ddof=1)) / signal)


def signal_uncertainty_alignment(mu, sigma) -> float:
    """Cross-sectional Pearson correlation between the signal and the scale.

    ``NaN`` when either series is constant, because alignment is undefined for a
    degenerate cross-section.
    """
    mean = _as_series(mu, "mu")
    scale = _as_series(sigma, "sigma").reindex(mean.index)
    if scale.isna().any():
        raise ValueError("sigma does not cover every mu entry")
    if mean.std(ddof=1) <= 0.0 or scale.std(ddof=1) <= 0.0:
        return float("nan")
    return float(np.corrcoef(mean.to_numpy(), scale.to_numpy())[0, 1])


def selection_set(weights, min_weight: float = 1e-8) -> frozenset:
    """Assets with weight above ``min_weight``."""
    series = _as_series(weights, "weights")
    if min_weight < 0.0:
        raise ValueError("min_weight must be non-negative")
    return frozenset(series.index[series.to_numpy() > min_weight])


def penalty_strength(
    mu,
    sigma,
    weights,
    kappa: float,
    geometry: str = "box",
) -> float:
    """Ambiguity penalty of a book, in units of the signal's cross-sectional SD.

    The score ``s`` is measured in return units per unit weight, and the budget
    constraint fixes total weight at one. Dividing the penalty by
    ``sd_xs(mu)`` therefore expresses it in the same units as the activation
    ratio, and it is comparable across geometries:

    - ``box``: ``kappa * sigma @ w / sd_xs(mu)``;
    - ``ellipsoid``: ``kappa * ||diag(sigma) w||_2 / sd_xs(mu)``.

    A strength of 0.5 means the robustification charges half a signal standard
    deviation per unit of book. This is the quantity to match when comparing two
    ambiguity geometries; ``kappa`` alone is not comparable across them.
    """
    mean = _as_series(mu, "mu")
    scale = _as_series(sigma, "sigma").reindex(mean.index)
    book = _as_series(weights, "weights").reindex(mean.index)
    if scale.isna().any() or book.isna().any():
        raise ValueError("sigma and weights must cover every mu entry")
    if not np.isfinite(kappa) or kappa < 0.0:
        raise ValueError("kappa must be finite and non-negative")
    dispersion = float(mean.std(ddof=1))
    if dispersion <= 0.0:
        return 0.0
    scaled = float(kappa) * scale.to_numpy() * book.to_numpy()
    if geometry == "box":
        penalty = float(np.sum(scaled))
    elif geometry == "ellipsoid":
        penalty = float(np.linalg.norm(scaled))
    else:
        raise ValueError("geometry must be 'box' or 'ellipsoid'")
    return float(penalty / dispersion)


def decision_divergence(left, right) -> float:
    """One-way divergence ``0.5 * sum_i |w_i - v_i|`` over the union of assets."""
    a = _as_series(left, "left")
    b = _as_series(right, "right")
    index = a.index.union(b.index)
    diff = a.reindex(index).fillna(0.0) - b.reindex(index).fillna(0.0)
    return float(0.5 * diff.abs().sum())


def selection_overlap(left, right, min_weight: float = 1e-8) -> float:
    """Jaccard overlap of two selected sets. ``1.0`` means identical holdings."""
    set_a = selection_set(left, min_weight)
    set_b = selection_set(right, min_weight)
    union = set_a | set_b
    if not union:
        return 1.0
    return float(len(set_a & set_b) / len(union))


def boundary_gap(score, k: int) -> float:
    """Standardized gap between the ``k``-th and ``(k+1)``-th largest score.

    A small gap means the selection boundary is close to a tie, so a small
    perturbation of the score flips membership. Returns ``inf`` when the gap is
    undefined (fewer than ``k+1`` assets) and ``0.0`` when there is no
    dispersion.
    """
    values = _as_series(score, "score").to_numpy()
    if not isinstance(k, (int, np.integer)) or k < 1:
        raise ValueError("k must be a positive integer")
    if k >= values.size:
        return float("inf")
    dispersion = float(np.std(values, ddof=1))
    if dispersion <= 0.0:
        return 0.0
    ordered = np.sort(values)[::-1]
    return float((ordered[k - 1] - ordered[k]) / dispersion)


def rank_ic(score, realized) -> float:
    """Spearman rank correlation between a score and a realized return."""
    signal = _as_series(score, "score")
    outcome = _as_series(realized, "realized").reindex(signal.index)
    if outcome.isna().any():
        raise ValueError("realized does not cover every score entry")
    if signal.nunique() < 2 or outcome.nunique() < 2:
        return float("nan")
    return float(signal.corr(outcome, method="spearman"))


def top_k_spread(score, realized, k: int) -> float:
    """Mean realized return of the top-``k`` score minus the rest.

    This is the decision-relevant version of rank IC: the optimizer does not
    hold the whole cross-section, it holds the selected set.
    """
    signal = _as_series(score, "score")
    outcome = _as_series(realized, "realized").reindex(signal.index)
    if outcome.isna().any():
        raise ValueError("realized does not cover every score entry")
    if not isinstance(k, (int, np.integer)) or not 1 <= k < len(signal):
        raise ValueError("k must lie strictly between 1 and the number of assets")
    order = np.argsort(-signal.to_numpy(), kind="stable")
    selected = outcome.to_numpy()[order[:k]]
    rest = outcome.to_numpy()[order[k:]]
    return float(selected.mean() - rest.mean())


@dataclass(frozen=True)
class DecisionStability:
    """Dispersion of a decision across resampled forecasts.

    Attributes:
        mean_divergence: Mean pairwise one-way divergence across draws.
        max_divergence: Largest pairwise one-way divergence.
        mean_overlap: Mean pairwise Jaccard overlap of selected sets.
        flip_share: Share of pairs whose selected sets are not identical.
        draws: Number of weight vectors compared.
    """

    mean_divergence: float
    max_divergence: float
    mean_overlap: float
    flip_share: float
    draws: int


def decision_stability(samples, min_weight: float = 1e-8) -> DecisionStability:
    """Compare decisions produced by resampled forecasts.

    Args:
        samples: Sequence of weight vectors (``pandas.Series`` or arrays with a
            shared index). At least two are required.
        min_weight: Threshold that defines membership of the selected set.

    Returns:
        A :class:`DecisionStability`. A stable decision has low divergence, high
        overlap, and a flip share near zero.
    """
    frames = [_as_series(sample, f"sample_{i}") for i, sample in enumerate(samples)]
    if len(frames) < 2:
        raise ValueError("need at least two decision samples")
    index = frames[0].index
    for frame in frames[1:]:
        if not frame.index.equals(index):
            raise ValueError("all decision samples must share one asset index")

    divergences: list[float] = []
    overlaps: list[float] = []
    for i in range(len(frames)):
        for j in range(i + 1, len(frames)):
            divergences.append(decision_divergence(frames[i], frames[j]))
            overlaps.append(selection_overlap(frames[i], frames[j], min_weight))

    divergence = np.asarray(divergences, dtype=float)
    overlap = np.asarray(overlaps, dtype=float)
    return DecisionStability(
        mean_divergence=float(divergence.mean()),
        max_divergence=float(divergence.max()),
        mean_overlap=float(overlap.mean()),
        flip_share=float((overlap < 1.0).mean()),
        draws=len(frames),
    )
