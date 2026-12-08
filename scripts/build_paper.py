"""Build the mini research paper, figures, LinkedIn card, and A4 one-pager.
...
"""

# ruff: noqa: E501

from __future__ import annotations

import json
import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyBboxPatch, Rectangle

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "results" / "tables"
PUBLISHED = ROOT / "paper" / "published-results"
CLEAN = ROOT / "paper" / "published-results-clean"
DEFAULT_DATA = CLEAN if (CLEAN / "final_report.json").exists() else PUBLISHED
DATA = DEFAULT_DATA if (DEFAULT_DATA / "final_report.json").exists() else TABLES
_env_data = os.environ.get("EPISTEMIC_DRO_DATA")
if _env_data:
    DATA = Path(_env_data)
PAPER = ROOT / "paper"
FIGURES = PAPER / "figures"
GENERATED = PAPER / "generated"


def _load(name: str) -> dict:
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def _fmt(value: float, digits: int = 3) -> str:
    return f"{value:.{digits}f}"


def _get(mapping: dict, *keys, default: float = float("nan")) -> float:
    """Read a nested path from a loaded JSON dict, or return ``default``."""
    value = mapping
    for key in keys:
        if not isinstance(value, dict) or key not in value:
            return default
        value = value[key]
    if isinstance(value, bool):
        return 1.0 if value else 0.0
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _decision_block() -> list[str]:
    """Build the ``dec`` record for the decision-reliability numbers."""
    audit = _load("decision_reliability_audit.json")
    stress = _load("inference_stress_v1clean.json")
    summary = audit["summary"]
    paired = audit["paired_ic"]["box"]

    def cell(geometry: str, kappa: str, field: str, part: str = "mean") -> float:
        raw = summary.get(geometry, {}).get(kappa, {}).get(field)
        if isinstance(raw, dict):
            return float(raw.get(part, float("nan")))
        if raw is None:
            return float("nan")
        return float(raw)

    def paired_cell(kappa: str, field: str) -> float:
        return _get(paired, kappa, field)

    def stress_cell(label: str, field: str) -> float:
        return _get(stress, "results", label, "M1_reduced_vs_B5_DRO_point", field)

    def mde_cell(label: str) -> float:
        return _get(
            stress,
            "minimum_detectable_effect",
            label,
            "mde_relative_mdd_for_20pct_threshold",
        )

    dates_path = DATA / "decision_reliability_dates.csv"
    alignment_abs = float("nan")
    realized_vol: dict[str, float] = {}
    realized_mean: dict[str, float] = {}
    if dates_path.exists():
        dates = pd.read_csv(dates_path)
        mask = (dates["geometry"] == "box") & (dates["kappa"] == 0.0)
        alignment_abs = float(dates.loc[mask, "alignment"].abs().mean())
        for kappa in (0.0, 1.0, 5.0, 20.0):
            book = dates[(dates["geometry"] == "box") & (dates["kappa"] == kappa)]
            series = book.sort_values("date")["net_return"]
            realized_vol[f"{kappa:g}"] = float(series.std(ddof=1) * np.sqrt(12.0))
            realized_mean[f"{kappa:g}"] = float(series.mean() * 12.0)

    analysis = _load("decision_reliability_analysis.json")
    response = analysis["kappa_response"]
    split = analysis["alignment_split"]
    tilt = _load("volatility_tilt_check.json")

    def change(geometry: str, kappa: str, field: str) -> float:
        return _get(response, geometry, kappa, field)

    stable = stress.get("stable_across_schemes", {})
    fields: dict[str, float] = {
        "A1": cell("box", "1", "activation"),
        "A1_lo": cell("box", "1", "activation", "low"),
        "A1_hi": cell("box", "1", "activation", "high"),
        "A5": cell("box", "5", "activation"),
        "pen1": cell("box", "1", "penalty_strength"),
        "pen5": cell("box", "5", "penalty_strength"),
        "div1": cell("box", "1", "divergence_from_zero"),
        "div5": cell("box", "5", "divergence_from_zero"),
        "turn0": cell("box", "0", "annualized_turnover"),
        "turn1": cell("box", "1", "annualized_turnover"),
        "turn5": cell("box", "5", "annualized_turnover"),
        "align": cell("box", "0", "alignment"),
        "align_lo": cell("box", "0", "alignment", "low"),
        "align_hi": cell("box", "0", "alignment", "high"),
        "align_abs": alignment_abs,
        "ic0": cell("box", "0", "score_ic"),
        "ic1": cell("box", "1", "score_ic"),
        "ic2": cell("box", "2", "score_ic"),
        "ic5": cell("box", "5", "score_ic"),
        "ic10": cell("box", "10", "score_ic"),
        "tks0": cell("box", "0", "top_k_spread"),
        "tks1": cell("box", "1", "top_k_spread"),
        "stab0": cell("box", "0", "stability_divergence"),
        "stab1": cell("box", "1", "stability_divergence"),
        "stab5": cell("box", "5", "stability_divergence"),
        "ell_stab0": cell("ellipsoid", "0", "stability_divergence"),
        "ell_stab5": cell("ellipsoid", "5", "stability_divergence"),
        "ell_stab20": cell("ellipsoid", "20", "stability_divergence"),
        "ell_sharpe5": cell("ellipsoid", "5", "net_sharpe"),
        "mde_thr_iid": mde_cell("iid"),
        "mde_thr_b3": mde_cell("block_3"),
        "mde_thr_b6": mde_cell("block_6"),
        "mde_thr_b12": mde_cell("block_12"),
        "mde_thr_b24": mde_cell("block_24"),
        "stable_h1": 1.0 if stable.get("H1_pass") else 0.0,
        "stable_h2": 1.0 if stable.get("H2_pass") else 0.0,
        "stable_h3": 1.0 if stable.get("H3_pass") else 0.0,
        "vol0": realized_vol.get("0", float("nan")),
        "vol1": realized_vol.get("1", float("nan")),
        "vol5": realized_vol.get("5", float("nan")),
        "vol20": realized_vol.get("20", float("nan")),
        "ret0": realized_mean.get("0", float("nan")),
        "ret1": realized_mean.get("1", float("nan")),
        "ret5": realized_mean.get("5", float("nan")),
        "ret20": realized_mean.get("20", float("nan")),
        "corr_dic_align": _get(split, "correlation_delta_ic_alignment"),
        "split_neg": _get(split, "negative_alignment", "mean"),
        "split_pos": _get(split, "positive_alignment", "mean"),
        "split_diff": _get(split, "difference_negative_minus_positive"),
        "split_dates_neg": _get(split, "negative_alignment", "dates"),
        "split_dates_pos": _get(split, "positive_alignment", "dates"),
        "mdd0": cell("box", "0", "max_drawdown"),
        "cvar0": cell("box", "0", "cvar95"),
        "cvar1": cell("box", "1", "cvar95"),
        "mdd1": cell("box", "1", "max_drawdown"),
        "mdd5": cell("box", "5", "max_drawdown"),
        "mdd20": cell("box", "20", "max_drawdown"),
        "sharpe0": cell("box", "0", "net_sharpe"),
        "sharpe1": cell("box", "1", "net_sharpe"),
        "sharpe5": cell("box", "5", "net_sharpe"),
        "sharpe20": cell("box", "20", "net_sharpe"),
        "turn20": cell("box", "20", "annualized_turnover"),
        "ovl_ell0": cell("ellipsoid", "0", "stability_overlap"),
        "ovl_ell20": cell("ellipsoid", "20", "stability_overlap"),
        "ell_sharpe_diff20": change("ellipsoid", "20", "sharpe_diff"),
        "ell_sharpe_diff20_lo": change("ellipsoid", "20", "sharpe_low"),
        "ell_sharpe_diff20_hi": change("ellipsoid", "20", "sharpe_high"),
        "corr_sigma_vol": _get(tilt, "alignment_sigma_trailing_vol", "mean"),
        "corr_sigma_vol_lo": _get(tilt, "alignment_sigma_trailing_vol", "low"),
        "corr_sigma_vol_hi": _get(tilt, "alignment_sigma_trailing_vol", "high"),
        "tilt_sharpe": _get(tilt, "summary", "tilt", "net_sharpe"),
        "tilt_mdd": _get(tilt, "summary", "tilt", "max_drawdown"),
        "tilt_cvar": _get(tilt, "summary", "tilt", "cvar95"),
        "tilt_turn": _get(tilt, "summary", "tilt", "annualized_turnover"),
        "tilt_div": _get(tilt, "summary", "tilt", "divergence"),
        "tilt_ic": _get(tilt, "summary", "tilt", "score_ic", "mean"),
        "tilt_dic": _get(tilt, "ic_difference", "tilt_minus_base", "mean"),
        "tilt_dic_lo": _get(tilt, "ic_difference", "tilt_minus_base", "low"),
        "tilt_dic_hi": _get(tilt, "ic_difference", "tilt_minus_base", "high"),
        "epi_minus_tilt_ic": _get(tilt, "ic_difference", "epistemic_minus_tilt", "mean"),
        "epi_minus_tilt_ic_lo": _get(tilt, "ic_difference", "epistemic_minus_tilt", "low"),
        "epi_minus_tilt_ic_hi": _get(tilt, "ic_difference", "epistemic_minus_tilt", "high"),
        "epi_vs_tilt_sharpe": _get(tilt, "paired", "epistemic_vs_tilt", "sharpe_diff_point"),
        "epi_vs_tilt_sharpe_lo": _get(tilt, "paired", "epistemic_vs_tilt", "sharpe_diff_low"),
        "epi_vs_tilt_sharpe_hi": _get(tilt, "paired", "epistemic_vs_tilt", "sharpe_diff_high"),
        "epi_vs_tilt_mdd": _get(tilt, "paired", "epistemic_vs_tilt", "mdd_diff_point"),
        "epi_vs_tilt_mdd_lo": _get(tilt, "paired", "epistemic_vs_tilt", "mdd_diff_low"),
        "epi_vs_tilt_mdd_hi": _get(tilt, "paired", "epistemic_vs_tilt", "mdd_diff_high"),
    }
    for kappa, suffix in (("1", "1"), ("5", "5")):
        fields[f"dstab{suffix}"] = change("box", kappa, "stability_change")
        fields[f"dstab{suffix}_lo"] = change("box", kappa, "stability_low")
        fields[f"dstab{suffix}_hi"] = change("box", kappa, "stability_high")
    for kappa, suffix in (("1", "1"), ("5", "5"), ("20", "20")):
        fields[f"dmdd{suffix}"] = change("box", kappa, "mdd_diff")
        fields[f"dmdd{suffix}_lo"] = change("box", kappa, "mdd_low")
        fields[f"dmdd{suffix}_hi"] = change("box", kappa, "mdd_high")
    for kappa, suffix in (("5", "ell5"), ("20", "ell20")):
        fields[f"dstab_{suffix}"] = change("ellipsoid", kappa, "stability_change")
        fields[f"dstab_{suffix}_lo"] = change("ellipsoid", kappa, "stability_low")
        fields[f"dstab_{suffix}_hi"] = change("ellipsoid", kappa, "stability_high")
        fields[f"level_{suffix}"] = fields["stab0"] + fields[f"dstab_{suffix}"]
    for kappa in ("1", "2", "5", "10"):
        fields[f"dic{kappa}"] = paired_cell(kappa, "mean_delta_ic")
        fields[f"dic{kappa}_lo"] = paired_cell(kappa, "low")
        fields[f"dic{kappa}_hi"] = paired_cell(kappa, "high")
        fields[f"dic{kappa}_t"] = paired_cell(kappa, "t_stat")
    for label, suffix in (
        ("iid", "iid"),
        ("block_3", "b3"),
        ("block_6", "b6"),
        ("block_12", "b12"),
        ("block_24", "b24"),
    ):
        fields[f"relmdd_{suffix}"] = stress_cell(label, "relative_mdd_point")
        fields[f"relmdd_low_{suffix}"] = stress_cell(label, "relative_mdd_low")
        fields[f"relmdd_high_{suffix}"] = stress_cell(label, "relative_mdd_high")

    fields["mde_thr_block"] = fields["mde_thr_b6"]
    missing = [
        name for name, value in fields.items() if not isinstance(value, float) or value != value
    ]
    if missing:
        raise ValueError(f"decision numbers contain missing values: {missing}")
    body = ",\n".join(f"  {name}: {value:.12f}" for name, value in fields.items())
    return ["#let dec = (", body, ")"]


