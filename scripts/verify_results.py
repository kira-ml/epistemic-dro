"""Verify the published aggregate results, verdicts, gates, assets, and paper source.

Run from the repository root:

    python scripts/verify_results.py

The script is deliberately independent of the local ``results/tables/`` run.
It reads the staged corrected aggregates in ``paper/published-results-clean/``,
falling back to the pre-correction record in ``paper/published-results/``.
"""

from __future__ import annotations

import csv
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PUBLISHED = ROOT / "paper" / "published-results"
CLEAN = ROOT / "paper" / "published-results-clean"
_DATA_DIR = CLEAN if CLEAN.exists() else PUBLISHED
if os.environ.get("EPISTEMIC_DRO_DATA"):
    _DATA_DIR = Path(os.environ["EPISTEMIC_DRO_DATA"])
PAPER = ROOT / "paper"
TOL = 1e-9


def _load(name: str) -> dict:
    return json.loads((_DATA_DIR / name).read_text(encoding="utf-8"))


def _close(a: float, b: float, tol: float = TOL) -> bool:
    return abs(float(a) - float(b)) <= tol


def main() -> int:
    checks: list[tuple[str, bool, str]] = []

    def check(name: str, condition: bool, detail: str = "") -> None:
        checks.append((name, bool(condition), detail))

    analysis = _load("dro_experiment_analysis.json")
    verdict = analysis["verdict"]
    check("v1 H1 FAIL", verdict["H1_tail_improvement"]["verdict"] == "FAIL")
    check("v1 H2 PASS", verdict["H2_sharpe_non_inferiority"]["verdict"] == "PASS")
    check("v1 H3 FAIL", verdict["H3_uncertainty_ablation"]["verdict"] == "FAIL")

    summary = _load("dro_experiment_summary.json")
    for strategy in ("M1_reduced", "B5_DRO_point", "B1_equal_weight"):
        for metric in ("net_sharpe", "max_drawdown", "cvar95"):
            check(
                f"v1 {strategy} {metric} matches analysis",
                _close(summary[strategy][metric], analysis["point_estimates"][strategy][metric]),
                f"{summary[strategy][metric]} vs {analysis['point_estimates'][strategy][metric]}",
            )

    v2_gate = _load("v2_uncertainty_audit.json")
    check("v2 holdout not allowed", v2_gate["holdout_allowed"] is False)
    check(
        "v2 gate below 80%",
        all(item["pass_rate"] < 0.80 for item in v2_gate["features"]),
        str([item["pass_rate"] for item in v2_gate["features"]]),
    )
    check(
        "v2 features do not survive",
        all(item["survives"] is False for item in v2_gate["features"]),
        str([item["survives"] for item in v2_gate["features"]]),
    )
    coverage = v2_gate["coverage"]
    check(
        "v2 coverage is a fraction",
        all(0.0 <= float(value) <= 1.0 for value in coverage.values()),
        str(coverage),
    )

    v3_gate = _load("v3_sigma_audit.json")
    check("v3 holdout not allowed", v3_gate["holdout_allowed"] is False)
    check(
        "v3 gate below 80%",
        v3_gate["sigma"]["pass_rate"] < 0.80,
        str(v3_gate["sigma"]["pass_rate"]),
    )
    check(
        "v3 sigma does not survive",
        v3_gate["sigma"]["survives"] is False,
        str(v3_gate["sigma"]["survives"]),
    )

    final = _load("final_report.json")
    check("final H1 FAIL", final["verdict"]["H1"] == "FAIL")
    check("final H2 PASS", final["verdict"]["H2"] == "PASS")
    check("final H3 FAIL", final["verdict"]["H3"] == "FAIL")

    with (PUBLISHED / "gate_power_summary.csv").open(encoding="utf-8") as handle:
        gate_rows = list(csv.DictReader(handle))
    gate_row = next(
        (
            row
            for row in gate_rows
            if row["n_assets"] == "72"
            and row["n_dates"] == "179"
            and row["signal"] == "linear"
            and row["beta"] == "0.5"
        ),
        None,
    )
    check("gate power row exists", gate_row is not None)
    if gate_row is not None:
        check("80% MI gate zero power at 20% R2", float(gate_row["mi_power"]) == 0.0)
        check("pooled gate full power at 20% R2", float(gate_row["pooled_power"]) == 1.0)

    gate_reeval = _load("gate_reevaluation.json")
    v1_passes = sum(1 for row in gate_reeval["v1_features"] if row["passes"])
    check("pooled v1 features pass", v1_passes >= 15, str(v1_passes))
    check("v2 pooled sigma passes", gate_reeval["v2_sigma"]["passes"] is True)
    check("v3 pooled sigma passes", gate_reeval["v3_sigma"]["passes"] is True)

    block_gate = _load("block_gate_study.json")
    check("iid pooled passes 20/21", block_gate["summary"]["iid_passes"] == 20)
    check("block-aware passes 3/21", block_gate["summary"]["block_passes"] == 3)
    v2_block = next(row for row in block_gate["results"] if row["signal"] == "v2:sigma")
    v3_block = next(row for row in block_gate["results"] if row["signal"] == "v3:sigma")
    check("v2 sigma does not survive block null", v2_block["passes_all_blocks"] is False)
    check("v3 sigma does not survive block null", v3_block["passes_all_blocks"] is False)

    effect = _load("effect_size_audit.json")
    check(
        "no survivor clears 0.02 with CI",
        effect["summary"]["any_survivor_clears_002_and_ci"] is False,
    )
    check(
        "trailing volatility dominates v2 sigma",
        effect["summary"]["v2_trailing_vol_mean_ic"] > effect["summary"]["v2_sigma_mean_ic"],
    )
    check(
        "trailing volatility dominates v3 sigma",
        effect["summary"]["v3_trailing_vol_mean_ic"] > effect["summary"]["v3_sigma_mean_ic"],
    )

    decision = _load("decision_reliability_audit.json")
    box = decision["summary"]["box"]
    ellipsoid = decision["summary"]["ellipsoid"]
    check("decision audit covers both geometries", bool(box) and bool(ellipsoid))
    check(
        "v1 box radius is active",
        box["1"]["activation"]["mean"] > 0.20,
        str(box["1"]["activation"]["mean"]),
    )
    check(
        "v1 box radius changes the book",
        box["1"]["divergence_from_zero"]["mean"] > 0.02,
        str(box["1"]["divergence_from_zero"]["mean"]),
    )
    paired_ic = decision["paired_ic"]["box"]["5"]
    check(
        "penalty does not improve the ranking beyond noise",
        paired_ic["low"] <= 0.0 <= paired_ic["high"],
        str(paired_ic),
    )
    check(
        "uncertainty is not systematically aligned with the signal",
        abs(box["0"]["alignment"]["mean"]) < 0.10,
        str(box["0"]["alignment"]["mean"]),
    )
    check(
        "box does not reduce decision dispersion",
        box["1"]["stability_divergence"]["mean"] >= 0.95 * box["0"]["stability_divergence"]["mean"],
        f"{box['1']['stability_divergence']['mean']} vs {box['0']['stability_divergence']['mean']}",
    )
    check(
        "ellipsoid reduces decision dispersion",
        ellipsoid["20"]["stability_divergence"]["mean"]
        < ellipsoid["0"]["stability_divergence"]["mean"],
        "20: "
        f"{ellipsoid['20']['stability_divergence']['mean']} vs "
        f"0: {ellipsoid['0']['stability_divergence']['mean']}",
    )
    check(
        "decision audit reproduces the frozen box strategy",
        abs(box["1"]["net_sharpe"] - summary["M1_reduced"]["net_sharpe"]) < 0.05,
        f"{box['1']['net_sharpe']} vs {summary['M1_reduced']['net_sharpe']}",
    )

    stress = _load("inference_stress_v1clean.json")
    tilt = _load("volatility_tilt_check.json")
    check("volatility comparator covers the sample", tilt["months"] == 179, str(tilt["months"]))
    correlation = tilt["alignment_sigma_trailing_vol"]["mean"]
    check(
        "bootstrap scale is not a pure volatility proxy",
        0.3 < correlation < 0.7,
        str(correlation),
    )
    check(
        "trailing-vol tilt matches the portfolio profile",
        abs(tilt["summary"]["tilt"]["net_sharpe"] - tilt["summary"]["epistemic"]["net_sharpe"])
        < 0.05,
        str(tilt["summary"]["tilt"]["net_sharpe"]),
    )
    check(
        "trailing-vol tilt trades less",
        tilt["summary"]["tilt"]["annualized_turnover"]
        < tilt["summary"]["epistemic"]["annualized_turnover"],
        str(tilt["summary"]["tilt"]["annualized_turnover"]),
    )
    check(
        "verdicts are stable across bootstrap schemes",
        all(bool(value) for value in stress["stable_across_schemes"].values()),
        str(stress["stable_across_schemes"]),
    )
    check(
        "the 20% threshold is above the design's MDE",
        stress["minimum_detectable_effect"]["block_6"]["mde_relative_mdd_for_20pct_threshold"]
        > 0.20,
        str(stress["minimum_detectable_effect"]["block_6"]["mde_relative_mdd_for_20pct_threshold"]),
    )

    adequacy = _load("validation_adequacy.json")
    endpoints = adequacy["endpoints"]
    check("validation adequacy covers 179 months", adequacy["design"]["months"] == 179)
    check(
        "H1 rule is underpowered at its own threshold",
        endpoints["h1_relative_mdd"]["mde_for_threshold"] > 0.20
        and endpoints["h1_relative_mdd"]["power_at_threshold"] < 0.10,
        str(endpoints["h1_relative_mdd"]),
    )
    check(
        "rank-IC endpoint is better scaled but underpowered",
        endpoints["box_ic_1"]["mde_80"] < 0.03
        and endpoints["box_ic_1"]["power_at_observed"] < 0.80,
        str(endpoints["box_ic_1"]),
    )
    check(
        "top-k endpoint is underpowered",
        endpoints["box_topk_1"]["power_at_observed"] < 0.20,
        str(endpoints["box_topk_1"]),
    )
    check(
        "ellipsoid stability at kappa=20 is adequately powered",
        endpoints["ellipsoid_stability_20"]["adequately_powered"] is True
        and endpoints["ellipsoid_stability_20"]["power_at_observed"] > 0.95,
        str(endpoints["ellipsoid_stability_20"]),
    )
    check(
        "only the ellipsoid stability endpoint is adequately powered",
        adequacy["summary"]["adequately_powered"] == ["ellipsoid_stability_20"],
        str(adequacy["summary"]["adequately_powered"]),
    )

    for pattern in ("*holdout*", "*v2_holdout*", "*v3_holdout*"):
        for directory in (ROOT / "results" / "tables", PUBLISHED, _DATA_DIR):
            matches = list(directory.glob(pattern)) if directory.exists() else []
            check(f"no holdout result {directory.name}/{pattern}", not matches, str(matches))

    for asset in ("mini_paper.pdf", "linkedin_carousel.pdf", "one_pager.pdf", "linkedin_card.png"):
        path = PAPER / asset
        check(f"asset exists: {asset}", path.exists() and path.stat().st_size > 50_000, str(path))

    numbers = (PAPER / "generated" / "numbers.typ").read_text(encoding="utf-8")

    def _match(pattern: str) -> list[float]:
        match = re.search(pattern, numbers)
        if not match:
            raise ValueError(f"pattern not found: {pattern}")
        return [float(value) for value in match.groups()]

    v1_values = _match(
        r"m1: \(sharpe: ([-\d.]+), mdd: ([-\d.]+), cvar: ([-\d.]+), turnover: ([-\d.]+)\)"
    )
    v1_keys = ("net_sharpe", "max_drawdown", "cvar95", "annualized_turnover")
    for value, key in zip(v1_values, v1_keys, strict=True):
        check(f"paper v1 {key} matches summary", _close(value, summary["M1_reduced"][key]))

    v2_values = _match(r"v2 = \(m1_sharpe: ([-\d.]+), m1_mdd: ([-\d.]+), m1_cvar: ([-\d.]+)")
    v2_summary = _load("v2_summary_dev.json")
    for value, key in zip(v2_values, ("net_sharpe", "max_drawdown", "cvar95"), strict=True):
        check(f"paper v2 {key} matches summary", _close(value, v2_summary["M1_v2"][key]))

    v3_values = _match(r"v3 = \(m1_sharpe: ([-\d.]+), m1_mdd: ([-\d.]+), m1_cvar: ([-\d.]+)")
    v3_summary = _load("v3_summary_dev.json")
    for value, key in zip(v3_values, ("net_sharpe", "max_drawdown", "cvar95"), strict=True):
        check(f"paper v3 {key} matches summary", _close(value, v3_summary["M1_v3"][key]))

    v2_gate_values = _match(
        r"v2_gate = \(pass: ([-\d.]+), coverage_val: ([-\d.]+), coverage_test: ([-\d.]+)\)"
    )
    check(
        "paper v2 gate matches audit",
        _close(v2_gate_values[0], v2_gate["features"][0]["pass_rate"]),
    )
    check(
        "paper v2 validation coverage matches audit",
        _close(v2_gate_values[1], v2_gate["coverage"]["mean_validation_coverage"]),
    )
    check(
        "paper v2 test coverage matches audit",
        _close(v2_gate_values[2], v2_gate["coverage"]["mean_test_coverage"]),
    )

    v3_gate_values = _match(
        r"v3_gate = \(pass: ([-\d.]+), mean_sigma: ([-\d.]+), "
        r"mean_realized: ([-\d.]+), corr: ([-\d.]+), decile_spread: ([-\d.]+)\)"
    )
    check(
        "paper v3 gate matches audit",
        _close(v3_gate_values[0], v3_gate["sigma"]["pass_rate"]),
    )
    for value, key, label in (
        (v3_gate_values[1], "mean_sigma", "mean sigma"),
        (v3_gate_values[2], "mean_realized_abs", "mean realized absolute return"),
        (v3_gate_values[3], "correlation", "correlation"),
        (v3_gate_values[4], "decile_spread", "decile spread"),
    ):
        check(
            f"paper v3 {label} matches audit",
            _close(value, v3_gate["calibration"][key]),
        )

    dec_activation = re.search(r"  A1: ([-\d.]+)", numbers)
    check("paper dec block present", dec_activation is not None)
    if dec_activation is not None:
        check(
            "paper activation matches audit",
            _close(float(dec_activation.group(1)), box["1"]["activation"]["mean"]),
            dec_activation.group(1),
        )
    dec_stability = re.search(r"  ell_stab20: ([-\d.]+)", numbers)
    if dec_stability is not None:
        check(
            "paper ellipsoid stability matches audit",
            _close(
                float(dec_stability.group(1)),
                ellipsoid["20"]["stability_divergence"]["mean"],
            ),
            dec_stability.group(1),
        )

    val_block = re.search(r"#let val = \(", numbers)
    check("paper val block present", val_block is not None)
    if val_block is not None:
        for field, endpoint, key in (
            ("ic_mde", "box_ic_1", "mde_80"),
            ("ic_power", "box_ic_1", "power_at_observed"),
            ("ellstab20_power", "ellipsoid_stability_20", "power_at_observed"),
            ("h1_mde_thr", "h1_relative_mdd", "mde_for_threshold"),
        ):
            match = re.search(rf"  {field}: ([-\d.]+)", numbers)
            check(
                f"paper val {field} present",
                match is not None,
                field,
            )
            if match is not None:
                check(
                    f"paper val {field} matches adequacy",
                    _close(float(match.group(1)), float(endpoints[endpoint][key])),
                    f"{match.group(1)} vs {endpoints[endpoint][key]}",
                )

    failures = [item for item in checks if not item[1]]
    for name, ok, detail in checks:
        status = "PASS" if ok else "FAIL"
        print(f"{status:4s}  {name}" + (f"  [{detail}]" if detail and not ok else ""))
    print(f"\n{len(checks) - len(failures)}/{len(checks)} checks passed")
    if failures:
        print("VERIFICATION FAILED")
        return 1
    print("VERIFICATION PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
