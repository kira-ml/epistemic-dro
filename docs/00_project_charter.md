# Project Charter — Epistemic-Aware DRO for Mean-CVaR Portfolios

**Project ID:** EPI-DRO-2026-11<br>
**Owner:** Ken Ira Talingting<br>
**Date:** 2026-10-27<br>
**Last updated:** 2026-12-08<br>
**Status:** G0 passed (owner); G1 pivoted to ETF/factor methods study; v1 confirmatory phase closed
(H1/H3 fail, H2 pass); v2.0 decision-reliability edition; v2.1 model-risk validation edition<br>
**Risk class:** Medium (research prototype; no live capital; High if deployed)<br>
**Protocol version:** v1.1-rigor (v1.0-etf + 12-model addendum, 2026-11-02); validation layer v2.1,
2026-12-08 (does not change the pre-registered tests)

---

## 1. Decision

**Decision the work informs:** Whether to include an epistemic-uncertainty layer in a distributionally robust mean-CVaR allocation pipeline, rather than using point-estimate DRO or standard mean-variance.

**User / decision-maker:** Quant researcher or portfolio manager evaluating the method for a research prototype.

**Action that changes:** Include or exclude the uncertainty-aware DRO layer in the prototype. No live trading, no capital allocation, no deployment.

**What this is not:** A security recommendation system, a live strategy, or a claim of alpha.

**Validation decision (v2.1, 2026-12-08):** Whether the model is fit for use as a robustness overlay, and
what evidence a decision-level validation must contain. The answer is no for the box model: it is active but
directionally uninformative, a simpler volatility tilt matches the portfolio profile, and the ranking
endpoint is underpowered at the observed effect. Residual model risk is **high** for the stated use. The model
is accepted only as a research diagnostic. See `22_model_risk_validation.md`.

---

## 2. Problem

A standard pipeline predicts expected returns, plugs the point estimates into an optimizer, and lets the optimizer concentrate in assets whose returns were overestimated. This is **error maximization**: the optimizer treats estimation noise as signal.

The project tests a specific remedy:

1. An ML model predicts cross-sectional returns and reports epistemic uncertainty.
2. A DRO optimizer treats the true mean as lying inside an uncertainty set around the prediction.
3. A CVaR constraint or penalty controls tail risk.
4. Transaction costs and turnover are explicit.
5. A walk-forward, net-of-cost evaluation compares the result with simple baselines.

---

## 3. Units and timing

| Field | Definition |
|---|---|
| Unit of analysis | ETF-month |
| Universe | 50–100 liquid US-listed ETFs, monthly, point-in-time eligibility (ETF/factor methods study; stock universe not available) |
| Decision date | Month-end close |
| Target | Next-month cross-sectional excess-return rank (or winsorized return) |
| Prediction time | Month-end, using only information available then |
| Outcome window | One month ahead |
| Rebalance frequency | Monthly |
| Sample period | 2005–2024 (data permitting) |
| Out-of-sample period | 2010–2024 (data permitting) |

---

## 4. Hypotheses

| ID | Hypothesis | Falsification condition |
|---|---|---|
| **H1** | Uncertainty-aware DRO has lower max drawdown and CVaR95 than point-estimate DRO and mean-variance, net of costs. | The guardrail improvement is within noise or reverses under plausible costs. |
| **H2** | Uncertainty-aware DRO's net Sharpe is not materially worse than the best baseline. | Net Sharpe is worse than the best baseline by more than the pre-registered margin. |
| **H3** | The tail-risk improvement is attributable to the uncertainty layer. | The ablation without uncertainty matches or beats the full method. |

These are **competing hypotheses**, not a single headline claim. A negative result is reportable.

---

## 5. Success criteria

### Primary metric

**Net Sharpe ratio**: monthly portfolio returns after 10 bps one-way transaction costs, annualized, using an explicit risk-free series. The risk-free series is never silently defaulted to zero.

### Secondary / diagnostic metrics

Max drawdown, CVaR95, Sortino, Calmar, annualized turnover, cost drag, uncertainty calibration.

### Guardrails

Max drawdown, CVaR95, turnover, max weight, leverage, short exposure, leakage checks.

### Minimum meaningful effect

**Provisional, to be frozen before the confirmatory run:**

- Net Sharpe not worse than the best baseline by more than **0.20**.
- Max drawdown reduced by at least **20% relative**.
- CVaR95 improved with a bootstrap interval that excludes zero.
- The ablation without the uncertainty layer does not reproduce the improvement.

If these thresholds are not met, the honest conclusion is that the method did not demonstrate value under this protocol.

### Validation acceptance criteria (v2.1, post-hoc framework)

These criteria govern whether the model is fit for its intended use. They do not change H1–H3. They are the
screen a future version must pass before any production claim:

| Criterion | Requirement | Current result |
|---|---|---|
| Conceptual soundness | The mechanism has a sign, not only a scale | Fail: symmetric scale has no direction; alignment near zero |
| Decision relevance | Activation > 0.20 and decision divergence > 2% | Pass: $A(1)=0.516$; 5.7% |
| Decision quality | Positive $\Delta$IC with a 90% interval excluding zero | Fail: +0.0106 [−0.0039, +0.0259] |
| Challenger | The model beats a simpler scale on decision quality or parsimony | Fail: trailing-vol tilt matches the profile with lower turnover |
| Validation adequacy | Declared endpoint with at least 80% power at the economic threshold | Fail: H1 rule 5% power at 20%; rank-IC 31% at the observed effect |
| Independence | Independent validator and review record | Not met: owner-only review |
| Monitoring | Failure signals defined and owned | Defined; not live |

