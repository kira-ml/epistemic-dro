# Risk Register and Pre-Mortem — Epistemic-Aware DRO

**Date:** 2026-10-27<br>
**Last updated:** 2026-12-08<br>
**Status:** Active — v2.1 validation edition; v1 protocol unchanged<br>
**Owner:** Ken Ira Talingting

---

## 1. Pre-mortem

It is 2026-11-30. The project failed. Why?

1. The ETF data arrived late or covered too few funds, so even the methods claim was not credible.
2. The ML model leaked future information through ETF metadata, factor data, or universe construction.
3. The DRO formulation was wrong, and the “robust” portfolio was just a constrained mean-variance portfolio.
4. CVaR was estimated from too few scenarios, so the tail constraint was noise.
5. Hyperparameters were tuned on the test period, producing a result that did not replicate.
6. Transaction costs were underestimated, and the strategy traded too much.
7. The solver failed silently and equal weights were substituted.
8. The uncertainty layer was uncalibrated, so the ambiguity set was arbitrary.
9. The result was within noise, but the report claimed success.
10. Scope creep added deep ensembles, RL, or market-impact modelling and none of the core pieces was finished.

---

## 2. Risk register

| ID | Risk | Likelihood | Impact | Early warning | Mitigation | Kill / stop |
|---|---|---|---|---|---|---|
| R1 | No usable ETF snapshot by G1 | Medium | Critical | Manifest missing; < 50 eligible ETFs | Public ETF data + FRED + FF factors; document coverage | Stop and report data limitation |
| R2 | ETF closure survivorship | High | High | Universe count only rises; no closures | Include closures where source allows; disclose omission; no survivorship-free claim | Narrow claim, do not hide |
| R3 | Look-ahead in ETF metadata | Medium | High | Current expense ratio/yield used as if PIT | Exclude or disclose; use history only if available | Remove the feature |
| R4 | Universe leakage / backfill | Medium | High | ETF included before inception | PIT eligibility; as-of joins; no backfill | Stop and fix |
| R5 | DRO formulation error | Medium | High | “Robust” weights identical to MVO | Unit tests; compare box/ellipsoid; inspect KKT | Fix or drop claim |
| R6 | CVaR scenario insufficiency | Medium | High | Fewer than 1/(1−α) scenarios; unstable tails | Use enough history; stress windows | Widen scenarios or stop |
| R7 | Hyperparameter overfitting | High | High | Many trials; test-set tuning | Validation-only tuning; frozen protocol; DSR | Report as exploratory |
| R8 | Multiple testing | High | High | Best of many runs | Pre-register; report all trials; deflated Sharpe | Do not claim significance |
| R9 | Cost underestimate | Medium | High | High turnover; result dies at 20 bps | 5/10/20/50 bps sensitivity | Report cost sensitivity |
| R10 | Solver failure / fallback | Medium | High | Equal weights after failure | Raise on failure; log status | Stop and fix |
| R11 | Uncalibrated uncertainty | High | Medium | Coverage far from nominal | Reliability plot; conformal calibration | Simplify uncertainty |
| R12 | Reproducibility failure | Medium | High | Results differ across runs | Seeds, lockfile, config hash, manifest | Fix before reporting |
| R13 | Scope creep | High | Medium | Deep ensembles/RL added before baseline | Gate discipline; v1 scope | Defer to v2 |
| R14 | Claim inflation | Medium | High | “Alpha,” “institutional-grade,” “beats market” | Claim calibration table; model card | Rewrite claims |
| R15 | Negative result hidden | Medium | High | Only favorable runs reported | Decision log; all trials logged | Publish honestly |
| R16 | Low cross-sectional breadth | High | High | < 50 eligible ETFs; weak dispersion | Report breadth per month; power limitation; no broad-market claim | Stop if too thin |
| R17 | Public data revision / provider drift | Medium | Medium | Snapshot cannot be reproduced | Record pull date and SHA-256 manifest; pin the snapshot | Rebuild and disclose |
| R18 | Rigor theater — gates exist but are not enforced | Medium | High | No ledger entry for a claimed gate; tests skipped | Ledger evidence; CI-style checks; pre-mortem review | Block the claim until evidenced |
| R19 | Validation power failure — the test cannot see a decision-relevant effect | High | High | MDE above the economic threshold; low power at the observed effect | Declare the endpoint, MDE, and power before the run; report a bound on a null | Do not claim absence beyond the MDE |
| R20 | Challenger redundancy — a simpler model matches the model | High | High | Challenger within noise at lower turnover or complexity | Pre-declared challenger; parsimony test; report both | Do not claim incremental value without a decision-quality difference |
| R21 | Regulatory overreach — claiming SR 11-7 / SS1/23 compliance | Medium | High | "Compliant", "approved", or "validated" language without an independent validator | Structural mapping only; explicit non-claims; legal review before any external filing | Rewrite the claim; withdraw the compliance implication |
| R22 | Independence gap — owner is the sole reviewer | High | High | No external reviewer; no model risk committee | Disclose; seek independent validation before production | No production claim until reviewed |
| R23 | Decision materiality without decision quality — the model changes the book but not the outcome | High | High | High divergence with flat $\Delta$IC; no improvement over a tilt | Report materiality and usefulness separately; label the mechanism | Withdraw the robustness claim; relabel as a tilt |

---

## 3. Ruin scenarios

For a research project, “ruin” means the result is unusable or the claim is false.

| Scenario | Absorbing loss | Prevention |
|---|---|---|
| ETF coverage is too thin or survivorship-biased | Entire empirical claim collapses | Gate G1; coverage audit; disclose closed-fund omission |
| Test set reused | No unbiased estimate remains | Frozen holdout; log every evaluation |
| Solver silently fails | Weights are not the optimizer’s output | Fatal errors; no fallback |
| Results are noise | Resume claim is misleading | CIs; DSR; pre-registration; breadth reporting |
| Provider data redistributed | License/terms breach | Gitignore; no raw data in repo; check terms |

---

## 4. Monitoring

Weekly during November:

- ETF data coverage and manifest status.
- Leakage test status.
- Baseline reproducibility.
- Solver failure rate.
- Number of trials / multiple-testing count.
- Cost sensitivity.
- Eligible ETF count per month.
- Whether the claim still matches the evidence (methods study, not stock selection).
- Validation adequacy: the declared endpoint, MDE, and power.
- Challenger performance: does the simpler scale still match the model?
- Independence: has an external reviewer challenged the model?

---

## 5. Review

| Date | Reviewer | Changes |
|---|---|---|
| 2026-10-31 | Owner | Data decision (missed → pivot) |
| 2026-11-02 | Owner | ETF pivot, MIT license, docs freeze; R1–R4 rewritten; R16–R17 added |
| 2026-11-02 | Owner | Adopt 12-model rigor layer v1.1; R18 (rigor theater) added |
| 2026-11-07 | Owner | Leakage/baseline review |
| 2026-11-21 | Owner | Ablation review |
| 2026-11-30 | Owner | Final claim review |
| 2026-12-08 | Owner | Validation edition: R19–R23 added; model risk rating and independence gap recorded |
