# Model Card — Epistemic-Aware DRO

**Status:** Active — v2.1 validation edition; reduced Ridge/DRO experiment completed; no LightGBM fit<br>
**Version:** 0.3 (reduced experiment + validation layer)<br>
**Owner:** Ken Ira Talingting<br>
**Last updated:** 2026-12-08<br>
**Validation status:** Not validated for use as a robustness overlay; research diagnostic only (see §15 and
`22_model_risk_validation.md`)

---

## 1. Model details

| Field | Value |
|---|---|
| Model name | Epistemic-aware DRO mean-CVaR portfolio |
| Model type | Cross-sectional ML return model + convex robust optimizer |
| Version | 0.2 (reduced experiment; no LightGBM fit) |
| License | MIT (see `LICENSE`) |
| Contact | Ken Ira Talingting |

---

## 2. Intended use

- Research on robust portfolio construction.
- Comparing uncertainty-aware DRO with point-estimate DRO and standard baselines.
- Educational demonstration of leakage-tested walk-forward evaluation.

## 3. Out-of-scope use

- Live trading or capital allocation.
- Individual investment advice.
- Any use with real money without independent validation, execution modelling, and risk review.
- Claims of alpha or market-beating performance.

---

## 4. Data

| Field | Value |
|---|---|
| Source | Public ETF total-return data + FRED `TB3MS` + Fama-French factors (DEC-20261102-001) |
| Coverage | 2005–2024 (planned; ETF inception limits the early cross-section) |
| Frequency | Monthly |
| Universe | 50–100 liquid US-listed ETFs (planned) |
| PIT | Required for prices, returns, and eligibility; ETF metadata is not PIT unless a history exists |
| Claim scope | Methods study; no stock-selection validity, no survivorship-free claim |
| Sensitive data | No personal data; provider terms apply |

---

## 5. Features

Planned, ETF-appropriate: momentum (1, 3, 6, 12 months), realised volatility (3 and 12 months), 12-month drawdown, dollar-volume liquidity, 36-month market beta, and factor exposures (market, size, value, momentum). Expense ratio and distribution yield are used only if a historical series exists; otherwise they are excluded or disclosed as current-snapshot fields.

Feature provenance and leakage audit: `docs/01_data_card.md`.

---

## 6. Targets

Next-month cross-sectional excess-return rank (or winsorized return). The target is not used in feature construction.

---

## 7. Uncertainty

| Method | Description | Calibration |
|---|---|---|
| Bootstrap Ridge ensemble (used in reduced M1) | Std. dev. across 5 bootstrap Ridge models | Not conformal; treated as a weak epistemic proxy |
| Ensemble (original plan) | Variance across 5 LightGBM seeds | Not fitted — G-R4 null |
| Conformal (original plan) | Split-conformal half-width | Not fitted — G-R4 null |

The uncertainty estimate feeds the DRO ambiguity set. It is not a guarantee of return bounds. The reduced M1's bootstrap dispersion is **not** the original LightGBM ensemble and must be labelled as such.

---

## 8. Optimization

- Box or ellipsoidal ambiguity set around the predicted mean.
- Mean-CVaR objective or CVaR constraint.
- Long-only, sum = 1, max weight 5%.
- Transaction costs and turnover penalty.
- Convex solver; failure is fatal, not replaced by equal weights.

---

## 9. Evaluation

| Metric | Role |
|---|---|
| Net Sharpe | Primary |
| Max drawdown | Guardrail |
| CVaR95 | Guardrail |
| Sortino, Calmar | Diagnostic |
| Turnover, cost drag | Diagnostic |
| Calibration | Diagnostic |

Walk-forward, net of costs, bootstrap intervals, deflated Sharpe. See `docs/02_experiment_card.md`.

Every result table must pass the counter-metric gate in `src/epistemic_dro/evaluation.py` (net Sharpe + max drawdown + CVaR95 simultaneously). See `docs/12_research_rigor.md` G-R10.

### Current reduced result (clean `_v1clean` run)

The reduced M1 (Ridge B0 mean + five-draw bootstrap sigma) ran on 2010–2024, 179 months, net 10 bps. These
are the clean run used by the paper; the earlier 0.816/0.798/0.673 table was a pre-drift-correction run and
is superseded (see `20_v1_drift_correction.md`).

