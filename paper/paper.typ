#import "generated/numbers.typ": *

#let fmt(x, digits) = {
  let s = str(calc.round(x, digits: digits))
  if s.len() > 0 and s.at(s.len() - 1) == "." { s = s.slice(0, s.len() - 1) }
  let parts = s.split(".")
  let out = if parts.len() == 1 {
    if digits == 0 { s } else { s + "." + "000000".slice(0, digits) }
  } else {
    let have = parts.at(1).len()
    if have < digits { s + "000000".slice(0, digits - have) } else { s }
  }
  out.replace("-", "−")
}
#let pct(x, digits) = fmt(x * 100, digits) + "%"
#let ci(low, high, digits) = "[" + fmt(low, digits) + ", " + fmt(high, digits) + "]"
#let pct_ci(low, high, digits) = "[" + pct(low, digits) + ", " + pct(high, digits) + "]"
#let flag(x) = if x >= 0.5 { "stable" } else { "scheme-dependent" }

#set document(
  title: "Robust to what?",
  author: "Ken Ira Lacson Talingting",
  keywords: (
    "decision reliability",
    "distributionally robust optimization",
    "CVaR",
    "uncertainty",
    "negative result",
    "ETFs",
  ),
)
#set page(
  paper: "a4",
  margin: (top: 24mm, bottom: 22mm, x: 24mm),
  footer: context [
    #set text(size: 7.5pt, fill: luma(115))
    #grid(
      columns: (1fr, auto),
      [github.com/kira-ml/epistemic-dro · CC BY 4.0],
      align(right)[#counter(page).display("1")],
    )
  ],
)
#set text(font: "New Computer Modern", size: 10.4pt, lang: "en", hyphenate: true)
#set par(justify: true, leading: 0.68em, spacing: 1.0em)
#set heading(numbering: "1.1")
#show heading.where(level: 1): it => block(above: 1.5em, below: 0.5em)[
  #set text(size: 13pt, weight: "bold")
  #it
  #v(-0.3em)
  #line(length: 100%, stroke: 0.4pt + luma(170))
]
#show heading.where(level: 2): it => block(above: 1.2em, below: 0.35em)[
  #set text(size: 11pt, weight: "bold")
  #it
]
#set figure(numbering: "1")
#set math.equation(numbering: "(1)")
#set table(stroke: none, inset: (x: 4pt, y: 3pt))
#show figure.caption: it => block(width: 100%, above: 0.4em)[
  #set text(size: 8.6pt)
  #set par(justify: false, leading: 0.55em)
  #align(left, it)
]

// ---------------------------------------------------------------------------
// Front matter
// ---------------------------------------------------------------------------

#align(center)[
  #text(size: 20pt, weight: "bold")[Robust to what?]
  #v(0.25em)
  #text(size: 11pt)[
    Direction and power in uncertainty-aware portfolio decisions
  ]
  #v(0.85em)
  #text(size: 10pt)[Ken Ira Lacson Talingting]
  #v(0.10em)
  #text(size: 8.5pt, fill: luma(100))[Working paper v2 · November 2026]
]

#v(0.8em)

#block(
  width: 100%,
  fill: luma(246),
  stroke: 0.5pt + luma(200),
  inset: 9pt,
)[
  #set text(size: 9pt)
  #set par(leading: 0.62em)
  *Status: a methods study with a negative result, not a strategy.* The pre-registered portfolio tests were
  frozen before the analysis and are unchanged: the tail-improvement test and the uncertainty ablation fail,
  and the Sharpe non-inferiority guardrail passes. The new material is a post-hoc decision-level audit that
  explains the null and quantifies the power of the test that produced it. The 2025–2026 holdout was never
  touched. This is a study of 72 US-listed ETFs; it makes no alpha, stock-selection, causal, or
  live-deployment claim. Nothing here is investment advice. *Review status:* not peer-reviewed; one external
  reviewer with an applied-mathematics and machine-learning background provided comments. No finance or
  portfolio-risk referee has reviewed the paper.
]

#v(0.7em)

