"""Is the box penalty just a volatility tilt?

The decision-reliability audit shows that the box radius lowers realized
volatility and return together and leaves the Sharpe flat. That is consistent
with the penalty acting as a low-volatility tilt rather than as an information
channel, but consistency is not a test.

This script runs the direct comparator. At each rebalance it solves three books:

- ``base``: kappa = 0, no penalty;
- ``epistemic``: kappa = 1 with the bootstrap scale ``sigma``;
- ``tilt``: kappa = 1 with trailing 36-month volatility, rescaled so its
  cross-sectional mean equals the mean of ``sigma``.

The rescaling matches the average penalty strength, which is the right way to
compare a scale that is measured in return units (``sigma``) with one that is
not (trailing volatility). If the trailing-volatility tilt reproduces the
epistemic book's ranking and tail profile, the "uncertainty" label is doing no
work on this data. If it does not, the epistemic scale carries something the
volatility tilt does not.

The script also reports the cross-sectional correlation between ``sigma`` and
trailing volatility, which is the direct measure of "is sigma a volatility
proxy?".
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
from epistemic_dro.decision import decision_divergence, rank_ic, robust_score
from epistemic_dro.features import FeatureSpec, build_features, build_targets
from epistemic_dro.inference import paired_bootstrap
from epistemic_dro.metrics import cvar, drift_weights, max_drawdown, sharpe
from epistemic_dro.models import bootstrap_date_sample
from epistemic_dro.optimization import solve_box_dro_cvar

ROOT = Path(__file__).resolve().parents[1]
KAPPA = 1.0


def _bootstrap(
    train: pd.DataFrame,
    feature_columns: list[str],
    target_column: str,
    features_at_t: pd.DataFrame,
    seeds: tuple[int, ...],
) -> tuple[pd.Series, pd.Series]:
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
        np.maximum(matrix.std(axis=0, ddof=1), 1e-6),
        index=features_at_t.index,
        dtype=float,
    )
    return mean, scale


def _summarise(values: list[float]) -> dict[str, float]:
    array = np.asarray(values, dtype=float)
    array = array[np.isfinite(array)]
    if array.size < 4:
        return {"mean": float("nan"), "low": float("nan"), "high": float("nan")}
    interval = block_bootstrap_ci(array, np.mean, reps=2000, mean_block=6, seed=42)
    return {"mean": float(array.mean()), "low": interval["low"], "high": interval["high"]}


def main() -> None:
    parser = argparse.ArgumentParser(description="Volatility-tilt comparator.")
    parser.add_argument("--raw", type=Path, default=ROOT / "data" / "raw_v2")
    parser.add_argument("--out", type=Path, default=ROOT / "results" / "tables")
    parser.add_argument("--start", default="2010-01-01")
    parser.add_argument("--end", default="2024-11-30")
    parser.add_argument("--train-months", type=int, default=60)
    parser.add_argument("--scenario-months", type=int, default=60)
    parser.add_argument("--vol-months", type=int, default=36)
    parser.add_argument("--seeds", type=int, default=5)
    parser.add_argument("--cost-bps", type=float, default=10.0)
    parser.add_argument("--suffix", default="_v1")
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
    risk_free = panel.risk_free.set_index("date")["rf"].sort_index()

    all_dates = sorted(features.index.get_level_values("date").unique())
    rebalance_dates = [
        date for date in all_dates if pd.Timestamp(args.start) <= date <= pd.Timestamp(args.end)
    ]
    date_position = {date: index for index, date in enumerate(all_dates)}

    variants = ("base", "epistemic", "tilt")
    previous: dict[str, pd.Series | None] = {name: None for name in variants}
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

        mu, sigma = _bootstrap(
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

        trailing = returns_pivot.loc[:date].tail(args.vol_months)
        trailing_vol = trailing.std(ddof=1)
        assets = [asset for asset in scenarios.columns if asset in trailing_vol.index]
        if len(assets) < 20:
            continue
        scenarios = scenarios[assets]
        mu = mu.reindex(assets)
        sigma = sigma.reindex(assets)
        vol = trailing_vol.reindex(assets)
        next_returns = next_returns_pivot.loc[date].reindex(assets)
        valid = next_returns.notna() & np.isfinite(mu) & np.isfinite(sigma) & np.isfinite(vol)
        assets = [asset for asset, keep in zip(assets, valid.to_numpy(), strict=True) if keep]
        if len(assets) < 20:
            continue
        scenarios = scenarios[assets]
        mu = mu.reindex(assets)
        sigma = sigma.reindex(assets)
        vol = vol.reindex(assets)
        next_returns = next_returns.reindex(assets)
        if mu.isna().any() or sigma.isna().any() or vol.isna().any():
            continue
        if vol.mean() <= 0.0:
            continue

        # Match the average penalty strength: the epistemic scale is a standard
        # error (~0.006) and trailing volatility is a return dispersion (~0.05).
        tilt = vol * (float(sigma.mean()) / float(vol.mean()))
        alignment = float(np.corrcoef(sigma.to_numpy(), vol.to_numpy())[0, 1])

        month_return = returns_pivot.loc[date].reindex(assets)
        realised = next_returns.to_numpy()
        weights_by_variant: dict[str, pd.Series] = {}

        for name in variants:
            scale = {
                "base": sigma,
                "epistemic": sigma,
                "tilt": tilt,
            }[name]
            kappa = 0.0 if name == "base" else KAPPA
            drifted = (
                None
                if previous[name] is None
                else drift_weights(previous[name].reindex(assets).fillna(0.0), month_return)
            )
            solution = solve_box_dro_cvar(
                mu,
                scale,
                scenarios,
                kappa=kappa,
                cvar_level=0.95,
                cvar_penalty=1.0,
                max_weight=0.05,
                prev_weights=drifted,
                cost_bps=args.cost_bps,
                solver="CLARABEL",
            )
            weights = solution.weights.reindex(assets).fillna(0.0)
            weights = weights / weights.sum()
            previous[name] = weights
            weights_by_variant[name] = weights
            realised_series = pd.Series(realised, index=assets, dtype=float)
            net_return = float(weights @ realised_series) - float(solution.turnover) * (
                args.cost_bps / 10_000.0
            )
            row = {
                "date": date,
                "variant": name,
                "net_return": net_return,
                "turnover": float(solution.turnover),
                "n_assets": len(assets),
                "alignment_sigma_vol": alignment,
            }
            if name == "epistemic":
                row["score_ic"] = rank_ic(robust_score(mu, sigma, KAPPA), realised_series)
                row["divergence"] = decision_divergence(weights, weights_by_variant["base"])
            elif name == "tilt":
                row["score_ic"] = rank_ic(robust_score(mu, tilt, KAPPA), realised_series)
                row["divergence"] = decision_divergence(weights, weights_by_variant["base"])
            else:
                row["score_ic"] = rank_ic(robust_score(mu, sigma, 0.0), realised_series)
                row["divergence"] = 0.0
            rows.append(row)

        print(f"{date.date()}: {len(assets)} assets; corr(sigma, trailing vol)={alignment:+.3f}")

    frame = pd.DataFrame(rows).sort_values(["variant", "date"])
    args.out.mkdir(parents=True, exist_ok=True)
    frame.to_csv(args.out / f"volatility_tilt_dates{args.suffix}.csv", index=False)

    summary: dict[str, dict[str, float]] = {}
    for name in variants:
        subset = frame[frame["variant"] == name].set_index("date").sort_index()
        net = subset["net_return"]
        risk_free_series = risk_free.reindex(net.index)
        if risk_free_series.isna().any():
            raise SystemExit("risk-free series does not cover every date")
        summary[name] = {
            "months": int(len(net)),
            "net_sharpe": float(sharpe(net, rf=risk_free_series)),
            "max_drawdown": float(max_drawdown(net)),
            "cvar95": float(cvar(net, level=0.05)),
            "annualized_mean": float(net.mean() * 12.0),
            "annualized_vol": float(net.std(ddof=1) * math.sqrt(12.0)),
            "annualized_turnover": float(subset["turnover"].mean() * 12.0),
            "score_ic": _summarise(subset["score_ic"].tolist()),
            "divergence": float(subset["divergence"].mean()),
        }

    paired: dict[str, dict[str, float]] = {}
    pivot = frame.pivot(index="date", columns="variant", values="net_return").dropna()
    risk_free_series = risk_free.reindex(pd.to_datetime(pivot.index))

    for left, right in (
        ("epistemic", "base"),
        ("tilt", "base"),
        ("epistemic", "tilt"),
    ):
        paired[f"{left}_vs_{right}"] = paired_bootstrap(
            pivot[left].to_numpy(),
            pivot[right].to_numpy(),
            risk_free_series.to_numpy(),
            reps=2000,
            scheme="block",
            mean_block=6.0,
            seed=42,
        )

    ic_pivot = frame.pivot(index="date", columns="variant", values="score_ic").dropna()
    ic_difference = {
        "epistemic_minus_base": _summarise((ic_pivot["epistemic"] - ic_pivot["base"]).tolist()),
        "tilt_minus_base": _summarise((ic_pivot["tilt"] - ic_pivot["base"]).tolist()),
        "epistemic_minus_tilt": _summarise((ic_pivot["epistemic"] - ic_pivot["tilt"]).tolist()),
    }

    alignment = _summarise(frame["alignment_sigma_vol"].dropna().unique().tolist())

    output = {
        "suffix": args.suffix,
        "months": int(len(pivot)),
        "kappa": KAPPA,
        "scaling": (
            "trailing volatility rescaled so its cross-sectional mean equals the mean of sigma"
        ),
        "alignment_sigma_trailing_vol": alignment,
        "summary": summary,
        "paired": paired,
        "ic_difference": ic_difference,
        "note": (
            "Diagnostic comparator, not a strategy. If the tilt reproduces the "
            "epistemic book's IC and tail profile, the uncertainty label adds "
            "nothing beyond a volatility tilt on this data."
        ),
    }
    path = args.out / f"volatility_tilt_check{args.suffix}.json"
    path.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")

    print("\ncorr(sigma, trailing vol):", alignment)
    print(
        f"{'variant':10s} {'Sharpe':>7s} {'MDD':>7s} {'CVaR':>7s} "
        f"{'vol':>7s} {'IC':>8s} {'div':>6s}"
    )
    for name, row in summary.items():
        print(
            f"{name:10s} {row['net_sharpe']:7.3f} {row['max_drawdown']:7.3f} "
            f"{row['cvar95']:7.4f} {row['annualized_vol']:7.3f} "
            f"{row['score_ic']['mean']:8.4f} {row['divergence']:6.3f}"
        )
    print("\nIC differences")
    print(json.dumps(ic_difference, indent=2))
    print("\nepistemic vs tilt (paired)")
    print(json.dumps(paired["epistemic_vs_tilt"], indent=2)[:800])
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