**Power note (ETF pivot):** a 50–100 ETF cross-section has less breadth and lower dispersion than a 150–200 stock cross-section. The thresholds are unchanged, but the report must include a power/breadth limitation and must not attribute a null result to the method without acknowledging the narrower universe.

---

## 6. Constraints

### Hard

- Long-only.
- Sum of weights = 1.
- Max weight 5%.
- Monthly rebalance.
- 10 bps one-way transaction cost baseline; sensitivity at 5, 20, 50 bps.
- No leverage, no shorting.
- Point-in-time data only.
- No random train/test splits.

### Soft

- Interpretability.
- Runtime under 10 minutes per walk-forward run.
- Local reproducibility.
- No external experiment tracker required.

---

## 7. Data

**Status: PIVOTED (2026-11-02).** No point-in-time stock-level source was secured by the **2026-10-31** deadline. Kill criterion 1 was executed.

**v1 decision (DEC-20261102-001):**

1. **Universe:** 50–100 liquid US-listed ETFs with point-in-time eligibility.
2. **Prices/returns:** public total-return ETF data (provider recorded in the snapshot manifest).
3. **Risk-free:** FRED `TB3MS`, converted to a monthly return.
4. **Factors:** Fama-French 3-factor + momentum for exposures and diagnostics.
5. **Claim:** a methods study on the covered ETF universe. No stock-selection validity, and no survivorship-free claim.

The stock-level options (CRSP + Compustat via WRDS, Sharadar, Norgate) remain the preferred route for a future stock experiment, but they are out of scope for v1. See [`01_data_card.md`](01_data_card.md).

---

## 8. Scope

### In scope

- Cross-sectional ML return model with uncertainty.
- Box or ellipsoidal DRO.
- Mean-CVaR optimization.
- Transaction costs and turnover.
- Walk-forward evaluation.
- Baselines and ablations.
- Reproducible repository and report.

### Out of scope

- Live trading or execution.
- Intraday data, market-impact curve, or order-book modelling.
- Deep RL.
- Causal claims from observational data.
- Redistribution of licensed data.
- A guarantee of outperformance.

---

## 9. Kill criteria

Stop or pivot if:

1. **Data access is not secured by 2026-10-31.** **TRIGGERED 2026-11-02:** pivoted to a 50–100 ETF/factor universe and narrowed the claim to a methods study.
2. **Leakage cannot be resolved by 2026-11-07.** Stop and fix the data before modelling.
3. **Baselines are not reproducible by 2026-11-07.** No model comparison is meaningful.
4. **The uncertainty layer cannot be calibrated by 2026-11-14.** Simplify to a defensible uncertainty proxy or stop.
5. **Ablation shows no separation by 2026-11-21.** Report the negative result; do not add complexity to force a positive one.
6. **Results disappear at plausible costs.** Report the cost sensitivity; do not hide it.
7. **ETF coverage is too incomplete to support even a methods claim.** If fewer than 50 ETFs are eligible in a test month, or closed-fund omission is severe enough to dominate the result, stop and report the data limitation instead of manufacturing a universe.

---

## 10. Timeline

| Dates | Gate | Deliverable | Status (2026-11-02) |
|---|---|---|---|
| Oct 27–31 | G0/G1 | Charter, data decision, repo, smoke test | **G0 passed; data decision missed → pivot executed** |
| Nov 1–7 | G1 | ETF data pipeline, leakage audit, splits, baselines | **In progress** |
| Nov 8–14 | G2 | ML + uncertainty, calibration, first OOS results | Complete (reduced M1) |
| Nov 15–21 | G3 | DRO + CVaR + costs, ablations | Complete (H1/H3 fail, H2 pass) |
| Nov 22–28 | G4 | Stress tests, report, model card, repo polish | Complete (research close; no deployment) |
| Nov 29–30 | Buffer | Final review | Complete (v1 closed; v2.0/v2.1 post-hoc) |

Docs were frozen on 2026-11-02 (`docs-freeze-v1`), and the rigor addendum was frozen as `docs-freeze-v1.1`. The freeze protects the protocol; it does not mark G1–G4 as passed.

---

## 11. Deliverables

- Reproducible Python package with tests.
- `README.md` with results and reproduction commands.
- `docs/01_data_card.md`.
- `docs/02_experiment_card.md` (frozen before confirmatory run; v1.1-rigor frozen 2026-11-02).
- `docs/03_model_card.md`.
- `docs/04_decision_log.md`.
- `LICENSE` (MIT).
- Rigor artifacts: `docs/12_research_rigor.md`, `docs/axiomatic_spec.md`, `docs/data_dictionary.md`, `docs/pre_mortem.md`, `docs/causal_dag.json`, `experiments/ledger.jsonl`.
- Results tables and figures (net of costs).
- A clear answer to H1–H3, including limitations and the ETF-pivot scope.

---

## 12. Approval

| Role | Name | Decision | Date |
|---|---|---|---|
| Owner | Ken Ira Talingting | Proceed to G1 (stock-level scope) | 2026-10-27 |
| Owner | Ken Ira Talingting | Execute ETF/factor pivot (kill criterion 1); MIT license; freeze docs v1.0 | 2026-11-02 |
| Reviewer | TBD | TBD | TBD |

**Next gate:** G1 data readiness for the ETF universe. The next action is to build the snapshot and manifest, validate the schema, and complete the leakage audit per `docs/01_data_card.md` §6 and §10.