#block(inset: (left: 6pt, right: 6pt))[
  #set text(size: 9.5pt)
  #set par(leading: 0.64em)
  *Abstract.* Robust portfolio construction is sold as protection against estimation error. This paper
  shows that the protection is conditional in three ways that the literature rarely checks, and it measures
  all three on a frozen panel of 72 US-listed ETFs.

  *Direction.* A box ambiguity set over the mean penalizes each asset by its own uncertainty scale. For a
  long-only, fully invested book the penalty is invariant to any common shift of the forecasts, so it can
  only act through the cross-sectional dispersion of the scale; and because the scale is symmetric, it
  carries no information about the *sign* of the forecast error. We prove the invariance and the symmetry
  result. The v1 penalty is active — activation ratio #fmt(dec.A1, 2), changing #pct(dec.div1, 1) of the
  book per month — but the decision-relevant rank IC is flat in the radius, and the cross-sectional
  alignment between the forecast and its scale is #fmt(dec.align, 3), indistinguishable from zero. At the
  portfolio level it behaves like a low-volatility tilt: realized volatility falls from #pct(dec.vol0, 1)
  to #pct(dec.vol20, 1) while mean net return falls from #pct(dec.ret0, 1) to #pct(dec.ret20, 1), leaving
  the Sharpe flat. A matched trailing-volatility tilt reproduces that profile (Sharpe
  #fmt(dec.tilt_sharpe, 2), max drawdown #pct(dec.tilt_mdd, 1), CVaR #pct(dec.tilt_cvar, 2)) with less
  turnover, and the epistemic scale is only moderately related to volatility
  (#fmt(dec.corr_sigma_vol, 2) [#fmt(dec.corr_sigma_vol_lo, 2), #fmt(dec.corr_sigma_vol_hi, 2)]). Its
  ranking point estimate is larger than the tilt's, but the difference is not distinguishable from zero.
  The extra complexity bought decision churn, not decision quality.

  *Geometry.* An ellipsoidal ambiguity set charges concentration rather than per-asset ranking, is not
  invariant to a constant scale, and cuts decision dispersion across resampled forecasts from
  #fmt(dec.stab0, 3) to #fmt(dec.level_ell20, 3) at a radius where the Sharpe difference is not
  distinguishable from zero. The geometry of the ambiguity set determines what the decision can learn; the
  radius does not.

  *Power.* The pre-registered rule required the lower 90% confidence bound on the relative drawdown
  improvement to exceed 20%. That is a conjunction of an economic threshold and a statistical one, and at
  179 months it has roughly 5% power against a true 20% improvement: the design would need an effect near
  #pct(dec.mde_thr_block, 0) to pass. The verdict is unchanged under an iid bootstrap and under stationary
  block bootstraps at 3, 6, 12, and 24 months, so the failure is not a resampling artifact; it is a
  specification problem.

  The contribution is the audit: two diagnostics (activation and alignment), a geometry contrast, two
  propositions, one power calculation, and a decision-level endpoint that is better powered than the
  portfolio-level test it replaces.
]

#v(0.5em)

// ---------------------------------------------------------------------------
// 1
// ---------------------------------------------------------------------------

= The question

A standard pipeline predicts expected returns [10] and feeds the point estimates into an optimizer. The
optimizer concentrates in assets whose returns were overestimated — the error-maximization problem [1]. A
distributionally robust mean-CVaR optimizer [3–6] is supposed to shrink those bets, and an ML model that
reports *where* it is uncertain is supposed to tell the optimizer which bets to shrink.

That is the hypothesis. This paper is about why it did not hold on this data, and about what would have
had to be true for it to hold.

The v1 protocol asked a portfolio-level question: does an uncertainty-aware DRO improve the tail-risk/return
trade-off, net of costs, out of sample? It answered no. The tail-improvement test failed, the uncertainty
ablation failed, and the Sharpe non-inferiority guardrail passed. A negative result is a legitimate outcome,
and `docs/13_final_report.md` records it.

But a negative portfolio result admits two readings. Either the mechanism does not exist, or the experiment
could not see it. This paper separates them, and in doing so replaces a single null with a mechanism and a
measurement.

*The mechanism.* A box ambiguity set over the mean penalizes asset $i$ by $kappa sigma_i$. For a
long-only, fully invested book, a constant part of $sigma$ is absorbed by the budget constraint and drops
out of the decision (Proposition 1). What remains is a per-asset tilt whose sign is unrelated to the sign of
the forecast error, because $sigma_i$ is symmetric. A symmetric penalty is a mean-preserving spread of the
score, and a mean-preserving spread weakly reduces the probability of a correct ranking (Proposition 2). The
decision-level audit finds no gain, which is that bound seen at the level where the mechanism operates.

*The measurement.* The paper introduces two diagnostics that any uncertainty-aware portfolio study can
report: the *activation ratio* (how large the penalty is relative to the signal's cross-sectional
dispersion) and the *alignment* (the cross-sectional correlation between the forecast and its scale). It
also reports a *decision-level* endpoint — the rank IC and top-$k$ spread of the robust score — which is far
better powered than the portfolio-level test, because it uses 179 cross-sections of ~70 assets rather than
179 portfolio returns.

*The power problem.* The pre-registered rule was that the lower 90% bound of the relative max-drawdown
improvement must exceed 20%. That is not a test of a 20% improvement; it is a test that the improvement is at
least 20% *with 80% confidence*, which requires a true effect near #pct(dec.mde_thr_block, 0). The failure is
therefore partly a specification failure: the rule fused an economic threshold and a statistical one, and the
fusion made the test nearly impossible to pass. The same problem appeared in a different guise in two
subsequent attempts, where an information gate with no detectable power stopped the work before the holdout.

The two failures share a shape. A robustness claim needs a *direction* and an *instrument*. This study had a
penalty without direction and a gate without power, and it measured both.

// ---------------------------------------------------------------------------
// 2
// ---------------------------------------------------------------------------

= What reliability means

A forecast is judged by accuracy. A decision is judged by something else: it is a map from a noisy estimate
to an action, and its quality depends on where the estimate sits relative to the boundaries of the action
region. Two forecasts with the same IC can induce decisions with very different reliability.

The frozen v1 attempt used a box ambiguity set with a Ridge mean and a bootstrap scale. The audit keeps that
object fixed and adds a second geometry for contrast. The results below are conditional statements about
this class of decision; they are not a claim that no uncertainty method can work.

== Setup

At each rebalance there are $n$ assets and a decision set
$cal(W) = {w in RR^n : bold(1)^top w = 1, 0 <= w_i <= u}$, with cap $u$. The forecast is
$(hat(mu), hat(sigma))$, with $hat(sigma) >= 0$. The scenario matrix $R$ holds $T$ historical monthly
returns. The empirical CVaR at level $1 - alpha$ uses the Rockafellar–Uryasev representation [7]

$ "CVaR"_(1-alpha)(w) = min_tau [ tau + 1/((1-alpha)T) sum_(s=1)^T (-R_s^top w - tau)^+ ] , $

which is convex and positively homogeneous in $w$. The decision solves

$ max_(w in cal(W)) hat(mu)^top w - Pi_kappa(w; hat(sigma)) - lambda "CVaR"_(1-alpha)(w)
  - c ||w - w^-||_1 , $ <eq-decision>

with $Pi_kappa$ the worst-case expected-return loss over an ambiguity set, $w^-$ the drifted previous book,
and $c$ the one-way cost.

*Box.* $cal(U)^"box"_kappa = {mu : |mu_i - hat(mu)_i| <= kappa hat(sigma)_i}$. For $w >= 0$,

$ Pi^"box"_kappa (w; hat(sigma)) = kappa sum_i hat(sigma)_i w_i . $ <eq-box>

*Ellipsoid.* $cal(U)^"ell"_kappa = {mu : (mu - hat(mu))^top Sigma_mu^(-1) (mu - hat(mu)) <= kappa^2}$
with $Sigma_mu = "diag"(hat(sigma)_i^2)$. The support function gives [3, 4, 18]

$ Pi^"ell"_kappa (w; hat(sigma)) = kappa || "diag"(hat(sigma)) w ||_2 . $ <eq-ell>

Both are convex. @eq-box is linear; @eq-ell is a second-order cone term.

== Three results

#block(
  width: 100%,
  inset: (left: 8pt, right: 6pt),
  stroke: (left: 1.2pt + luma(120)),
)[
  *Proposition 1 (a box penalty acts only through the cross-sectional dispersion of the scale).* If
  $hat(sigma) = s bold(1)$ for some $s >= 0$, then for every $kappa >= 0$ the optimal set of
  @eq-decision under @eq-box is identical to the optimal set at $kappa = 0$. For a general $hat(sigma)$, the
  penalty changes the objective only through $hat(sigma) - macron(sigma)bold(1)$.

  _Proof._ For $w in cal(W)$, $bold(1)^top w = 1$, so $kappa hat(sigma)^top w = kappa s$ when
  $hat(sigma) = s bold(1)$. The objective differs from the $kappa = 0$ objective by the constant
  $-kappa s$, so the argmax is unchanged. Writing $hat(sigma) = macron(sigma)bold(1) + (hat(sigma) -
  macron(sigma)bold(1))$ gives the general statement.
]

The consequence is uncomfortable for the label. A "distributionally robust" portfolio built on a box
ambiguity set is *not* robust to a common adverse shift of all mean forecasts when the book is fully invested
and long-only. The common shift cannot be hedged by changing weights, so it drops out of the decision. The
only channel is the relative uncertainty across assets.

The natural scale-free summary is the *activation ratio*

$ A(kappa) = kappa dot ("sd"_"xs"(hat(sigma))) / ("sd"_"xs"(hat(mu))) , $ <eq-activation>

where $"sd"_"xs"$ is the cross-sectional standard deviation. $A = 0$ means the penalty cannot reorder any
pair of assets; $A = 1$ means it shifts the score by one signal standard deviation. The v1 run has
$A(1) = #fmt(dec.A1, 2)$ with a 90% block interval #ci(dec.A1_lo, dec.A1_hi, 2). The penalty was **not**
vacuous. That distinction matters: a null result from an inactive penalty is uninformative, while a null
result from an active penalty is evidence about the mechanism.

