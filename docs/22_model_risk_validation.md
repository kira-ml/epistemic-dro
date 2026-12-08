# Model Risk and Decision Validation — EPI-DRO-M1

**Status:** Active — v2.1 validation edition (2026-12-08)<br>
**Model:** EPI-DRO-M1 v1.0 (Ridge mean + five-draw bootstrap scale + box-DRO mean-CVaR)<br>
**Owner:** Ken Ira Talingting<br>
**Validation type:** Owner validation with independent-review gap disclosed<br>
**Intended use:** Decision-support for a long-only, fully invested ETF book; research prototype<br>
**Validation decision:** **Reject for use as a robustness overlay. Accept, with conditions, as a research diagnostic.**

---

## 1. Purpose and status

This document is the validation report behind the paper *Robust to what? Decision validation of an
uncertainty-aware portfolio model*. It applies the structure of model risk management — conceptual
soundness, implementation, outcomes analysis, benchmarking, sensitivity, monitoring, and independent
challenge — to a decision-level question:

> Does the uncertainty layer change the portfolio decision in a direction that improves it, and could the
> validation design detect that change?

It is **not** a regulatory filing, a compliance attestation, or an independent validation. The mapping to
SR 11-7 and PRA SS1/23 in §4 is structural. The rating in §8 is an owner assessment. The independence gap is
recorded as finding F-06, not hidden.

The pre-registered v1 tests (H1 tail improvement, H2 Sharpe non-inferiority, H3 uncertainty ablation) are
unchanged. The decision-level audit, validation-adequacy analysis, challenger benchmark, findings register,
and rating are post-hoc. They explain the pre-registered result; they do not replace it. The 2025–2026
holdout is untouched.

---

## 2. Model inventory entry

| Field | Entry |
|---|---|
| Model ID | EPI-DRO-M1 v1.0 |
| Model class | Cross-sectional ML return forecast + convex robust optimizer |
| Forecast | Ridge regression on 13 lagged ETF features; 60-month rolling window; one-month purge |
| Uncertainty | Standard deviation of the fitted mean across five date-block bootstrap draws |
| Optimizer | Box-DRO mean-CVaR; long-only; sum to one; 5% cap; linear costs; CVXPY/CLARABEL |
| Data | 72 current-listed US-listed ETFs, 2010–2024; FRED `TB3MS`; Ken French factors |
| Owner | Ken Ira Talingting |
| Dependencies | PIT snapshot; feature pipeline; bootstrap seeds; solver version; risk-free series |
| Potential tier | Tier 2 (decision-support; material to the book) if deployed |
| Current tier | Tier 3 (research prototype; no live capital) |
| Validation status | Validated as a research diagnostic; not validated as a robustness overlay |
| Residual model risk | High for the stated use |

The tier distinction matters. A Tier 3 research model can be wrong cheaply. A Tier 2 decision-support model
changes a book that carries capital, so its failure modes need evidence, monitoring, and independent
challenge. This project is Tier 3 today, but the validation is written as if the model were being considered
for Tier 2 use, because that is the decision the evidence should inform.

---

## 3. Intended use and materiality

**Intended use.** A robustness overlay for a long-only, fully invested ETF book: the uncertainty layer is
supposed to shrink bets where the forecast is imprecise and improve the tail-risk/return trade-off net of
costs.

**Out of scope.** Live trading, client money, capacity, market impact, intraday execution, stock selection,
causal claims, and any claim that robust optimization is useless in general.

**Materiality.** The model is decision-material at the book level and immaterial at the cost level:

| Dimension | Measure | Reading |
|---|---:|---|
| Book change at $\kappa=1$ | 5.7% per month | A non-trivial share of the book moves |
| Book change at $\kappa=5$ | 22.4% per month | The radius can dominate the decision |
| Annualized turnover | 2.41 vs 2.23 (zero radius) | +0.18$\times$ |
| Cost at 10 bps one-way | about 1.8 bp/yr | Small at the fund level |
| Ranking information | $\Delta$IC +0.0106 [−0.0039, +0.0259] | Not distinguishable from zero |

Materiality is therefore not the same as usefulness. The model changes the book enough to matter, and the
change does not improve the ordering enough to justify the label. That combination is the core model risk.

---

## 4. Framework mapping

