from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from epistemic_dro.decision import (
    activation_ratio,
    boundary_gap,
    decision_divergence,
    decision_stability,
    penalty_strength,
    rank_ic,
    robust_score,
    selection_overlap,
    selection_set,
    signal_uncertainty_alignment,
    top_k_spread,
)


def test_robust_score_is_mean_minus_kappa_sigma() -> None:
    mu = pd.Series({"a": 0.02, "b": 0.01})
    sigma = pd.Series({"a": 0.01, "b": 0.004})
    score = robust_score(mu, sigma, 2.0)
    assert score.loc["a"] == pytest.approx(0.0)
    assert score.loc["b"] == pytest.approx(0.002)


def test_robust_score_rejects_negative_kappa() -> None:
    with pytest.raises(ValueError):
        robust_score(pd.Series([0.1]), pd.Series([0.1]), -1.0)


def test_robust_score_rejects_negative_sigma() -> None:
    with pytest.raises(ValueError):
        robust_score(pd.Series([0.1, 0.2]), pd.Series([0.1, -0.1]), 1.0)


def test_activation_ratio_is_zero_at_zero_kappa() -> None:
    mu = pd.Series([0.01, 0.02, 0.03])
    sigma = pd.Series([0.001, 0.002, 0.004])
    assert activation_ratio(mu, sigma, 0.0) == 0.0


def test_activation_ratio_matches_definition() -> None:
    mu = pd.Series([0.01, 0.02, 0.04])
    sigma = pd.Series([0.001, 0.002, 0.003])
    expected = 2.0 * float(sigma.std(ddof=1)) / float(mu.std(ddof=1))
    assert activation_ratio(mu, sigma, 2.0) == pytest.approx(expected)


def test_activation_ratio_handles_flat_signal() -> None:
    mu = pd.Series([0.01, 0.01, 0.01])
    sigma = pd.Series([0.001, 0.002, 0.003])
    assert activation_ratio(mu, sigma, 1.0) == 0.0


def test_alignment_sign() -> None:
    index = [f"a{i}" for i in range(6)]
    mu = pd.Series(np.linspace(-1.0, 1.0, 6), index=index)
    assert signal_uncertainty_alignment(mu, -2.0 * mu) == pytest.approx(-1.0)
    assert signal_uncertainty_alignment(mu, 2.0 * mu + 5.0) == pytest.approx(1.0)


def test_alignment_is_nan_for_constant_scale() -> None:
    mu = pd.Series([0.01, 0.02, 0.03])
    sigma = pd.Series([0.01, 0.01, 0.01])
    assert np.isnan(signal_uncertainty_alignment(mu, sigma))


def test_decision_divergence_bounds() -> None:
    a = pd.Series({"x": 0.5, "y": 0.5})
    b = pd.Series({"x": 0.5, "y": 0.5})
    c = pd.Series({"x": 1.0, "y": 0.0})
    assert decision_divergence(a, b) == pytest.approx(0.0)
    assert decision_divergence(a, c) == pytest.approx(0.5)


def test_decision_divergence_handles_disjoint_support() -> None:
    a = pd.Series({"x": 1.0})
    b = pd.Series({"y": 1.0})
    assert decision_divergence(a, b) == pytest.approx(1.0)


def test_selection_set_and_overlap() -> None:
    a = pd.Series({"x": 0.5, "y": 0.5, "z": 0.0})
    b = pd.Series({"x": 0.5, "y": 0.0, "z": 0.5})
    assert selection_set(a) == frozenset({"x", "y"})
    assert selection_overlap(a, a) == pytest.approx(1.0)
    assert selection_overlap(a, b) == pytest.approx(1.0 / 3.0)


def test_boundary_gap_zero_when_tied() -> None:
    score = pd.Series([0.0, 0.0, -1.0, 1.0])
    assert boundary_gap(score, 2) == pytest.approx(0.0)


