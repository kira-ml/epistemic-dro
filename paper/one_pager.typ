#import "generated/numbers.typ": *

// Model-risk and decision-validation one-pager. Replaces the v1 layout: it
// imports the generated numbers so it cannot drift from the paper.

#let ivory = rgb("#F6F1E7")
#let paper = rgb("#FBF8F2")
#let ink = rgb("#101820")
#let navy = rgb("#0B1F33")
#let slate = rgb("#5C6B73")
#let gold = rgb("#A98754")
#let oxblood = rgb("#6E2B2B")
#let rule = rgb("#CFC6B8")
#let white = rgb("#FFFFFF")

#let serif = ("Times New Roman", "Nimbus Roman", "Liberation Serif")
#let sans = ("Arial", "Liberation Sans", "DejaVu Sans")

#set page(width: 210mm, height: 297mm, margin: 0pt, fill: ivory)
#set text(font: serif, size: 8.4pt, fill: ink)
#set par(leading: 0.55em, spacing: 0.7em)

#let fmt(x, digits) = {
  let s = str(calc.round(x, digits: digits))
  if s.len() > 0 and s.at(s.len() - 1) == "." { s = s.slice(0, s.len() - 1) }
  let parts = s.split(".")
  let out = if parts.len() == 1 {
    if digits == 0 { s } else { s + "." + "000000".slice(0, digits) }
  } else {
    let have = parts.at(1).len()
    if have < digits { s + "." + "000000".slice(0, digits - have) } else { s }
  }
  out.replace("-", "−")
}
#let pct(x, digits) = fmt(x * 100, digits) + "%"
#let ci(low, high, digits) = "[" + fmt(low, digits) + ", " + fmt(high, digits) + "]"

#let label(body, color: gold) = text(
  font: sans,
  size: 6.6pt,
  weight: "bold",
  fill: color,
  tracking: 0.12em,
)[#body]

#let section(title, color: navy) = block(
  width: 100%,
  stroke: (top: 0.7pt + ink),
  inset: (top: 3pt),
)[#text(font: sans, size: 6.6pt, weight: "bold", fill: color, tracking: 0.14em)[#title]]

#let fact(value, caption) = block(inset: (x: 4mm, y: 3mm))[
  #text(font: serif, size: 20pt, weight: "bold", fill: navy)[#value]
  #v(-0.1em)
  #text(font: sans, size: 6.4pt, fill: slate)[#caption]
]

// ---------------------------------------------------------------------------
// MASTHEAD
// ---------------------------------------------------------------------------
#block(
  width: 100%,
  fill: navy,
  inset: (x: 14mm, y: 6mm),
)[
  #grid(
    columns: (1fr, auto),
    [
      #label("MODEL RISK & DECISION VALIDATION FOR FINANCIAL ML", color: rgb("#D9C7A6"))
      #v(0.2em)
      #text(font: serif, size: 15pt, weight: "bold", fill: white)[
        Robust to what? A penalty is not a protection.
      ]
    ],
    [
      #align(right)[#text(font: sans, size: 6.4pt, fill: rgb("#D9C7A6"))[DEC 2026]]
    ],
  )
]

#block(inset: (x: 14mm, y: 6mm))[
  #text(font: serif, size: 20pt, weight: "bold", fill: ink)[
    An uncertainty penalty can move the book without improving the decision.
  ]
  #v(0.3em)
  #line(length: 100%, stroke: 0.8pt + gold)
  #v(0.3em)
  #text(size: 9pt, fill: slate)[
    A pre-registered negative result, a post-hoc decision-level audit that explains it, and a power
    calculation showing the pre-registered test could not resolve its own threshold. 72 US-listed ETFs,
    179 monthly rebalances, 2010–2024. The 2025–2026 holdout is untouched.
  ]
]

// ---------------------------------------------------------------------------
// KEY FACTS
// ---------------------------------------------------------------------------
#block(width: 100%, stroke: (top: 0.8pt + ink, bottom: 0.4pt + rule))[
  #grid(
    columns: (1fr, 1fr, 1fr, 1fr),
    fact(fmt(dec.A1, 2), "activation at the frozen radius"),
    fact(pct(dec.div1, 1), "book changed per month"),
    fact(fmt(dec.dic1, 3), "paired ΔIC, 90% CI includes 0"),
    fact(pct(dec.mde_thr_block, 0), "effect needed for 80% power"),
  )
]

// ---------------------------------------------------------------------------
// SUMMARY
// ---------------------------------------------------------------------------
#block(inset: (x: 14mm, y: 5mm))[
  #grid(
    columns: (1.35fr, 1fr),
    gutter: 8mm,
    [
      #section("WHAT WAS TESTED")
      #v(0.25em)
      #text(size: 8.3pt)[
        Whether a distributionally robust mean–CVaR optimizer,
        given an ML forecast and its uncertainty, produces a better
        tail-risk/return trade-off net of costs, out of sample. The
        pre-registered answer is no: H1 (tail improvement) and H3
        (uncertainty ablation) fail, H2 (Sharpe non-inferiority) passes.
      ]
    ],
    [
      #section("WHAT THE AUDIT ADDS", color: oxblood)
      #v(0.25em)
      #text(size: 8.1pt)[
        #list(
          [The penalty was active, so the null is not a no-op.],
          [It carried no directional information.],
          [It is a low-volatility tilt, not an information channel.],
          [Geometry, not radius, governs decision stability.],
          [The H1 rule had ≈5% power at its 20% threshold.],
          [The rank-IC endpoint is better scaled but underpowered: 31% at the observed effect.],
          [The model is high residual risk for the robustness-overlay use.],
        )
      ]
    ],
  )
]

