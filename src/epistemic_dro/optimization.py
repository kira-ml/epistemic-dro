"""Distributionally robust mean-CVaR optimization.

Two ambiguity sets are provided. They encode different beliefs about how the
forecast error is distributed across assets, and they do **not** produce the
same decision.

Box (``solve_box_dro_cvar``), the v1 choice:

    U_box = {mu : |mu_i - mu_hat_i| <= kappa * sigma_i}

For long-only weights the worst-case mean is

    mu_hat @ w - kappa * sum_i sigma_i * w_i

which is convex and linear. For a fully invested long-only book the penalty is
a pure score tilt: it depends only on the cross-sectional dispersion of
``sigma``. If ``sigma`` is constant across assets, ``sum_i sigma_i w_i =
sigma * 1`` and the penalty is a constant that cannot change the argmax.

Ellipsoid (``solve_ellipsoidal_dro_cvar``):

    U_ell = {mu : (mu - mu_hat)' Sigma_mu^{-1} (mu - mu_hat) <= kappa^2}

with ``Sigma_mu = diag(sigma_i^2)``. The worst-case mean is

    mu_hat @ w - kappa * || diag(sigma) w ||_2

which penalizes concentration rather than per-asset ranking. It is *not*
invariant to a constant ``sigma``: a constant scale still penalizes a
concentrated book. This is the geometry that matches a fully invested long-only
constraint, because a common adverse shift of all means cannot be diversified
away by changing weights and is therefore not a source of decision risk.

The CVaR term uses historical scenario returns and the Rockafellar-Uryasev
formulation:

    CVaR_alpha = min_t [ t + 1/((1-alpha)T) * sum_t max(0, -r_t @ w - t) ]

A solver failure is fatal. There is no equal-weight fallback: silently replacing
a failed solve would hide the failure inside the results.
"""

from __future__ import annotations

from dataclasses import dataclass

import cvxpy as cp
import numpy as np
import pandas as pd

__all__ = [
    "DROSolution",
    "SolverFailure",
    "solve_box_dro_cvar",
    "solve_ellipsoidal_dro_cvar",
]


class SolverFailure(RuntimeError):
    """Raised when the optimizer does not return an accepted solution."""


@dataclass(frozen=True)
class DROSolution:
    """A weight vector plus the diagnostics needed to audit it."""

    weights: pd.Series
    objective: float
    status: str
    worst_case_mean: float
    cvar: float
    turnover: float
    solver: str


def _validate_inputs(
    mu: pd.Series,
    sigma: pd.Series,
    scenarios: pd.DataFrame,
    max_weight: float,
    cvar_level: float,
    kappa: float,
) -> list[str]:
    if not isinstance(mu, pd.Series):
        raise TypeError("mu must be a pandas Series")
    if not isinstance(sigma, pd.Series):
        raise TypeError("sigma must be a pandas Series")
    if not isinstance(scenarios, pd.DataFrame):
        raise TypeError("scenarios must be a pandas DataFrame")

    assets = list(mu.index)
    if not assets:
        raise ValueError("mu is empty")
    if list(sigma.index) != assets:
        raise ValueError("sigma index must match mu index exactly")
    if list(scenarios.columns) != assets:
        raise ValueError("scenario columns must match mu index exactly")
    if len(scenarios) < 2:
        raise ValueError("need at least two scenario rows")
    if scenarios.isna().any().any():
        raise ValueError("scenarios contain missing values")
    if not np.isfinite(mu.to_numpy(dtype=float)).all():
        raise ValueError("mu contains non-finite values")
    if not np.isfinite(sigma.to_numpy(dtype=float)).all():
        raise ValueError("sigma contains non-finite values")
    if (sigma.to_numpy(dtype=float) < 0.0).any():
        raise ValueError("sigma must be non-negative")
    if not (0.0 < max_weight <= 1.0):
        raise ValueError("max_weight must lie in (0, 1]")
    if len(assets) * max_weight < 1.0 - 1e-12:
        raise ValueError(f"infeasible max_weight: {len(assets)} assets * {max_weight} < 1")
    if not (0.0 < cvar_level < 1.0):
        raise ValueError("cvar_level must lie strictly between 0 and 1")
    if kappa < 0.0:
        raise ValueError("kappa must be non-negative")
    if len(scenarios) < 1.0 / (1.0 - cvar_level):
        raise ValueError(
            "not enough scenario rows for the requested CVaR tail; "
            "need at least 1/(1-level) observations"
        )
    return assets