def _validation_block() -> list[str]:
    """Build the ``val`` record for the validation-adequacy numbers."""
    adequacy = _load("validation_adequacy.json")
    endpoints = adequacy["endpoints"]

    def row(name: str, field: str) -> float:
        return _get(endpoints, name, field)

    def ci(name: str, index: int) -> float:
        values = endpoints.get(name, {}).get("ci90", [])
        if len(values) != 2:
            return float("nan")
        return float(values[index])

    fields: dict[str, float] = {
        "months": _get(adequacy, "design", "months"),
        "alpha": _get(adequacy, "design", "alpha_one_sided"),
        "power": _get(adequacy, "design", "power"),
        "n_endpoints": float(len(endpoints)),
        "n_powered": float(len(adequacy["summary"]["adequately_powered"])),
        "h1_effect": row("h1_relative_mdd", "effect"),
        "h1_se": row("h1_relative_mdd", "standard_error"),
        "h1_lo": ci("h1_relative_mdd", 0),
        "h1_hi": ci("h1_relative_mdd", 1),
        "h1_mde": row("h1_relative_mdd", "mde_80"),
        "h1_mde_thr": row("h1_relative_mdd", "mde_for_threshold"),
        "h1_power": row("h1_relative_mdd", "power_at_observed"),
        "h1_power_thr": row("h1_relative_mdd", "power_at_threshold"),
        "ic_effect": row("box_ic_1", "effect"),
        "ic_se": row("box_ic_1", "standard_error"),
        "ic_lo": ci("box_ic_1", 0),
        "ic_hi": ci("box_ic_1", 1),
        "ic_mde": row("box_ic_1", "mde_80"),
        "ic_power": row("box_ic_1", "power_at_observed"),
        "ic_n80": row("box_ic_1", "required_n_80"),
        "topk_effect": row("box_topk_1", "effect"),
        "topk_lo": ci("box_topk_1", 0),
        "topk_hi": ci("box_topk_1", 1),
        "topk_mde": row("box_topk_1", "mde_80"),
        "topk_power": row("box_topk_1", "power_at_observed"),
        "topk_n80": row("box_topk_1", "required_n_80"),
        "boxstab1_effect": row("box_stability_1", "effect"),
        "boxstab1_lo": ci("box_stability_1", 0),
        "boxstab1_hi": ci("box_stability_1", 1),
        "boxstab1_mde": row("box_stability_1", "mde_80"),
        "boxstab1_power": row("box_stability_1", "power_at_observed"),
        "boxstab1_n80": row("box_stability_1", "required_n_80"),
        "boxstab5_effect": row("box_stability_5", "effect"),
        "boxstab5_lo": ci("box_stability_5", 0),
        "boxstab5_hi": ci("box_stability_5", 1),
        "boxstab5_mde": row("box_stability_5", "mde_80"),
        "boxstab5_power": row("box_stability_5", "power_at_observed"),
        "boxstab5_n80": row("box_stability_5", "required_n_80"),
        "ellstab5_effect": row("ellipsoid_stability_5", "effect"),
        "ellstab5_lo": ci("ellipsoid_stability_5", 0),
        "ellstab5_hi": ci("ellipsoid_stability_5", 1),
        "ellstab5_mde": row("ellipsoid_stability_5", "mde_80"),
        "ellstab5_power": row("ellipsoid_stability_5", "power_at_observed"),
        "ellstab5_n80": row("ellipsoid_stability_5", "required_n_80"),
        "ellstab20_effect": row("ellipsoid_stability_20", "effect"),
        "ellstab20_lo": ci("ellipsoid_stability_20", 0),
        "ellstab20_hi": ci("ellipsoid_stability_20", 1),
        "ellstab20_mde": row("ellipsoid_stability_20", "mde_80"),
        "ellstab20_power": row("ellipsoid_stability_20", "power_at_observed"),
        "ellstab20_n80": row("ellipsoid_stability_20", "required_n_80"),
    }
    missing = [
        name for name, value in fields.items() if not isinstance(value, float) or value != value
    ]
    if missing:
        raise ValueError(f"validation numbers contain missing values: {missing}")
    body = ",\n".join(f"  {name}: {value:.12f}" for name, value in fields.items())
    return ["#let val = (", body, ")"]