#block(
  width: 100%,
  inset: (left: 8pt, right: 6pt),
  stroke: (left: 1.2pt + luma(120)),
)[
  *Proposition 2 (a symmetric scale penalty is a mean-preserving spread of the score).* Consider a pair of
  assets with latent mean difference $Delta = mu_i - mu_j$ and estimate
  $hat(Delta) = Delta + epsilon$, with $EE[epsilon] = 0$ and $"Var"(epsilon) = tau^2$. Treat
  $delta = hat(sigma)_i - hat(sigma)_j$ as fixed. The box score ranks the pair correctly with probability

  $ p(kappa | delta) = Phi((Delta - kappa delta) / tau) . $ <eq-pair>

  Hence $partial p \/ partial kappa = -(delta \/ tau) phi((Delta - kappa delta) \/ tau)$: the penalty helps the
  pair if and only if $delta$ has the *opposite* sign to $Delta$. If $delta$ is independent of $Delta$ and
  symmetric about zero with variance $v$, then to second order in $kappa$,

  $ EE_delta[p(kappa | delta)] approx Phi(Delta \/ tau) + (kappa^2 v) / (2 tau^2) Phi''(Delta \/ tau)
    <= Phi(Delta \/ tau) quad "for" Delta > 0 , $ <eq-jensen>

  _because $Phi''(z) = -z phi(z) < 0$ for $z > 0$. An uninformative symmetric scale penalty therefore
  weakly reduces ranking accuracy; it is an added noise term, not a shrinkage of the error._
]

The relevant diagnostic is not the calibration of $hat(sigma)$ but its cross-sectional *alignment* with the
signed forecast error. Define

$ a_t = "corr"_"xs"(hat(mu)_t, hat(sigma)_t) . $ <eq-alignment>

If $a_t approx 0$ on average, @eq-jensen gives no systematic gain, and the second-order loss it predicts may
be too small to detect. The sign of $partial p \/ partial kappa$ is then not systematically favourable.

The result is easy to miss because a well-calibrated interval says how *large* the error is, not which way
it points. Penalizing $hat(mu)$ by $hat(sigma)$ treats a scale estimate as if it were a location correction.
For a symmetric error law the Bayes-optimal point forecast of the mean is $hat(mu)$, not
$hat(mu) - kappa hat(sigma)$. The box penalty is a conservative decision rule, and conservatism has to be
justified by the asymmetry of the loss, not by an expectation that the mean is lower.

#block(
  width: 100%,
  inset: (left: 8pt, right: 6pt),
  stroke: (left: 1.2pt + luma(120)),
)[
  *Proposition 3 (in the cap-active regime the decision is a selection).* Suppose the cap binds on at least
  $k = ceil(1 \/ u)$ assets and the CVaR term is locally linear with per-asset marginal $gamma_i$ (a fixed
  active scenario set). Then @eq-decision is a linear program with coefficient
  $c_i = hat(mu)_i - kappa hat(sigma)_i - lambda gamma_i$. The optimal solution is a vertex: $w_i = u$ on the
  $k$ assets with the largest $c_i$, zero elsewhere, up to one fractional asset. Consequently:

  + the decision depends on the *ordering* of $c$, not its levels;
  + the decision map is discontinuous in $hat(mu)$: a perturbation that swaps the $k$-th and $(k+1)$-th
    coefficient changes the book by $u$ in two assets;
  + the probability of such a swap under forecast noise is decreasing in the standardized boundary gap
    $g_k = (c_((k)) - c_((k+1))) \/ "sd"_"xs"(c)$.
]

In this regime the average IC is the wrong diagnostic. What matters is the gap at the cut. A model can have
a positive average IC and a boundary gap that is pure noise; it will then churn the selected set without
improving it. The propositions are proved in full in `docs/21_decision_reliability.md`.

== What the audit measures

All quantities are computed per rebalance date and aggregated with a stationary block bootstrap of the mean
(mean block length 6 months, 2000 repetitions). The block scheme is the default because max drawdown is a
path functional and an iid resample of months destroys the clustering that creates it.

#figure(
  table(
    columns: (1.25fr, 2.2fr, 2.0fr),
    align: (left, left, left),
    inset: (x: 4pt, y: 3.5pt),
    stroke: none,
    table.hline(stroke: 0.8pt),
    table.header([*Quantity*], [*Definition*], [*Reading*]),
    table.hline(stroke: 0.4pt),
    [Activation $A$], [@eq-activation], [0 = inactive; 1 = as large as the signal],
    [Penalty strength], [$Pi_kappa(w; hat(sigma)) \/ "sd"_"xs"(hat(mu))$], [Geometry-agnostic; match this, not $kappa$],
    [Alignment $a$], [@eq-alignment], [Sign and size of the uncertainty/forecast relation],
    [Decision divergence], [$1/2 ||w - w^((0))||_1$], [Fraction of the book changed by the penalty],
    [Stability divergence], [mean pairwise divergence over bootstrap forecasts], [Decision noise from forecast estimation],
    [Boundary gap $g_k$], [standardized $k$-th vs $(k+1)$-th score], [Proximity of the cut to a tie],
    [Score IC], [$"Spearman"(s_t, r_(t+1))$], [Does the robust score rank next-month returns?],
    table.hline(stroke: 0.8pt),
  ),
  caption: [Decision-level diagnostics. Reliability is two-dimensional: stability without informativeness is inertia, and informativeness without stability is noise-chasing.],
  numbering: none,
)

// ---------------------------------------------------------------------------
// 3
// ---------------------------------------------------------------------------

= Apparatus

*Data.* Two frozen snapshots of the same 72 current-listed equity ETFs. The 2024-12 snapshot carries the v1
diagnostics; a 2026-11 snapshot (data through 2026-10) carries the portfolio run, restricted to 2010–2024,
and the v2/v3 development runs. Every development run stops at 2024-11, so the 2025–2026 holdout is
untouched. Prices are Yahoo adjusted total returns; the risk-free rate is FRED `TB3MS`; factors are the Ken
French three-factor and momentum series [8, 9]. The universe is point-in-time: an ETF enters only on or after
its first-trade date, with at least 36 months of history, a \$5 price floor, and \$1M average daily dollar
volume. Breadth is 68+ ETFs in every 2010+ month. The snapshot is current-listed, so closed funds are
omitted; no survivorship-free claim is made.

*Features and model.* Thirteen lagged ETF features: momentum at 1/3/6/12 months, volatility at 3/12 months,
12-month max drawdown, 12-month dollar volume, 36-month beta, and four factor exposures. Every feature at
month-end $t$ uses only data timestamped at or before $t$. The forecast is a Ridge regression [11] on
standardized features, fitted monthly on a rolling 60-month window. `sigma` is the standard deviation of the
fitted mean across five date-block bootstrap resamples. That is an estimate of the *sampling* dispersion of
the forecast, not of the conditional return distribution, and the paper keeps that object fixed.

*Protocol.* Monthly walk-forward, 60-month training window, one-month purge, 12-month test window [16]. No
random splits. Long-only, sum to one, 5% cap, 10 bps one-way costs, with 5/20/50 bps sensitivity. Net Sharpe
is the primary metric; max drawdown and CVaR95 are guardrails. The solver is CLARABEL; a solver failure is
fatal, with no equal-weight fallback.

