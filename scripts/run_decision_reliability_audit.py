"""Decision-reliability audit of uncertainty-aware mean-CVaR portfolios.

The frozen v1 experiment asked whether an uncertainty penalty improves the
tail-risk/return trade-off. It found no separation. This audit asks the prior
question: **can the penalty change the decision, and does changing it help?**

For every monthly rebalance it reports, per ambiguity radius and geometry:

- the activation ratio ``kappa * sd_xs(sigma) / sd_xs(mu)``;
- the cross-sectional alignment ``corr_xs(mu, sigma)``;
- the decision divergence from the zero-radius decision;
- decision stability across the bootstrap forecast ensemble;
- the boundary gap at the cap-implied selection cut;
- the rank IC and top-k spread of the robust score against next-month returns;
- the net return, turnover, and cost of the resulting book.

Two geometries are run. The box set (v1) is a linear penalty and is invariant to
a constant ``sigma``. The ellipsoidal set is a second-order cone penalty that
charges concentration and is not invariant to a constant ``sigma``.

Nothing is tuned. The full kappa grid is reported; there is no "best" radius
selected from the results.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

from epistemic_dro.baselines import fit_ridge_baseline
from epistemic_dro.bootstrap import block_bootstrap_ci
from epistemic_dro.data import load_panel
from epistemic_dro.decision import (
    activation_ratio,
    boundary_gap,
    decision_divergence,
    decision_stability,
    penalty_strength,
    rank_ic,
    robust_score,
    signal_uncertainty_alignment,
    top_k_spread,
)
from epistemic_dro.features import FeatureSpec, build_features, build_targets
from epistemic_dro.metrics import cvar, drift_weights, max_drawdown, sharpe
from epistemic_dro.models import bootstrap_date_sample
from epistemic_dro.optimization import solve_box_dro_cvar, solve_ellipsoidal_dro_cvar

ROOT = Path(__file__).resolve().parents[1]

BOX_KAPPAS = (0.0, 0.5, 1.0, 2.0, 5.0, 10.0, 20.0)
ELLIPSOID_KAPPAS = (0.0, 2.0, 5.0, 10.0, 20.0, 50.0)
GEOMETRIES = {"box": BOX_KAPPAS, "ellipsoid": ELLIPSOID_KAPPAS}

#: Bootstrap-decision stability is measured at these radii only. It costs five
#: extra solves per date; the subset spans the inactive, the v1, and the strong
#: penalty for each geometry.
STABILITY_KAPPAS = {"box": (0.0, 1.0, 5.0), "ellipsoid": (0.0, 5.0, 20.0)}
LOG_EPS = 1e-6


def _bootstrap_forecasts(
    train: pd.DataFrame,
    feature_columns: list[str],
    target_column: str,
    features_at_t: pd.DataFrame,
    seeds: tuple[int, ...],
) -> tuple[pd.Series, pd.Series, np.ndarray]:
    """Fit the bootstrap ensemble and return mean, scale, and the draw matrix."""
    train_dates = sorted(train.index.get_level_values("date").unique())
    predictions = []
    for seed in seeds:
        rng = np.random.default_rng(seed)
        sampled = rng.choice(train_dates, size=len(train_dates), replace=True)
        sample = bootstrap_date_sample(train, sampled)
        baseline = fit_ridge_baseline(sample[feature_columns], sample[target_column], alpha=1.0)
        predictions.append(baseline.predict(features_at_t[feature_columns]))
    matrix = np.vstack([prediction.to_numpy() for prediction in predictions])
    mean = pd.Series(matrix.mean(axis=0), index=features_at_t.index, dtype=float)
    scale = pd.Series(
        np.maximum(matrix.std(axis=0, ddof=1), LOG_EPS),
        index=features_at_t.index,
        dtype=float,
    )
    return mean, scale, matrix


def _solve(
    geometry: str,
    mu: pd.Series,
    sigma: pd.Series,
    scenarios: pd.DataFrame,
    prev_weights: pd.Series | None,
    *,
    kappa: float,
    cost_bps: float,
):
    solver = solve_box_dro_cvar if geometry == "box" else solve_ellipsoidal_dro_cvar
    return solver(
        mu,
        sigma,
        scenarios,
        kappa=kappa,
        cvar_level=0.95,
        cvar_penalty=1.0,
        max_weight=0.05,
        prev_weights=prev_weights,
        turnover_penalty=0.0,
        cost_bps=cost_bps,
        solver="CLARABEL",
    )


def _summarise(values: list[float]) -> dict[str, float]:
    array = np.asarray(values, dtype=float)
    finite = array[np.isfinite(array)]
    if finite.size == 0:
        return {"mean": float("nan"), "low": float("nan"), "high": float("nan")}
    if finite.size < 4:
        return {
            "mean": float(finite.mean()),
            "low": float("nan"),
            "high": float("nan"),
        }
    interval = block_bootstrap_ci(finite, np.mean, reps=2000, mean_block=6, seed=42)
    return {"mean": float(finite.mean()), "low": interval["low"], "high": interval["high"]}


def main() -> None:
    parser = argparse.ArgumentParser(description="Decision-reliability audit.")
    parser.add_argument("--raw", type=Path, default=ROOT / "data" / "raw_v2")
    parser.add_argument("--out", type=Path, default=ROOT / "results" / "tables")
    parser.add_argument("--start", default="2010-01-01")
    parser.add_argument("--end", default="2024-11-30")
    parser.add_argument("--train-months", type=int, default=60)
    parser.add_argument("--scenario-months", type=int, default=60)
    parser.add_argument("--seeds", type=int, default=5)
    parser.add_argument("--cost-bps", type=float, default=10.0)
    parser.add_argument("--suffix", default="")
    parser.add_argument(
        "--stride",
        type=int,
        default=1,
        help="Use every k-th rebalance date (debug only; default 1 = all).",
    )
    args = parser.parse_args()

    panel = load_panel(args.raw)
    features = build_features(
        panel.prices,
        panel.metadata,
        panel.universe,
        panel.factors,
        FeatureSpec(include_derived=False),
    )
    targets = build_targets(panel.returns)
    data = features.join(targets, how="inner").sort_index()
    target_column = targets.columns[0]
    feature_columns = list(features.columns)

    returns_pivot = panel.returns.pivot(index="date", columns="ticker", values="ret").sort_index()
    next_returns_pivot = returns_pivot.shift(-1)
    rf = panel.risk_free.set_index("date")["rf"].sort_index()

    all_dates = sorted(features.index.get_level_values("date").unique())
    rebalance_dates = [
        date for date in all_dates if pd.Timestamp(args.start) <= date <= pd.Timestamp(args.end)
    ][:: max(1, args.stride)]
    date_position = {date: index for index, date in enumerate(all_dates)}

    configs = [
        {"geometry": geometry, "kappa": kappa}
        for geometry, grid in GEOMETRIES.items()
        for kappa in grid
    ]
    # State is tracked per configuration so turnover is measured against the
    # drifted book of the same rule, never against another rule's book.
    previous: dict[tuple[str, float], pd.Series | None] = {
        (config["geometry"], config["kappa"]): None for config in configs
    }

    rows: list[dict] = []
    for date in rebalance_dates:
        position = date_position[date]
        train_dates = all_dates[max(0, position - args.train_months) : position]
        if len(train_dates) < args.train_months:
            continue
        train = data[data.index.get_level_values("date").isin(train_dates)]
        if len(train) < 100:
            continue
        features_at_t = features.loc[date]
        if features_at_t.empty:
            continue

        mu, sigma, matrix = _bootstrap_forecasts(
            train,
            feature_columns,
            target_column,
            features_at_t,
            tuple(range(args.seeds)),
        )

        scenarios = returns_pivot.loc[:date].tail(args.scenario_months)
        scenarios = scenarios.reindex(columns=mu.index).dropna(axis=1, how="any")
        scenarios = scenarios.dropna(axis=0, how="any")
        if len(scenarios) < 36 or scenarios.shape[1] < 20:
            continue
        assets = list(scenarios.columns)
        mu = mu.reindex(assets)
        sigma = sigma.reindex(assets)
        next_returns = next_returns_pivot.loc[date].reindex(assets)
        valid = next_returns.notna()
        assets = [asset for asset in assets if valid[asset]]
        if len(assets) < 20:
            continue
        scenarios = scenarios[assets]
        mu = mu.reindex(assets)
        sigma = sigma.reindex(assets)
        next_returns = next_returns.reindex(assets)
        if mu.isna().any() or sigma.isna().any():
            continue

        month_return = returns_pivot.loc[date].reindex(assets)
        realised = next_returns.to_numpy()
        k_select = max(1, int(round(1.0 / 0.05)))
        alignment = signal_uncertainty_alignment(mu, sigma)

        reference: dict[str, pd.Series] = {}
        for config in configs:
            geometry = config["geometry"]
            kappa = config["kappa"]
            key = (geometry, kappa)
            drifted = (
                None
                if previous[key] is None
                else drift_weights(previous[key].reindex(assets).fillna(0.0), month_return)
            )
            solution = _solve(
                geometry,
                mu,
                sigma,
                scenarios,
                drifted,
                kappa=kappa,
                cost_bps=args.cost_bps,
            )
            weights = solution.weights.reindex(assets).fillna(0.0)
            weights = weights / weights.sum()
            if kappa == 0.0:
                # The zero-radius decision of the same geometry is the reference.
                # It is solved once, here, so divergence(0, 0) is exactly zero.
                reference[geometry] = weights

            stability = None
            if kappa in STABILITY_KAPPAS[geometry]:
                # Same scenario panel and same previous book; only the forecast
                # draw changes. This isolates forecast-estimation noise.
                bootstrap_weights = []
                for b in range(matrix.shape[0]):
                    draw = pd.Series(matrix[b], index=features_at_t.index).reindex(assets)
                    draw_solution = _solve(
                        geometry,
                        draw,
                        sigma,
                        scenarios,
                        drifted,
                        kappa=kappa,
                        cost_bps=args.cost_bps,
                    )
                    draw_weights = draw_solution.weights.reindex(assets).fillna(0.0)
                    bootstrap_weights.append(draw_weights / draw_weights.sum())
                stability = decision_stability(bootstrap_weights)

            score = robust_score(mu, sigma, kappa)
            realised_series = pd.Series(realised, index=assets, dtype=float)
            net_return = float(weights @ realised_series) - float(solution.turnover) * (
                args.cost_bps / 10_000.0
            )
            previous[key] = weights

            # The per-asset robust score, its boundary gap, and its rank IC are
            # defined only for the box set. The ellipsoidal penalty depends on
            # the whole book, so it has no per-asset score and no ranking
            # interpretation; reporting one would silently reuse the box score.
            is_box = geometry == "box"

            rows.append(
                {
                    "date": date,
                    "geometry": geometry,
                    "kappa": kappa,
                    "n_assets": len(assets),
                    "activation": (activation_ratio(mu, sigma, kappa) if is_box else float("nan")),
                    "penalty_strength": penalty_strength(mu, sigma, weights, kappa, geometry),
                    "alignment": alignment,
                    "divergence_from_zero": (
                        0.0 if kappa == 0.0 else decision_divergence(weights, reference[geometry])
                    ),
                    "stability_divergence": (
                        stability.mean_divergence if stability else float("nan")
                    ),
                    "stability_overlap": (stability.mean_overlap if stability else float("nan")),
                    "stability_flip_share": (stability.flip_share if stability else float("nan")),
                    "boundary_gap": (boundary_gap(score, k_select) if is_box else float("nan")),
                    "score_ic": (rank_ic(score, realised_series) if is_box else float("nan")),
                    "top_k_spread": (
                        top_k_spread(score, realised_series, k_select) if is_box else float("nan")
                    ),
                    "gross_return": float(weights @ realised_series),
                    "net_return": net_return,
                    "turnover": float(solution.turnover),
                    "weight_sum": float(weights.sum()),
                }
            )

        print(
            f"{date.date()}: {len(assets)} assets; "
            f"A(k=1)={activation_ratio(mu, sigma, 1.0):.3f}; "
            f"corr(mu,sigma)={alignment:+.3f}"
        )

    if not rows:
        raise SystemExit("no audit rows produced")
    frame = pd.DataFrame(rows).sort_values(["geometry", "kappa", "date"])
    args.out.mkdir(parents=True, exist_ok=True)
    # Write the per-date panel before any aggregation. The solve loop is the
    # expensive part; a failure in a summary must not discard it.
    frame.to_csv(args.out / f"decision_reliability_dates{args.suffix}.csv", index=False)

    summary: dict[str, dict[str, dict[str, float]]] = {}
    for geometry, grid in GEOMETRIES.items():
        summary[geometry] = {}
        for kappa in grid:
            subset = frame[(frame["geometry"] == geometry) & (frame["kappa"] == kappa)]
            if subset.empty:
                continue
            net = subset.set_index("date")["net_return"].sort_index()
            risk_free = rf.reindex(net.index)
            if risk_free.isna().any():
                raise SystemExit("risk-free series does not cover every audit date")
            excess = net - risk_free
            summary[geometry][f"{kappa:g}"] = {
                "months": int(len(net)),
                "activation": _summarise(subset["activation"].tolist()),
                "penalty_strength": _summarise(subset["penalty_strength"].tolist()),
                "alignment": _summarise(subset["alignment"].tolist()),
                "divergence_from_zero": _summarise(subset["divergence_from_zero"].tolist()),
                "stability_divergence": _summarise(subset["stability_divergence"].tolist()),
                "stability_overlap": _summarise(subset["stability_overlap"].tolist()),
                "stability_flip_share": _summarise(subset["stability_flip_share"].tolist()),
                "boundary_gap": _summarise(subset["boundary_gap"].tolist()),
                "score_ic": _summarise(subset["score_ic"].tolist()),
                "top_k_spread": _summarise(subset["top_k_spread"].tolist()),
                "net_sharpe": float(sharpe(net, rf=risk_free) if len(net) > 2 else float("nan")),
                "max_drawdown": float(max_drawdown(net)),
                "cvar95": float(cvar(net, level=0.05)),
                "annualized_turnover": float(subset["turnover"].mean() * 12.0),
                "excess_annual_mean": float(excess.mean() * 12.0),
            }

    paired_ic: dict[str, dict[str, dict[str, float]]] = {}
    for geometry, grid in GEOMETRIES.items():
        # Only the box geometry has a per-asset score, so only it can have a
        # score IC. The ellipsoidal decision depends on the whole book.
        if geometry != "box":
            continue
        paired_ic[geometry] = {}
        base = frame[(frame["geometry"] == geometry) & (frame["kappa"] == 0.0)]
        base = base.set_index("date")["score_ic"]
        for kappa in grid:
            if kappa == 0.0:
                continue
            other = frame[(frame["geometry"] == geometry) & (frame["kappa"] == kappa)]
            joined = pd.concat(
                [base.rename("zero"), other.set_index("date")["score_ic"].rename("other")],
                axis=1,
            ).dropna()
            if len(joined) < 4:
                continue
            diff = (joined["other"] - joined["zero"]).to_numpy()
            paired_ic[geometry][f"{kappa:g}"] = {
                "mean_delta_ic": float(np.mean(diff)),
                "low": float(block_bootstrap_ci(diff, np.mean, mean_block=6)["low"]),
                "high": float(block_bootstrap_ci(diff, np.mean, mean_block=6)["high"]),
                "share_positive": float((diff > 0).mean()),
                "months": int(len(diff)),
                "t_stat": float(np.mean(diff) / (np.std(diff, ddof=1) / math.sqrt(len(diff)))),
            }

    manifest = {
        "script": "run_decision_reliability_audit.py",
        "raw_snapshot": str(args.raw),
        "start": args.start,
        "end": args.end,
        "train_months": args.train_months,
        "scenario_months": args.scenario_months,
        "seeds": args.seeds,
        "cost_bps": args.cost_bps,
        "feature_count": len(feature_columns),
        "feature_set": "v1 (13 features, include_derived=False)",
        "box_kappas": list(BOX_KAPPAS),
        "ellipsoid_kappas": list(ELLIPSOID_KAPPAS),
        "max_weight": 0.05,
        "selection_cut": 20,
        "bootstrap": "block-aware percentile, mean block 6, 2000 reps",
        "months": int(frame["date"].nunique()),
    }

    output = {
        "manifest": manifest,
        "summary": summary,
        "paired_ic": paired_ic,
    }
    (args.out / f"decision_reliability_audit{args.suffix}.json").write_text(
        json.dumps(output, indent=2) + "\n", encoding="utf-8"
    )
    frame.to_csv(args.out / f"decision_reliability_dates{args.suffix}.csv", index=False)

    print("\nDecision-reliability summary")
    print(json.dumps(summary, indent=2)[:4000])
    print(f"wrote {args.out / f'decision_reliability_audit{args.suffix}.json'}")


if __name__ == "__main__":
    main()
