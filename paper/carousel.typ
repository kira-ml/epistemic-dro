#import "generated/numbers.typ": *

#let accent = rgb("#1f5c99")
#let red = rgb("#9c3527")
#let amber = rgb("#b07a1e")
#let muted = rgb("#6b6b6b")
#let ink = rgb("#1a1a1a")
#let paper = rgb("#f7f5f0")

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

#set page(width: 540pt, height: 675pt, margin: 38pt, fill: paper)
#set text(
  font: ("Times New Roman", "Nimbus Roman", "Liberation Serif", "DejaVu Serif"),
  size: 14pt,
  fill: ink,
  lang: "en",
)
#set par(justify: false, leading: 0.65em, spacing: 0.9em)

#let eyebrow(x) = text(size: 9pt, fill: muted, tracking: 1.2pt)[#x]
#let footer = place(
  bottom + left,
  text(size: 8pt, fill: muted)[github.com/kira-ml/epistemic-dro · CC BY 4.0 · not investment advice],
)

// 1 -------------------------------------------------------------------------
#v(64pt)
#eyebrow[DECISION RELIABILITY FOR FINANCIAL ML · 72 US ETFs · 2010–2024]
#v(20pt)
#text(size: 30pt, weight: "bold")[Robust to what?]
#v(6pt)
#text(size: 20pt, weight: "bold", fill: accent)[A penalty is not a protection.]
#v(20pt)
#text(size: 15pt, fill: muted)[A decision-level audit of an uncertainty-aware mean-CVaR portfolio: what the robustifier actually changed, and whether the test could see it.]
#v(14pt)
#text(size: 9.5pt, fill: muted)[Pre-registered negative result · post-hoc mechanism and validation audit · holdout untouched · not investment advice]
#v(54pt)
#text(size: 11pt, fill: accent, weight: "bold")[Swipe →]
#footer

#pagebreak()

// 2 -------------------------------------------------------------------------
#eyebrow[THE QUESTION]
#v(14pt)
#text(size: 25pt, weight: "bold")[Can the robustifier change the decision?]
#v(16pt)
#text(size: 14pt)[A "robust" portfolio is usually judged by its Sharpe. That is the wrong unit. A decision is a map from a noisy estimate to an action, and its quality depends on where the estimate sits relative to the boundary of the action region.]
#v(12pt)
#text(size: 14pt)[So the audit asks two prior questions: *is the penalty active enough to change the book*, and *does changing the book improve the ordering?*]
#v(18pt)
#block(fill: white, stroke: 0.6pt + rgb("#dddddd"), inset: 12pt)[
  #text(size: 12pt)[*Activation* — penalty dispersion relative to the signal]
  #v(5pt)
  #text(size: 12pt)[*Alignment* — is uncertainty related to the *sign* of the forecast error?]
  #v(5pt)
  #text(size: 12pt)[*Geometry* — does the penalty charge ranking or concentration?]
]
#v(16pt)
#text(size: 11pt, fill: muted)[If the radius is too small, a null is uninformative. This one was not.]
#footer

#pagebreak()