The mapping follows the three core elements of SR 11-7 (model development, implementation, and use; model
validation; governance, policies, and controls) and the five principles of PRA SS1/23 (model identification
and risk classification; governance; model development, implementation, and use; independent model
validation; model risk mitigants).

| Element | Validation question | Artifact | Result |
|---|---|---|---|
| Model identification and tiering | Is the model inventoried, classified, and tiered? | §2; model card | Pass (owner assessment) |
| Conceptual soundness | Is the mechanism plausible and internally consistent? | Propositions 1–3; `docs/21` | Partial |
| Development and implementation | Is the model specified and implemented as intended? | Code; tests; solver policy; config hash | Pass |
| Outcomes analysis | Do outcomes support the intended use? | Walk-forward H1–H3; block bootstrap | Fail on H1/H3; pass H2 |
| Benchmarking / challenger | Does a simpler model do as well? | Trailing-volatility comparator | Fail on parsimony |
| Sensitivity and stress | Do conclusions survive plausible changes? | Costs 5–50 bps; block grid 3–24; geometry | Pass on costs/blocks; partial on geometry |
| Validation adequacy | Could the validation detect a decision-relevant effect? | `validation_adequacy.json`; §6 | Partial: endpoint-specific |
| Ongoing monitoring | Are failure signals defined and owned? | §10; `docs/08` | Defined; not live |
| Independent validation | Has an independent party challenged the model? | Review record | Not met |
| Governance and documentation | Is the evidence traceable and reproducible? | Ledger; claim ledger; verifier | Pass |

**Non-claim.** This table shows where the project sits against a validation framework. It does not establish
compliance with SR 11-7, PRA SS1/23, or any other regime. A compliance conclusion requires an independent
validator, a formal model inventory, supervisory engagement, and evidence that the institution's policies
were followed.

---

## 5. Validation questions and evidence

The order is deliberate. Decision relevance (V3) must be established before decision quality (V4) is
interpretable: a null from an inactive mechanism is uninformative.

| ID | Question | Evidence | Finding |
|---|---|---|---|
| V1 | Is the mechanism conceptually sound? | Propositions 1–3 | Partial: invariance is sound; a symmetric scale has no direction |
| V2 | Is the implementation faithful? | Tests; fatal solver policy; reproducibility | Pass |
| V3 | Does the model change the decision? | Activation; decision divergence | Pass: $A(1)=0.516$; 5.7% of the book per month |
| V4 | Does the change improve the decision? | Alignment; $\Delta$IC; top-$k$ spread | Fail: no detectable improvement |
| V5 | Does it beat a simpler challenger? | Trailing-volatility comparator | Fail on parsimony: same profile, lower turnover |
| V6 | Could the validation detect a decision-relevant effect? | MDE and power; §6 | Partial: endpoint-specific |
| V7 | Is the model independently validated and monitored? | Review record; monitoring plan | Not met: owner-only; monitoring defined but not live |

### 5.1 Conceptual soundness

The theory is internally consistent and produces testable predictions:

- **Proposition 1.** A box penalty over the mean is invariant to a constant scale for a long-only, fully
  invested book. It acts only through the cross-sectional dispersion of the scale.
- **Proposition 2.** A symmetric scale penalty is a mean-preserving spread of the score. With no alignment
  between the scale and the signed forecast error, it cannot improve the ranking, and to second order it
  weakly degrades it.
- **Proposition 3.** In the cap-active regime the decision is a selection; its reliability is governed by the
  standardized boundary gap, not the average IC.

The propositions are conditional statements about the decision map. They do not say that no uncertainty
method can work. They do say that this class of penalty needs a directional signal, and the data show none.

### 5.2 Implementation

- Solver failure raises `SolverFailure`; there is no silent equal-weight fallback.
- The walk-forward split, purge/embargo, PIT rules, and cost model are frozen in `docs/02`.
- The result-level reproduction uses committed aggregates; raw vendor data is not distributed.
- The verifier checks the published verdicts, metrics, decision audit, comparator, and paper numbers.

### 5.3 Outcomes

| Strategy | Net Sharpe | Max drawdown | CVaR95 | Turnover |
|---|---:|---:|---:|---:|
| M1 uncertainty ($\kappa=1$) | 0.807 | −24.70% | −8.35% | 2.41 |
| B5 point estimate | 0.802 | −24.67% | −8.40% | 2.23 |
| 1/N | 0.672 | −26.62% | −9.76% | 0.36 |