*What is pre-registered and what is not.* The portfolio tests H1 (tail improvement), H2 (Sharpe
non-inferiority), and H3 (uncertainty ablation) were frozen before the v1 analysis and are unchanged. The
decision-level audit, the ellipsoidal comparator, the block-bootstrap stress test, and the power calculation
were designed after the v1 result was known. They are labelled post-hoc wherever they appear, and they
explain the pre-registered result rather than replacing it.

// ---------------------------------------------------------------------------
// 4
// ---------------------------------------------------------------------------

= The penalty was active

The first possible explanation of the null is that the ambiguity radius was too small to matter. It is not.
Table @tab-active reports the activation and the decision divergence for the box geometry.

#figure(
  table(
    columns: (auto, auto, auto, auto, auto),
    align: (right, right, right, right, right),
    inset: 5pt,
    stroke: none,
    table.hline(stroke: 0.8pt),
    table.header([*$kappa$*], [*Activation $A$*], [*Penalty strength*], [*Divergence from $kappa=0$*], [*Ann. turnover*]),
    table.hline(stroke: 0.4pt),
    [0], [0.00], [0.00], [0.00], [#fmt(dec.turn0, 2)],
    [1], [#fmt(dec.A1, 2)], [#fmt(dec.pen1, 2)], [#fmt(dec.div1, 3)], [#fmt(dec.turn1, 2)],
    [5], [#fmt(dec.A5, 2)], [#fmt(dec.pen5, 2)], [#fmt(dec.div5, 3)], [#fmt(dec.turn5, 2)],
    table.hline(stroke: 0.8pt),
  ),
  caption: [Box geometry, 2010–2024, 179 monthly rebalances, 13-feature Ridge, five date-block bootstrap draws. Activation is the cross-sectional penalty dispersion relative to the signal. Penalty strength is the realized penalty of the book in signal standard deviations. Divergence is the one-way share of the book that differs from the zero-radius decision.],
) <tab-active>

At $kappa = 1$ the penalty shifts the score by #fmt(dec.A1, 2) cross-sectional standard deviations and
changes #pct(dec.div1, 1) of the book per month; at $kappa = 5$ it changes #pct(dec.div5, 1). The
optimizer is a cap-active selector: roughly eighteen of the twenty-one held names sit at the 5% cap. A
penalty of this size therefore reorders assets near the selection cut and swaps names in and out. The
mechanism had room to work.

That kills the simplest critique — "the robustification was a no-op" — and makes the null more interesting.
The v1 experiment did not fail because nothing happened. It failed because what happened did not help.

// ---------------------------------------------------------------------------
// 5
// ---------------------------------------------------------------------------

= The penalty had no direction

The scale is symmetric. A high `sigma` says the forecast is imprecise, not that it is too high. If the
penalty is to improve a ranking, the assets with the highest predicted returns must have the lowest
uncertainty, so that the penalty corrects the ranking in the right direction (@eq-pair). That is an
empirical question, and the answer on this data is no.

The mean cross-sectional alignment is #fmt(dec.align, 3) with a 90% block interval
#ci(dec.align_lo, dec.align_hi, 3); the mean absolute alignment is #fmt(dec.align_abs, 2). The date-level
correlation swings between roughly $-0.8$ and $+0.7$ and changes sign from month to month. There is no
stable relation between the forecast and its scale for the penalty to exploit.

@eq-jensen predicts that the sign of the effect is set by that alignment. Table @tab-ic reports the
decision-level test.

#figure(
  table(
    columns: (auto, auto, auto, auto),
    align: (right, right, right, right),
    inset: 5pt,
    stroke: none,
    table.hline(stroke: 0.8pt),
    table.header([*$kappa$*], [*Mean rank IC*], [*$Delta$IC vs $kappa=0$*], [*90% block CI*]),
    table.hline(stroke: 0.4pt),
    [0], [#fmt(dec.ic0, 4)], [—], [—],
    [1], [#fmt(dec.ic1, 4)], [#fmt(dec.dic1, 4)], [#ci(dec.dic1_lo, dec.dic1_hi, 4)],
    [2], [#fmt(dec.ic2, 4)], [#fmt(dec.dic2, 4)], [#ci(dec.dic2_lo, dec.dic2_hi, 4)],
    [5], [#fmt(dec.ic5, 4)], [#fmt(dec.dic5, 4)], [#ci(dec.dic5_lo, dec.dic5_hi, 4)],
    [10], [#fmt(dec.ic10, 4)], [#fmt(dec.dic10, 4)], [#ci(dec.dic10_lo, dec.dic10_hi, 4)],
    table.hline(stroke: 0.8pt),
  ),
  caption: [Rank IC of the robust score $hat(mu) - kappa hat(sigma)$ against next-month realized return, 179 cross-sections. The paired differences are computed date by date and aggregated with a stationary block bootstrap (mean block 6). A positive $Delta$IC would mean the penalty improved the ranking.],
) <tab-ic>

The result is a null, not a degradation. Every point estimate is small and positive, and every interval
includes zero: the paired difference is #fmt(dec.dic1, 4) at $kappa = 1$ ($t = #fmt(dec.dic1_t, 2)$) and
#fmt(dec.dic5, 4) at $kappa = 5$. That is what "no directional information" looks like when the effect is
small relative to noise. The score is perturbed; the perturbation is orthogonal to the realized ordering.

@eq-jensen also makes a signed prediction. Splitting the dates by the sign of the alignment, the paired
$Delta$IC is #fmt(dec.split_neg, 4) on the #fmt(dec.split_dates_neg, 0) dates with negative alignment and
#fmt(dec.split_pos, 4) on the #fmt(dec.split_dates_pos, 0) dates with positive alignment; the difference is
#fmt(dec.split_diff, 4), and the Spearman correlation between $Delta$IC and the alignment is
#fmt(dec.corr_dic_align, 2). The point estimate has the sign the proposition predicts and is far too small
to be distinguished from zero. The data cannot confirm the signed channel; it can only rule out a large
one.

The decision-relevant version of the test agrees. The top-$k$ spread of the selected set is
#fmt(dec.tks0, 4) per month at $kappa = 0$ and #fmt(dec.tks1, 4) at $kappa = 1$. The penalty does not
improve the set the optimizer actually holds.

== What the radius actually does

If the penalty does not change the ranking, why do the tail metrics improve at large radii? Because
subtracting a scale that is correlated with volatility tilts the book toward low-volatility assets. That is
a well-known risk-reduction trade, and it is visible in the realized moments.

#figure(
  table(
    columns: (auto, auto, auto, auto, auto, auto),
    align: (right, right, right, right, right, right),
    inset: 5pt,
    stroke: none,
    table.hline(stroke: 0.8pt),
    table.header([*$kappa$*], [*Realized vol*], [*Mean net return*], [*Net Sharpe*], [*Max DD*], [*Turnover*]),
    table.hline(stroke: 0.4pt),
    [0], [#pct(dec.vol0, 1)], [#pct(dec.ret0, 1)], [#fmt(dec.sharpe0, 3)], [#pct(dec.mdd0, 1)], [#fmt(dec.turn0, 2)],
    [1], [#pct(dec.vol1, 1)], [#pct(dec.ret1, 1)], [#fmt(dec.sharpe1, 3)], [#pct(dec.mdd1, 1)], [#fmt(dec.turn1, 2)],
    [5], [#pct(dec.vol5, 1)], [#pct(dec.ret5, 1)], [#fmt(dec.sharpe5, 3)], [#pct(dec.mdd5, 1)], [#fmt(dec.turn5, 2)],
    [20], [#pct(dec.vol20, 1)], [#pct(dec.ret20, 1)], [#fmt(dec.sharpe20, 3)], [#pct(dec.mdd20, 1)], [#fmt(dec.turn20, 2)],
    table.hline(stroke: 0.8pt),
  ),
  caption: [What the box radius does to the book, 2010–2024. Realized volatility and mean net return are annualized from the monthly net series. The radius lowers volatility and return together, leaves the Sharpe flat, and pays for the drawdown reduction with turnover.],
) <tab-tilt>

Realized volatility falls from #pct(dec.vol0, 1) to #pct(dec.vol20, 1) and mean net return falls from
#pct(dec.ret0, 1) to #pct(dec.ret20, 1). The Sharpe is flat. The drawdown improvement at $kappa = 20$ is
#pct(dec.dmdd20, 1) with a 90% interval #pct_ci(dec.dmdd20_lo, dec.dmdd20_hi, 1), and the annualized turnover is
#fmt(dec.turn20, 1) times the zero-radius book.

Is the tilt specifically *epistemic*? To test that, we replaced the bootstrap scale with trailing 36-month
volatility at each rebalance, rescaled so its cross-sectional mean equals the mean of $hat(sigma)$. The
rescaling matches average penalty strength; the two scales are in different units, so comparing them at the
same $kappa$ would be meaningless.

#figure(
  table(
    columns: (1.2fr, auto, auto, auto, auto, auto, auto, auto),
    align: (left, right, right, right, right, right, right, right),
    inset: 5pt,
    stroke: none,
    table.hline(stroke: 0.8pt),
    table.header([*Scale*], [*Score IC*], [*$Delta$IC*], [*Book changed*], [*Turnover*], [*Sharpe*], [*Max DD*], [*CVaR95*]),
    table.hline(stroke: 0.4pt),
    [none ($kappa=0$)], [#fmt(dec.ic0, 4)], [—], [0.0%], [#fmt(dec.turn0, 2)], [#fmt(dec.sharpe0, 3)], [#pct(dec.mdd0, 1)], [#pct(dec.cvar0, 2)],
    [bootstrap $hat(sigma)$], [#fmt(dec.ic1, 4)], [#fmt(dec.dic1, 4)], [#pct(dec.div1, 1)], [#fmt(dec.turn1, 2)], [#fmt(dec.sharpe1, 3)], [#pct(dec.mdd1, 1)], [#pct(dec.cvar1, 2)],
    [trailing vol], [#fmt(dec.tilt_ic, 4)], [#fmt(dec.tilt_dic, 4)], [#pct(dec.tilt_div, 1)], [#fmt(dec.tilt_turn, 2)], [#fmt(dec.tilt_sharpe, 3)], [#pct(dec.tilt_mdd, 1)], [#pct(dec.tilt_cvar, 2)],
    table.hline(stroke: 0.8pt),
  ),
  caption: [The direct comparator at $kappa = 1$. The trailing-volatility column uses 36-month realized volatility rescaled to the mean of $hat(sigma)$, so the average penalty strength matches. Score IC is the rank IC of the penalized score; $Delta$IC is its paired change against the unpenalized score.],
) <tab-comparator>

The trailing-volatility tilt reproduces the portfolio profile: Sharpe #fmt(dec.tilt_sharpe, 3) against
#fmt(dec.sharpe1, 3), max drawdown #pct(dec.tilt_mdd, 1) against #pct(dec.mdd1, 1), CVaR
#pct(dec.tilt_cvar, 2) against #pct(dec.cvar1, 2), and it reaches that profile with lower turnover
(#fmt(dec.tilt_turn, 2) against #fmt(dec.turn1, 2)) and less of the book changed (#pct(dec.tilt_div, 1)
against #pct(dec.div1, 1)). The epistemic scale is not merely volatility: the cross-sectional correlation is
#fmt(dec.corr_sigma_vol, 2) #ci(dec.corr_sigma_vol_lo, dec.corr_sigma_vol_hi, 2). Its ranking point estimate
is also larger (#fmt(dec.dic1, 4) against #fmt(dec.tilt_dic, 4)). But neither difference is distinguishable
from zero: the $Delta$IC difference is #fmt(dec.epi_minus_tilt_ic, 4) #ci(dec.epi_minus_tilt_ic_lo, dec.epi_minus_tilt_ic_hi, 4),
the Sharpe difference is #fmt(dec.epi_vs_tilt_sharpe, 3) #ci(dec.epi_vs_tilt_sharpe_lo, dec.epi_vs_tilt_sharpe_hi, 3),
and the drawdown difference is #pct(dec.epi_vs_tilt_mdd, 1) #pct_ci(dec.epi_vs_tilt_mdd_lo, dec.epi_vs_tilt_mdd_hi, 1).

The reading is a parsimony result, not an alpha result. A model-free scale reaches the same portfolio
outcome with less trading. The extra structure in $hat(sigma)$ is visible in the ranking point estimate but
does not survive the translation into a capped, fully invested book. That is the decision-reliability
failure in its precise form: the signal was active, not directional enough to matter, and not better than a
simpler scale.

// ---------------------------------------------------------------------------
// 6
// ---------------------------------------------------------------------------

= The decision changed; the outcome did not

If the penalty changes #pct(dec.div1, 1) of the book per month without changing the ordering, the portfolio
result should be flat. It is. Table @tab-perf reports the pre-registered comparison.

#figure(
  table(
    columns: (1.5fr, auto, auto, auto, auto),
    align: (left, right, right, right, right),
    inset: 5pt,
    stroke: none,
    table.hline(stroke: 0.8pt),
    table.header([*Strategy*], [*Net Sharpe*], [*Max DD*], [*CVaR95*], [*Turnover*]),
    table.hline(stroke: 0.4pt),
    [M1 uncertainty ($kappa=1$)], [#fmt(v1.m1.sharpe, 3)], [#pct(v1.m1.mdd, 2)], [#pct(v1.m1.cvar, 2)], [#fmt(v1.m1.turnover, 2)],
    [B5 point estimate], [#fmt(v1.b5.sharpe, 3)], [#pct(v1.b5.mdd, 2)], [#pct(v1.b5.cvar, 2)], [#fmt(v1.b5.turnover, 2)],
    [1/N], [#fmt(v1.b1.sharpe, 3)], [#pct(v1.b1.mdd, 2)], [#pct(v1.b1.cvar, 2)], [#fmt(v1.b1.turnover, 2)],
    table.hline(stroke: 0.8pt),
  ),
  caption: [Pre-registered v1 comparison, 2010–2024, 179 months, net of 10 bps. B5 uses zero sigma; with zero sigma it is mathematically identical to CVaR-only, so the DRO-versus-no-DRO leg is uninformative. The relevant comparison is M1 versus B5.],
) <tab-perf>

The uncertainty layer changes the decision and not the outcome. The pre-registered tests say so directly:
H1 fails (relative max-drawdown difference #pct(v1_boot.rel_mdd_point, 1), 90% CI
#pct_ci(v1_boot.rel_mdd_ci.at(0), v1_boot.rel_mdd_ci.at(1), 1)); H3 fails (the ablation is within noise); H2
passes its 0.20 non-inferiority margin (Sharpe difference #fmt(v1_boot.sharpe_diff, 3), 90% CI
#ci(v1_boot.sharpe_ci.at(0), v1_boot.sharpe_ci.at(1), 3)). Passing H2 is not evidence of improvement; it is
evidence that the strategy was not materially worse.

The one positive secondary result is that the DRO/CVaR optimizer beats 1/N on Sharpe and CVaR95. That is
the optimizer, not the uncertainty layer, and the paper does not claim otherwise.

== Stability is a different question

A natural defence of the uncertainty layer is that it should at least make the decision *more stable*: if
the scale is large, the optimizer should rely less on the forecast. The audit tests this directly by
re-solving under each of the five bootstrap forecast draws and measuring the dispersion of the resulting
books.

The box penalty does not reliably reduce decision dispersion. At $kappa = 0$ the mean pairwise divergence
across bootstrap draws is #fmt(dec.stab0, 3); at $kappa = 1$ it changes by #fmt(dec.dstab1, 3) with a 90%
interval #ci(dec.dstab1_lo, dec.dstab1_hi, 3); at $kappa = 5$ by #fmt(dec.dstab5, 3) with an interval
#ci(dec.dstab5_lo, dec.dstab5_hi, 3). The interval includes zero at $kappa = 1$ and touches it at
$kappa = 5$. The penalty compresses or expands the score but does not shrink the noise in it, which is what
@eq-jensen and Proposition 3 imply. Stability and shrinkage are different operations, and a scale penalty
performs only the second.

The ellipsoidal geometry behaves differently. Because it charges concentration, it pushes the book toward a
smoother allocation, and a smoother allocation is less sensitive to which asset sits at the selection cut.
Its decision-dispersion change is #fmt(dec.dstab_ell5, 3) at $kappa = 5$ (90% interval
#ci(dec.dstab_ell5_lo, dec.dstab_ell5_hi, 3)) and #fmt(dec.dstab_ell20, 3) at $kappa = 20$ (interval
#ci(dec.dstab_ell20_lo, dec.dstab_ell20_hi, 3)). Both exclude zero. Selected-set overlap with the
zero-radius book rises from #fmt(dec.ovl_ell0, 2) to #fmt(dec.ovl_ell20, 2). At $kappa = 20$ the Sharpe
difference is #fmt(dec.ell_sharpe_diff20, 3) with a 90% interval
#ci(dec.ell_sharpe_diff20_lo, dec.ell_sharpe_diff20_hi, 3), so the stability gain is not distinguishable
from free.

This is the most useful constructive result in the paper: if the goal is decision reliability, the geometry
of the ambiguity set matters more than its radius. A ranking penalty changes *which* assets are at the cut
without reducing the noise at the cut; a concentration penalty changes the *shape* of the book, and the
shape is what makes the decision sensitive to forecast noise. The ellipsoidal variant is reported as a
diagnostic comparator, not as a strategy: it is not tuned, and its net Sharpe at $kappa = 5$
(#fmt(dec.ell_sharpe5, 3)) is not offered as an improvement.

#figure(
  image("figures/reliability_frontier.png", width: 100%),
  caption: [Decision divergence and decision dispersion against penalty strength. Left: the one-way share of the book that differs from the zero-radius decision, as a function of the realized penalty of the book in signal standard deviations. At equal penalty strength the ellipsoid changes more of the book, because its penalty is second-order in weights while the box's is first-order. Right: change in mean pairwise dispersion across the five bootstrap forecasts, with 90% block intervals. The box penalty's interval includes zero; the ellipsoidal, concentration-based penalty's does not.],
) <fig-reliability>

// ---------------------------------------------------------------------------
// 7
// ---------------------------------------------------------------------------

= The gate was mis-specified

A negative result is only as good as the test that produced it. The v1 tail test required two things at
once: a relative max-drawdown improvement of at least 20%, and a lower 90% confidence bound above 20%. The
second is much stronger than the first.

For a one-sided lower-bound test with standard error $s$, the effect a design finds with 80% power is
$theta_"MDE" = theta_0 + (z_(0.95) + z_(0.80)) s$. With the observed sampling error, a true 20% improvement
has roughly 5% power; the design would need a true effect near #pct(dec.mde_thr_block, 0). The observed
effect is #pct(v1_boot.rel_mdd_point, 1). The test did not fail because the effect was absent; it failed
because the rule asked for a larger effect than the design could resolve.

Is the verdict an artifact of the resampling scheme? No. Table @tab-boot repeats the comparison under the
published iid bootstrap and under stationary block bootstraps at 3, 6, 12, and 24 months.

#figure(
  table(
    columns: (auto, auto, auto, auto, auto),
    align: (right, right, right, right, right),
    inset: 5pt,
    stroke: none,
    table.hline(stroke: 0.8pt),
    table.header([*Scheme*], [*Relative MDD*], [*90% CI low*], [*90% CI high*], [*MDE for 20%*]),
    table.hline(stroke: 0.4pt),
    [iid], [#pct(dec.relmdd_iid, 1)], [#pct(dec.relmdd_low_iid, 1)], [#pct(dec.relmdd_high_iid, 1)], [#pct(dec.mde_thr_iid, 0)],
    [block 3], [#pct(dec.relmdd_b3, 1)], [#pct(dec.relmdd_low_b3, 1)], [#pct(dec.relmdd_high_b3, 1)], [#pct(dec.mde_thr_b3, 0)],
    [block 6], [#pct(dec.relmdd_b6, 1)], [#pct(dec.relmdd_low_b6, 1)], [#pct(dec.relmdd_high_b6, 1)], [#pct(dec.mde_thr_b6, 0)],
    [block 12], [#pct(dec.relmdd_b12, 1)], [#pct(dec.relmdd_low_b12, 1)], [#pct(dec.relmdd_high_b12, 1)], [#pct(dec.mde_thr_b12, 0)],
    [block 24], [#pct(dec.relmdd_b24, 1)], [#pct(dec.relmdd_low_b24, 1)], [#pct(dec.relmdd_high_b24, 1)], [#pct(dec.mde_thr_b24, 0)],
    table.hline(stroke: 0.8pt),
  ),
  caption: [The pre-registered comparison under five resampling schemes. The block lengths are a declared sensitivity grid, not tuned values. Blocks longer than a tenth of the sample have few effective blocks and should be read as a lower bound on the interval, not a precise one.],
) <tab-boot>

The H1, H2, and H3 verdicts are identical under every scheme
(#flag(dec.stable_h1), #flag(dec.stable_h2), #flag(dec.stable_h3)). The failure is not a resampling
artifact; it is a specification problem. A rule that fuses an economic threshold with a statistical test
turns "is the effect economically large?" and "is it precisely estimated?" into a single question, and at
179 months that question has almost no power.

The same shape appears in the two subsequent attempts. v2 and v3 changed the uncertainty object and were
stopped before the holdout by an information gate that required a signal to beat a date-blocked permutation
null in 80% of dates. A synthetic pilot found that the gate had no detectable power at a 20% $R^2$ signal at
72 assets, while an iid pooled test did detect it [18]. The gate controlled size and ignored power. The
stops were defensible decisions, not measurements, and the paper says so.

// ---------------------------------------------------------------------------
// 8
// ---------------------------------------------------------------------------

= What would change the answer

Not a new feature search on the same data. Four conditions, in order of importance:

+ *A directional uncertainty signal.* The penalty must predict the *sign* of the forecast error, not only
  its magnitude: high expected return should come with low uncertainty, or the penalty must be applied only
  where that alignment is established. A symmetric interval, however well calibrated, is not enough.
+ *A geometry matched to the constraint set.* For a fully invested long-only book, a common shift of all
  means is not hedgeable, so a box set that charges the common component is spending its budget on a
  direction the decision cannot use. The ellipsoidal set charges concentration instead and is the better
  match.
+ *A decision-level endpoint and a declared power.* The rank IC and top-$k$ spread of the robust score are
  measurable on every rebalance and are far better powered than a portfolio-return comparison. A
  pre-registration should state the endpoint, the minimum detectable effect, and the number of dates needed.
+ *Separated economic and statistical thresholds.* Report the point estimate against the economic threshold,
  and the interval against zero. Do not require the interval to clear the economic threshold; that
  conjunction is a different, much stricter test.

The holdout remains untouched. A fourth attempt on this data is not justified: the effect-size audit finds
that the surviving block-aware signals have intervals that include zero, and trailing volatility dominates
the conditional scale. A future attempt needs new data or a genuinely different object, and it needs a
pre-registration with the four conditions above.

// ---------------------------------------------------------------------------
// 9
// ---------------------------------------------------------------------------

= Limitations

- The universe is current-listed; closed funds are omitted. The results are not survivorship-free.
- The ETF cross-section is narrower than a stock universe, and 179 monthly observations are few for a
  path-dependent tail metric.
- The v1 uncertainty proxy is a five-draw bootstrap standard deviation of a Ridge mean. That is a noisy
  estimate of the sampling dispersion: with four degrees of freedom its relative error is large, and the
  same five seeds are reused at every date, so its sampling error is partly systematic. A larger bootstrap,
  or an analytic sandwich covariance, would estimate the same object more precisely. The audit measures the
  decision dispersion this proxy induces; it does not claim the proxy is optimal.
- The ellipsoidal variant uses a diagonal error covariance. A full covariance would be more expressive and
  much harder to estimate from 60 monthly observations. The diagonal choice is stated, not defended as
  optimal.
- Proposition 3 is local: the CVaR marginal depends on the book, so the decision is piecewise-linear rather
  than globally linear.
- The trailing-volatility comparator is rescaled to match the mean penalty strength, not the full
  cross-sectional distribution of the bootstrap scale. The match is therefore on average, not in every
  date or every asset. A quantile-matched comparator would be a stronger test; it would not change the
  fact that the two books' portfolio profiles are within noise of each other.
- The decision-level audit, the ellipsoidal comparator, the volatility comparator, the block bootstrap, and
  the power calculation are post-hoc. They explain the pre-registered result; they do not replace it.
- The block-bootstrap grid includes block lengths that are long relative to the sample. Those intervals are
  reported for transparency, not as precise estimates.
- Deflated Sharpe probabilities [15] are strategy-level and do not test M1 against B5.
- The linear cost model is not a market-impact model. There is no live deployment.
- The v2/v3 analysis plans and their stop decisions were committed together after the development results
  were computed. That record documents the rule and the outcome together; it is not a prospectively
  registered plan.
- The paper is not peer-reviewed.

// ---------------------------------------------------------------------------
// 10
// ---------------------------------------------------------------------------

= Reproducibility

The code, frozen protocols, gates, and aggregate results are in the repository. Raw snapshots are
gitignored. The main commands are:

```bash
python scripts/build_snapshot.py --force
python scripts/check_data.py
python scripts/run_baseline.py --raw data/raw --feature-set v1 --report-end 2024-12-31
python scripts/run_information_audit.py --raw data/raw --feature-set v1 --out results/tables
python scripts/run_dro_experiment.py --raw data/raw_v2 --start 2010-01-01 --end 2024-11-30 --feature-set v1 --suffix _v1clean
python scripts/analyze_dro_experiment.py --suffix _v1clean --raw data/raw_v2
python scripts/run_decision_reliability_audit.py --raw data/raw_v2 --suffix _v1
python scripts/run_inference_stress.py --suffix _v1clean --raw data/raw_v2
EPISTEMIC_DRO_DATA=paper/published-results-clean python scripts/build_paper.py
pytest -q
ruff check .
```

The v2/v3 holdout commands are deliberately omitted. The frozen gates did not pass, so the holdout must not
be run retrospectively. The paper's numbers are built from the staged `paper/published-results-clean/`
directory. The previous edition is archived at `paper/archive/v1_holdout_untouched.typ`.

// ---------------------------------------------------------------------------
// 11
// ---------------------------------------------------------------------------

= References

#set text(size: 8.6pt)
#set par(justify: false, leading: 0.50em, hanging-indent: 1.4em)
#set enum(numbering: n => "[" + str(n) + "]")

+ Michaud, R. O. (1989). The Markowitz optimization enigma: is "optimized" optimal?
  *Financial Analysts Journal*, 45(1), 31–42.

+ DeMiguel, V., Garlappi, L., & Uppal, R. (2009). Optimal versus naive diversification:
  how inefficient is the 1/N portfolio strategy? *Review of Financial Studies*, 22(5),
  1915–1953.

+ Ben-Tal, A., & Nemirovski, A. (1998). Robust convex optimization. *Mathematics of
  Operations Research*, 23(4), 769–805.

+ Bertsimas, D., Brown, D. B., & Caramanis, C. (2011). Theory and applications of robust
  optimization. *SIAM Review*, 53(3), 464–501.

+ Delage, E., & Ye, Y. (2010). Distributionally robust optimization under moment
  uncertainty with application to data-driven problems. *Operations Research*, 58(3),
  595–612.

+ Mohajerin Esfahani, P., & Kuhn, D. (2018). Data-driven distributionally robust
  optimization using the Wasserstein metric: performance guarantees and tractable
  reformulations. *Mathematical Programming*, 171(1–2), 115–166.

+ Rockafellar, R. T., & Uryasev, S. (2000). Optimization of conditional value-at-risk.
  *Journal of Risk*, 2(3), 21–41.

+ Fama, E. F., & French, K. R. (1993). Common risk factors in the returns on stocks and
  bonds. *Journal of Financial Economics*, 33(1), 3–56.

+ Carhart, M. M. (1997). On persistence in mutual fund performance. *Journal of Finance*,
  52(1), 57–82.

+ Gu, S., Kelly, B., & Xiu, D. (2020). Empirical asset pricing via machine learning.
  *Review of Financial Studies*, 33(5), 2223–2273.

+ Hoerl, A. E., & Kennard, R. W. (1970). Ridge regression: biased estimation for
  nonorthogonal problems. *Technometrics*, 12(1), 55–67.

+ Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q., & Liu, T.-Y. (2017).
  LightGBM: a highly efficient gradient boosting decision tree. *NeurIPS 30*.

+ Vovk, V., Gammerman, A., & Shafer, G. (2005). *Algorithmic Learning in a Random World*.
  Springer.

+ Angelopoulos, A. N., & Bates, S. (2021). A gentle introduction to conformal prediction
  and distribution-free uncertainty quantification. arXiv:2107.07511.

+ Bailey, D. H., & López de Prado, M. (2014). The deflated Sharpe ratio: correcting for
  selection bias, backtest overfitting, and non-normality. *Journal of Portfolio
  Management*, 40(5), 94–107.

+ López de Prado, M. (2018). *Advances in Financial Machine Learning*. Wiley.

+ Politis, D. N., & Romano, J. P. (1994). The stationary bootstrap. *Journal of the
  American Statistical Association*, 89(428), 1303–1313.

+ Goldfarb, D., & Iyengar, G. (2003). Robust portfolio selection problems. *Mathematics of
  Operations Research*, 28(1), 1–38.

#pagebreak()
#heading(numbering: none)[Appendix A. Claim ledger]
<app-claims>

#set par(justify: false, leading: 0.55em)
#set text(size: 9pt)

The table states the strongest reading the evidence supports, not the most favourable one. It is meant to
be read before the abstract. `Measured` means computed on this sample and internally verified; `Pre-registered`
means the rule was fixed before the result; `Post-hoc` means computed after the result was seen; `Decision`
means a stop or a choice, not a measurement; `Not claimed` means outside the paper's scope.

#figure(
  block[
    #set text(size: 8.4pt)
    #table(
      columns: (1.3fr, 0.9fr, 2.5fr),
      align: (left, left, left),
      inset: (x: 4pt, y: 4pt),
      stroke: none,
      table.hline(stroke: 0.8pt),
      table.header([*Claim*], [*Status*], [*Evidence; what would change it*]),
      table.hline(stroke: 0.4pt),
      [The v1 uncertainty penalty does not improve the tail/return trade-off.],
        [Pre-registered test; corrected development run],
        [H1 fails: relative MDD #pct(v1_boot.rel_mdd_point, 1), 90% CI
         #pct_ci(v1_boot.rel_mdd_ci.at(0), v1_boot.rel_mdd_ci.at(1), 1); H3 fails; H2 passes its 0.20
         non-inferiority guardrail. #linebreak()
         *Changes if:* a different uncertainty object, or a larger sample.],
      [The penalty was active; the null is not a no-op artifact.],
        [Post-hoc measurement],
        [Activation #fmt(dec.A1, 2), decision divergence #pct(dec.div1, 1) per month, and
         #pct(dec.div5, 1) at $kappa = 5$. #linebreak()
         *Changes if:* a different scale estimator or a larger cross-section.],
      [The penalty had no directional information, and the decision-relevant ranking does not improve with the radius.],
        [Post-hoc; mechanism test],
        [Mean alignment #fmt(dec.align, 3); IC #fmt(dec.ic0, 4) at $kappa=0$ and #fmt(dec.ic5, 4) at
         $kappa=5$; the paired difference at $kappa=1$ is #fmt(dec.dic1, 4) with a 90% interval that
         includes zero. The signed split is #fmt(dec.split_neg, 4) vs #fmt(dec.split_pos, 4); the
         proposition's sign is present and not detectable. #linebreak()
         *Changes if:* a signal with signed-error information, or an alignment test on a different
         universe.],
      [What the radius does is a low-volatility tilt that a model-free scale can reproduce.],
        [Post-hoc measurement; direct comparator],
        [Realized volatility #pct(dec.vol0, 1) to #pct(dec.vol20, 1); mean net return
         #pct(dec.ret0, 1) to #pct(dec.ret20, 1); Sharpe flat; drawdown change
         #pct(dec.dmdd20, 1) #pct_ci(dec.dmdd20_lo, dec.dmdd20_hi, 1). Trailing 36-month volatility,
         rescaled to the mean penalty strength, gives Sharpe #fmt(dec.tilt_sharpe, 3), max drawdown
         #pct(dec.tilt_mdd, 1), and CVaR #pct(dec.tilt_cvar, 1) with turnover #fmt(dec.tilt_turn, 2)
         against #fmt(dec.turn1, 2). #linebreak()
         *Changes if:* a scale that is directional rather than dispersion-like, or a geometry that
         rewards concentration.],
      [A symmetric scale penalty does not reliably reduce decision noise.],
        [Post-hoc; theory plus measurement],
        [Proposition 2 and the dispersion change: #fmt(dec.dstab1, 3) #ci(dec.dstab1_lo, dec.dstab1_hi, 3)
         at $kappa=1$ and #fmt(dec.dstab5, 3) #ci(dec.dstab5_lo, dec.dstab5_hi, 3) at $kappa=5$. #linebreak()
         *Changes if:* the scale is correlated with the signed error, which would break the symmetry
         assumption.],
      [A concentration penalty stabilizes the decision; a ranking penalty does not.],
        [Post-hoc diagnostic; not a strategy claim],
        [Ellipsoidal dispersion change #fmt(dec.dstab_ell5, 3) #ci(dec.dstab_ell5_lo, dec.dstab_ell5_hi, 3)
         at $kappa=5$ and #fmt(dec.dstab_ell20, 3) #ci(dec.dstab_ell20_lo, dec.dstab_ell20_hi, 3) at
         $kappa=20$; both exclude zero. Its net Sharpe is not claimed as an improvement. #linebreak()
         *Changes if:* a different error covariance, or a different cap.],
      [The pre-registered tail rule had almost no power at its own threshold.],
        [Post-hoc power calculation],
        [MDE for a 20% improvement #pct(dec.mde_thr_block, 0) at 179 months; the observed effect is
         #pct(v1_boot.rel_mdd_point, 1). #linebreak()
         *Changes if:* a longer sample, or a separated economic/statistical rule.],
      [The verdict is not an artifact of iid resampling.],
        [Post-hoc robustness],
        [H1, H2, and H3 verdicts identical under iid and block bootstraps at 3/6/12/24 months. #linebreak()
         *Changes if:* a block length that changes a verdict; none does here.],
      [v2 and v3 were stopped by an information gate with no detectable power.],
        [Development diagnostic; post-hoc simulation],
        [0 of 2 seeds at a 20% $R^2$ signal; v2 pass rate #pct(v2_gate.pass, 1), v3
         #pct(v3_gate.pass, 1). #linebreak()
         *Changes if:* a factor/autocorrelated simulation with more seeds.],
      [The 2025–2026 holdout is untouched.],
        [Design fact, auditable],
        [No holdout command was run; no holdout result exists; the verifier checks the published
         aggregates. #linebreak()
         *Changes if:* any holdout run.],
      [Robust optimization is useless for portfolios.],
        [Not claimed],
        [One universe, one period, one class of ambiguity set. #linebreak()
         *Changes if:* a directional signal and a matched geometry, tested on new data.],
      table.hline(stroke: 0.8pt),
    ),
  ],
  caption: [Claim ledger. The status vocabulary is defined above.],
) <tab-claims>