def solve_box_dro_cvar(
    mu: pd.Series,
    sigma: pd.Series,
    scenarios: pd.DataFrame,
    *,
    kappa: float = 1.0,
    cvar_level: float = 0.95,
    cvar_penalty: float = 1.0,
    max_weight: float = 0.05,
    prev_weights: pd.Series | None = None,
    turnover_penalty: float = 0.0,
    cost_bps: float = 10.0,
    solver: str = "CLARABEL",
) -> DROSolution:
    """Solve the box-DRO mean-CVaR problem.

    Args:
        mu: Predicted mean returns, one per asset.
        sigma: Uncertainty (standard deviation of the mean forecast), one per
            asset. Must be non-negative.
        scenarios: Historical monthly returns, rows are scenarios, columns are
            assets in the same order as ``mu``.
        kappa: Ambiguity radius. ``0`` reduces to mean-CVaR with no DRO.
        cvar_level: Confidence level, e.g. ``0.95`` for the worst 5%.
        cvar_penalty: Weight on the CVaR term. Larger values penalize tail risk.
        max_weight: Per-asset cap.
        prev_weights: Previous post-rebalance weights. ``None`` means an initial
            allocation from cash.
        turnover_penalty: Additional penalty on one-way turnover.
        cost_bps: One-way transaction cost in basis points.
        solver: cvxpy solver name.

    Returns:
        A :class:`DROSolution`.

    Raises:
        SolverFailure: If the solve is not optimal or the solution violates a
            constraint beyond numerical tolerance.
    """
    assets = _validate_inputs(mu, sigma, scenarios, max_weight, cvar_level, kappa)
    n_assets = len(assets)
    n_scenarios = len(scenarios)

    mu_vector = mu.to_numpy(dtype=float)
    sigma_vector = sigma.to_numpy(dtype=float)
    returns = scenarios.to_numpy(dtype=float)

    if prev_weights is None:
        previous = np.zeros(n_assets, dtype=float)
    else:
        if not isinstance(prev_weights, pd.Series):
            raise TypeError("prev_weights must be a pandas Series or None")
        previous = prev_weights.reindex(assets).fillna(0.0).to_numpy(dtype=float)
        if (previous < 0.0).any():
            raise ValueError("prev_weights must be non-negative")

    weights = cp.Variable(n_assets, nonneg=True)
    value_at_risk = cp.Variable()
    excess = cp.Variable(n_scenarios, nonneg=True)
    turnover = cp.Variable(n_assets, nonneg=True)

    worst_case_mean = mu_vector @ weights - kappa * (sigma_vector @ weights)
    cvar_expression = value_at_risk + (1.0 / ((1.0 - cvar_level) * n_scenarios)) * cp.sum(excess)

    constraints = [
        cp.sum(weights) == 1.0,
        weights <= max_weight,
        excess >= -returns @ weights - value_at_risk,
    ]

    constraints.extend(
        [
            turnover >= weights - previous,
            turnover >= previous - weights,
        ]
    )

    transaction_cost = (cost_bps / 10_000.0) * cp.sum(turnover)
    objective = cp.Maximize(
        worst_case_mean
        - cvar_penalty * cvar_expression
        - turnover_penalty * cp.sum(turnover)
        - transaction_cost
    )

    problem = cp.Problem(objective, constraints)
    try:
        problem.solve(solver=solver)
    except Exception as exc:  # cvxpy raises solver-specific exceptions
        raise SolverFailure(f"solver {solver!r} raised: {exc}") from exc

    if problem.status not in (cp.OPTIMAL, cp.OPTIMAL_INACCURATE):
        raise SolverFailure(
            f"solver {solver!r} returned status {problem.status!r}; "
            "no fallback portfolio is substituted"
        )

    raw_weights = np.asarray(weights.value, dtype=float).ravel()
    if not np.isfinite(raw_weights).all():
        raise SolverFailure("solver returned non-finite weights")

    tolerance = 1e-6
    if abs(raw_weights.sum() - 1.0) > tolerance:
        raise SolverFailure(f"weights sum to {raw_weights.sum():.8f}, not 1")
    if (raw_weights < -tolerance).any():
        raise SolverFailure("solver returned negative weights")
    if (raw_weights > max_weight + tolerance).any():
        raise SolverFailure("solver returned a weight above max_weight")

    cleaned = np.clip(raw_weights, 0.0, None)
    cleaned = cleaned / cleaned.sum()
    weight_series = pd.Series(cleaned, index=assets, dtype=float)

    realized_scenarios = returns @ cleaned
    tail = max(1, int(np.ceil((1.0 - cvar_level) * n_scenarios)))
    realized_cvar = float(np.sort(realized_scenarios)[:tail].mean())
    realized_turnover = float(np.abs(cleaned - previous).sum())

    return DROSolution(
        weights=weight_series,
        objective=float(problem.value),
        status=str(problem.status),
        worst_case_mean=float(mu_vector @ cleaned - kappa * (sigma_vector @ cleaned)),
        cvar=realized_cvar,
        turnover=realized_turnover,
        solver=solver,
    )