| Strategy | Net Sharpe | Max drawdown | CVaR95 |
|---|---:|---:|---:|
| M1_reduced | 0.807 | −24.70% | −8.35% |
| B5_DRO_point | 0.802 | −24.67% | −8.40% |
| B1_equal_weight | 0.672 | −26.62% | −9.76% |

**Verdict:** H1 fails (relative MDD −0.1%, 90% CI [−2.3%, +4.2%]), H2 passes its 0.20 non-inferiority margin,
H3 fails (uncertainty ablation does not separate). This is a negative result for the epistemic-uncertainty
mechanism. The clean-run detail is in `13_final_report.md`; the decision-level audit is in
`21_decision_reliability.md` and `22_model_risk_validation.md`.

---

## 10. Limitations

- No live-trading validation.
- CVaR depends on historical scenarios.
- DRO protects only within the chosen ambiguity set.
- Results may not survive higher transaction costs.
- A short sample cannot establish regime robustness.
- The model is not a causal model.
- The ETF universe is narrower and less dispersed than a stock universe; power is limited.
- Public ETF data may omit closed funds, so the result is not survivorship-free. Do not claim otherwise.
- Expense ratio and distribution yield may be current snapshots rather than point-in-time values.
- The reduced M1 uses bootstrap Ridge dispersion, not the original LightGBM ensemble; H1/H3 are not supported.
- B5 and B3 collapse to the same portfolio because sigma is zero; the DRO-vs-no-DRO comparison is uninformative in this reduced design.

---

## 11. Ethical and legal considerations

- No personal data.
- Provider data may not be redistributed; check the terms before publishing figures.
- No investment advice.
- Code is MIT-licensed; the license does not grant rights to third-party data.
- Results must be presented with limitations and without hype.

---

## 12. Monitoring (research)

- Re-run the frozen protocol after data updates.
- Track calibration, turnover, and cost sensitivity.
- Log deviations in `docs/04_decision_log.md`.
- Do not deploy without a separate G4 review.

---

## 13. Fill-in checklist

- [ ] Data source and vintage recorded.
- [ ] Features and labels documented.
- [ ] Axiomatic spec and Bayes-risk estimate complete (`docs/axiomatic_spec.md` §5).
- [ ] MI/CMI feature audit complete (`docs/data_dictionary.md` §3).
- [ ] Ridge B0 baseline logged (`experiments/baseline_benchmarks.md`).
- [ ] Target-shuffling test passes on the real pipeline.
- [ ] Model beats Ridge with Diebold-Mariano \(p < 0.01\), or the simpler model is reported.
- [ ] Model hyperparameters frozen.
- [ ] Uncertainty calibration reported.
- [ ] Optimizer constraints verified.
- [ ] Walk-forward results and ablation complete.
- [ ] Counter-metric gate passed.
- [ ] Experiment ledger complete (`experiments/ledger.jsonl`).
- [ ] Limitations and failure modes written.
- [ ] No claim beyond the evidence.


---

## 14. Decision-reliability layer (v2.0, 2026-11-29)

**Status:** post-hoc diagnostic layer. It does not change the frozen model, the pre-registered tests, or the claim scope.

### 14.1 What is modelled

The object is the *decision map*, not the forecast. Two ambiguity geometries are implemented:

- **Box** (v1): `Pi(w) = kappa * sum_i sigma_i w_i`. Invariant to a constant `sigma` for a long-only, fully invested book (Proposition 1 in `docs/21_decision_reliability.md`).
- **Ellipsoid** (comparator): `Pi(w) = kappa * ||diag(sigma) w||_2`. Charges concentration; not invariant to a constant `sigma`.

Both are solved as convex programs (LP and SOCP respectively) with the same constraints: long-only, sum to one, 5% cap, linear costs, fatal solver failure.

### 14.2 What is measured