// ---------------------------------------------------------------------------
// FINDING 1
// ---------------------------------------------------------------------------
#block(inset: (x: 14mm, y: 4mm))[
  #section("FINDING 1 · DIRECTION")
  #v(0.35em)
  #grid(
    columns: (1.15fr, 1fr),
    gutter: 8mm,
    [
      #text(size: 8.3pt)[
        A box ambiguity set is invariant to a common shift of all forecasts: for a fully invested
        long-only book, that shift cannot be hedged by changing weights, so it drops out of the
        decision. What remains is a per-asset tilt whose sign is unrelated to the sign of the forecast
        error, because the scale is symmetric.

        Measured: alignment #fmt(dec.align, 3) #ci(dec.align_lo, dec.align_hi, 3); paired $Delta$IC
        #fmt(dec.dic1, 4) #ci(dec.dic1_lo, dec.dic1_hi, 4). The decision-relevant ranking neither
        improves nor degrades. Realized volatility falls #pct(dec.vol0, 1) → #pct(dec.vol20, 1) while
        mean net return falls #pct(dec.ret0, 1) → #pct(dec.ret20, 1): a low-volatility tilt. A rescaled
        trailing-volatility tilt reaches the same Sharpe (#fmt(dec.tilt_sharpe, 3)), drawdown
        (#pct(dec.tilt_mdd, 1)) and CVaR (#pct(dec.tilt_cvar, 1)) with less turnover, so the extra
        uncertainty structure does not reach the portfolio.
      ]
    ],
    [
      #table(
        columns: (auto, auto, auto),
        align: (right, right, right),
        inset: (x: 3pt, y: 2.4pt),
        stroke: none,
        table.hline(stroke: 0.6pt),
        [*$kappa$*], [*IC*], [*$Delta$IC*],
        [0], [#fmt(dec.ic0, 4)], [—],
        [1], [#fmt(dec.ic1, 4)], [#fmt(dec.dic1, 4)],
        [5], [#fmt(dec.ic5, 4)], [#fmt(dec.dic5, 4)],
        [10], [#fmt(dec.ic10, 4)], [#fmt(dec.dic10, 4)],
        table.hline(stroke: 0.6pt),
      )
      #v(0.3em)
      #text(size: 6.8pt, fill: slate)[Rank IC of the robust score against next-month return. 90% block intervals include zero at every radius.]
    ],
  )
]

// ---------------------------------------------------------------------------
// FINDING 2 + FIGURE
// ---------------------------------------------------------------------------
#block(inset: (x: 14mm, y: 4mm))[
  #section("FINDING 2 · GEOMETRY", color: oxblood)
  #v(0.35em)
  #grid(
    columns: (1fr, 1fr),
    gutter: 8mm,
    [
      #text(size: 8.3pt)[
        An ellipsoidal set charges concentration rather than per-asset ranking. It is not invariant to a
        constant scale, and it targets what makes a capped book fragile: how many names carry the book.
        Decision dispersion falls from #fmt(dec.stab0, 3) to #fmt(dec.level_ell20, 3) at $kappa = 20$
        (#ci(dec.dstab_ell20_lo, dec.dstab_ell20_hi, 3)). The Sharpe difference is
        #fmt(dec.ell_sharpe_diff20, 3) #ci(dec.ell_sharpe_diff20_lo, dec.ell_sharpe_diff20_hi, 3):
        the stability gain is not distinguishable from free.
      ]
    ],
    [
      #image("figures/reliability_frontier.png", width: 100%)
      #text(size: 6.6pt, fill: slate)[Left: decision divergence vs penalty strength. Right: change in decision dispersion, 90% block intervals.]
    ],
  )
]

// ---------------------------------------------------------------------------
// FINDING 3
// ---------------------------------------------------------------------------
#block(inset: (x: 14mm, y: 4mm))[
  #section("FINDING 3 · POWER")
  #v(0.35em)
  #text(size: 8.3pt)[
    The pre-registered H1 rule required the *lower* 90% bound of the relative max-drawdown improvement
    to exceed 20%. That fuses an economic threshold with a statistical test. With the observed sampling
    error, a true 20% improvement has roughly 5% power; the design needs an effect near
    #pct(dec.mde_thr_block, 1) to pass. The H1/H2/H3 verdicts are identical under iid and under
    stationary block bootstraps at 3, 6, 12, and 24 months, so the failure is not a resampling artifact.
    It is a specification problem, and it is recorded rather than repaired retroactively.
  ]
]

// ---------------------------------------------------------------------------
// FOOTER
// ---------------------------------------------------------------------------
#block(
  width: 100%,
  stroke: (top: 0.6pt + rule),
  inset: (x: 14mm, y: 4mm),
)[
  #grid(
    columns: (1fr, auto),
    [
      #text(font: sans, size: 6.4pt, fill: slate)[
        Post-hoc decision-level audit and post-hoc validation layer; the pre-registered v1 tests are
        unchanged. Methods study: no alpha, stock-selection, survivorship-free, causal, or live-deployment
        claim. The SR 11-7 / PRA SS1/23 mapping is structural, not a compliance claim. Owner-only review;
        no independent validation. Not investment advice.
      ]
    ],
    [
      #align(right)[#text(font: sans, size: 6.4pt, fill: navy)[github.com/kira-ml/epistemic-dro]]
    ],
  )
]
