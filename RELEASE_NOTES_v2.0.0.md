# v2.0.0 — Robust to What?

**Decision Reliability for Financial ML · 2026-11-29**

This release reframes the project around the *decision* rather than the forecast. The pre-registered v1
portfolio tests are unchanged: H1 (tail improvement) fails, H2 (Sharpe non-inferiority) passes, H3
(uncertainty ablation) fails. The 2025–2026 holdout is untouched.

## What is new

**Theory** (`docs/21_decision_reliability.md`)

- **Proposition 1.** A box ambiguity set over the mean is invariant to the common component of the
  forecast error. For a long-only, fully invested book the penalty acts only through the cross-sectional
  dispersion of the scale. A box "DRO" is not robust to the shift a fully invested book cannot hedge.
- **Proposition 2.** A symmetric scale penalty is a mean-preserving spread of the score. It improves a
  ranking only if the scale is aligned with the *signed* forecast error; otherwise it adds noise.
- **Proposition 3.** In the cap-active regime the optimizer is a top-*k* selector. Its reliability is
  governed by the boundary gap, not by the average IC.

**Measurement**

- `src/epistemic_dro/decision.py`: activation ratio, alignment, decision divergence, bootstrap decision
  dispersion, boundary gap, score IC, top-*k* spread.
- `src/epistemic_dro/bootstrap.py`: stationary and moving-block resampling; minimum detectable effect.
- `src/epistemic_dro/inference.py`: paired bootstrap of Sharpe/max-drawdown/CVaR differences.
- `src/epistemic_dro/optimization.py`: ellipsoidal-DRO mean-CVaR as a second-order cone program, with tests
  that the box is invariant and the ellipsoid is not under a constant scale.

**Findings** (179 months, 2010–2024, 13-feature Ridge, five date-block bootstrap draws)

| Result | Value |
|---|---|
| Activation ratio at the frozen radius | 0.516 [0.480, 0.554] |
| Book changed per month | 5.7% (22.4% at κ = 5) |
| Alignment corr(μ, σ) | −0.042 [−0.099, +0.014] |
| Paired ΔIC at κ = 1 | +0.0106 [−0.0039, +0.0259] |
| Realized volatility, κ = 0 → 20 | 13.7% → 13.3% |
| Mean net return, κ = 0 → 20 | 12.2% → 11.8% |
| Decision dispersion, ellipsoid κ = 0 → 20 | 0.116 → 0.079 [−0.051, −0.022] |
| MDE for the pre-registered 20% rule | 24.1% |

The box penalty is active but directionally uninformative: at the portfolio level a volatility tilt rather
than an information channel. A trailing 36-month volatility tilt, rescaled to the same average penalty
strength, reproduces the profile (Sharpe 0.807, max drawdown −24.5%, CVaR −8.42%) with lower turnover (2.13
against 2.41). The bootstrap scale is not merely volatility (correlation 0.478 [0.449, 0.507]) and its
ranking point estimate is larger (+0.0106 against +0.0012), but neither difference is distinguishable from
zero. The extra structure bought decision churn, not decision quality. The ellipsoidal concentration penalty
reduces decision dispersion with an interval excluding zero. The pre-registered tail rule had roughly 5%
power at its own threshold.

**Inference**

- The H1/H2/H3 verdicts are identical under the published iid bootstrap and under stationary block
  bootstraps at 3, 6, 12, and 24 months. The failure is a specification problem, not a resampling artifact.
- `scripts/run_inference_stress.py` reproduces the table and the MDE.

**Documents**

- New paper: *Robust to what? Direction and power in uncertainty-aware portfolio decisions*.
- The v1 edition is archived at `paper/archive/v1_holdout_untouched.typ`.
- New decision-log entries DEC-20261129-001 to -005.
- Final-report addendum §13.

## Verification

- `pytest -q` → 135 passed.
- `ruff check .` → clean.
- `python scripts/verify_results.py` → 79/79 checks passed.
- `python scripts/build_paper.py` → paper, carousel, one-pager, card, and figures regenerated.

## Not claimed

No alpha, stock-selection, survivorship-free, causal, or live-deployment claim. The decision-level audit,
the ellipsoidal comparator, the block bootstrap, and the power calculation are post-hoc and labelled as
such. The paper is not peer-reviewed.
