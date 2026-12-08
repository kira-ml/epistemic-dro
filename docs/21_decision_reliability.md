# Decision Reliability: Theory

**Status:** active — mathematical foundation for the v2 decision-reliability edition
**Supersedes:** nothing. It extends `docs/axiomatic_spec.md` and `docs/12_research_rigor.md`.
**Scope:** long-only, fully invested, capped portfolios with a mean-CVaR objective and an
ambiguity set over the mean. It does not cover Wasserstein ambiguity on the return
distribution, which is a different object (see §7).

---

## 1. Why the decision, not the forecast, is the unit of analysis

A forecast is evaluated by its accuracy: out-of-sample $R^2$, rank IC, calibration. A
*decision* is evaluated by something else. It is a map from a noisy estimate to an action,
and its quality depends on where the estimate sits relative to the boundaries of the action
region, not on its average error.

Two forecasts can have the same IC and induce decisions with very different reliability. A
forecast that is accurate on average but noisy at the selection boundary produces a
high-turnover, path-dependent book. A forecast with a lower average IC but a stable ordering
at the boundary produces a stable book.

The frozen v1 experiment tested the forecast-level claim ("does an uncertainty-aware forecast
improve the portfolio?") and found no separation. This document formalizes the
decision-level claim that explains why, and defines the quantities the audit measures.

---

## 2. Setup

At rebalance date $t$ there are $n$ eligible assets and a decision set

$$
\mathcal{W} = \left\{ w \in \mathbb{R}^n : \mathbf{1}^\top w = 1,\ 0 \le w_i \le u \right\},
$$

with per-asset cap $u \in (0,1]$ and $n u \ge 1$. The forecast is a pair
$(\hat\mu, \hat\sigma) \in \mathbb{R}^n \times \mathbb{R}^n_+$. The scenario matrix
$R \in \mathbb{R}^{T \times n}$ holds $T$ historical monthly return vectors. The empirical
CVaR at level $1-\alpha$ is the Rockafellar–Uryasev value

$$
\operatorname{CVaR}_{1-\alpha}(w)
= \min_{\tau \in \mathbb{R}} \left[
\tau + \frac{1}{(1-\alpha)T} \sum_{s=1}^{T} \left(-R_s^\top w - \tau\right)^+
\right],
$$

which is convex and positively homogeneous in $w$.

The decision program is

$$
\max_{w \in \mathcal{W}} \
\hat\mu^\top w \;-\; \Pi_\kappa(w; \hat\sigma) \;-\; \lambda \operatorname{CVaR}_{1-\alpha}(w)
\;-\; c \lVert w - w^- \rVert_1 ,
\tag{P}
$$

where $\Pi_\kappa$ is the worst-case loss of expected return over an ambiguity set
$\mathcal{U}_\kappa(\hat\mu,\hat\sigma)$, $w^-$ is the drifted previous book, $c \ge 0$ is the
one-way cost, and $\lambda > 0$ is the risk-aversion coefficient.

Two geometries are used.

**Box.** $\mathcal{U}^{\text{box}}_\kappa = \{\mu : |\mu_i - \hat\mu_i| \le \kappa\hat\sigma_i
\ \forall i\}$. For $w \ge 0$,

$$
\Pi^{\text{box}}_\kappa(w;\hat\sigma) = \kappa \sum_i \hat\sigma_i w_i .
\tag{1}
$$

**Ellipsoid.** $\mathcal{U}^{\text{ell}}_\kappa = \{\mu : (\mu-\hat\mu)^\top
\Sigma_\mu^{-1}(\mu-\hat\mu) \le \kappa^2\}$ with $\Sigma_\mu = \operatorname{diag}(\hat\sigma_i^2)$.
The support function gives

$$
\Pi^{\text{ell}}_\kappa(w;\hat\sigma) = \kappa \left\lVert \operatorname{diag}(\hat\sigma) w
\right\rVert_2 .
\tag{2}
$$

Both are convex. (1) is linear; (2) is a second-order cone term.

---

## 3. Three results

### Proposition 1 (a box penalty acts only through the cross-sectional dispersion of $\hat\sigma$)

*If $\hat\sigma = s\mathbf{1}$ for some $s \ge 0$, then for every $\kappa \ge 0$ the optimal
set of (P) under the box geometry is identical to the optimal set at $\kappa = 0$. Moreover,
for a general $\hat\sigma$, the box penalty changes the objective only through the vector
$\hat\sigma - \bar\sigma\mathbf{1}$, where $\bar\sigma$ is any constant.*

*Proof.* For $w \in \mathcal{W}$, $\mathbf{1}^\top w = 1$, so
$\kappa \hat\sigma^\top w = \kappa s$ when $\hat\sigma = s\mathbf{1}$. The objective differs
from the $\kappa=0$ objective by the constant $-\kappa s$, so the argmax is unchanged. For
general $\hat\sigma$, write $\hat\sigma = \bar\sigma\mathbf{1} + (\hat\sigma -
\bar\sigma\mathbf{1})$; the first term contributes the constant $-\kappa\bar\sigma$ and the
second is the only decision-relevant part. $\square$

**Consequence.** A "distributionally robust" portfolio built on a box ambiguity set is not
robust to a common adverse shift of all mean forecasts when the book is fully invested and
long-only. The common shift cannot be hedged by changing weights, so it drops out of the
decision. The only channel is the *relative* uncertainty across assets.

**Consequence.** Reporting "DRO versus point estimate" without reporting the dispersion of
$\hat\sigma$ is uninterpretable. The natural scale-free summary is the activation ratio

$$
A(\kappa) = \kappa \cdot \frac{\operatorname{sd}_{xs}(\hat\sigma)}
{\operatorname{sd}_{xs}(\hat\mu)} ,
\tag{3}
$$

where $\operatorname{sd}_{xs}$ is the cross-sectional standard deviation. $A=0$ means the
penalty cannot reorder any pair of assets; $A=1$ means it shifts the score by one signal
standard deviation. The v1 run has $A(1) \approx 0.5$, so the penalty was **not** vacuous.
That distinction matters: a null result from an inactive penalty is uninformative, while a
null result from an active penalty is evidence about the mechanism.

### Proposition 2 (a symmetric scale penalty is a mean-preserving spread of the score)

*Consider a pair of assets with latent mean difference $\Delta = \mu_i - \mu_j$ and estimate
$\hat\Delta = \Delta + \varepsilon$, $\mathbb{E}[\varepsilon]=0$,
$\operatorname{Var}(\varepsilon)=\tau^2$. Let $\delta = \hat\sigma_i - \hat\sigma_j$ be
treated as fixed. The box score ranks the pair correctly with probability*

$$
p(\kappa \mid \delta) = \Phi\!\left(\frac{\Delta - \kappa\delta}{\tau}\right).
\tag{4}
$$

*Hence $\partial p/\partial\kappa = -(\delta/\tau)\varphi((\Delta-\kappa\delta)/\tau)$: the
penalty helps the pair if and only if $\delta$ has the opposite sign to $\Delta$ — the asset
with the higher true mean must have the lower uncertainty.*

*If $\delta$ is independent of $\Delta$ and symmetric about zero with variance $v$, then to
second order in $\kappa$*

$$
\mathbb{E}_\delta\left[p(\kappa\mid\delta)\right]
\;\approx\; \Phi\!\left(\frac{\Delta}{\tau}\right)
\;+\; \frac{\kappa^2 v}{2\tau^2}\,
\Phi''\!\left(\frac{\Delta}{\tau}\right)
\;\le\; \Phi\!\left(\frac{\Delta}{\tau}\right)
\quad\text{for } \Delta>0,
\tag{5}
$$

*because $\Phi''(z) = -z\varphi(z) < 0$ for $z>0$. An uninformative symmetric scale penalty
therefore weakly **reduces** ranking accuracy; it is an added noise term, not a shrinkage of
the error.*

**Consequence.** The relevant diagnostic is not the calibration of $\hat\sigma$ but its
cross-sectional *alignment* with the signed forecast error. Define

$$
a_t = \operatorname{corr}_{xs}\!\left(\hat\mu_t, \hat\sigma_t\right).
\tag{6}
$$

If $a_t \approx 0$ on average, the box penalty cannot improve the ranking, and (5) predicts a
mild degradation. If $a_t < 0$ systematically, it can. The audit reports $a_t$ per date.

**Why this is not obvious from the forecast literature.** A well-calibrated predictive
interval says how large the error is, not which way it points. Penalizing $\hat\mu$ by
$\hat\sigma$ treats a *scale* estimate as if it were a *location* correction. For a symmetric
error law, the Bayes-optimal point forecast of the mean is $\hat\mu$, not
$\hat\mu - \kappa\hat\sigma$. The box penalty is a conservative decision rule, and conservatism
has to be justified by the asymmetry of the loss, not by an expectation that the mean is
lower.

### Proposition 3 (in the cap-active regime the decision is a selection, and its reliability is governed by the boundary gap)

*Suppose the cap binds on at least $k = \lceil 1/u \rceil$ assets and the CVaR term is
locally linear with per-asset marginal $\gamma_i$ (a fixed active scenario set). Then (P) is a
linear program with objective coefficient $c_i = \hat\mu_i - \kappa\hat\sigma_i - \lambda\gamma_i$.
The optimal solution is a vertex: $w_i = u$ on the $k$ assets with the largest $c_i$, zero
elsewhere (up to one fractional asset). Consequently:*

*(i) the decision depends on the **ordering** of $c$, not on its levels;*

*(ii) the decision map is discontinuous in $\hat\mu$: a perturbation that swaps the $k$-th and
$(k+1)$-th coefficient changes the book by $u$ in two assets, a one-way divergence of $u$;*

*(iii) the probability of such a swap under forecast noise is a decreasing function of the
standardized boundary gap*

$$
g_k = \frac{c_{(k)} - c_{(k+1)}}{\operatorname{sd}_{xs}(c)} .
\tag{7}
$$

*Proof.* (i)–(ii): the feasible set is a polytope and the objective is linear; an optimal
vertex is determined by the ordering of the reduced costs. (iii): a swap requires the noise
in $c_{(k)} - c_{(k+1)}$ to exceed the gap; for any noise law with a decreasing survival
function, that probability is decreasing in $g_k$. $\square$

**Consequence.** In this regime the *average* IC is the wrong diagnostic. What matters is the
gap at the cut. A model can have a positive average IC and a boundary gap that is pure noise;
it will then churn the selected set without improving it.

**Consequence.** It also explains why the uncertainty layer looked inert at the portfolio
level while being active at the weight level. The box penalty reorders assets near the cut,
which changes membership, but (5) says the reordering is uninformative, so the changed
membership has no expected return consequence. Decision divergence and performance
divergence are different objects.

---

## 4. Decision-level metrics

All metrics are computed per rebalance date and then aggregated with a block-aware bootstrap
(mean block length 6 months; see `src/epistemic_dro/bootstrap.py`).

| Quantity | Definition | Reading |
|---|---|---|
| Activation ratio $A$ | Eq. (3) | 0 = penalty inactive; 1 = penalty as large as the signal |
| Penalty strength | $\Pi_\kappa(w;\hat\sigma) / \operatorname{sd}_{xs}(\hat\mu)$ | Geometry-agnostic; match this, not $\kappa$, to compare box and ellipsoid |
| Alignment $a$ | Eq. (6) | Sign and size of the uncertainty/forecast relation |
| Decision divergence | $\tfrac12\lVert w - w^{(0)}\rVert_1$ | Fraction of the book changed by the penalty |
| Stability divergence | Mean pairwise $\tfrac12\lVert w^{(b)} - w^{(b')}\rVert_1$ over bootstrap forecasts $b$ | Decision noise attributable to forecast-estimation error |
| Selected-set overlap | Mean pairwise Jaccard of the held sets | 1 = identical holdings |
| Boundary gap $g_k$ | Eq. (7) | Proximity of the selection cut to a tie |
| Score IC | $\operatorname{Spearman}(s_t, r_{t+1})$ | Does the robust score rank next-month returns? |
| Top-$k$ spread | $\overline{r}_{\text{top-}k} - \overline{r}_{\text{rest}}$ | Does the selected set beat the rest? |

**Reliability is two-dimensional.** Stability without informativeness is inertia; a rule that
always holds the same book is perfectly stable and possibly worthless. Informativeness
without stability is noise-chasing. A decision is reliable only if both are adequate, and the
paper reports both rather than collapsing them into one number.

---

## 5. What would refute these results

| Claim | Falsifier |
|---|---|
| Box penalty is invariant to constant $\hat\sigma$ (Prop. 1) | An exact numerical counterexample. The audit checks this on real data; the test suite checks it on synthetic data. |
| Symmetric scale penalty weakly reduces ranking accuracy (Prop. 2) | A systematic positive $\Delta$IC at $\kappa>0$ with $a_t \approx 0$. The audit tests this directly on the realized next-month cross-section. |
| Cap-active regime is a selection rule (Prop. 3) | A solution that is interior in most assets, or a cap that does not bind. The audit reports the share of the book at the cap. |
| Alignment governs the sign of the effect | A positive $\Delta$IC concentrated in dates with $a_t > 0$. The audit can split by the sign of $a_t$. |

The propositions are conditional statements about the decision map. They do not assert that
no uncertainty method can work, only that *this* class of penalty, applied to *this* class of
decision, has a signed and testable effect.

---

## 6. Relation to the frozen v1 hypothesis

The v1 protocol fixed H1 (tail improvement), H2 (Sharpe non-inferiority), and H3 (uncertainty
ablation) before the analysis. This document does not change them. It adds the decision-level
analysis that the protocol did not specify, and it labels that addition as post-hoc in the
paper.

The mapping is:

- H3 asked whether switching the penalty on changes the tail metrics. The decision-level
  analogue asks whether it changes the *ranking*, which is the channel through which it could
  change anything. The audit is better *scaled*: 179 cross-sections $\times$ ~70 assets rather
  than 179 portfolio returns. It is not automatically better powered. The validation-adequacy
  analysis reports the MDE and power of each endpoint. At the observed effect the rank-IC
  endpoint has about 31% power and the top-$k$ endpoint about 10%; the ellipsoidal stability
  endpoint at $\kappa=20$ is the one adequately powered decision effect. See
  `docs/22_model_risk_validation.md` §6.
- H1 asked whether the penalty improves drawdown by 20% relative. The audit adds the
  minimum detectable effect of that test, so the reader can see whether a failure is evidence
  of absence or absence of evidence.

---

## 7. Scope and limitations

- The ambiguity set is over the **mean**. A Wasserstein ball over the return distribution
  defines a different decision problem, and Proposition 1 does not apply to it.
- The ellipsoid uses a diagonal $\Sigma_\mu$. A full covariance of forecast errors would be
  more expressive and much harder to estimate from 60 monthly observations; the diagonal
  choice is the parsimonious one and is stated as a limitation, not a result.
- Proposition 3 is local: the CVaR marginal $\gamma$ depends on $w$, so the argument holds on
  each region of a fixed active scenario set. The decision is piecewise-linear in $\hat\mu$,
  not globally linear.
- The propositions treat $\hat\sigma$ as fixed. In reality $\hat\sigma$ is estimated, with
  its own sampling error, which adds a second source of decision noise. The audit measures
  the total decision dispersion across bootstrap forecasts, so this is captured empirically
  even though the propositions abstract from it.
- Nothing here is a claim about live trading, market impact, or capacity.
