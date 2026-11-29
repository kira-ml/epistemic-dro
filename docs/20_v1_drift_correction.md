# v1 Drift Correction — 2026-11-28

**Status:** corrected v1 run complete; paper/report still cite the undrifted run  
**Finding:** E-03 in `REDTEAM_REVIEW_2026-11-27.md` / `CREDIBILITY_RISK_REGISTER_2026-11-28.md`  
**New run:** `results/tables/*_driftfix.*`  
**Convention:** previous target weights are drifted through the month that just ended before the next turnover/cost comparison.

---

## What changed

`src/epistemic_dro/metrics.py` now has `drift_weights`, with the same invariant
as the robustfolio harness:

\[
w_i(t^-)=\frac{w_i(t-1)(1+r_i(t-1))}{\sum_j w_j(t-1)(1+r_j(t-1))}.
\]

`run_dro_experiment.py`, `run_v2_experiment.py`, and `run_v3_experiment.py` now
drift `previous[name]` before passing it to the optimizer and the turnover
calculation. Tests were added in `tests/test_metrics.py`.

## Corrected v1 results

| Strategy | Net Sharpe (undrifted) | Net Sharpe (drift-corrected) | Ann. turnover (undrifted) | Ann. turnover (corrected) |
|---|---:|---:|---:|---:|
| `M1_reduced` | 0.815972 | **0.826157** | 1.9024 | **2.4726** |
| `B5_DRO_point` | 0.797841 | **0.823230** | 1.8235 | **2.3247** |
| `B3_CVaR` | 0.797841 | **0.823230** | 1.8235 | **2.3247** |
| `B1_equal_weight` | 0.673238 | **0.671699** | 0.1121 | **0.3607** |

The B1 turnover correction is **3.2×**, confirming the audit. The DRO
strategies’ turnover rises by about 30%, not the 4–5% seen in the v2 weights;
the v1 portfolios are more concentrated, so the drift is larger.

## Corrected hypothesis tests

| Test | Result | Verdict |
|---|---|---|
| H1 MDD | relative +0.59%, 90% CI [−2.08%, +3.44%] | fail (20% bar) |
| H1 CVaR | +0.000253, 90% CI [+6.55e−05, +0.000478] | **excludes zero** |
| H2 Sharpe non-inferiority | +0.00293, 90% CI [−0.01259, +0.01836] | pass |
| H3 MDD | 90% CI [−0.00436, +0.00821] | fail (includes zero) |
| H3 CVaR | 90% CI [+6.55e−05, +0.000478] | **excludes zero** |

The H1 and H3 verdicts are unchanged (**FAIL**), but the reason changes. In the
undrifted run the CVaR interval included zero; in the corrected run it excludes
zero, with a small positive difference (M1 has a slightly less negative CVaR).
The MDD leg still fails, so H1/H3 fail. The paper’s sentence “the CVaR
difference interval includes zero” is no longer true and must be updated.

## What this does not fix

- The paper, `docs/13_final_report.md`, and `paper/generated/numbers.typ` still
  use the undrifted numbers. They must cite the `_driftfix` run or add a
  correction section.
- The v2/v3 runners are fixed in code but have **not** been re-run. Their
  published tables remain undrifted until re-run.
- The sigma-object and DRO-label issues (E-01, E-04) are separate and still
  open.

## Reproduction

```powershell
cd D:\quant-finance-ml\epistemic-dro
.\.venv\Scripts\python.exe scripts\run_dro_experiment.py --start 2010-01-01 --end 2024-11-30 --suffix _driftfix
.\.venv\Scripts\python.exe scripts\analyze_dro_experiment.py --suffix _driftfix
```

Do not overwrite the frozen result tables; the `_driftfix` files are a separate
artefact.

---

## Second correction (2026-11-28): clean v1

The `_driftfix` run above is **not a clean v1 correction**. The current
`build_features` builder adds six derived features, so `_driftfix` uses 19
features, while the published v1 uses the frozen 13. The difference between
`_driftfix` and the published v1 is therefore drift **plus** a feature-set
change, not drift alone.

A clean correction is `_v1clean`:

```powershell
.\.venv\Scripts\python.exe scripts\run_dro_experiment.py --raw data\raw_v2 `
  --start 2010-01-01 --end 2024-11-30 --feature-set v1 --suffix _v1clean
.\.venv\Scripts\python.exe scripts\analyze_dro_experiment.py --suffix _v1clean --raw data\raw_v2
```

It uses 13 features, the shared `raw_v2` snapshot, drifted weights, and a
date-block bootstrap that preserves duplicate dates (the published run used
`.isin`, which collapsed them).

| Strategy | Net Sharpe | Ann. turnover |
|---|---:|---:|
| M1_reduced | 0.807162 | 2.4101 |
| B5_DRO_point | 0.801925 | 2.2307 |
| B3_CVaR | 0.801925 | 2.2307 |
| B1_equal_weight | 0.671699 | 0.3607 |

H1/H3/H2:
- H1 relative MDD point **−0.13%**, 90% CI [−2.29%, +4.18%]; CVaR diff 90% CI [−0.000341, +0.001414] includes zero → FAIL.
- H2 Sharpe diff **+0.0052**, 90% CI [−0.0147, +0.0246], inside the 0.20 margin → PASS.
- H3 MDD diff 90% CI [−0.00522, +0.01012], CVaR diff CI includes zero → FAIL.

This restores the paper's original "CVaR interval includes zero" reading. The
`_driftfix` run's CVaR interval excluded zero because it changed the feature
set as well as the drift. Use `_v1clean` for the paper.

The published v1 used `data/raw`; `_v1clean` uses the shared `data/raw_v2`
snapshot. The overlapping period differs only by Yahoo revisions; the paper
must state the snapshot change.