def _previous_vector(prev_weights: pd.Series | None, assets: list[str]) -> np.ndarray:
    """Previous post-rebalance weights, or zeros for an initial allocation."""
    if prev_weights is None:
        return np.zeros(len(assets), dtype=float)
    if not isinstance(prev_weights, pd.Series):
        raise TypeError("prev_weights must be a pandas Series or None")
    previous = prev_weights.reindex(assets).fillna(0.0).to_numpy(dtype=float)
    if (previous < 0.0).any():
        raise ValueError("prev_weights must be non-negative")
    return previous


def _extract_weights(
    variable: cp.Variable,
    assets: list[str],
    max_weight: float,
    *,
    context: str,
) -> pd.Series:
    """Validate, clean, and normalise a solver weight vector."""
    raw = np.asarray(variable.value, dtype=float).ravel()
    if not np.isfinite(raw).all():
        raise SolverFailure(f"{context}: solver returned non-finite weights")
    tolerance = 1e-6
    if abs(raw.sum() - 1.0) > tolerance:
        raise SolverFailure(f"{context}: weights sum to {raw.sum():.8f}, not 1")
    if (raw < -tolerance).any():
        raise SolverFailure(f"{context}: solver returned negative weights")
    if (raw > max_weight + tolerance).any():
        raise SolverFailure(f"{context}: solver returned a weight above max_weight")
    cleaned = np.clip(raw, 0.0, None)
    cleaned = cleaned / cleaned.sum()
    return pd.Series(cleaned, index=assets, dtype=float)


def _realized_cvar(weights: np.ndarray, returns: np.ndarray, cvar_level: float) -> float:
    """Exact empirical CVaR of the solved portfolio at the requested level."""
    scenarios = returns @ weights
    tail = max(1, int(np.ceil((1.0 - cvar_level) * len(scenarios))))
    return float(np.sort(scenarios)[:tail].mean())