def build_numbers() -> None:
    v1 = _load("dro_experiment_summary.json")
    v1_analysis = _load("dro_experiment_analysis.json")
    b0 = _load("ridge_b0_summary.json")
    v2 = _load("v2_summary_dev.json")
    v2_gate = _load("v2_uncertainty_audit.json")
    v3 = _load("v3_summary_dev.json")
    v3_gate = _load("v3_sigma_audit.json")
    final = _load("final_report.json")
    gate_summary = pd.read_csv(DATA / "gate_power_summary.csv")
    gate_reeval = _load("gate_reevaluation.json")
    block_gate = _load("block_gate_study.json")
    v2_block = next(row for row in block_gate["results"] if row["signal"] == "v2:sigma")
    v3_block = next(row for row in block_gate["results"] if row["signal"] == "v3:sigma")
    v2_block_max = max(v2_block["block_pvalues"].values())
    v3_block_max = max(v3_block["block_pvalues"].values())
    effect = _load("effect_size_audit.json")

    def signal_row(name: str) -> dict:
        return next(row for row in effect["results"] if row["signal"] == name)

    e_mom = signal_row("v1:mom_6m")
    e_vol = signal_row("v1:vol_12m")
    e_down = signal_row("v1:downside_vol_12m")
    e_v2 = signal_row("v2:sigma")
    e_v3 = signal_row("v3:sigma")
    e_trail = signal_row("v2:trailing_vol")

    def gate_row(assets: int, beta: float) -> dict:
        match = gate_summary[
            (gate_summary["n_assets"] == assets)
            & (gate_summary["n_dates"] == 179)
            & (gate_summary["beta"] == beta)
            & (gate_summary["signal"] == "linear")
        ]
        return match.iloc[0].to_dict()

    g00 = gate_row(72, 0.0)
    g02 = gate_row(72, 0.2)
    g05 = gate_row(72, 0.5)
    v1_passes = sum(1 for row in gate_reeval["v1_features"] if row["passes"])
    v1_total = len(gate_reeval["v1_features"])
    p_min = min(row["pvalue"] for row in gate_reeval["v1_features"])

    def strategy(summary: dict, name: str) -> dict:
        row = summary[name]
        return {
            "sharpe": row["net_sharpe"],
            "mdd": row["max_drawdown"],
            "cvar": row["cvar95"],
            "turnover": row["annualized_turnover"],
            "cost_drag": row["annualized_cost_drag"],
        }

    lines = [
        "// Generated by scripts/build_paper.py. Do not edit by hand.",
        "#let v1 = (",
        f"  m1: (sharpe: {strategy(v1, 'M1_reduced')['sharpe']:.12f}, mdd: {strategy(v1, 'M1_reduced')['mdd']:.12f}, cvar: {strategy(v1, 'M1_reduced')['cvar']:.12f}, turnover: {strategy(v1, 'M1_reduced')['turnover']:.12f}),",
        f"  b5: (sharpe: {strategy(v1, 'B5_DRO_point')['sharpe']:.12f}, mdd: {strategy(v1, 'B5_DRO_point')['mdd']:.12f}, cvar: {strategy(v1, 'B5_DRO_point')['cvar']:.12f}, turnover: {strategy(v1, 'B5_DRO_point')['turnover']:.12f}),",
        f"  b1: (sharpe: {strategy(v1, 'B1_equal_weight')['sharpe']:.12f}, mdd: {strategy(v1, 'B1_equal_weight')['mdd']:.12f}, cvar: {strategy(v1, 'B1_equal_weight')['cvar']:.12f}, turnover: {strategy(v1, 'B1_equal_weight')['turnover']:.12f}),",
        ")",
        "#let v1_boot = (",
        f"  sharpe_diff: {v1_analysis['comparisons']['B5_DRO_point']['sharpe_diff_mean']:.12f},",
        f"  sharpe_ci: ({v1_analysis['comparisons']['B5_DRO_point']['sharpe_diff_ci90'][0]:.12f}, {v1_analysis['comparisons']['B5_DRO_point']['sharpe_diff_ci90'][1]:.12f}),",
        f"  mdd_diff: {v1_analysis['comparisons']['B5_DRO_point']['mdd_diff_mean']:.12f},",
        f"  mdd_ci: ({v1_analysis['comparisons']['B5_DRO_point']['mdd_diff_ci90'][0]:.12f}, {v1_analysis['comparisons']['B5_DRO_point']['mdd_diff_ci90'][1]:.12f}),",
        f"  cvar_diff: {v1_analysis['comparisons']['B5_DRO_point']['cvar_diff_mean']:.12f},",
        f"  cvar_ci: ({v1_analysis['comparisons']['B5_DRO_point']['cvar_diff_ci90'][0]:.12f}, {v1_analysis['comparisons']['B5_DRO_point']['cvar_diff_ci90'][1]:.12f}),",
        f"  rel_mdd_low: {v1_analysis['verdict']['H1_tail_improvement']['relative_mdd_ci90'][0]:.12f},",
        f"  rel_mdd_ci: ({v1_analysis['verdict']['H1_tail_improvement']['relative_mdd_ci90'][0]:.12f}, {v1_analysis['verdict']['H1_tail_improvement']['relative_mdd_ci90'][1]:.12f}),",
        f"  rel_mdd_point: {(v1['M1_reduced']['max_drawdown'] - v1['B5_DRO_point']['max_drawdown']) / abs(v1['B5_DRO_point']['max_drawdown']):.12f},",
        ")",
        f"#let b0 = (r2: {b0['pooled_oos_r2']:.12f}, ic: {b0['mean_rank_ic']:.12f}, t: {b0['ic_t_stat']:.12f}, folds: {b0['folds']}, months: {b0['oos_months']}, rows: {b0['oos_rows']})",
        f"#let v2 = (m1_sharpe: {v2['M1_v2']['net_sharpe']:.12f}, m1_mdd: {v2['M1_v2']['max_drawdown']:.12f}, m1_cvar: {v2['M1_v2']['cvar95']:.12f}, b5_sharpe: {v2['B5_uncond_sigma']['net_sharpe']:.12f}, b5_mdd: {v2['B5_uncond_sigma']['max_drawdown']:.12f}, b5_cvar: {v2['B5_uncond_sigma']['cvar95']:.12f})",
        f"#let v2_gate = (pass: {v2_gate['features'][0]['pass_rate']:.12f}, coverage_val: {v2_gate['coverage']['mean_validation_coverage']:.12f}, coverage_test: {v2_gate['coverage']['mean_test_coverage']:.12f})",
        f"#let v3 = (m1_sharpe: {v3['M1_v3']['net_sharpe']:.12f}, m1_mdd: {v3['M1_v3']['max_drawdown']:.12f}, m1_cvar: {v3['M1_v3']['cvar95']:.12f}, b5_sharpe: {v3['B5_uncond_sigma']['net_sharpe']:.12f}, b5_mdd: {v3['B5_uncond_sigma']['max_drawdown']:.12f}, b5_cvar: {v3['B5_uncond_sigma']['cvar95']:.12f})",
        f"#let v3_gate = (pass: {v3_gate['sigma']['pass_rate']:.12f}, mean_sigma: {v3_gate['calibration']['mean_sigma']:.12f}, mean_realized: {v3_gate['calibration']['mean_realized_abs']:.12f}, corr: {v3_gate['calibration']['correlation']:.12f}, decile_spread: {v3_gate['calibration']['decile_spread']:.12f})",
        f"#let dsr = (m1: {final['deflated_sharpe']['M1_reduced']['deflated_sharpe_probability']:.12f}, b5: {final['deflated_sharpe']['B5_DRO_point']['deflated_sharpe_probability']:.12f}, b1: {final['deflated_sharpe']['B1_equal_weight']['deflated_sharpe_probability']:.12f})",
        f"#let gate = (mi_pass_00_72: {g00['mi_pass_rate']:.12f}, mi_pass_02_72: {g02['mi_pass_rate']:.12f}, mi_pass_05_72: {g05['mi_pass_rate']:.12f}, mi_power_00_72: {g00['mi_power']:.12f}, mi_power_02_72: {g02['mi_power']:.12f}, mi_power_05_72: {g05['mi_power']:.12f}, pooled_power_00_72: {g00['pooled_power']:.12f}, pooled_power_02_72: {g02['pooled_power']:.12f}, pooled_power_05_72: {g05['pooled_power']:.12f}, decile_pass_00_72: {g00['decile_pass_rate']:.12f}, decile_pass_02_72: {g02['decile_pass_rate']:.12f}, decile_pass_05_72: {g05['decile_pass_rate']:.12f}, decile_power_00_72: {g00['decile_power']:.12f}, decile_power_02_72: {g02['decile_power']:.12f}, decile_power_05_72: {g05['decile_power']:.12f}, v1_passes: {v1_passes}, v1_total: {v1_total}, v2_pooled_p: {gate_reeval['v2_sigma']['pvalue']:.12f}, v3_pooled_p: {gate_reeval['v3_sigma']['pvalue']:.12f}, p_min: {p_min:.12f}, block_passes: {block_gate['summary']['block_passes']}, block_total: {block_gate['summary']['total']}, iid_passes: {block_gate['summary']['iid_passes']}, v2_block_max: {v2_block_max:.12f}, v3_block_max: {v3_block_max:.12f})",
        f"#let effect = (mom_ic: {e_mom['mean_ic']:.12f}, mom_ci: ({e_mom['block_ci90'][0]:.12f}, {e_mom['block_ci90'][1]:.12f}), vol_ic: {e_vol['mean_ic']:.12f}, vol_ci: ({e_vol['block_ci90'][0]:.12f}, {e_vol['block_ci90'][1]:.12f}), down_ic: {e_down['mean_ic']:.12f}, down_ci: ({e_down['block_ci90'][0]:.12f}, {e_down['block_ci90'][1]:.12f}), v2_ic: {e_v2['mean_ic']:.12f}, v2_ci: ({e_v2['block_ci90'][0]:.12f}, {e_v2['block_ci90'][1]:.12f}), v3_ic: {e_v3['mean_ic']:.12f}, v3_ci: ({e_v3['block_ci90'][0]:.12f}, {e_v3['block_ci90'][1]:.12f}), trail_ic: {e_trail['mean_ic']:.12f}, trail_ci: ({e_trail['block_ci90'][0]:.12f}, {e_trail['block_ci90'][1]:.12f}))",
    ]
    lines.extend(_decision_block())
    lines.extend(_validation_block())
    GENERATED.mkdir(parents=True, exist_ok=True)
    (GENERATED / "numbers.typ").write_text("\n".join(lines) + "\n", encoding="utf-8")


