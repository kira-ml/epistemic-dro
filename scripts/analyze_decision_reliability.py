"""Aggregate the decision-reliability panel.

Reads the per-date output of ``run_decision_reliability_audit.py`` and produces:

- the kappa response of the portfolio metrics with paired block-bootstrap
  intervals against the zero-radius decision;
- the response of decision stability, with an interval on the change;
- the alignment split: Proposition 2 predicts that a symmetric scale penalty
  raises ranking accuracy on dates where the scale is negatively aligned with
  the signal, and lowers it where the alignment is positive.

The split is a falsification test of the mechanism, not a selection rule. Both
halves are reported whatever the sign.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from epistemic_dro.bootstrap import block_bootstrap_ci
from epistemic_dro.inference import paired_bootstrap

ROOT = Path(__file__).resolve().parents[1]


def _ci(values: np.ndarray, mean_block: float = 6.0) -> dict[str, float]:
    values = np.asarray(values, dtype=float)
    values = values[np.isfinite(values)]
    if values.size < 4:
        return {"mean": float("nan"), "low": float("nan"), "high": float("nan")}
    interval = block_bootstrap_ci(values, np.mean, reps=2000, mean_block=mean_block)
    return {
        "mean": float(values.mean()),
        "low": interval["low"],
        "high": interval["high"],
        "se": interval["se"],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Decision-reliability aggregation.")
    parser.add_argument("--suffix", default="_v1")
    parser.add_argument("--raw", type=Path, default=ROOT / "data" / "raw_v2")
    parser.add_argument("--out", type=Path, default=ROOT / "results" / "tables")
    args = parser.parse_args()

    frame = pd.read_csv(args.out / f"decision_reliability_dates{args.suffix}.csv")
    frame["date"] = pd.to_datetime(frame["date"])
    risk_free = pd.read_parquet(args.raw / "risk_free.parquet")
    risk_free = risk_free.set_index("date")["rf"].sort_index()

    response: dict[str, dict[str, dict[str, float]]] = {}
    for geometry in ("box", "ellipsoid"):
        subset = frame[frame["geometry"] == geometry]
        zero = subset[subset["kappa"] == 0.0].set_index("date")
        response[geometry] = {}
        for kappa in sorted(subset["kappa"].unique()):
            if kappa == 0.0:
                continue
            other = subset[subset["kappa"] == kappa].set_index("date")
            joined = (
                zero[["net_return", "stability_divergence", "divergence_from_zero"]]
                .join(
                    other[["net_return", "stability_divergence", "divergence_from_zero"]],
                    lsuffix="_zero",
                    rsuffix="_k",
                )
                .dropna(subset=["net_return_zero", "net_return_k"])
            )
            rf = risk_free.reindex(joined.index)
            if rf.isna().any():
                raise SystemExit("risk-free missing for some audit dates")
            comparison = paired_bootstrap(
                joined["net_return_k"].to_numpy(),
                joined["net_return_zero"].to_numpy(),
                rf.to_numpy(),
                reps=2000,
                scheme="block",
                mean_block=6.0,
                seed=42,
            )
            stability_change = _ci(
                (joined["stability_divergence_k"] - joined["stability_divergence_zero"]).to_numpy()
            )
            response[geometry][f"{kappa:g}"] = {
                "months": int(len(joined)),
                "sharpe_diff": comparison["sharpe_diff_point"],
                "sharpe_low": comparison["sharpe_diff_low"],
                "sharpe_high": comparison["sharpe_diff_high"],
                "mdd_diff": comparison["mdd_diff_point"],
                "mdd_low": comparison["mdd_diff_low"],
                "mdd_high": comparison["mdd_diff_high"],
                "cvar_diff": comparison["cvar_diff_point"],
                "cvar_low": comparison["cvar_diff_low"],
                "cvar_high": comparison["cvar_diff_high"],
                "stability_change": stability_change["mean"],
                "stability_low": stability_change["low"],
                "stability_high": stability_change["high"],
            }

    box = frame[frame["geometry"] == "box"]
    zero = box[box["kappa"] == 0.0].set_index("date")
    one = box[box["kappa"] == 1.0].set_index("date")
    joined = (
        zero[["alignment", "score_ic"]]
        .join(one[["score_ic"]], lsuffix="_zero", rsuffix="_one")
        .dropna()
    )
    joined["delta_ic"] = joined["score_ic_one"] - joined["score_ic_zero"]

    split = {}
    for label, mask in (
        ("negative_alignment", joined["alignment"] < 0.0),
        ("positive_alignment", joined["alignment"] >= 0.0),
    ):
        values = joined.loc[mask, "delta_ic"].to_numpy()
        split[label] = {
            "dates": int(len(values)),
            **_ci(values),
        }
    negative = joined.loc[joined["alignment"] < 0.0, "delta_ic"].to_numpy()
    positive = joined.loc[joined["alignment"] >= 0.0, "delta_ic"].to_numpy()
    split["difference_negative_minus_positive"] = (
        _ci(negative)["mean"] - _ci(positive)["mean"]
        if len(negative) >= 4 and len(positive) >= 4
        else float("nan")
    )
    split["correlation_delta_ic_alignment"] = float(
        joined["delta_ic"].corr(joined["alignment"], method="spearman")
    )

    output = {
        "suffix": args.suffix,
        "months": int(frame["date"].nunique()),
        "kappa_response": response,
        "alignment_split": split,
        "note": (
            "Positive mdd_diff and cvar_diff mean the radius improved the tail. "
            "The alignment split tests Proposition 2: delta_IC should be higher "
            "when alignment is negative. Both halves are reported."
        ),
    }
    path = args.out / f"decision_reliability_analysis{args.suffix}.json"
    path.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")

    for geometry in ("box", "ellipsoid"):
        print(f"\n== {geometry}")
        print(
            f"{'k':>5s} {'dSharpe':>9s} {'90% CI':>20s} {'relMDD':>9s} "
            f"{'90% CI':>20s} {'dStab':>8s} {'90% CI':>20s}"
        )
        for kappa, row in response[geometry].items():
            print(
                f"{kappa:>5s} {row['sharpe_diff']:9.3f} "
                f"[{row['sharpe_low']:7.3f},{row['sharpe_high']:7.3f}] "
                f"{row['mdd_diff']:9.3f} "
                f"[{row['mdd_low']:7.3f},{row['mdd_high']:7.3f}] "
                f"{row['stability_change']:8.3f} "
                f"[{row['stability_low']:7.3f},{row['stability_high']:7.3f}]"
            )
    print("\nalignment split (box, kappa=1)")
    print(json.dumps(split, indent=2))
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
