# One-page summary — Robust to what?

**Question:** Can an uncertainty-aware mean-CVaR optimizer produce a more reliable portfolio decision, and
does changing the decision improve the outcome?

**Answer:** The penalty was active but carried no directional information. It changed 5.7% of the book per
month without improving the decision-relevant ranking; what it did was tilt toward low-volatility assets.
The pre-registered tail test failed, and its own 20% threshold had roughly 5% power.

| Result | Value |
|---|---|
| Activation ratio at the frozen radius | 0.516 [0.480, 0.554] |
| Book changed per month | 5.7% (22.4% at κ = 5) |
| Alignment corr(μ, σ) | −0.042 [−0.099, +0.014] |
| Paired ΔIC at κ = 1 | +0.0106 [−0.0039, +0.0259] |
| Realized volatility, κ = 0 → 20 | 13.7% → 13.3% |
| Mean net return, κ = 0 → 20 | 12.2% → 11.8% |
| corr(σ, trailing 36-month vol) | 0.478 [0.449, 0.507] |
| Trailing-vol tilt at matched penalty | Sharpe 0.807, MDD −24.5%, turnover 2.13 |
| Decision dispersion, ellipsoid κ = 0 → 20 | 0.116 → 0.079 [−0.051, −0.022] |
| Effect needed for the 20% H1 rule (80% power) | 24.1% |

**Pre-registered verdict (unchanged)**

| Test | Verdict |
|---|---|
| H1 tail improvement | FAIL — relative MDD −0.1%, 90% CI [−2.3%, +4.2%] |
| H2 Sharpe non-inferiority | PASS — difference +0.005, 90% CI [−0.015, +0.025] |
| H3 uncertainty ablation | FAIL — within noise |

**The three findings**

1. **Direction.** A box ambiguity set is invariant to a common shift of all forecasts, so for a fully
   invested long-only book the penalty acts only through the cross-sectional dispersion of the scale. A
   symmetric scale says "imprecise", not "too high". Alignment is indistinguishable from zero and the
   ranking does not improve. At the portfolio level the radius is a low-volatility tilt, and a rescaled
   trailing-volatility tilt reaches the same Sharpe (0.807), drawdown (−24.5%) and CVaR (−8.42%) with lower
   turnover (2.13 against 2.41). The bootstrap scale is not merely volatility (correlation 0.48), but its
   larger ranking point estimate is not distinguishable from the tilt's.
2. **Geometry.** An ellipsoidal set charges concentration rather than per-asset ranking. It cuts decision
   dispersion from 0.116 to 0.079 at κ = 20 (90% interval [−0.051, −0.022]) with a Sharpe difference of
   −0.016 [−0.061, +0.024]. Geometry, not radius, governs reliability.
3. **Power.** The frozen H1 rule required the lower 90% bound of the relative MDD improvement to exceed
   20%. A true 20% effect had roughly 5% power. The verdicts are identical under iid and block bootstraps
   at 3/6/12/24 months, so the failure is a specification problem, not a resampling artifact.

**What would change the answer**

A directional uncertainty signal (one that predicts the sign, not only the magnitude, of forecast error),
a geometry matched to the constraint set, a decision-level endpoint with declared power, and separated
economic and statistical thresholds. Not a feature search on the same data.

**Artifacts**

- Paper: `paper/mini_paper.pdf`
- Code: `github.com/kira-ml/epistemic-dro`
- License: paper text and figures **CC BY 4.0**; code **MIT**.

**Disclosure**

Working paper, not peer-reviewed, not investment advice. No alpha, stock-selection, survivorship-free,
causal, or live-deployment claim. The ETF universe is current-listed, so results are not survivorship-free.
v1 is a reduced M1 (Ridge mean + bootstrap sigma). The decision-level audit, the ellipsoidal comparator,
the block bootstrap, and the power calculation are post-hoc and labelled as such. The 2025–2026 holdout was
never run.