def _style() -> None:
    plt.rcParams.update(
        {
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "axes.edgecolor": "#b8b8b8",
            "axes.labelcolor": "#202020",
            "text.color": "#202020",
            "xtick.color": "#4a4a4a",
            "ytick.color": "#4a4a4a",
            "font.family": "serif",
            "font.serif": [
                "Times New Roman",
                "Nimbus Roman",
                "Liberation Serif",
                "DejaVu Serif",
            ],
            "mathtext.fontset": "stix",
            "axes.spines.top": False,
            "axes.spines.right": False,
        }
    )


def _decision_figure() -> None:
    """Two-panel decision-reliability figure from the staged per-date panel."""
    path = DATA / "decision_reliability_dates.csv"
    analysis_path = DATA / "decision_reliability_analysis.json"
    if not path.exists() or not analysis_path.exists():
        return
    frame = pd.read_csv(path)
    analysis = json.loads(analysis_path.read_text(encoding="utf-8"))
    colors = {"box": "#1f5c99", "ellipsoid": "#c46a1b"}
    labels = {"box": "box (ranking penalty)", "ellipsoid": "ellipsoid (concentration penalty)"}
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 3.6), dpi=200)

    for geometry in ("box", "ellipsoid"):
        subset = frame[frame["geometry"] == geometry]
        grouped = (
            subset.groupby("kappa")
            .agg(penalty=("penalty_strength", "mean"), divergence=("divergence_from_zero", "mean"))
            .reset_index()
            .sort_values("penalty")
        )
        axes[0].plot(
            grouped["penalty"],
            grouped["divergence"],
            marker="o",
            markersize=3.4,
            linewidth=1.6,
            color=colors[geometry],
            label=labels[geometry],
        )

        rows = []
        for kappa, row in analysis["kappa_response"][geometry].items():
            if not np.isfinite(row.get("stability_change", float("nan"))):
                continue
            penalty = grouped.loc[grouped["kappa"] == float(kappa), "penalty"]
            if penalty.empty:
                continue
            rows.append(
                (
                    float(penalty.iloc[0]),
                    row["stability_change"],
                    row["stability_change"] - row["stability_low"],
                    row["stability_high"] - row["stability_change"],
                )
            )
        if rows:
            array = np.asarray(rows, dtype=float)
            axes[1].errorbar(
                array[:, 0],
                array[:, 1],
                yerr=np.vstack([array[:, 2], array[:, 3]]),
                marker="o",
                markersize=3.4,
                linewidth=1.6,
                capsize=2.4,
                color=colors[geometry],
                label=labels[geometry],
            )

    axes[0].set_xlabel("Penalty strength (signal SDs)")
    axes[0].set_ylabel("Decision divergence from $\\kappa=0$")
    axes[0].set_title("The ellipsoid moves more book per unit penalty", fontsize=10, loc="left")
    axes[0].legend(frameon=False, fontsize=7.5, loc="upper left")

    axes[1].axhline(0.0, color="#888888", linewidth=0.9, linestyle=":")
    axes[1].set_xlabel("Penalty strength (signal SDs)")
    axes[1].set_ylabel("Change in decision dispersion")
    axes[1].set_title("Only the ellipsoid stabilises", fontsize=10, loc="left")
    axes[1].legend(frameon=False, fontsize=7.5, loc="lower left")

    for axis in axes:
        axis.grid(axis="y", color="#e6e6e6", linewidth=0.8)
        axis.tick_params(labelsize=8)
    fig.tight_layout()
    fig.savefig(FIGURES / "reliability_frontier.png", bbox_inches="tight")
    plt.close(fig)


