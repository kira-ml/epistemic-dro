# LinkedIn post drafts

## Version 0 — flagship (use this first)

My "robust" portfolio optimizer was working. That was the problem.

I built an uncertainty-aware DRO mean-CVaR portfolio: an ML forecast, a per-asset uncertainty scale, and a
robust optimizer that was supposed to shrink the bets it was least sure about. The pre-registered test found
no improvement. So I audited the decision itself.

**The penalty was active.** The ambiguity radius shifted the robust score by half a cross-sectional standard
deviation of the signal and changed **5.7% of the book every month**. This was not a "the radius was too
small" null.

**It had no direction.** A scale says the forecast is imprecise, not that it is too high. Alignment between
the forecast and its scale was **−0.042 [−0.099, +0.014]**. The paired change in decision-relevant rank IC
was **+0.011 [−0.004, +0.026]**. The ranking did not improve.

**What it actually did was tilt.** Realized volatility fell from 13.7% to 13.3%; mean net return fell from
12.2% to 11.8%; the Sharpe stayed flat. A trailing-volatility tilt, matched on average penalty strength,
reached the same Sharpe (0.807), drawdown (−24.5%) and CVaR (−8.42%) with *less* turnover (2.13 against
2.41). The bootstrap scale is not merely volatility — correlation 0.48 — but its extra structure did not
reach the portfolio. The "robustification" was a low-volatility tilt wearing a robust label.

**The geometry matters more than the radius.** A box set charges each asset by its own scale, and for a
fully invested long-only book a common shift of all forecasts cannot be hedged, so it drops out. An
ellipsoidal set charges concentration instead. It cut decision dispersion across resampled forecasts from
**0.116 to 0.079** at a radius where the Sharpe difference was not distinguishable from zero. Same data,
same forecast, different geometry, different reliability.

**And the gate could not resolve its own threshold.** The pre-registered rule required the lower 90% bound
of a 20% drawdown improvement. A true 20% effect had roughly **5% power**. The verdicts were identical under
iid and block bootstraps, so this was a specification problem, not a resampling artifact.

**Then I validated the validation.** The decision-level rank-IC endpoint is better scaled but still
underpowered: MDE **0.023**, power **31%** at the observed 0.011. The top-k endpoint is worse (10%). The one
adequately powered decision effect is the ellipsoidal stability gain at κ = 20 (99.6%). A validation that
cannot see the decision is not evidence of absence. I rate the model **high residual risk for use as a
robustness overlay** and acceptable only as a research diagnostic.

The holdout is still untouched. One completed pre-registered result, two pre-holdout stops, zero holdout
touches.

The lesson is not "robust optimization doesn't work." It is that a robustness claim needs three things the
literature rarely reports: a **direction** (does the uncertainty predict the sign of the error?), an
**instrument with power** at the threshold you care about, and a **validation that can see the decision** it
is validating.

Paper + code: https://github.com/kira-ml/epistemic-dro

If you work on uncertainty quantification, DRO, or conformal prediction, I'd like to compare notes.

Not investment advice. No alpha claim. No live deployment. Methods study; current-listed ETF universe; not
survivorship-free. The decision-level audit, validation-adequacy analysis, and model-risk rating are
post-hoc and labelled as such. The SR 11-7 / PRA SS1/23 mapping is structural, not a compliance claim. The
owner is the sole reviewer; no independent validation.

#QuantResearch #MachineLearning #PortfolioOptimization #ModelRisk #DecisionScience #ResearchIntegrity

> **Do not post until:** the `v2.1.0` release resolves, CI is green, and the paper asset matches the
> committed source.

---

## Version A — carousel caption

My uncertainty-aware DRO portfolio was active and directionally uninformative.

The radius changed 5.7% of the book each month — and left the decision-relevant ranking unchanged
(ΔIC +0.011, 90% CI [−0.004, +0.026]). What it did was tilt toward low volatility: 13.7% → 13.3%, with
return falling 12.2% → 11.8% and the Sharpe flat.

Three things I would check before trusting any "robust" portfolio:

1. **Alignment.** Does the uncertainty predict the *sign* of the forecast error, or only its magnitude?
2. **Power.** Can your design detect the effect your rule requires? Mine could not: the 20% tail rule had
   ~5% power, and the rank-IC endpoint has 31% power at the observed effect.
3. **Validation adequacy.** Does the validation test the decision, or only the portfolio outcome? Report the
   MDE before the verdict.

An ellipsoidal concentration penalty cut decision dispersion from 0.116 to 0.079 with no detectable Sharpe
cost. Geometry, not radius, is the lever. Rating: high residual risk for the robustness-overlay use;
research diagnostic only.

Paper + code in the first comment. Holdout untouched. Not investment advice. No compliance claim.

---

## Version B — one-liner

A robust optimizer can change 5.7% of your book every month and still not change the quality of your
decision. I measured the difference: alignment, activation, and power. Paper + code in the comments.