// 3 -------------------------------------------------------------------------
#eyebrow[FINDING 1 · THE PENALTY WAS ACTIVE]
#v(14pt)
#text(size: 24pt, weight: "bold")[The decision moved.]
#v(14pt)
#text(size: 13pt)[The box radius shifts the robust score by #fmt(dec.A1, 2) cross-sectional standard deviations of the signal (90% CI #ci(dec.A1_lo, dec.A1_hi, 2)). That changes #pct(dec.div1, 1) of the book every month, and #pct(dec.div5, 1) at $kappa = 5$.]
#v(14pt)
#table(
  columns: (auto, auto, auto, auto),
  align: (right, right, right, right),
  inset: 5pt,
  stroke: none,
  [*$kappa$*], [*Activation*], [*Book changed*], [*Turnover*],
  [0], [0.00], [0.00%], [#fmt(dec.turn0, 2)],
  [1], [#fmt(dec.A1, 2)], [#pct(dec.div1, 1)], [#fmt(dec.turn1, 2)],
  [5], [#fmt(dec.A5, 2)], [#pct(dec.div5, 1)], [#fmt(dec.turn5, 2)],
)
#v(10pt)
#text(size: 11pt, fill: muted)[179 monthly rebalances. ~18 of ~21 held names sit at the 5% cap, so the optimizer is a cap-active selector: small score changes swap names at the selection cut.]
#v(12pt)
#text(size: 13pt, fill: red, weight: "bold")[So the null is not "the radius was too small".]
#footer

#pagebreak()

// 4 -------------------------------------------------------------------------
#eyebrow[FINDING 2 · NO DIRECTION]
#v(14pt)
#text(size: 24pt, weight: "bold")[The book changed. The ranking did not.]
#v(14pt)
#text(size: 13pt)[A scale is symmetric: it says the forecast is imprecise, not that it is too high. Alignment between the forecast and its scale is #fmt(dec.align, 3) (90% CI #ci(dec.align_lo, dec.align_hi, 3)) — indistinguishable from zero.]
#v(10pt)
#text(size: 13pt)[The paired change in decision-relevant rank IC is #fmt(dec.dic1, 4) at $kappa = 1$, 90% CI #ci(dec.dic1_lo, dec.dic1_hi, 4). At every radius tested the interval includes zero.]
#v(14pt)
#table(
  columns: (auto, auto, auto),
  align: (right, right, right),
  inset: 5pt,
  stroke: none,
  [*$kappa$*], [*Mean IC*], [*$Delta$IC*],
  [0], [#fmt(dec.ic0, 4)], [—],
  [1], [#fmt(dec.ic1, 4)], [#fmt(dec.dic1, 4)],
  [5], [#fmt(dec.ic5, 4)], [#fmt(dec.dic5, 4)],
  [10], [#fmt(dec.ic10, 4)], [#fmt(dec.dic10, 4)],
)
#v(10pt)
#text(size: 11pt, fill: muted)[What the radius does is tilt toward low volatility: realized vol #pct(dec.vol0, 1) → #pct(dec.vol20, 1); mean net return #pct(dec.ret0, 1) → #pct(dec.ret20, 1); Sharpe flat. A rescaled trailing-volatility tilt matches that portfolio profile with less turnover (#fmt(dec.tilt_turn, 2) vs #fmt(dec.turn1, 2)).]
#v(10pt)
#text(size: 13pt, fill: accent, weight: "bold")[A tilt that a model-free scale reproduces.]
#footer

#pagebreak()

// 5 -------------------------------------------------------------------------
#eyebrow[FINDING 3 · GEOMETRY]
#v(14pt)
#text(size: 24pt, weight: "bold")[The geometry matters more than the radius.]
#v(14pt)
#text(size: 13pt)[A box set charges each asset by its own scale. For a fully invested long-only book, a common shift of all forecasts cannot be hedged, so it drops out. An ellipsoidal set charges concentration instead — and concentration is what makes a capped book fragile.]
#v(12pt)
#table(
  columns: (auto, auto, auto),
  align: (right, right, right),
  inset: 5pt,
  stroke: none,
  [*Decision dispersion*], [*$kappa = 0$*], [*$kappa = 20$*],
  [Box], [#fmt(dec.stab0, 3)], [not measured],
  [Ellipsoid], [#fmt(dec.stab0, 3)], [#fmt(dec.level_ell20, 3)],
)
#v(6pt)
#text(size: 10.5pt, fill: muted)[Ellipsoid change at $kappa = 20$: #fmt(dec.dstab_ell20, 3), 90% CI #ci(dec.dstab_ell20_lo, dec.dstab_ell20_hi, 3). Sharpe change #fmt(dec.ell_sharpe_diff20, 3), CI #ci(dec.ell_sharpe_diff20_lo, dec.ell_sharpe_diff20_hi, 3).]
#v(10pt)
#image("figures/reliability_frontier.png", width: 100%)
#footer

#pagebreak()

// 6 -------------------------------------------------------------------------
#eyebrow[FINDING 4 · POWER]
#v(14pt)
#text(size: 24pt, weight: "bold")[The gate could not resolve its own threshold.]
#v(14pt)
#text(size: 13pt)[The frozen H1 rule required the *lower* 90% bound of the relative max-drawdown improvement to exceed 20%. That is an economic and a statistical threshold fused into one test.]
#v(12pt)
#table(
  columns: (auto, auto),
  align: (right, right),
  inset: 5pt,
  stroke: none,
  [Effect needed for 80% power], [#pct(dec.mde_thr_block, 1)],
  [Power against a true 20% effect], [≈5%],
  [Observed effect], [#pct(v1_boot.rel_mdd_point, 1)],
  [Rank-IC power at observed effect], [#pct(val.ic_power, 0)],
  [Top-k power at observed effect], [#pct(val.topk_power, 0)],
  [Verdicts under iid / block 3-6-12-24], [identical],
)
#v(10pt)
#text(size: 11pt, fill: muted)[Block bootstraps preserve the clustering that creates drawdowns. The iid scheme is reported as a reference. The failure is a specification problem, not a resampling artifact.]
#v(12pt)
#text(size: 13pt, fill: red, weight: "bold")[H1/H3 fail. H2 non-inferiority passes. The 2025–2026 holdout stays untouched.]
#footer

#pagebreak()

// 7 -------------------------------------------------------------------------
#eyebrow[WHAT THIS DEMONSTRATES]
#v(18pt)
#text(size: 27pt, weight: "bold")[A robustness claim needs]
#v(4pt)
#text(size: 27pt, weight: "bold", fill: accent)[a direction, an instrument, and a test that can see it.]
#v(18pt)
#text(size: 13pt)[*Direction.* A symmetric scale cannot tell you which way the error points. Measure alignment, not just calibration.]
#v(8pt)
#text(size: 13pt)[*Geometry.* Match the ambiguity set to the constraint. A common shift is not hedgeable in a fully invested long-only book; concentration is.]
#v(8pt)
#text(size: 13pt)[*Power.* Report the minimum detectable effect before a verdict. Separate the economic threshold from the statistical test.]
#v(8pt)
#text(size: 13pt)[*Validation.* A decision-level endpoint is better scaled, not automatically better powered. Report power at the effect you observed. Rate the model for the use the label implies.]
#v(8pt)
#text(size: 13pt)[*Discipline.* Pre-register, then keep the result. One completed negative result, two pre-holdout stops, zero holdout touches.]
#v(12pt)
#text(size: 10pt, fill: muted)[Stack: purged walk-forward · Ridge · box/ellipsoidal DRO · CVaR · cvxpy/CLARABEL · block bootstrap · MDE · CI verifier.]
#v(12pt)
#block(fill: accent, inset: 12pt)[
  #text(size: 12pt, fill: white, weight: "bold")[Paper + code: github.com/kira-ml/epistemic-dro]
]
#footer