def build_figures() -> None:
    _style()
    FIGURES.mkdir(parents=True, exist_ok=True)

    returns = pd.read_csv(DATA / "dro_experiment_returns.csv")
    rf = pd.read_parquet(ROOT / "data" / "raw" / "risk_free.parquet")
    rf = rf.set_index("date")["rf"].sort_index()
    pivot = returns.pivot(index="date", columns="strategy", values="net_return").sort_index()
    pivot.index = pd.to_datetime(pivot.index)
    rf = rf.reindex(pivot.index)
    excess = (1.0 + pivot).div(1.0 + rf, axis=0) - 1.0
    cumulative = (1.0 + excess).cumprod()

    fig, ax = plt.subplots(figsize=(8.4, 4.2), dpi=200)
    colors = {"M1_reduced": "#1f5c99", "B5_DRO_point": "#c46a1b", "B1_equal_weight": "#6b6b6b"}
    labels = {
        "M1_reduced": "M1 reduced (uncertainty)",
        "B5_DRO_point": "B5 point DRO",
        "B1_equal_weight": "1/N",
    }
    for name in ("M1_reduced", "B5_DRO_point", "B1_equal_weight"):
        ax.plot(
            cumulative.index,
            cumulative[name],
            label=labels[name],
            color=colors[name],
            linewidth=1.8,
        )
    ax.set_title(
        "Cumulative net excess return — metric path, not an investable return",
        fontsize=10.5,
        loc="left",
    )
    ax.set_ylabel("Growth of 1")
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    ax.grid(axis="y", color="#e6e6e6", linewidth=0.8)
    ax.tick_params(labelsize=8)
    fig.tight_layout()
    fig.savefig(FIGURES / "v1_cumulative.png", bbox_inches="tight")
    plt.close(fig)

    v2_gate = _load("v2_uncertainty_audit.json")
    v3_gate = _load("v3_sigma_audit.json")
    pass_rates = [v2_gate["features"][0]["pass_rate"], v3_gate["sigma"]["pass_rate"]]
    fig, ax = plt.subplots(figsize=(6.6, 3.4), dpi=200)
    bars = ax.bar(
        ["v2\nconformal quantiles", "v3\nconditional tail risk"],
        pass_rates,
        color=["#9a9a9a", "#9a9a9a"],
        width=0.5,
    )
    ax.axhline(0.80, color="#9c3527", linewidth=1.4, linestyle="--")
    ax.text(1.55, 0.815, "frozen gate: 80%", color="#9c3527", fontsize=8, ha="right")
    for bar, value in zip(bars, pass_rates, strict=False):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            value + 0.02,
            f"{value:.1%}",
            ha="center",
            fontsize=10,
            fontweight="bold",
        )
    ax.set_ylim(0, 1.0)
    ax.set_ylabel("Date-level pass rate")
    ax.set_title("Pre-holdout information gates", fontsize=10.5, loc="left")
    ax.grid(axis="y", color="#e6e6e6", linewidth=0.8)
    ax.tick_params(labelsize=8)
    fig.tight_layout()
    fig.savefig(FIGURES / "gate_pass_rates.png", bbox_inches="tight")
    plt.close(fig)

    sigma = pd.read_parquet(DATA / "v3_sigma_dev.parquet").dropna(subset=["sigma", "realized_abs"])
    sigma["decile"] = pd.qcut(sigma["sigma"], 10, labels=False, duplicates="drop")
    decile = sigma.groupby("decile")["realized_abs"].mean()
    fig, ax = plt.subplots(figsize=(6.6, 3.4), dpi=200)
    ax.bar(decile.index + 1, decile.values, color="#1f5c99", width=0.72)
    ax.set_xlabel("Predicted tail-risk decile")
    ax.set_ylabel("Mean realized |excess return|")
    ax.set_title(
        "Calibration is good — per-date information is not stable", fontsize=10.5, loc="left"
    )
    ax.grid(axis="y", color="#e6e6e6", linewidth=0.8)
    ax.tick_params(labelsize=8)
    fig.tight_layout()
    fig.savefig(FIGURES / "v3_calibration.png", bbox_inches="tight")
    plt.close(fig)

    gate = pd.read_csv(DATA / "gate_power_summary.csv")
    gate = gate[
        (gate["n_assets"] == 72) & (gate["n_dates"] == 179) & (gate["signal"] == "linear")
    ].sort_values("beta")
    fig, axes = plt.subplots(
        1, 2, figsize=(9.0, 3.6), dpi=200, gridspec_kw={"width_ratios": [1.1, 1.0]}
    )
    axes[0].plot(
        gate["beta"], gate["mi_pass_rate"], marker="o", color="#1f5c99", label="80% MI gate"
    )
    axes[0].plot(
        gate["beta"], gate["decile_pass_rate"], marker="s", color="#c46a1b", label="decile gate"
    )
    axes[0].axhline(0.80, color="#9c3527", linestyle="--", linewidth=1.2)
    axes[0].text(0.02, 0.82, "80% threshold", color="#9c3527", fontsize=7.5)
    axes[0].set_xlabel("Signal strength β")
    axes[0].set_ylabel("Date-level pass rate")
    axes[0].set_ylim(0, 1.0)
    axes[0].set_title("Per-date pass rate (72 assets)", fontsize=9.5, loc="left")
    axes[0].legend(frameon=False, fontsize=7.5, loc="upper left")
    axes[0].grid(axis="y", color="#e6e6e6", linewidth=0.8)

    betas = [0.2, 0.5]
    labels = ["β=0.2\n(R²≈3.8%)", "β=0.5\n(R²≈20%)"]
    x = np.arange(len(betas))
    width = 0.24
    mi = [gate[gate["beta"] == b]["mi_power"].iloc[0] for b in betas]
    pooled = [gate[gate["beta"] == b]["pooled_power"].iloc[0] for b in betas]
    decile = [gate[gate["beta"] == b]["decile_power"].iloc[0] for b in betas]
    axes[1].bar(x - width, mi, width, label="80% MI", color="#9a9a9a")
    axes[1].bar(x, pooled, width, label="pooled MI", color="#1f5c99")
    axes[1].bar(x + width, decile, width, label="decile", color="#c46a1b")
    axes[1].set_xticks(x, labels, fontsize=8)
    axes[1].set_ylim(0, 1.05)
    axes[1].set_ylabel("Gate power")
    axes[1].set_title("Gate power (72 assets)", fontsize=9.5, loc="left")
    axes[1].legend(frameon=False, fontsize=7.5, loc="upper right")
    axes[1].grid(axis="y", color="#e6e6e6", linewidth=0.8)
    fig.tight_layout()
    fig.savefig(FIGURES / "gate_power.png", bbox_inches="tight")
    plt.close(fig)

    _decision_figure()


