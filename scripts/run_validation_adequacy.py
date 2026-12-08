"""Compute validation adequacy for the decision-level endpoints.

Reads the per-date decision-reliability panel and the v1 inference-stress
output, then reports, for every endpoint used in the paper:

- the observed paired effect and its 90% block-bootstrap interval;
- the standard error of the effect;
- the minimum detectable effect (MDE) at 80% power and a one-sided 5% test;
- the power of the design at the observed effect;
- the sample multiple needed to detect the observed effect at 80% power.

The point of the exercise is to keep a null result honest. A test that cannot
see a decision-relevant effect supports "no evidence above the MDE", not
"no effect". The output is a design diagnostic, not a new estimate of the
strategy's performance.

Usage:
    python scripts/run_validation_adequacy.py
    python scripts/run_validation_adequacy.py --published paper/published-results-clean
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd

from epistemic_dro.bootstrap import block_bootstrap_ci, minimum_detectable_effect
from epistemic_dro.validation import power_at_effect, required_observations

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "results" / "tables"
CLEAN = ROOT / "paper" / "published-results-clean"

ALPHA = 0.05
POWER = 0.80
LEVEL = 0.90
MEAN_BLOCK = 6.0
REPS = 2000
SEED = 42


def _resolve(path: Path, fallbacks: tuple[Path, ...]) -> Path:
    if path.exists():
        return path
    for candidate in fallbacks:
        if candidate.exists():
            return candidate
    raise SystemExit(f"input not found: {path} (fallbacks: {fallbacks})")


def _paired_delta(
    frame: pd.DataFrame,
    geometry: str,
    kappa: float,
    column: str,
) -> tuple[np.ndarray, dict[str, float]]:
    subset = frame[frame["geometry"] == geometry]
    candidate = subset[subset["kappa"] == kappa].set_index("date")
    base = subset[subset["kappa"] == 0.0].set_index("date")
    if column not in candidate or column not in base:
        raise SystemExit(f"column {column!r} missing for {geometry} kappa={kappa}")
    joined = (
        candidate[[column]].join(base[[column]], lsuffix="_candidate", rsuffix="_base").dropna()
    )
    if len(joined) < 4:
        raise SystemExit(f"not enough paired dates for {geometry} kappa={kappa} {column}")
    delta = joined[f"{column}_candidate"].to_numpy() - joined[f"{column}_base"].to_numpy()
    interval = block_bootstrap_ci(
        delta,
        np.mean,
        reps=REPS,
        mean_block=MEAN_BLOCK,
        level=LEVEL,
        seed=SEED,
    )
    return delta, interval


def _adequacy_row(
    *,
    label: str,
    estimand: str,
    effect: float,
    standard_error: float,
    ci_low: float,
    ci_high: float,
    n: int,
    rule: str,
    mde_for_threshold: float | None = None,
    power_at_threshold: float | None = None,
) -> dict:
    mde = minimum_detectable_effect(standard_error, alpha=ALPHA, power=POWER)
    power_observed = power_at_effect(effect, standard_error, alpha=ALPHA)
    required = required_observations(effect, standard_error, n=n, alpha=ALPHA, power=POWER)
    row = {
        "label": label,
        "estimand": estimand,
        "rule": rule,
        "n": int(n),
        "effect": float(effect),
        "standard_error": float(standard_error),
        "ci90": [float(ci_low), float(ci_high)],
        "mde_80": float(mde),
        "power_at_observed": float(power_observed),
        "observed_over_mde": (
            float(abs(effect) / mde) if math.isfinite(mde) and mde > 0.0 else None
        ),
        "required_n_80": (float(required) if math.isfinite(required) else None),
        "adequately_powered": bool(power_observed >= POWER),
    }
    if mde_for_threshold is not None:
        row["mde_for_threshold"] = float(mde_for_threshold)
    if power_at_threshold is not None:
        row["power_at_threshold"] = float(power_at_threshold)
    return row


def main() -> None:
    parser = argparse.ArgumentParser(description="Validation adequacy of the decision endpoints.")
    parser.add_argument(
        "--dates",
        type=Path,
        default=CLEAN / "decision_reliability_dates.csv",
    )
    parser.add_argument(
        "--stress",
        type=Path,
        default=CLEAN / "inference_stress_v1clean.json",
    )
    parser.add_argument("--out", type=Path, default=TABLES)
    parser.add_argument("--published", type=Path, default=None)
    args = parser.parse_args()

    dates_path = _resolve(
        args.dates,
        (
            CLEAN / "decision_reliability_dates.csv",
            TABLES / "decision_reliability_dates_v1.csv",
        ),
    )
    stress_path = _resolve(
        args.stress,
        (
            TABLES / "inference_stress_v1clean.json",
            CLEAN / "inference_stress_v1clean.json",
        ),
    )
    dates_path = dates_path.resolve()
    stress_path = stress_path.resolve()

    def _relative(path: Path) -> str:
        try:
            return str(path.relative_to(ROOT)).replace("\\", "/")
        except ValueError:
            return str(path)

    frame = pd.read_csv(dates_path)
    frame["date"] = pd.to_datetime(frame["date"])
    n_dates = int(frame["date"].nunique())

    endpoints: dict[str, dict] = {}

    # Pre-registered portfolio endpoint. The rule is a lower 90% bound above
    # 20%, so the MDE is the threshold plus the sampling margin.
    stress = json.loads(stress_path.read_text(encoding="utf-8"))
    h1 = stress["results"]["block_6"]["M1_reduced_vs_B5_DRO_point"]
    se = float(h1["relative_mdd_se"])
    effect = float(h1["relative_mdd_point"])
    mde_zero = minimum_detectable_effect(se, alpha=ALPHA, power=POWER)
    threshold = 0.20
    endpoints["h1_relative_mdd"] = _adequacy_row(
        label="H1 relative max drawdown (20% threshold)",
        estimand="Relative improvement in max drawdown, candidate vs point-estimate baseline",
        effect=effect,
        standard_error=se,
        ci_low=float(h1["relative_mdd_low"]),
        ci_high=float(h1["relative_mdd_high"]),
        n=int(h1["months"]),
        rule="lower 90% bound > 20%",
        mde_for_threshold=threshold + mde_zero,
        power_at_threshold=float(
            NormalDist().cdf((threshold - threshold) / se - NormalDist().inv_cdf(1.0 - ALPHA))
        ),
    )
    endpoints["h1_relative_mdd"]["mde_over_zero"] = float(mde_zero)
    # The H1 rule is a threshold rule, not a detect-the-observed-effect rule;
    # a sample-size multiple for the observed -0.1% effect is not meaningful.
    endpoints["h1_relative_mdd"]["required_n_80"] = None

    decision_specs = [
        (
            "box_ic_1",
            "Delta rank IC, box kappa=1",
            "Paired change in score rank IC vs the zero-radius score",
            "box",
            1.0,
            "score_ic",
        ),
        (
            "box_topk_1",
            "Delta top-k spread, box kappa=1",
            "Paired change in selected-minus-rest return vs the zero-radius book",
            "box",
            1.0,
            "top_k_spread",
        ),
        (
            "box_stability_1",
            "Delta decision dispersion, box kappa=1",
            "Paired change in mean pairwise book divergence across bootstrap forecasts",
            "box",
            1.0,
            "stability_divergence",
        ),
        (
            "box_stability_5",
            "Delta decision dispersion, box kappa=5",
            "Paired change in mean pairwise book divergence across bootstrap forecasts",
            "box",
            5.0,
            "stability_divergence",
        ),
        (
            "ellipsoid_stability_5",
            "Delta decision dispersion, ellipsoid kappa=5",
            "Paired change in mean pairwise book divergence across bootstrap forecasts",
            "ellipsoid",
            5.0,
            "stability_divergence",
        ),
        (
            "ellipsoid_stability_20",
            "Delta decision dispersion, ellipsoid kappa=20",
            "Paired change in mean pairwise book divergence across bootstrap forecasts",
            "ellipsoid",
            20.0,
            "stability_divergence",
        ),
    ]
    for key, label, estimand, geometry, kappa, column in decision_specs:
        delta, interval = _paired_delta(frame, geometry, kappa, column)
        endpoints[key] = _adequacy_row(
            label=label,
            estimand=estimand,
            effect=float(np.mean(delta)),
            standard_error=float(interval["se"]),
            ci_low=float(interval["low"]),
            ci_high=float(interval["high"]),
            n=len(delta),
            rule="paired difference; 90% block interval",
        )

    adequately = [key for key, row in endpoints.items() if row["adequately_powered"]]
    underpowered = [key for key, row in endpoints.items() if not row["adequately_powered"]]

    output = {
        "schema_version": 1,
        "generated_by": "scripts/run_validation_adequacy.py",
        "inputs": {
            "decision_panel": _relative(dates_path),
            "inference_stress": _relative(stress_path),
        },
        "design": {
            "months": n_dates,
            "alpha_one_sided": ALPHA,
            "power": POWER,
            "ci_level": LEVEL,
            "mean_block": MEAN_BLOCK,
            "reps": REPS,
            "seed": SEED,
            "normal_approximation": True,
        },
        "endpoints": endpoints,
        "summary": {
            "adequately_powered": adequately,
            "underpowered": underpowered,
            "note": (
                "Adequate power means at least 80% at the observed effect. "
                "An underpowered null bounds the effect above the MDE; it does not "
                "establish absence. The H1 rule is a threshold rule, so a true "
                "effect at 20% has 5% power by construction."
            ),
        },
        "note": (
            "Design diagnostic, not a strategy result. The MDE uses the observed "
            "bootstrap standard error and a normal approximation. The sample "
            "multiple assumes the standard error scales as 1/sqrt(n)."
        ),
    }

    args.out.mkdir(parents=True, exist_ok=True)
    json_path = args.out / "validation_adequacy.json"
    json_path.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")

    csv_path = args.out / "validation_adequacy.csv"
    fields = [
        "endpoint",
        "label",
        "n",
        "effect",
        "standard_error",
        "ci_low",
        "ci_high",
        "mde_80",
        "power_at_observed",
        "observed_over_mde",
        "required_n_80",
        "adequately_powered",
    ]
    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for key, row in endpoints.items():
            writer.writerow(
                {
                    "endpoint": key,
                    "label": row["label"],
                    "n": row["n"],
                    "effect": row["effect"],
                    "standard_error": row["standard_error"],
                    "ci_low": row["ci90"][0],
                    "ci_high": row["ci90"][1],
                    "mde_80": row["mde_80"],
                    "power_at_observed": row["power_at_observed"],
                    "observed_over_mde": row["observed_over_mde"],
                    "required_n_80": row["required_n_80"],
                    "adequately_powered": row["adequately_powered"],
                }
            )

    if args.published is not None:
        args.published.mkdir(parents=True, exist_ok=True)
        (args.published / "validation_adequacy.json").write_text(
            json_path.read_text(encoding="utf-8"), encoding="utf-8"
        )
        (args.published / "validation_adequacy.csv").write_text(
            csv_path.read_text(encoding="utf-8"), encoding="utf-8"
        )

    print(f"{'endpoint':26s} {'effect':>12s} {'se':>10s} {'mde80':>10s} {'power':>7s} {'n80':>8s}")
    for key, row in endpoints.items():
        n80 = row["required_n_80"]
        n80_text = "n/a" if n80 is None else f"{n80:,.0f}"
        print(
            f"{key:26s} {row['effect']:12.6f} {row['standard_error']:10.6f} "
            f"{row['mde_80']:10.6f} {row['power_at_observed']:7.3f} {n80_text:>8s}"
        )
    print(f"\nadequately powered: {', '.join(adequately) if adequately else 'none'}")
    print(f"underpowered: {', '.join(underpowered) if underpowered else 'none'}")
    print(f"wrote {json_path} and {csv_path}")
    if args.published is not None:
        print(f"staged to {args.published}")


if __name__ == "__main__":
    main()
