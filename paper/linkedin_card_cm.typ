#import "generated/numbers.typ": *

#set document(title: "Robust to what? — LinkedIn card")

#let paper = rgb("#f7f5f0")
#let ink = rgb("#1a1a1a")
#let muted = rgb("#6b6b6b")
#let navy = rgb("#14213d")
#let blue = rgb("#1f5c99")
#let oxblood = rgb("#9c3527")
#let gold = rgb("#b07a1e")
#let white = rgb("#ffffff")
#let rule = rgb("#dddddd")

#set page(width: 160mm, height: 200mm, margin: 10mm, fill: paper)
#set text(font: "New Computer Modern", size: 9pt, fill: ink, lang: "en")
#set par(justify: false, leading: 0.55em, spacing: 0.6em)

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

#let kicker(body) = text(size: 7pt, tracking: 0.12em, fill: muted)[#body]

#let finding-box(title, verdict, detail, color) = block(
  width: 100%,
  fill: white,
  stroke: 0.5pt + rule,
  inset: (x: 7pt, y: 5pt),
  radius: 3pt,
)[
  #text(size: 10pt, weight: "bold", fill: ink)[#title]
  #v(0.1em)
  #text(size: 8.6pt, weight: "bold", fill: color)[#verdict]
  #v(0.05em)
  #text(size: 8.2pt, fill: muted)[#detail]
]

#v(2mm)

#kicker[DECISION RELIABILITY FOR FINANCIAL ML · 72 US ETFs · 2010–2024]

#v(4mm)
#text(size: 24pt, weight: "bold", fill: ink)[My robust optimizer was active.]
#v(0.1em)
#text(size: 24pt, weight: "bold", fill: blue)[It just wasn't informative.]

#v(1.5mm)
#text(size: 10.5pt, fill: muted)[What I measured instead of another Sharpe ratio.]

#v(4mm)
#finding-box(
  "1  Direction",
  "No directional information",
  [alignment #fmt(dec.align, 2) · paired ΔIC #fmt(dec.dic1, 3) #ci(dec.dic1_lo, dec.dic1_hi, 3) #linebreak()
  The ranking did not improve at any radius.],
  oxblood,
)

#v(1.6mm)
#finding-box(
  "2  What the radius did",
  "A tilt a simpler scale reproduces",
  [vol #pct(dec.vol0, 1) → #pct(dec.vol20, 1) · return #pct(dec.ret0, 1) → #pct(dec.ret20, 1) #linebreak()
  Trailing vol matches the profile with less turnover (#fmt(dec.tilt_turn, 2) vs #fmt(dec.turn1, 2)).],
  gold,
)

#v(1.6mm)
#finding-box(
  "3  What mattered",
  "Geometry, not the radius",
  [decision dispersion #fmt(dec.stab0, 3) → #fmt(dec.level_ell20, 3) #ci(dec.dstab_ell20_lo, dec.dstab_ell20_hi, 3) #linebreak()
  Sharpe difference #fmt(dec.ell_sharpe_diff20, 3) #ci(dec.ell_sharpe_diff20_lo, dec.ell_sharpe_diff20_hi, 3).],
  blue,
)

#v(3.4mm)
#block(width: 100%, fill: blue, inset: (x: 8pt, y: 6pt), radius: 3pt)[
  #text(size: 11.8pt, weight: "bold", fill: white)[A robustness claim needs a direction and an instrument.]
  #v(0.15em)
  #text(size: 8.2pt, fill: rgb("#dce8f3"))[
    My 20% tail rule had ≈5% power. The holdout is still untouched. #linebreak()
    Pre-registered result kept; the audit is post-hoc and labelled.
  ]
]

#v(3.2mm)
#block(width: 100%, stroke: (top: 0.6pt + rule), inset: (top: 3pt))[
  #text(size: 7.4pt, fill: muted)[
    *Pre-registered v1 verdict, kept unchanged:* H1 tail improvement FAIL · H2 Sharpe non-inferiority PASS · H3 uncertainty ablation FAIL.
  ]
]

#v(3mm)
#place(bottom + left)[
  #grid(
    columns: (1fr, auto),
    [#text(size: 7.2pt, fill: muted)[Paper + code: github.com/kira-ml/epistemic-dro]],
    [#text(size: 7.2pt, fill: muted)[Paper CC BY 4.0]],
  )
  #v(0.5mm)
  #text(size: 6.6pt, fill: rgb("#8a8a8a"))[
    Not investment advice. No alpha claim. No live deployment. Current-listed; not survivorship-free.
  ]
]