def build_linkedin_card() -> None:
    """Render the Times card from Typst, then rasterize it.

    The old matplotlib card used a sans font, so it drifted from the paper's
    typography. The Typst source is now the single source of truth for the card.
    """
    import pymupdf
    import typst

    typst.compile(
        str(PAPER / "linkedin_card_cm.typ"),
        output=str(PAPER / "linkedin_card_cm.pdf"),
    )
    doc = pymupdf.open(PAPER / "linkedin_card_cm.pdf")
    doc[0].get_pixmap(dpi=200).save(PAPER / "linkedin_card.png")
    doc.close()


# Legacy matplotlib card, kept for reference. The current card is built above
# from linkedin_card_cm.typ so it uses the same Times type as the paper.
def build_linkedin_card_legacy() -> None:
    _style()
    fig, ax = plt.subplots(figsize=(8.0, 10.0), dpi=180)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    fig.patch.set_facecolor("#f7f5f0")
    ax.add_patch(Rectangle((0, 0), 1, 1, facecolor="#f7f5f0", edgecolor="none"))

    ax.text(
        0.07,
        0.94,
        "MODEL RISK & DECISION VALIDATION  ·  72 US ETFs  ·  2010–2024  ·  WORKING PAPER",
        fontsize=9,
        color="#6b6b6b",
        family="serif",
    )
    ax.text(
        0.07,
        0.865,
        "A model-risk validation case study.",
        fontsize=26,
        fontweight="bold",
        color="#1a1a1a",
    )
    ax.text(
        0.07,
        0.815,
        "The decision changed. The ranking did not.",
        fontsize=24,
        fontweight="bold",
        color="#1f5c99",
    )
    ax.text(
        0.07,
        0.765,
        "Validation adequacy, challenger benchmarking, and a residual rating.",
        fontsize=12,
        color="#4a4a4a",
    )

    boxes = [
        (
            "v1  Epistemic uncertainty",
            "H1 / H3 fail  ·  H2 non-inferiority pass",
            "Ridge mean + bootstrap σ\nno stable mean or uncertainty signal",
            "#9c3527",
        ),
        (
            "v2  Conformal quantiles",
            "Stopped before holdout",
            "coverage 0.899 / 0.859\ninformation gate 65.4% < 80%",
            "#b07a1e",
        ),
        (
            "v3  Conditional tail risk",
            "Stopped before holdout",
            "calibration 4.29% vs 4.30%\ninformation gate 43.0% < 80%",
            "#b07a1e",
        ),
    ]
    y = 0.70
    for title, verdict, detail, color in boxes:
        ax.add_patch(
            FancyBboxPatch(
                (0.07, y - 0.105),
                0.86,
                0.115,
                boxstyle="round,pad=0.012,rounding_size=0.012",
                facecolor="white",
                edgecolor="#dddddd",
                linewidth=0.8,
            )
        )
        ax.text(0.10, y - 0.025, title, fontsize=12.5, fontweight="bold", color="#1a1a1a")
        ax.text(0.10, y - 0.055, verdict, fontsize=10.5, color=color, fontweight="bold")
        ax.text(0.10, y - 0.090, detail, fontsize=8.8, color="#555555", linespacing=1.35)
        y -= 0.14

    ax.add_patch(
        FancyBboxPatch(
            (0.07, 0.13),
            0.86,
            0.12,
            boxstyle="round,pad=0.012,rounding_size=0.012",
            facecolor="#1f5c99",
            edgecolor="none",
        )
    )
    ax.text(
        0.10,
        0.205,
        "Decision relevance ≠ decision quality.  Validation > narratives.",
        fontsize=13,
        fontweight="bold",
        color="white",
    )
    ax.text(
        0.10,
        0.170,
        "One active mechanism. One underpowered test. One high residual-risk rating.",
        fontsize=9.3,
        color="#dce8f3",
    )
    ax.text(0.10, 0.143, "The apparatus is the result.", fontsize=9.3, color="#dce8f3")

    ax.text(
        0.07, 0.075, "Paper + code: github.com/kira-ml/epistemic-dro", fontsize=8.5, color="#6b6b6b"
    )
    ax.text(
        0.93,
        0.075,
        "Paper CC BY 4.0",
        fontsize=8.5,
        color="#6b6b6b",
        family="serif",
        ha="right",
    )
    ax.text(
        0.07,
        0.045,
        "Not investment advice. No alpha claim. No live deployment. Current-listed; not survivorship-free.",
        fontsize=7.8,
        color="#8a8a8a",
    )
    fig.savefig(PAPER / "linkedin_card.png", bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)


def compile_paper() -> None:
    import typst

    typst.compile(str(PAPER / "paper.typ"), output=str(PAPER / "mini_paper.pdf"))
    typst.compile(str(PAPER / "carousel.typ"), output=str(PAPER / "linkedin_carousel.pdf"))


def make_one_pager_pdf() -> None:
    import typst

    typst.compile(
        str(PAPER / "one_pager.typ"),
        output=str(PAPER / "one_pager.pdf"),
        root=str(PAPER),
    )


if __name__ == "__main__":
    build_numbers()
    build_figures()
    build_linkedin_card()
    compile_paper()
    make_one_pager_pdf()
    print(
        "wrote paper/mini_paper.pdf, paper/linkedin_carousel.pdf, "
        "paper/one_pager.pdf, paper/linkedin_card.png, paper/figures/"
    )
