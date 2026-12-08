# Robust to What? — Model Risk and Decision Validation for Financial ML

[![CI](https://github.com/kira-ml/epistemic-dro/actions/workflows/ci.yml/badge.svg)](https://github.com/kira-ml/epistemic-dro/actions/workflows/ci.yml)

**A model-risk validation case study of an uncertainty-aware portfolio decision.**

Most "robust" portfolio projects report a Sharpe ratio and call it robustness. This one asks the prior
question: *can the robustification change the decision, does changing it help, and could the validation
detect the change?* It answers with a pre-registered negative result, a decision-level audit that explains
it, a validation-adequacy analysis that bounds it, and a model-risk rating that says what the model is and
is not fit for.

The deliverable is not a strategy. It is a reusable **decision-validation apparatus** for uncertainty-aware
allocation methods: two diagnostics (activation and alignment), three propositions, a geometry contrast, a
minimum-detectable-effect calculation for every endpoint, a challenger benchmark, a findings register, and a
residual model-risk rating. It is written to the structure of SR 11-7 and PRA SS1/23 without claiming
compliance with either.

**Read the paper:** [`paper/mini_paper.pdf`](paper/mini_paper.pdf) ·
**Visual summary:** [`paper/one_pager.pdf`](paper/one_pager.pdf) ·
**Theory:** [`docs/21_decision_reliability.md`](docs/21_decision_reliability.md) ·
**Validation report:** [`docs/22_model_risk_validation.md`](docs/22_model_risk_validation.md)

---

## The result in five numbers

| Number | Meaning |
|---|---|
| **0.52** | Activation ratio at the frozen radius. The penalty shifted the robust score by half a cross-sectional standard deviation of the signal. The null is not an artifact of too small a radius. |
| **5.7%** | Share of the book the penalty changed per month (22% at κ = 5). The decision moved. |
| **+0.0106 [−0.0039, +0.0259]** | Paired change in the decision-relevant rank IC at the frozen radius. The ranking did not improve, and the interval includes zero at every radius tested. |
| **24.1%** | Effect a true 20% drawdown improvement would need for the pre-registered test to have 80% power. At the pre-registered 20% threshold the test had roughly 5% power. |
| **0.0227 / 31%** | The rank-IC endpoint's minimum detectable effect and its power at the observed 0.0106. The decision endpoint is better scaled than the portfolio test, not automatically better powered. The top-*k* endpoint is worse (10% power). |

A negative result from an *inactive* mechanism is uninformative. A negative result from an active one is
evidence. A negative result from an underpowered test is a bound, not an absence. This project reports all
three distinctions.

---

## The three findings

### 1. Direction: a scale penalty is a volatility tilt, not an information channel

A box ambiguity set over the mean penalizes asset *i* by κσᵢ. For a long-only, fully invested book:

- **A common shift of all forecasts cannot be hedged by changing weights, so it drops out of the
  decision.** The penalty acts only through the cross-sectional dispersion of σ (Proposition 1). A box
  "DRO" portfolio is therefore not robust to the one shift a fully invested book cannot escape.
- **σ is symmetric.** It says the forecast is imprecise, not that it is too high. Penalizing μ by σ treats
  a scale estimate as a location correction. If the scale is not aligned with the *signed* forecast error,
  the penalty cannot improve the ranking (Proposition 2).
- **The cap makes the optimizer a selector.** With 70 assets and a 5% cap, ~18 of the 21 held names sit at
  the cap. The decision is a top-*k* choice whose reliability is governed by the gap between the *k*-th and
  (*k*+1)-th score, not by the average IC (Proposition 3).

Measured on 179 monthly rebalances (2010–2024, 72 US ETFs):

| Diagnostic | Value | Reading |
|---|---:|---|
| Activation ratio A(1) | 0.516 [0.480, 0.554] | Penalty active |
| Alignment corr(μ, σ) | −0.042 [−0.099, +0.014] | No stable directional relation |
| Paired ΔIC at κ = 1 | +0.0106 [−0.0039, +0.0259] | Ranking unchanged |
| Realized volatility, κ = 0 → 20 | 13.7% → 13.3% | Low-volatility tilt |
| Mean net return, κ = 0 → 20 | 12.2% → 11.8% | Paid for proportionally |
| Max drawdown, κ = 0 → 20 | −24.7% → −23.2% | Small, interval includes zero |
| Annualized turnover, κ = 0 → 20 | 2.2× → 10.4× | The tilt is not free |
| corr(σ, trailing 36-month vol) | 0.478 [0.449, 0.507] | σ is not merely volatility |
| Trailing-vol tilt at matched penalty | Sharpe 0.807, MDD −24.5%, turnover 2.13 | Same profile, less trading |

The penalty changes the book without changing the quality of the ordering. What it does is tilt toward
low-volatility assets, which lowers volatility and return together and leaves the Sharpe flat.

**The comparator matters.** A trailing 36-month volatility tilt, rescaled to the same average penalty
strength, reproduces the portfolio profile: Sharpe 0.807 against 0.807, max drawdown −24.5% against
−24.7%, CVaR −8.42% against −8.35% — with turnover 2.13 against 2.41 and 3.5% of the book changed per month
against 5.7%. The epistemic scale is *not* merely volatility (correlation 0.48), and its ranking point
estimate is larger (+0.0106 against +0.0012), but neither difference is distinguishable from zero. The
extra structure bought decision churn, not decision quality: a parsimony failure, measured rather than
asserted.

### 2. Geometry: concentration penalties change reliability; ranking penalties do not

The ellipsoidal ambiguity set charges concentration (κ‖diag(σ)w‖₂) rather than per-asset ranking
(κ σᵀw). It is not invariant to a constant σ, and it targets the object that actually makes a capped
portfolio fragile: how many names carry the book.

| Decision dispersion across resampled forecasts | κ = 0 | κ = 5 | κ = 20 |
|---|---:|---:|---:|
| Box (ranking penalty) | 0.116 | 0.114 [−0.007, +0.002] | not measured |
| Ellipsoid (concentration penalty) | 0.116 | 0.108 [−0.014, −0.001] | 0.079 [−0.051, −0.022] |

The ellipsoidal penalty cuts decision dispersion by roughly a third at a radius where the Sharpe
difference is not distinguishable from zero. Selected-set overlap with the zero-radius book rises from
0.80 to 0.91. That is the constructive result: **the geometry of the ambiguity set determines what the
decision can learn; the radius does not.**

### 3. Power: the pre-registered gate could not resolve its own threshold

The frozen H1 rule required the lower 90% bound of the relative max-drawdown improvement to exceed 20%.
That is a conjunction of an economic threshold and a statistical one. At 179 months:

- the minimum detectable effect for a 20% improvement is **24.1%**;
- a true 20% improvement gives the test roughly **5% power**;
- the observed effect is −0.1%.

The verdict is unchanged under the published iid bootstrap and under stationary block bootstraps at 3, 6,
12, and 24 months. The failure is not a resampling artifact; it is a specification problem. The same
pattern — a gate that controls size and ignores power — stopped two subsequent attempts before the
holdout.

---

## What this demonstrates

This is a **model-risk and decision-validation** project, not a strategy pitch. The specialized work is the
validation layer:

- **Model inventory and tiering.** A named model, intended use, potential Tier 2 / current Tier 3 status,
  dependencies, materiality, and a validation disposition (`docs/22`, §2–§3).
- **Conceptual soundness.** Three propositions that generate falsifiable predictions about the decision map,
  not just the forecast (`docs/21`).
- **Decision validation.** Activation, alignment, decision divergence, decision dispersion, boundary gap,
  and score IC are measured per rebalance. The question is whether the decision changed and whether the
  change was informative (`src/epistemic_dro/decision.py`).
- **Validation adequacy.** Every endpoint carries its MDE and power at the observed effect. The project shows
  that the pre-registered rule could not resolve its own threshold, and that the ranking endpoint is still
  underpowered (`validation_adequacy.json`).
- **Challenger benchmarking.** A model-free trailing-volatility tilt is run as a formal challenger; it matches
  the portfolio profile with lower turnover, which is a parsimony finding against the model.
- **Findings, rating, and conditions.** Seven findings with severity and disposition, a residual model-risk
  rating, conditions for use, a stop rule, and review triggers (`docs/22`, §7–§10).
- **Independence gap disclosed.** The owner is the sole reviewer; no production claim is made. This is a
  finding (F-06), not a footnote.

The regulatory mapping to SR 11-7 and PRA SS1/23 is structural. It shows where the project sits against a
validation framework; it is not a compliance attestation, a regulatory filing, or an independent validation.

## What is actually built

| Layer | Implementation |
|---|---|
| Data | 72 point-in-time US-listed ETFs, 2000–2024; Yahoo adjusted total returns; FRED `TB3MS`; Ken French factors. Current-listed universe: no survivorship-free claim. |
| Forecast | Monthly walk-forward Ridge on 13 lagged cross-sectional features; 60-month rolling window; one-month purge. |
| Uncertainty | Date-block bootstrap of the fitted mean (five draws); discarded duplicates preserved. |
| Optimizers | Box-DRO mean-CVaR and ellipsoidal-DRO mean-CVaR, both CVXPY/CLARABEL, long-only, sum-to-one, 5% cap, linear costs. Solver failure is fatal — no silent equal-weight fallback. |
| Decision audit | Activation, alignment, decision divergence, bootstrap decision dispersion, boundary gap, score IC, top-*k* spread. |
| Validation adequacy | Per-endpoint MDE at 80% power, power at the observed effect, sample multiple, and a bound-not-absence reading (`scripts/run_validation_adequacy.py`). |
| Model risk validation | Inventory, tier, materiality, validation questions, findings register, residual rating, conditions for use, monitoring triggers (`docs/22`). |
| Inference | Iid and stationary block bootstrap; minimum detectable effect; paired differences applied to both strategies. |
| Rigor | Pre-registered H1–H3; targeted-shuffling falsification; date-blocked MI audit; block-aware null; preserved holdout; claim ledger. |

---

## Why this is model risk and decision validation, not another backtest

A forecast is judged by accuracy. A decision is a map from a noisy estimate to an action, and its quality
depends on where the estimate sits relative to the boundaries of the action region. This project makes the
decision the unit of analysis, and then validates the model that produces it:

1. **It separates "the mechanism is absent" from "the test could not see it."** Activation, alignment, MDE,
   and power are reported before any verdict.
2. **It measures the decision, not the label.** A portfolio called "distributionally robust" is not
   robust if its ambiguity set only reorders assets. That is a mathematical property, proved and then
   measured.
3. **It reports what the method actually does.** The box penalty is a low-volatility tilt, and a model-free
   trailing-volatility tilt reproduces the portfolio profile with less turnover. The paper measures that
   comparator rather than asserting it.
4. **It validates the validation.** The pre-registered rule could not resolve its own threshold; the
   decision-level ranking endpoint is better scaled but still underpowered; the top-*k* endpoint is worse.
   The one adequately powered decision effect is the ellipsoidal stability gain.
5. **It keeps the pre-registered result even when a better story is available.** H1/H3 fail, H2 passes,
   the 2025–2026 holdout is untouched, and every post-hoc analysis is labelled as such.
6. **It ends in a model-risk decision, not a narrative.** High residual risk for use as a robustness
   overlay; research diagnostic only; conditions, stop rule, and monitoring triggers.

The reusable question is: *would a materially different decision have produced a materially better
outcome, could this design have detected it, and is the model fit for the use the label implies?* That
question transfers to any financial ML system.

---

## Scope and non-claims

- Methods study on 72 ETFs. **No** stock-selection claim, alpha claim, causal claim, or live-deployment
  claim.
- Current-listed universe: **no** survivorship-free claim.
- The box result is about a box ambiguity set over the mean on this universe and period. It is **not** a
  claim that robust optimization is useless, and **not** a claim about Wasserstein ambiguity sets.
- The ellipsoidal variant is a diagnostic comparator, not a tuned strategy.
- The decision-level audit, ellipsoidal comparator, block bootstrap, power calculation, validation-adequacy
  analysis, findings register, and model-risk rating are **post-hoc** and labelled as such. The
  pre-registered tests are unchanged.
- The SR 11-7 / PRA SS1/23 mapping is **structural, not a compliance attestation**. This is not a regulatory
  filing, an independent validation, or an approval for production use.
- The owner is the sole reviewer. No independent model risk function, model risk committee, or finance
  referee has reviewed the work. This is finding F-06 and a condition for production use.
- Not peer-reviewed. One external reviewer with an applied-mathematics / ML background commented; no
  finance referee has reviewed it.

---

## Reproduce

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install -e ".[dev,ml,paper]"
pytest -q
ruff check .
python scripts/run_smoke.py          # synthetic data only
python scripts/reproduce_all.py      # tests, lint, verifier, paper build
```

Full rebuild from a vendor snapshot (requires `FRED_API_KEY` in `.env`):

```bash
python scripts/build_snapshot.py --force
python scripts/check_data.py
python scripts/run_baseline.py --raw data/raw --feature-set v1
python scripts/run_information_audit.py --raw data/raw --feature-set v1
python scripts/run_dro_experiment.py --raw data/raw_v2 --feature-set v1 --suffix _v1clean
python scripts/analyze_dro_experiment.py --suffix _v1clean --raw data/raw_v2
python scripts/run_decision_reliability_audit.py --raw data/raw_v2 --suffix _v1
python scripts/analyze_decision_reliability.py --raw data/raw_v2 --suffix _v1
python scripts/run_volatility_tilt_check.py --raw data/raw_v2 --suffix _v1
python scripts/run_inference_stress.py --suffix _v1clean --raw data/raw_v2
python scripts/run_validation_adequacy.py --published paper/published-results-clean
python scripts/build_paper.py
python scripts/verify_results.py
```

Raw data snapshots are gitignored. Result-level reproduction uses the committed aggregates in
`paper/published-results-clean/` and needs no vendor data.

---

## Repository layout

```
epistemic-dro/
├── src/epistemic_dro/
│   ├── decision.py        # activation, alignment, decision dispersion, boundary gap
│   ├── validation.py      # MDE, power at the observed effect, required sample
│   ├── bootstrap.py       # stationary and moving-block resampling, MDE
│   ├── inference.py       # paired bootstrap of Sharpe / MDD / CVaR differences
│   ├── optimization.py    # box-DRO and ellipsoidal-DRO mean-CVaR
│   ├── baselines.py       # mandatory Ridge B0
│   ├── features.py        # point-in-time ETF features
│   ├── falsification.py   # target-shuffling harness
│   ├── leakage.py         # lookahead / group / key guards
│   ├── metrics.py         # Sharpe, CVaR, drawdown, turnover
│   └── evaluation.py      # counter-metric gate
├── scripts/
│   ├── run_decision_reliability_audit.py  # the κ × geometry panel
│   ├── analyze_decision_reliability.py    # response curves, alignment split
│   ├── run_volatility_tilt_check.py       # model-free scale comparator
│   ├── run_inference_stress.py            # iid vs block bootstrap, MDE
│   ├── run_validation_adequacy.py         # per-endpoint MDE, power, sample multiple
│   └── ...                                # snapshot, baseline, MI audit, v2/v3 stops
├── docs/
│   ├── 21_decision_reliability.md         # propositions and definitions
│   ├── 22_model_risk_validation.md        # inventory, findings, adequacy, rating
│   ├── 13_final_report.md                 # pre-registered verdict and close
│   └── ...                                # charter, data card, experiment card, decision log
├── paper/
│   ├── paper.typ / mini_paper.pdf         # v2: Robust to what?
│   ├── archive/v1_holdout_untouched.typ   # v1 edition
│   └── published-results-clean/           # staged aggregates
└── tests/                                 # 144 tests
```

---

## Relationship to the rest of the portfolio

- [`robustfolio`](https://github.com/kira-ml/robustfolio) tests robust covariance and turnover-aware
  allocation on the same class of universe under a frozen protocol. This project isolates the
  **uncertainty layer** and asks whether it changes the decision.
- **Two nulls, one evaluation problem** — the synthesis essay connecting the two results.

Both are instances of the same professional question: *when should a quantitative decision be trusted, and
how would we know?*

---

## License and data

Code: **MIT** ([`LICENSE`](LICENSE)). Paper text and figures: **CC BY 4.0**
([`paper/LICENSE`](paper/LICENSE)). Third-party data are not distributed and remain subject to provider
terms. See [`data/README.md`](data/README.md).

## Contact

Ken Ira Talingting · research prototype · 2026
