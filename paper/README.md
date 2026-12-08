# Public-facing package — Robust to what?

**Recommendation:** lead with the decision-level finding, not with the model. The paper carries the
technical claim; the carousel carries the hook.

## The layered release

| Layer | File | Job | Where it goes |
|---|---|---|---|
| **Mini paper** | [`mini_paper.pdf`](mini_paper.pdf) | Credibility; full method, three propositions, evidence, limitations, claim ledger | Featured link, comments, repo, email |
| **LinkedIn carousel** | [`linkedin_carousel.pdf`](linkedin_carousel.pdf) | Reach and dwell time; 7 native slides | LinkedIn document post |
| **Visual card** | [`linkedin_card.png`](linkedin_card.png) | Single-image hook; 4:5 feed card | LinkedIn image post / carousel cover |
| **One-page summary** | [`one_pager.pdf`](one_pager.pdf) | A4 research note; leave-behind / print | Email, attachment, event handout |
| **Short post** | [`linkedin_post.md`](linkedin_post.md) | Context and CTA | Post caption |
| **Career strategy** | [`career_post_strategy.md`](career_post_strategy.md) | Positioning and pre-post checklist | Read before posting |
| **Plain-text summary** | [`one_page_summary.md`](one_page_summary.md) | Editable source summary | Doc/PDF export |
| **Theory** | [`../docs/21_decision_reliability.md`](../docs/21_decision_reliability.md) | Propositions, definitions, falsifiers | Methods appendix |
| **Validation report** | [`../docs/22_model_risk_validation.md`](../docs/22_model_risk_validation.md) | Inventory, tier, findings, rating, conditions, monitoring | Model-risk appendix |
| **Archived v1 paper** | [`archive/v1_holdout_untouched.typ`](archive/v1_holdout_untouched.typ) | The previous edition | Record |

## The story in one paragraph

A box-DRO mean-CVaR portfolio was supposed to use ML uncertainty to avoid concentrated bets. The frozen
test found no separation. The audit explains why: the penalty was **active** — it changed 5.7% of the book
per month — but it carried **no directional information**. A symmetric scale says "imprecise", not "too
high". What the radius actually did was tilt toward low-volatility assets, lowering volatility and return
together and leaving the Sharpe flat. An ellipsoidal concentration penalty, by contrast, cut decision
dispersion from 0.116 to 0.079 with a Sharpe difference indistinguishable from zero: geometry matters more
than radius. And the pre-registered tail rule had roughly 5% power at its own 20% threshold, so its failure
is partly a specification problem.

The validation layer adds the model-risk decision: the rank-IC endpoint is better scaled than the portfolio
test but still underpowered at the observed effect (MDE 0.0227, power 31%); the top-*k* endpoint is worse
(10%); the ellipsoidal stability gain at κ = 20 is the one adequately powered decision effect (99.6%). A
model-free trailing-volatility challenger matches the portfolio profile with lower turnover. The model is
rated **high residual risk for use as a robustness overlay** and accepted only as a research diagnostic.

## Why this order

- **The negative result is the hook, and the mechanism is the substance.** "My robustifier was active and
  still didn't help — here is why" is more distinctive than another strategy post.
- **The paper carries the technical claim.** The carousel cannot defend the method; the paper can.
- **The one-pager is a leave-behind**, not the acquisition layer.
- **The holdout is still untouched.** One completed pre-registered result, two pre-holdout stops, zero
  holdout touches.

## Posting sequence

1. Upload `linkedin_carousel.pdf` as a **document post**.
2. Use the short caption in [`linkedin_post.md`](linkedin_post.md).
3. Put the paper link in the **first comment** and in the featured section.
4. Post the 4:5 `linkedin_card.png` as a standalone image 3–7 days later if the carousel performs.
5. Optional: a short screen-recorded walkthrough of the reliability-frontier figure.

## Guardrails

- No alpha claim, no "beat the market", no investable framing.
- Say **v1 reduced M1** when referring to the v1 uncertainty result; it is not the original LightGBM
  ensemble.
- Say **v2/v3 stopped before the holdout**; do not imply a holdout result.
- Label the decision-level audit, the ellipsoidal comparator, the block bootstrap, the power calculation,
  the validation-adequacy analysis, and the model-risk rating as **post-hoc**.
- Say **high residual model risk for use as a robustness overlay; research diagnostic only**. Do not imply
  the model is approved, compliant, or independently validated.
- The SR 11-7 / PRA SS1/23 mapping is structural; it is not a compliance claim.
- The owner is the sole reviewer; no finance referee has reviewed the work (F-06).
- Keep "not investment advice" on the visual and in the caption.
- Do not add a fourth model search to the post.

## Typography

The paper uses **Times New Roman**, with metric-compatible fallbacks (`Nimbus Roman`, `Liberation Serif`)
for non-Windows builds. Math uses Typst's New Computer Modern Math; code blocks use DejaVu Sans Mono.
Figures use a Times-compatible serif with STIX math. This matches the standard ML / data-science /
quantitative-finance paper convention rather than a sans-serif or novelty typeface.

## Data and licensing

Code is **MIT** (see [`../LICENSE`](../LICENSE)). The paper text and figures are **CC BY 4.0** (see
[`LICENSE`](LICENSE)); attribution: Ken Ira Talingting, *Robust to what?*, with a link to this repository.
Yahoo Finance, FRED, and Ken French data are **not** redistributed.
[`published-results-clean/`](published-results-clean/) contains aggregate and derived research outputs only.
Nothing here is investment advice.

## Rebuild

```bash
python scripts/reproduce_all.py
```

This runs the tests, lint, result verifier, and paper build from the committed aggregate tables. Raw vendor
snapshots are external and are not rebuilt.

`verify_results.py` checks the published verdicts, gates, paper assets, and the headline numbers in
`paper/generated/numbers.typ` against the committed aggregate tables. CI runs it on every push. The
carousel and the one-pager import `generated/numbers.typ`, so they cannot drift from the paper.