def test_boundary_gap_is_standardized() -> None:
    score = pd.Series([3.0, 2.0, 0.0, -1.0])
    expected = (2.0 - 0.0) / float(score.std(ddof=1))
    assert boundary_gap(score, 2) == pytest.approx(expected)


def test_boundary_gap_infinite_when_k_too_large() -> None:
    assert boundary_gap(pd.Series([1.0, 2.0]), 2) == float("inf")


def test_rank_ic_perfect_and_reversed() -> None:
    realized = pd.Series([0.1, 0.2, 0.3, 0.4])
    assert rank_ic(pd.Series([1.0, 2.0, 3.0, 4.0]), realized) == pytest.approx(1.0)
    assert rank_ic(pd.Series([4.0, 3.0, 2.0, 1.0]), realized) == pytest.approx(-1.0)


def test_top_k_spread_selects_the_best_scores() -> None:
    score = pd.Series([4.0, 3.0, 2.0, 1.0])
    realized = pd.Series([0.10, 0.05, 0.00, -0.05])
    assert top_k_spread(score, realized, 2) == pytest.approx(0.10)


def test_top_k_spread_rejects_bad_k() -> None:
    with pytest.raises(ValueError):
        top_k_spread(pd.Series([1.0, 2.0]), pd.Series([0.1, 0.2]), 2)


def test_decision_stability_identical_draws() -> None:
    weights = pd.Series({"a": 0.5, "b": 0.3, "c": 0.2})
    stability = decision_stability([weights, weights, weights])
    assert stability.mean_divergence == pytest.approx(0.0)
    assert stability.mean_overlap == pytest.approx(1.0)
    assert stability.flip_share == pytest.approx(0.0)
    assert stability.draws == 3


def test_decision_stability_detects_a_swap() -> None:
    first = pd.Series({"a": 0.5, "b": 0.5, "c": 0.0})
    second = pd.Series({"a": 0.5, "b": 0.0, "c": 0.5})
    stability = decision_stability([first, second])
    assert stability.mean_divergence == pytest.approx(0.5)
    assert stability.mean_overlap == pytest.approx(1.0 / 3.0)
    assert stability.flip_share == pytest.approx(1.0)


def test_decision_stability_requires_shared_index() -> None:
    with pytest.raises(ValueError):
        decision_stability([pd.Series({"a": 0.5, "b": 0.5}), pd.Series({"a": 0.5, "c": 0.5})])


def test_penalty_strength_box_with_constant_sigma_is_weight_invariant() -> None:
    index = ["a", "b", "c"]
    mu = pd.Series([0.01, 0.02, 0.03], index=index)
    sigma = pd.Series([0.005, 0.005, 0.005], index=index)
    first = pd.Series({"a": 1.0, "b": 0.0, "c": 0.0})
    second = pd.Series({"a": 0.2, "b": 0.3, "c": 0.5})
    assert penalty_strength(mu, sigma, first, 2.0, "box") == pytest.approx(
        penalty_strength(mu, sigma, second, 2.0, "box")
    )


def test_penalty_strength_ellipsoid_depends_on_concentration() -> None:
    index = ["a", "b", "c"]
    mu = pd.Series([0.01, 0.02, 0.03], index=index)
    sigma = pd.Series([0.005, 0.005, 0.005], index=index)
    concentrated = pd.Series({"a": 1.0, "b": 0.0, "c": 0.0})
    spread = pd.Series({"a": 0.34, "b": 0.33, "c": 0.33})
    assert penalty_strength(mu, sigma, concentrated, 2.0, "ellipsoid") > penalty_strength(
        mu, sigma, spread, 2.0, "ellipsoid"
    )


def test_penalty_strength_rejects_unknown_geometry() -> None:
    with pytest.raises(ValueError):
        penalty_strength(
            pd.Series([0.1, 0.2]),
            pd.Series([0.1, 0.1]),
            pd.Series([0.5, 0.5]),
            1.0,
            "wasserstein",
        )