| Diagnostic | Definition | Why it is here |
|---|---|---|
| Activation ratio | `kappa * sd_xs(sigma) / sd_xs(mu)` | Separates "inactive radius" from "active but unhelpful" |
| Alignment | `corr_xs(mu, sigma)` | A symmetric scale is informative about ranking only if it is aligned with the signed error |
| Penalty strength | `Pi(w) / sd_xs(mu)` | Geometry-agnostic comparison of ambiguity sets |
| Decision divergence | `0.5 * ||w - w_zero||_1` | How much of the book the penalty changes |
| Decision dispersion | mean pairwise divergence over bootstrap forecasts | Reliability of the decision under forecast-estimation noise |
| Boundary gap | standardized k-th vs (k+1)-th score | Proximity of the selection cut to a tie |
| Score IC / top-k spread | rank IC and selected-minus-rest return | Whether the robust score orders next-month returns |

### 14.3 Results and intended use

The box penalty is active but directionally uninformative (alignment -0.042; paired delta-IC +0.0106 with an interval including zero). It reduces realized volatility and return together: a volatility tilt, not an information channel. The ellipsoidal penalty reduces decision dispersion from 0.116 to 0.079 at kappa = 20 with a Sharpe difference not distinguishable from zero.

**Intended use:** a diagnostic and reporting template for uncertainty-aware allocation methods on this universe. **Out of scope:** live trading, capacity, claims about Wasserstein ambiguity sets, and any claim that a specific uncertainty model is useless in general.

### 14.4 Limits of this layer

- The scale is a five-draw bootstrap standard deviation of a Ridge mean. It is a noisy estimate of the sampling dispersion; an analytic sandwich covariance or a larger bootstrap would estimate the same object more precisely.
- The ellipsoid uses a diagonal error covariance.
- The decision-level analysis, the ellipsoid, the block bootstrap, and the MDE are post-hoc.
- The trailing-volatility comparator is rescaled to match the mean penalty strength, not the full cross-sectional distribution of the bootstrap scale. The match is on average, not in every date or every asset.
- The comparator result is a parsimony finding at the portfolio level. It does not show that the bootstrap scale contains no information: its ranking point estimate is larger than the trailing-volatility tilt's, though the difference is not distinguishable from zero.

---

## 15. Model risk validation (v2.1, 2026-12-08)

**Validation decision:** reject for use as a robustness overlay; accept, with conditions, as a research
diagnostic. Full report: `22_model_risk_validation.md`.

### 15.1 Inventory and tier

| Field | Entry |
|---|---|
| Potential tier | Tier 2 (decision-support; material to the book) if deployed |
| Current tier | Tier 3 (research prototype; no live capital) |
| Materiality | 5.7% of the book changed per month at $\kappa=1$; 22.4% at $\kappa=5$; +0.18$\times$ turnover; under 2 bp/yr at 10 bps |
| Residual model risk | High for the stated use |

### 15.2 Validation findings

| ID | Finding | Severity | Disposition |
|---|---|---|---|
| F-01 | Box penalty active but directionally uninformative | High | Do not claim robustness; label as a volatility tilt |
| F-02 | Pre-registered H1 rule underpowered at its own threshold | High | Separate economic and statistical thresholds; declare MDE |
| F-03 | Ranking endpoint underpowered; top-$k$ worse | Medium | Use $\Delta$IC and report a bound; do not use top-$k$ as primary |
| F-04 | Simpler challenger matches the profile with less turnover | High | Parsimony: use the simpler scale unless incremental value is shown |
| F-05 | Geometry matters more than radius; ellipsoid stability gain powered | Medium | Diagnostic comparator; do not tune the radius |
| F-06 | Validation lacks independence | High | Independent validation before production |
| F-07 | External validity limited by the current-listed ETF universe | Medium | New data card and pre-registration for a survivorship-free universe |

### 15.3 Conditions for use

1. Research only; no live capital or client money.
2. Label the box penalty as a volatility tilt, not a robustness mechanism.
3. Do not claim a tail improvement; H1/H3 fail, H2 is a non-inferiority guardrail.
4. A future version needs a directional signal, a decision-level endpoint with a declared MDE, and a positive
   $\Delta$IC with an interval excluding zero.
5. Independent validation before any production use.

### 15.4 Monitoring

See `08_monitoring_plan.md` and `22_model_risk_validation.md` §10. The key signals are activation, alignment,
$\Delta$IC, decision dispersion, turnover, and challenger performance. The triggers are review triggers, not
statistical tests.
