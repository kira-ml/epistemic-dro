"""Is the v1 verdict an artifact of iid resampling?

The published v1 analysis resampled months independently. Max drawdown is a path
functional, so that scheme breaks the clustering that creates drawdowns and
understates the interval. This script recomputes the paired comparisons under

- the original iid scheme, and
- a stationary block bootstrap at mean block lengths 3, 6, 12, and 24 months,

and reports the minimum detectable effect (MDE) for each pre-registered test.

The MDE is the true effect a design of this size would find with 80% power. For
a one-sided lower-bound test at 10% the MDE over zero is
``(z_0.95 + z_0.80) * SE``. For a threshold ``theta`` it is
``theta + (z_0.95 + z_0.80) * SE``.

Nothing here changes a verdict. If a verdict is the same under every scheme, the
paper can say the conclusion is not a resampling artifact. If it is not, the
paper must say so.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from epistemic_dro.bootstrap import BLOCK_GRID, minimum_detectable_effect
from epistemic_dro.inference import paired_bootstrap

ROOT = Path(__file__).resolve().parents[1]
PAIRS = (("M1_reduced", "B5_DRO_point"), ("M1_reduced", "B1_equal_weight"))


def _verdict(comparison: dict[str, float]) -> dict[str, bool]:
    """Apply the frozen H1/H2/H3 rules to one comparison."""
    h1_pass = comparison["relative_mdd_low"] >= 0.20 and comparison["cvar_diff_low"] > 0.0
    h3_pass = comparison["mdd_diff_low"] > 0.0 and comparison["cvar_diff_low"] > 0.0
    return {
        "H1_pass": h1_pass,
        "H2_pass": comparison["sharpe_diff_low"] >= -0.20,
        "H3_pass": h3_pass,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Bootstrap-scheme stress test.")
    parser.add_argument("--suffix", default="_v1clean")
    parser.add_argument("--raw", type=Path, default=ROOT / "data" / "raw_v2")
    parser.add_argument("--out", type=Path, default=ROOT / "results" / "tables")
    parser.add_argument("--reps", type=int, default=2000)
    parser.add_argument("--level", type=float, default=0.90)
    args = parser.parse_args()

    returns = pd.read_csv(ROOT / "results" / "tables" / f"dro_experiment_returns{args.suffix}.csv")
    pivot = returns.pivot(index="date", columns="strategy", values="net_return").sort_index()
    pivot = pivot.dropna()
    risk_free = pd.read_parquet(args.raw / "risk_free.parquet")
    risk_free = risk_free.set_index("date")["rf"].sort_index()
    rf = risk_free.reindex(pd.to_datetime(pivot.index))
    if rf.isna().any():
        raise SystemExit("risk-free missing for some experiment dates")

    schemes = [("iid", "iid", 1.0)] + [
        (f"block_{int(block)}", "block", float(block)) for block in BLOCK_GRID[1:]
    ]
    results: dict[str, dict[str, dict[str, float]]] = {}
    verdicts: dict[str, dict[str, dict[str, bool]]] = {}
    mde: dict[str, dict[str, float]] = {}

    for label, scheme, mean_block in schemes:
        results[label] = {}
        verdicts[label] = {}
        for candidate, baseline in PAIRS:
            comparison = paired_bootstrap(
                pivot[candidate].to_numpy(),
                pivot[baseline].to_numpy(),
                rf.to_numpy(),
                reps=args.reps,
                level=args.level,
                scheme=scheme,
                mean_block=mean_block,
                seed=42,
            )
            key = f"{candidate}_vs_{baseline}"
            results[label][key] = comparison
            verdicts[label][key] = _verdict(comparison)

            if key == "M1_reduced_vs_B5_DRO_point":
                mde[label] = {
                    "relative_mdd_observed": comparison["relative_mdd_point"],
                    "relative_mdd_se": comparison["relative_mdd_se"],
                    "mde_relative_mdd_over_zero": minimum_detectable_effect(
                        comparison["relative_mdd_se"], alpha=0.05, power=0.80
                    ),
                    "mde_relative_mdd_for_20pct_threshold": 0.20
                    + minimum_detectable_effect(
                        comparison["relative_mdd_se"], alpha=0.05, power=0.80
                    ),
                    "sharpe_diff_se": comparison["sharpe_diff_se"],
                    "mde_sharpe_diff_over_zero": minimum_detectable_effect(
                        comparison["sharpe_diff_se"], alpha=0.05, power=0.80
                    ),
                    "mde_sharpe_within_020_margin": -0.20
                    + minimum_detectable_effect(
                        comparison["sharpe_diff_se"], alpha=0.05, power=0.80
                    ),
                }

    stable = {}
    for test in ("H1_pass", "H2_pass", "H3_pass"):
        values = {verdicts[label]["M1_reduced_vs_B5_DRO_point"][test] for label, _, _ in schemes}
        stable[test] = len(values) == 1

    output = {
        "suffix": args.suffix,
        "months": int(len(pivot)),
        "reps": args.reps,
        "level": args.level,
        "block_grid": [int(block) for block in BLOCK_GRID],
        "schemes": [label for label, _, _ in schemes],
        "results": results,
        "verdicts": verdicts,
        "minimum_detectable_effect": mde,
        "stable_across_schemes": stable,
        "note": (
            "Block lengths are a sensitivity grid, not tuned values. The iid "
            "column is the published scheme and is reported as a reference. "
            "An MDE above the pre-registered threshold means the design could "
            "only have passed on a larger true effect than the threshold."
        ),
    }
    args.out.mkdir(parents=True, exist_ok=True)
    path = args.out / f"inference_stress{args.suffix}.json"
    path.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")

    print(f"{'scheme':10s} {'relMDD':>9s} {'90% CI':>22s} {'MDE>0':>8s} {'MDE>20%':>9s}")
    for label, _, _ in schemes:
        row = mde[label]
        comparison = results[label]["M1_reduced_vs_B5_DRO_point"]
        print(
            f"{label:10s} {row['relative_mdd_observed']:9.3f} "
            f"[{comparison['relative_mdd_low']:7.3f}, {comparison['relative_mdd_high']:7.3f}] "
            f"{row['mde_relative_mdd_over_zero']:8.3f} "
            f"{row['mde_relative_mdd_for_20pct_threshold']:9.3f}"
        )
    print(f"\nstable across schemes: {stable}")
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