H1 fails (relative max drawdown −0.1%, 90% CI [−2.3%, +4.2%]); H3 fails (uncertainty ablation within noise);
H2 passes its 0.20 non-inferiority margin (Sharpe difference +0.005, 90% CI [−0.015, +0.025]). Passing H2 is
not evidence of improvement.

### 5.4 Benchmarking and challenger

A model-free trailing 36-month volatility tilt, rescaled to the mean penalty strength, reproduces the
portfolio profile with less turnover:

| Scale | Score IC | $\Delta$IC | Book changed | Turnover | Sharpe | Max DD | CVaR95 |
|---|---:|---:|---:|---:|---:|---:|---:|
| None ($\kappa=0$) | 0.0210 | — | 0.0% | 2.23 | 0.802 | −24.7% | −8.40% |
| Bootstrap $\hat\sigma$ | 0.0316 | 0.0106 | 5.7% | 2.41 | 0.807 | −24.7% | −8.35% |
| Trailing vol | 0.0222 | 0.0012 | 3.5% | 2.13 | 0.807 | −24.5% | −8.42% |

The epistemic scale is not merely volatility (cross-sectional correlation 0.478 [0.449, 0.507]), and its
ranking point estimate is larger, but the difference is not distinguishable from zero. The extra structure
bought decision churn, not decision quality. Parsimony favors the simpler scale unless incremental value is
demonstrated.

### 5.5 Sensitivity

- **Costs.** 5, 10, 20, and 50 bps one-way. The verdict is unchanged.
- **Inference.** iid and stationary block bootstraps at 3, 6, 12, and 24 months. The H1/H2/H3 verdicts are
  identical under every scheme.
- **Geometry.** Box and ellipsoidal ambiguity sets. The ellipsoid reduces decision dispersion; the box does
  not. The ellipsoidal comparison is a diagnostic, not a tuned strategy.
- **Radius.** A fixed $\kappa$ grid; no tuning. The response is reported rather than selected.

---

## 6. Validation adequacy

A validation finding is only as strong as the test that produced it. The MDE is the true effect detected
with 80% power by a one-sided 5% test; power is evaluated at the observed effect; the sample multiple assumes
the standard error scales as $1/\sqrt{n}$. All three are design diagnostics.

| Endpoint | Observed | 90% CI | MDE (80%) | Power at observed | Months for 80% |
|---|---:|---:|---:|---:|---:|
| H1 relative MDD, 20% rule, block 6 | -0.1% | [-2.3%, +2.8%] | 24.1% (threshold) | 5% at 20% | - |
| $\Delta$IC, box $\kappa=1$ | +0.0106 | [−0.0039, +0.0259] | 0.0227 | 31% | 822 |
| $\Delta$top-$k$, box $\kappa=1$ | −0.0003 | [−0.0015, +0.0009] | 0.0018 | 10% | 7,606 |
| $\Delta$dispersion, box $\kappa=1$ | −0.0024 | [−0.0069, +0.0022] | 0.0068 | 22% | 1,479 |
| $\Delta$dispersion, box $\kappa=5$ | −0.0143 | [−0.0287, +0.0002] | 0.0221 | 48% | 431 |
| $\Delta$dispersion, ellipsoid $\kappa=5$ | −0.0080 | [−0.0144, −0.0011] | 0.0100 | 63% | 282 |
| $\Delta$dispersion, ellipsoid $\kappa=20$ | −0.0371 | [−0.0510, −0.0224] | 0.0215 | 100% | 60 |

**Readings.**

1. The H1 rule was not a test of a 20% improvement; it was a test that the improvement exceeds 20% with 90%
   confidence. A true effect at the threshold has 5% power by construction. The table uses the block-6
   scheme; the pre-registered iid interval is [−2.3%, +4.2%] with an MDE of 25.0%. The verdict is identical.
2. The rank-IC endpoint is better scaled but still underpowered at the observed effect. The correct
   conclusion is a bound: the data rule out a ranking improvement larger than about 0.023, not a ranking
   effect of any size.
3. The top-$k$ endpoint is worse, not better. A decision-level endpoint is not automatically a better
   endpoint.
4. The ellipsoidal stability gain at $\kappa=20$ is the one adequately powered decision effect. That is why
   the geometry result is the constructive result and the ranking null is not.

---

## 7. Findings register

