from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from epistemic_dro.optimization import (
    solve_box_dro_cvar,
    solve_ellipsoidal_dro_cvar,
)


@pytest.fixture()
def toy_panel() -> tuple[pd.Series, pd.Series, pd.DataFrame]:
    rng = np.random.default_rng(42)
    n_assets = 10
    n_months = 120
    dates = pd.date_range("2010-01-31", periods=n_months, freq="ME")
    assets = [f"A{i:02d}" for i in range(n_assets)]
    returns = pd.DataFrame(
        rng.normal(0.005, 0.05, size=(n_months, n_assets)),
        index=dates,
        columns=assets,
    )
    mu = returns.mean()
    sigma = returns.std(ddof=1) / np.sqrt(12.0) + 1e-6
    return mu, sigma, returns


def test_solution_satisfies_constraints(toy_panel) -> None:
    mu, sigma, returns = toy_panel
    solution = solve_box_dro_cvar(
        mu,
        sigma,
        returns,
        kappa=1.0,
        cvar_level=0.95,
        cvar_penalty=1.0,
        max_weight=0.20,
        cost_bps=10.0,
    )
    assert solution.weights.sum() == pytest.approx(1.0, abs=1e-6)
    assert (solution.weights >= -1e-8).all()
    assert (solution.weights <= 0.20 + 1e-6).all()
    assert np.isfinite(solution.objective)
    assert solution.turnover == pytest.approx(1.0, abs=1e-6)


def test_second_solve_uses_previous_weights(toy_panel) -> None:
    mu, sigma, returns = toy_panel
    first = solve_box_dro_cvar(mu, sigma, returns, kappa=1.0, max_weight=0.20, cost_bps=10.0)
    second = solve_box_dro_cvar(
        mu,
        sigma,
        returns,
        kappa=1.0,
        max_weight=0.20,
        cost_bps=10.0,
        prev_weights=first.weights,
    )
    assert 0.0 <= second.turnover <= 2.0
    assert second.weights.sum() == pytest.approx(1.0, abs=1e-6)


def test_infeasible_max_weight_raises(toy_panel) -> None:
    mu, sigma, returns = toy_panel
    with pytest.raises(ValueError):
        solve_box_dro_cvar(mu, sigma, returns, max_weight=0.05)


def test_negative_sigma_raises(toy_panel) -> None:
    mu, sigma, returns = toy_panel
    bad_sigma = sigma.copy()
    bad_sigma.iloc[0] = -1.0
    with pytest.raises(ValueError):
        solve_box_dro_cvar(mu, bad_sigma, returns, max_weight=0.20)


def test_misaligned_assets_raise(toy_panel) -> None:
    mu, sigma, returns = toy_panel
    with pytest.raises(ValueError):
        solve_box_dro_cvar(mu, sigma[sigma.index[::-1]], returns, max_weight=0.20)


def test_zero_kappa_still_solves(toy_panel) -> None:
    mu, sigma, returns = toy_panel
    solution = solve_box_dro_cvar(
        mu,
        sigma,
        returns,
        kappa=0.0,
        max_weight=0.20,
        cvar_penalty=1.0,
    )
    assert solution.weights.sum() == pytest.approx(1.0, abs=1e-6)
    assert np.isfinite(solution.cvar)


def _manual_objective(
    weights: pd.Series,
    mu: pd.Series,
    sigma: pd.Series,
    returns: pd.DataFrame,
    *,
    kappa: float,
    cvar_penalty: float = 1.0,
    cost_bps: float = 10.0,
    previous: np.ndarray | None = None,
) -> float:
    """Objective recomputed from the weights, independent of cvxpy."""
    w = weights.to_numpy(dtype=float)
    scenarios = returns.to_numpy(dtype=float) @ w
    tail = max(1, int(np.ceil(0.05 * len(scenarios))))
    empirical_cvar = float(np.sort(scenarios)[:tail].mean())
    prior = np.zeros_like(w) if previous is None else previous
    turnover = float(np.abs(w - prior).sum())
    box_penalty = kappa * float(sigma.to_numpy(dtype=float) @ w)
    return float(
        mu.to_numpy(dtype=float) @ w
        - box_penalty
        - cvar_penalty * empirical_cvar
        - cost_bps / 10_000.0 * turnover
    )


def test_box_with_constant_sigma_is_invariant_to_kappa(toy_panel) -> None:
    """Proposition 1: a constant box radius is a constant, not a decision."""
    mu, _, returns = toy_panel
    sigma = pd.Series(0.01, index=mu.index)
    zero = solve_box_dro_cvar(mu, sigma, returns, kappa=0.0, max_weight=0.20)
    far = solve_box_dro_cvar(mu, sigma, returns, kappa=5.0, max_weight=0.20)

    objective_zero = _manual_objective(zero.weights, mu, sigma, returns, kappa=0.0)
    objective_far = _manual_objective(far.weights, mu, sigma, returns, kappa=5.0)
    assert objective_far == pytest.approx(objective_zero - 5.0 * 0.01, abs=1e-7)


def test_ellipsoid_with_constant_sigma_changes_the_decision(toy_panel) -> None:
    """The ellipsoid charges concentration, so a constant scale still acts."""
    mu, _, returns = toy_panel
    sigma = pd.Series(0.01, index=mu.index)
    zero = solve_ellipsoidal_dro_cvar(mu, sigma, returns, kappa=0.0, max_weight=0.20)
    far = solve_ellipsoidal_dro_cvar(mu, sigma, returns, kappa=5.0, max_weight=0.20)
    divergence = 0.5 * float((zero.weights - far.weights).abs().sum())
    assert divergence > 0.01


def test_ellipsoid_solution_satisfies_constraints(toy_panel) -> None:
    mu, sigma, returns = toy_panel
    solution = solve_ellipsoidal_dro_cvar(
        mu, sigma, returns, kappa=2.0, max_weight=0.20, cost_bps=10.0
    )
    assert solution.weights.sum() == pytest.approx(1.0, abs=1e-6)
    assert (solution.weights >= -1e-8).all()
    assert (solution.weights <= 0.20 + 1e-6).all()
    assert np.isfinite(solution.objective)
    assert np.isfinite(solution.worst_case_mean)


def test_ellipsoid_at_zero_kappa_matches_the_box(toy_panel) -> None:
    mu, sigma, returns = toy_panel
    box = solve_box_dro_cvar(mu, sigma, returns, kappa=0.0, max_weight=0.20)
    ellipsoid = solve_ellipsoidal_dro_cvar(mu, sigma, returns, kappa=0.0, max_weight=0.20)
    divergence = 0.5 * float((box.weights - ellipsoid.weights).abs().sum())
    assert divergence < 1e-4


def test_ellipsoid_diversifies_as_kappa_grows(toy_panel) -> None:
    mu, sigma, returns = toy_panel
    effective = []
    for kappa in (0.0, 5.0, 25.0):
        solution = solve_ellipsoidal_dro_cvar(mu, sigma, returns, kappa=kappa, max_weight=0.20)
        effective.append(1.0 / float((solution.weights**2).sum()))
    assert effective[0] < effective[1] < effective[2]


def test_ellipsoid_rejects_negative_sigma(toy_panel) -> None:
    mu, sigma, returns = toy_panel
    bad_sigma = sigma.copy()
    bad_sigma.iloc[0] = -1.0
    with pytest.raises(ValueError):
        solve_ellipsoidal_dro_cvar(mu, bad_sigma, returns, max_weight=0.20)