def solve_ellipsoidal_dro_cvar(
    mu: pd.Series,
    sigma: pd.Series,
    scenarios: pd.DataFrame,
    *,
    kappa: float = 1.0,
    cvar_level: float = 0.95,
    cvar_penalty: float = 1.0,
    max_weight: float = 0.05,
    prev_weights: pd.Series | None = None,
    turnover_penalty: float = 0.0,
    cost_bps: float = 10.0,
    solver: str = "CLARABEL",
) -> DROSolution:
    """Solve the ellipsoidal-DRO mean-CVaR problem.

    The ambiguity set is ``{mu : (mu - mu_hat)' diag(sigma^2)^{-1} (mu - mu_hat)
    <= kappa^2}``, whose support function gives the worst-case mean
    ``mu_hat @ w - kappa * ||diag(sigma) w||_2``. The program is a second-order
    cone program.

    Args:
        mu: Predicted mean returns, one per asset.
        sigma: Uncertainty scale, one per asset. Must be non-negative.
        scenarios: Historical monthly returns, rows are scenarios, columns are
            assets in the same order as ``mu``.
        kappa: Ambiguity radius. ``0`` reduces to mean-CVaR with no DRO.
        cvar_level: Confidence level, e.g. ``0.95`` for the worst 5%.
        cvar_penalty: Weight on the CVaR term.
        max_weight: Per-asset cap.
        prev_weights: Previous post-rebalance weights. ``None`` means an initial
            allocation from cash.
        turnover_penalty: Additional penalty on one-way turnover.
        cost_bps: One-way transaction cost in basis points.
        solver: cvxpy solver name.

    Returns:
        A :class:`DROSolution`. ``worst_case_mean`` uses the ellipsoidal support
        function, so it is not comparable with the box value at the same kappa.

    Raises:
        SolverFailure: If the solve is not optimal or the solution violates a
            constraint beyond numerical tolerance.
    """
    assets = _validate_inputs(mu, sigma, scenarios, max_weight, cvar_level, kappa)
    n_assets = len(assets)
    n_scenarios = len(scenarios)

    mu_vector = mu.to_numpy(dtype=float)
    sigma_vector = sigma.to_numpy(dtype=float)
    returns = scenarios.to_numpy(dtype=float)
    previous = _previous_vector(prev_weights, assets)

    weights = cp.Variable(n_assets, nonneg=True)
    value_at_risk = cp.Variable()
    excess = cp.Variable(n_scenarios, nonneg=True)
    turnover = cp.Variable(n_assets, nonneg=True)

    # ||diag(sigma) w||_2 is the support function of the ellipsoid at w.
    ambiguity_penalty = kappa * cp.norm(cp.multiply(sigma_vector, weights), 2)
    cvar_expression = value_at_risk + (1.0 / ((1.0 - cvar_level) * n_scenarios)) * cp.sum(excess)

    constraints = [
        cp.sum(weights) == 1.0,
        weights <= max_weight,
        excess >= -returns @ weights - value_at_risk,
        turnover >= weights - previous,
        turnover >= previous - weights,
    ]

    transaction_cost = (cost_bps / 10_000.0) * cp.sum(turnover)
    objective = cp.Maximize(
        mu_vector @ weights
        - ambiguity_penalty
        - cvar_penalty * cvar_expression
        - turnover_penalty * cp.sum(turnover)
        - transaction_cost
    )

    problem = cp.Problem(objective, constraints)
    try:
        problem.solve(solver=solver)
    except Exception as exc:  # cvxpy raises solver-specific exceptions
        raise SolverFailure(f"solver {solver!r} raised: {exc}") from exc

    if problem.status not in (cp.OPTIMAL, cp.OPTIMAL_INACCURATE):
        raise SolverFailure(
            f"solver {solver!r} returned status {problem.status!r}; "
            "no fallback portfolio is substituted"
        )

    weight_series = _extract_weights(weights, assets, max_weight, context="ellipsoidal")
    cleaned = weight_series.to_numpy(dtype=float)

    worst_case = float(mu_vector @ cleaned - kappa * np.linalg.norm(sigma_vector * cleaned))
    return DROSolution(
        weights=weight_series,
        objective=float(problem.value),
        status=str(problem.status),
        worst_case_mean=worst_case,
        cvar=_realized_cvar(cleaned, returns, cvar_level),
        turnover=float(np.abs(cleaned - previous).sum()),
        solver=solver,
    )