| ID | Finding | Severity | Evidence | Disposition |
|---|---|---|---|---|
| F-01 | Box penalty is active but directionally uninformative | High | $A(1)=0.516$; divergence 5.7%; alignment −0.042 [−0.099, +0.014]; $\Delta$IC +0.0106 [−0.0039, +0.0259] | Do not claim robustness; label as a volatility tilt |
| F-02 | Pre-registered H1 rule underpowered at its own threshold | High | MDE 24.1% for a 20% threshold; 5% power at 20% | Separate economic and statistical thresholds; declare MDE |
| F-03 | Ranking endpoint better scaled but still underpowered; top-$k$ worse | Medium | $\Delta$IC MDE 0.0227, power 31%; top-$k$ power 10% | Use $\Delta$IC and report a bound; do not use top-$k$ as primary |
| F-04 | Simpler challenger matches the portfolio profile with less turnover | High | Sharpe 0.807 vs 0.807; MDD −24.5% vs −24.7%; turnover 2.13 vs 2.41 | Parsimony: use the simpler scale unless incremental value is shown |
| F-05 | Geometry matters more than radius; ellipsoid stability gain is powered | Medium | $\Delta$dispersion −0.0371 [−0.0510, −0.0224]; power 100%; Sharpe difference not distinguishable from zero | Diagnostic comparator; do not tune the radius; test concentration penalties |
| F-06 | Validation lacks independence | High | Owner is the sole reviewer; no finance or portfolio-risk referee | Independent validation before any production use |
| F-07 | External validity limited by the current-listed ETF universe | Medium | 72 current-listed ETFs; closed funds omitted; no survivorship-free claim | New data card and pre-registration for a survivorship-free universe |

Severity is an owner assessment under this framework. It is not a committee rating. A finding is not closed
until the disposition is evidenced or the model is withdrawn from the use that creates the exposure.

---

## 8. Residual model risk rating

The rating is a profile, not a weighted score. A composite number would hide which dimension failed.

| Dimension | Rating | Basis |
|---|---|---|
| Conceptual soundness | Weak | Proposition 1 is sound; Proposition 2 says a symmetric scale has no direction; alignment is near zero |
| Implementation | Strong | Tests, fatal solver policy, reproducible aggregates |
| Outcomes | Negative | H1 and H3 fail; H2 non-inferiority passes |
| Benchmarking | Adverse | Trailing-volatility challenger matches the profile with lower turnover |
| Sensitivity | Adequate | Costs 5–50 bps; block grid 3–24; geometry is post-hoc |
| Monitoring | Defined, not live | Activation, alignment, dispersion, turnover, challenger triggers |
| Independence | Not met | Owner-only review; no independent validator |
| **Overall** | **High residual risk** | **For use as a robustness overlay; research diagnostic only** |

The rating is high for the *stated intended use*, not because the code is unreliable or the backtest is
fabricated. The implementation is strong and the negative result is credible. The model risk comes from the
gap between the label ("robust") and the mechanism (a volatility tilt), plus the absence of independent
challenge and the underpowered ranking endpoint.

---

## 9. Validation decision and conditions for use

**Decision.** Reject the model for use as a robustness overlay. Accept it, with conditions, as a research
diagnostic and as a negative-result case study.

**Conditions.**

1. **Research only.** No live capital, no client money, no production allocation.
2. **Label the mechanism.** The box penalty is a volatility tilt, not a robustness mechanism. The label must
   match the measured mechanism.
3. **No tail-improvement claim.** H1 and H3 fail; H2 is a non-inferiority guardrail, not evidence of
   improvement.
4. **Future version gate.** A future version must pre-register a directional uncertainty signal and a
   decision-level endpoint with a declared MDE. The acceptance test is a positive $\Delta$IC with a 90%
   interval excluding zero in an adequately powered design, not a favourable portfolio point estimate.
5. **Independent validation.** An independent validator must review the model, the data, the code, and the
   findings before any production use.

**Stop rule.** If a future version cannot show a positive $\Delta$IC with an interval excluding zero in a
pre-registered, adequately powered test, it should not be deployed as a robustness overlay. If it is deployed
as a volatility tilt, the documentation must say so, and the monitoring must track the tilt and the
challenger rather than the robustness claim.

---

## 10. Monitoring and review triggers

These are review triggers, not statistical tests. They are declared before use and are deliberately
conservative. A trigger opens a review; it does not automatically decommission the model.

| Signal | Cadence | Trigger | Owner action |
|---|---|---|---|
| Activation $A(1)$ | Monthly | $A(1) < 0.20$ or changes by more than 50% from the validation baseline | Review whether the mechanism is still active |
| Alignment $a_t$ | Monthly | Rolling 12-month mean $\lvert a \rvert > 0.10$ | Review whether a directional signal has appeared; a stable negative alignment is a candidate, not a failure |
| $\Delta$IC | Monthly | Rolling 12-month $\Delta$IC $> +0.02$ with an interval excluding zero, or $< -0.02$ | Re-open the ranking conclusion |
| Decision dispersion | Monthly | Ellipsoid gain disappears, or box dispersion rises by more than 20% | Review the geometry and the book concentration |
| Turnover | Monthly | Annualized turnover above 2$\times$ the validation baseline | Review cost and capacity |
| Challenger | Quarterly | Trailing-vol challenger beats by more than 0.10 Sharpe or 5 pp MDD over 24 months | Re-open the parsimony finding |
| Data and universe | Each re-run | Breadth below 68 ETFs, or a survivorship change | Freeze the result and re-document the data card |
| Independent review | Annual | No independent review in the last 12 months | Escalate to the model risk committee (when one exists) |

The monitoring plan is defined but not live: the project has no production data feed. The point is to make
the failure signals explicit before anyone relies on the model.

---

## 11. Independence and limitations

**Independence gap.** The owner is the sole reviewer. There is no independent model risk function, no model
risk committee, and no finance or portfolio-risk referee. This is finding F-06 and a condition for
production use. The paper is not peer-reviewed.

**Other limitations.**

- The universe is current-listed; closed funds are omitted. The result is not survivorship-free.
- The ETF cross-section is narrower than a stock universe; 179 monthly observations are few for a
  path-dependent tail metric.
- The uncertainty proxy is a five-draw bootstrap standard deviation; it has four degrees of freedom and
  reused seeds. It is a noisy estimate of the sampling dispersion.
- The ellipsoidal variant uses a diagonal error covariance; a full covariance is more expressive and harder
  to estimate from 60 months.
- Proposition 3 is local: the CVaR marginal depends on the book.
- The trailing-volatility comparator is rescaled to match the mean penalty strength, not the full
  cross-sectional distribution.
- The regulatory mapping is structural, not a compliance attestation.
- The rating and severities are owner assessments.

---

## 12. Reproduction

```bash
python scripts/run_decision_reliability_audit.py --raw data/raw_v2 --suffix _v1
python scripts/analyze_decision_reliability.py --raw data/raw_v2 --suffix _v1
python scripts/run_inference_stress.py --suffix _v1clean --raw data/raw_v2
python scripts/run_validation_adequacy.py --published paper/published-results-clean
python scripts/verify_results.py
pytest -q
ruff check .
```

The validation-adequacy artifact is `paper/published-results-clean/validation_adequacy.json` (with a CSV
mirror). The decision panel is `paper/published-results-clean/decision_reliability_dates.csv`. The staged
aggregates are sufficient to reproduce the paper's numbers; raw vendor data is not distributed.

---

## 13. Decision log references

- `DEC-20261129-001` — decision-reliability reframing (v2.0).
- `DEC-20261129-002` — box penalty active and directionally uninformative.
- `DEC-20261129-003` — inference stress; H1 rule mis-specified.
- `DEC-20261129-004` — ellipsoidal comparator; no strategy claim.
- `DEC-20261129-005` — v2.0 publication.
- `DEC-20261208-001` — model-risk validation framing (v2.1).
- `DEC-20261208-002` — validation-adequacy analysis added; no verdict change.
- `DEC-20261208-003` — model risk rating: high for robustness overlay; research diagnostic only.
- `DEC-20261208-004` — model card corrected to the clean v1 run; stale table removed.
- `DEC-20261208-005` — documentation deviation for the validation edition.

---

**Bottom line.** The model is a credible research apparatus and a weak robustness mechanism. It changes the
decision, but the change is not directional, not better than a simple volatility tilt, and not validated
with adequate power at the ranking endpoint. The honest disposition is a high residual model risk rating for
the intended use, a research-only condition, and a clear route to a future validation: a directional signal,
a matched geometry, a decision-level endpoint with declared power, and an independent reviewer.
