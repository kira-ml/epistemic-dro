# Decision Log — Epistemic-Aware DRO

Append-only. Each entry records the decision, the alternatives, the rationale, reversibility, and the review date.

---

## DEC-20261027-001 — Project selected

**Decision:** Build an epistemic-aware distributionally robust mean-CVaR portfolio as the November flagship.

**Alternatives considered:** Causal discovery for spurious correlations; regime-conditional HRP; GNN supply-chain contagion; deep RL execution; the DRO mean-CVaR project.

**Rationale:** The DRO project directly demonstrates the error-maximization problem, uses the user's ML background, and maps to the project's reasoning models (see `docs/07_domain_overlay.md` and the local operating manual). It is differentiated from `robustfolio` by the epistemic-uncertainty layer and CVaR objective.

**Reversibility:** High. The repository can be narrowed to a methods study or pivoted to ETFs if data access fails.

**Review:** 2026-11-01.

---

## DEC-20261027-002 — Scope v1

**Decision:** Use monthly US equities, 150–200 names, 2005–2024, walk-forward evaluation, 10 bps one-way costs, and a box DRO with CVaR.

**Alternatives considered:** Intraday data; deep ensembles; Wasserstein DRO; deep RL execution; 500+ names.

**Rationale:** A 4-week build needs a tractable, debuggable core. Deep ensembles and Wasserstein DRO are stretch goals, not baseline requirements. The core claim can be tested with a simpler uncertainty proxy and a convex box ambiguity set.

**Reversibility:** Medium. The universe and optimizer can be extended after the v1 result.

**Review:** 2026-11-07.

---

## DEC-20261027-003 — Data source blocked

**Decision:** Do not start modelling until a survivorship-bias-aware source is selected. Deadline: 2026-10-31.

**Alternatives:** Start with Yahoo/current constituents; use ETFs; use synthetic data.

**Rationale:** A stock-level flagship that uses current constituents or free prices would contain survivorship and look-ahead bias. Synthetic data can test code but cannot support empirical claims. If no PIT stock data are available, pivot to an ETF/factor universe and label the project as a methods study.

**Reversibility:** High (pivot), but the claim changes.

**Review:** 2026-10-31.

---

## DEC-20261027-004 — Primary metric and guardrails

**Decision:** Primary metric: net Sharpe after 10 bps one-way costs. Guardrails: max drawdown, CVaR95, turnover, max weight, leverage, short exposure.

**Alternatives:** Max drawdown as primary; CVaR as primary; a composite score.

**Rationale:** Net Sharpe is a standard, decision-relevant metric and avoids the circularity of evaluating a CVaR-optimized portfolio primarily on CVaR. Tail metrics remain guardrails because the project's thesis is tail-risk control. A composite score would hide trade-offs.

**Reversibility:** Low after the protocol is frozen. Change only with a logged deviation.

**Review:** 2026-11-07.

---

## DEC-20261027-005 — No live deployment

**Decision:** The project is a research prototype. No live capital, no execution, no deployment claims.

**Rationale:** A 4-week backtest cannot establish operational readiness. The project risk class is medium for research; it would be high if deployed (see `docs/05_risk_register.md` §3). Keeping the scope research-only prevents claim inflation.

**Reversibility:** Not applicable within this project.

**Review:** 2026-11-30.

---

## DEC-20261027-006 — Repository setup

**Decision:** Create `D:\quant-finance-ml\epistemic-dro` as a standalone repo with G0/G1 artefacts, a package skeleton, tests, and a synthetic-data smoke test.

**Rationale:** The repository is the apparatus. Starting with the charter, data card, experiment card, and leakage checks prevents the common failure mode of building a model before defining the decision and the data.

**Reversibility:** High.

**Review:** 2026-10-31.

---

## DEC-20261102-001 — ETF/factor pivot (kill criterion 1 executed)

**Decision:** Pivot v1 from 150–200 US stocks to 50–100 liquid US-listed ETFs, supported by Fama-French factors, FRED risk-free data, and public total-return ETF prices. Reclassify the project as a **methods study**.

**Alternatives considered:** Delay the project and wait for WRDS/Sharadar/Norgate access; proceed with free stock prices and current constituents; run a synthetic-only methods paper.

**Rationale:** No point-in-time stock-level source was secured by the 2026-10-31 deadline. Free stock prices with current constituents would manufacture survivorship and look-ahead bias, and synthetic data cannot support an empirical claim. The ETF pivot preserves the core question (does epistemic uncertainty improve a DRO mean-CVaR trade-off?) while narrowing the claim to what the data can support. Public ETF data may omit closed funds, so the project also gives up any survivorship-free claim.

**Reversibility:** Medium. The code path is reusable, but restoring a stock universe requires a new data card and a new pre-registration.

**Review:** 2026-11-07.

---

## DEC-20261102-002 — MIT license

**Decision:** License the code under the MIT License and add a `LICENSE` file; license stays separate from third-party data terms.

**Alternatives considered:** Apache-2.0; keep the license TBD.

**Rationale:** MIT is permissive, short, and standard for research code. Keeping TBD left the repository legally "all rights reserved" and contradicted the public README. MIT does not grant rights to data the project does not own.

**Reversibility:** Medium. A future license change applies prospectively; already-published copies remain under MIT.

**Review:** 2026-11-30.

---

## DEC-20261102-003 — Documentation freeze v1.0

**Decision:** Freeze the documentation set (`docs/00`–`docs/11`, the register, the root README, `data/README.md`, and `configs/base.yaml`) as protocol `v1.0-etf` and tag the commit `docs-freeze-v1`.

**Alternatives considered:** Keep the docs draft until G1 passes; freeze only `02_experiment_card.md`.

**Rationale:** The protocol must be fixed before any confirmatory run, and the ETF pivot changes the universe, features, and data card. Freezing the full set makes later changes auditable through the deviation log. The freeze is explicitly **not** a claim that G1–G4 passed; the data gate is still open.

**Reversibility:** Low for the pre-registered metric, splits, constraints, and cost model. Any change requires a dated deviation entry.

**Review:** 2026-11-30.

---

## DEC-20261102-004 — Adopt the 12-model research rigor layer (v1.1)

**Decision:** Adopt the 12 Foundational Mental Models as a binding research-rigor addendum (`docs/12_research_rigor.md`, `v1.1-rigor`). Add the axiomatic spec, data dictionary, pre-mortem, causal classification, mandatory Ridge B0 baseline, target-shuffling harness, MI screening rule, conditional robust loss, counter-metric gate, experiment ledger, Bayesian-optimization rule, and profiling gate.

**Alternatives considered:** Keep the v1.0 protocol as-is and treat the mental models as advisory; adopt only the leakage and baseline rules; postpone the rigor layer until after the first model run.

**Rationale:** The v1.0 docs already had strong PIT and walk-forward safeguards, but they lacked four things a flagship project needs: (1) an explicit noise-floor argument before model code, (2) a mandatory simple baseline, (3) a target-shuffling falsification test, and (4) a counter-metric gate that prevents a single Sharpe number from being gamed. Adding these before the first data run is cheaper and more credible than retrofitting them after seeing results. The addendum does **not** change the primary metric, split plan, constraints, cost model, universe, or claim scope.

**Reversibility:** Low for the gates. Any weakening requires a dated deviation entry and a new protocol version.

**Review:** 2026-11-07.

---

## DEC-20261102-005 — G1 snapshot, B0 null result, and robust loss

**Decision:** Accept the 2026-11-02 ETF snapshot; establish the mandatory Ridge B0 baseline; set the LightGBM objective to `huber` because the loss-tail Pareto index is below 4.0; continue the project only as a risk-management/uncertainty test, not as an alpha claim.

**Evidence:**
- Snapshot: 72/72 ETFs, 19,712 price rows, 19,640 return rows, 2000-01-03 .. 2024-12-31, 68+ eligible ETFs in every 2010+ month; FRED `TB3MS` used (252/252 months).
- Ridge B0 walk-forward: pooled OOS \(R^2\) = −0.0186; mean rank IC = 0.0128 (t = 0.56); 14 folds; 11,328 OOS rows.
- Shuffled-target Ridge B0: mean rank IC = −0.0040 (t = −0.48). The null is not an obvious leak.
- Target tails: excess kurtosis 3.804; Hill loss-tail \(\alpha\) = 3.08; the G-R7 rule requires a robust objective.
- Cross-sectional target variance: mean 0.001381; median 0.001009.

**Interpretation:** the linear predictive signal is statistically indistinguishable from zero. The ML layer cannot be assumed to add value. The remaining testable claim is whether epistemic uncertainty improves tail risk even with a weak mean forecast. If it does not, that is a clean negative result.

**Alternatives considered:** stop the project now; add features until a signal appears; keep the squared-error objective; claim the ML layer is useful without evidence.

**Rejected:** adding features or capacity to force a signal; keeping MSE when \(\alpha < 4\); claiming alpha from a null linear baseline.

**Reversibility:** Low for the claim. A new feature set requires a new data dictionary, a new G-R1 estimate, and a new pre-registration.

**Review:** 2026-11-07.

---

## DEC-20261102-006 — G-R4 null; reduced uncertainty proxy replaces LightGBM

**Decision:** Record the G-R4 information audit as a null result and do **not** fit LightGBM on the frozen feature set. Run a reduced uncertainty-aware DRO experiment using the Ridge B0 mean plus a 5-model bootstrap ensemble standard deviation as an explicitly labelled epistemic-uncertainty proxy.

**Evidence:** date-blocked MI audit (30 permutations, BH-FDR q < 0.05, 248 dates with ≥20 ETFs). No feature passed the 80% date-level survival rule. Mean MI ranged from 0.179 to 0.257 for the market/factor features and 0.017 for dollar volume; pass rates ranged from 0.023 to 0.552. Conditional MI was not evaluated because there were no marginal survivors. This is consistent with the Ridge B0 null (OOS \(R^2\) = −0.0186; mean IC = 0.0128, t = 0.56).

**Interpretation:** the frozen feature set does not provide a stable, detectable cross-sectional signal. Fitting a high-capacity model would be complexity without evidence. The original M1 (LightGBM ensemble) is not justified.

**Reduced experiment:** use Ridge B0 as the mean forecast and a 5-model bootstrap Ridge ensemble standard deviation as `sigma`. Label it **reduced M1** in every table. Compare reduced M1 vs B5 (DRO-point), B3 (CVaR-only), and B1 (1/N). The uncertainty proxy is epistemic in the weak sense of model-resampling dispersion; it is not a conformal guarantee and not the original LightGBM ensemble.

**Alternatives considered:** fit LightGBM anyway; relax the 80% rule after seeing the result; stop the project; use realized volatility as `sigma`.

**Rejected:** fitting LightGBM without G-R4 evidence; relaxing a pre-registered gate post hoc; presenting realized volatility as epistemic uncertainty.

**Reversibility:** Medium. A new feature set requires a new G-R4 audit and a new pre-registration.

**Review:** 2026-11-07.

---

## DEC-20261102-007 — Reduced DRO result: H1/H3 fail, H2 passes

**Decision:** Record the reduced uncertainty-aware DRO experiment as a **negative result for the epistemic-uncertainty mechanism**. Do not fit LightGBM, add features, or tune the protocol to force H1/H3. Report the DRO/CVaR-vs-1/N result as a secondary finding and close the confirmatory phase honestly.

**Evidence (2010-01 .. 2024-11; 179 months; net 10 bps):**

| Strategy | Net Sharpe | Max drawdown | CVaR95 | Ann. turnover |
|---|---:|---:|---:|---:|
| M1_reduced | 0.816 | −24.18% | −8.31% | 1.90 |
| B5_DRO_point | 0.798 | −24.28% | −8.44% | 1.82 |
| B3_CVaR | 0.798 | −24.28% | −8.44% | 1.82 |
| B1_equal_weight | 0.673 | −26.61% | −9.76% | 0.11 |

- H1: relative MDD improvement 0.4%; 90% CI [-1.1%, +6.2%]; CVaR diff CI [−0.0001, +0.0031] includes zero → **FAIL**.
- H2: M1 − B5 Sharpe +0.018; 90% CI [−0.000, +0.037] → **PASS** (within the 0.20 margin).
- H3: M1 vs B5 MDD CI [−0.0024, +0.0160]; CVaR CI includes zero → **FAIL**.
- Secondary: M1 beats 1/N on Sharpe (+0.143, CI [+0.020, +0.266]), MDD (+0.060, CI [+0.0016, +0.137]), and CVaR (+0.0146, CI [+0.0043, +0.026]). The optimizer structure helps; the uncertainty layer does not separate.

**Interpretation:** the DRO/CVaR machinery is associated with better risk-adjusted performance than naive diversification, but the epistemic-uncertainty layer adds no detectable tail-risk separation in this reduced test. B5 and B3 collapse to the same portfolio because sigma is zero. The mean forecast is weak (B0 OOS \(R^2\) −0.019).

**Alternatives considered:** add features until H1 passes; tune `kappa`/`cvar_penalty` on the test period; swap to a stock universe; claim the 1/N comparison as success for the uncertainty hypothesis; stop without reporting.

**Rejected:** post-hoc tuning; claiming H1/H3; presenting the reduced M1 as the original LightGBM M1; hiding the null.

**Reversibility:** Low for the claim. A new feature set or model requires a new G-R4 audit and a new pre-registration.

**Review:** 2026-11-30.

---

## DEC-20261102-008 — Final report and project close

**Decision:** Accept the final report (`docs/13_final_report.md`), close the confirmatory phase as a clean negative result for H1/H3, and stop modelling. Do not deploy, do not claim alpha, and do not add features or capacity to force a positive result.

**Final evidence:**
- H1 FAIL: 0.4% relative MDD improvement, 90% CI [-1.1%, +6.2%]; CVaR95 difference CI includes zero. *Corrected 2026-11-11: the interval was previously sign-flipped; the point estimate and verdict are unchanged.*
- H2 PASS: +0.018 Sharpe vs B5, 90% CI [−0.000, +0.037], within the 0.20 margin.
- H3 FAIL: uncertainty ablation does not separate from point-DRO.
- Secondary: M1 beats 1/N on Sharpe (+0.143), MDD (+0.060), and CVaR (+0.0146); the optimizer structure helps, not the uncertainty layer.
- Cost sensitivity 5/20/50 bps preserves the ordering; 50 bps M1 0.785, B5 0.771, B1 0.671.
- Stress windows: 2020 M1 0.681 vs B5 0.634; 2022 both negative (−0.508 vs −0.488); differences are small and inconsistent.
- Deflated Sharpe (strategy-level, 4 trials): M1 0.996, B5 0.995, B1 0.986. This does **not** test M1 vs B5; the incremental test fails.

**Alternatives considered:** extend the project with a new feature set; fit LightGBM despite the G-R4 null; tune kappa/CVaR on the test period; present the 1/N comparison as success for the uncertainty hypothesis.

**Rejected:** post-hoc tuning; claiming H1/H3; presenting the reduced M1 as the original LightGBM M1; hiding the null; deploying.

**Reversibility:** Closed for this protocol. A new feature set or uncertainty model requires a new data card, a new G-R4 audit, and a new pre-registration.

**Review:** 2026-11-30.

---

## DEC-20261102-010 — v2 stopped before holdout (G-R4v2 failure)

**Decision:** Stop v2 before touching the 2025-2026 holdout. The conformalized quantile uncertainty failed the pre-registered G-R4v2 information gate: sigma pass rate **0.654** (threshold 0.80, 179 dates, 30 permutations, BH-FDR). Do not relax the gate, do not run the holdout, and do not add features to force a signal.

**Context:** v2 was a new pre-registration (`docs/14_v2_preregistration.md`, `v2.0-holdout`) with a 19-feature set, LightGBM quantile regression (q05/q50/q95, 3 seeds), split-conformal calibration, and a non-degenerate comparator (`B5_uncond_sigma`, trailing 36-month realized volatility). Development only: 2010-01..2024-11.

**Development evidence:**
- M1_v2: Sharpe 0.812, MDD −22.29%, CVaR −8.16%, turnover 3.47, mean sigma 5.27%.
- B5_uncond_sigma: Sharpe 0.813, MDD −22.96%, CVaR −8.19%, turnover 2.57, mean sigma 5.66%.
- B3: Sharpe 0.743, MDD −24.30%, CVaR −8.66%.
- B1: Sharpe 0.673, MDD −26.61%, CVaR −9.76%.
- Conformal coverage: 0.899 validation, 0.859 development test.
- G-R4v2: sigma and interval width both pass rate 0.654; not stable enough.

**Interpretation:** the model is calibrated but its uncertainty is not a stable conditional tail signal. The dev tail improvement over trailing volatility is tiny and comes with worse Sharpe and higher turnover. Touching the holdout would consume it without a credible gate.

**Alternatives considered:** relax the 80% rule to 60%; run the holdout anyway; add features; use a different sigma mapping.

**Rejected:** post-hoc gate relaxation; consuming the holdout on a failed pre-holdout gate; adding capacity.

**Reversibility:** Closed for v2. A v3 requires a new pre-registration, a new uncertainty model, and an untouched holdout.

**Review:** 2026-11-30.

---

## DEC-20261102-011 — v3 pre-registration (conditional tail-risk forecast)

**Decision:** Open v3 as a **separate, narrower hypothesis**: a conditional forecast of next-month absolute excess return (realized-volatility proxy) used as DRO sigma, compared against trailing 36-month realized volatility on the preserved 2025–2026 holdout. This is **not** an epistemic-uncertainty test; label it accordingly.

**Rationale:** v1 and v2 failed because the epistemic uncertainty signal was not stable. Volatility is persistent and forecastable, so it is the most plausible remaining signal. The holdout was untouched by v2 and is reused only after a new pre-holdout gate passes.

**Protocol:** `docs/16_v3_preregistration.md`, `configs/v3.yaml`, tag `docs-freeze-v3`.

**Review:** 2026-11-30.

---

## DEC-20261102-012 — v3 stopped before holdout (G-R4v3 failure)

**Decision:** Stop v3 before touching the 2025–2026 holdout. The conditional tail forecast failed the pre-registered G-R4v3 information gate: sigma pass rate **0.430** (threshold 0.80, 179 dates, 30 permutations, BH-FDR). Do not relax the gate, do not run the holdout, and do not add features.

**Development evidence:**
- M1_v3: Sharpe 0.783, MDD −25.87%, CVaR −8.44%, turnover 3.16.
- B5_uncond_sigma: Sharpe 0.840, MDD −24.76%, CVaR −8.18%, turnover 1.26.
- B3: Sharpe 0.808, MDD −24.68%, CVaR −8.40%.
- B1: Sharpe 0.673, MDD −26.61%, CVaR −9.76%.
- Calibration: mean sigma 4.29% vs realized 4.30%; correlation 0.284; decile spread 3.76 pp.
- G-R4v3: mean MI 0.121 vs null 0.088; pass rate 0.430; fails.

**Interpretation:** calibration and cross-sectional spread are not enough; the per-date conditional information is not stable. The conditional forecast also underperforms trailing volatility on development. The holdout is preserved.

**Alternatives considered:** relax the 80% rule; run the holdout anyway; add features; use a pooled MI gate.

**Rejected:** post-hoc gate relaxation; consuming the last untouched holdout on a failed gate; another feature search.

**Reversibility:** Closed for v3. A v4 requires a new pre-registration, a stable signal, and an untouched holdout.

**Review:** 2026-11-30.

---

## DEC-20261102-013 — Public-facing paper and LinkedIn package

**Decision:** Publish a layered public package: a 6-page working paper (`paper/mini_paper.pdf`), a 6-slide LinkedIn carousel (`paper/linkedin_carousel.pdf`), a 4:5 visual card (`paper/linkedin_card.png`), a one-page leave-behind (`paper/one_pager.pdf`), and a short post draft (`paper/linkedin_post.md`). The paper is the canonical artifact; the carousel is the reach layer.

**Rationale:** a text-only one-pager is a weak acquisition format on LinkedIn. A native document carousel earns dwell time, while the paper carries the technical claim. The hook is the negative result and the preserved holdout, not a performance claim.

**Guardrails:** v1 is described as a reduced M1 (Ridge + bootstrap sigma), not the original LightGBM ensemble; v2/v3 are described as stopped before the holdout; no alpha, investable, causal, or deployment claim; “not investment advice” appears on the visual and in the caption.

**Reversibility:** High. The assets are generated from committed result tables by `scripts/build_paper.py`.

**Review:** 2026-11-30.

---

## DEC-20261102-014 — The 80% gate was underpowered

**Decision:** Record the gate power study as a methods result: the 80% date-level MI gate has **zero power** at a 20% \(R^2\) signal at 72 assets, while a pooled, date-blocked MI test detects the same signal in 100% of seeds. The v1/v2/v3 stops are evidence of **instability**, not proof that no signal exists. Do not retroactively promote any model to the holdout.

**Evidence (synthetic, 179 dates, 2 seeds, 30 permutations):**

| Assets | \(\beta=0.2\) (\(R^2\approx3.8\%\)) | \(\beta=0.5\) (\(R^2\approx20\%\)) |
|---|---|---|
| 50 | MI gate 0%; pooled 50–100% | MI gate 0%; pooled 100% |
| 72 | MI gate 0%; pooled 100% | MI gate 0%; pooled 100% |
| 150 | MI gate 0%; pooled 100% | MI gate 0%; pooled 100% |

At 72 assets, the per-date MI pass rate at \(\beta=0.5\) is 39.7%, below the 80% threshold. The gate has 0% false positives under the null; the problem is power, not size.

**Actual development re-evaluation (pooled, date-blocked):** 18 of 19 v1 features pass at BH q = 0.034; v2 sigma p = 0.032; v3 sigma p = 0.032. The p-values are at the 30-permutation floor, and the pooled test is not a stability test; this does not promote v1/v2/v3.

**Implication:** the original protocol conflated “signal exists on average” with “signal is detectable in 80% of dates.” A v4 protocol should pre-register two gates: an average-information gate with a minimum effect size and a block-aware null, and a stability gate with a power justification.

**Holdout:** still untouched. No retrospective run.

**Review:** 2026-11-30.

---

## DEC-20261102-015 — Block-aware null corrects the pooled gate

**Decision:** Add a block-permutation null to the pooled MI test. The iid pooled gate is too permissive under autocorrelation: it passes 20/21 development signals, but a block-aware null that preserves 6/12/24-month blocks passes only **3/21**. The v2 sigma fails every block length (max p = 0.119); the v3 sigma fails every block length (max p = 0.396). The v2/v3 stops remain defensible.

**Interpretation:** the original 80% date-level gate was too strict (zero power at 20% R²), and the iid pooled gate was too permissive (most passes were time-series artifacts). The defensible gate is a **block-aware pooled gate with a minimum effect size**, plus a stability criterion with declared power. The surviving v1 features are `mom_6m`, `vol_12m`, and `downside_vol_12m`; this is not enough to justify a v4 on the same data.

**Holdout:** still untouched. No retrospective run.

**Review:** 2026-11-30.

---

## DEC-20261102-016 — Effect-size audit: no v4 on this data

**Decision:** Close the v4 question. The three block-aware survivors (`mom_6m`, `vol_12m`, `downside_vol_12m`) have mean rank ICs whose 90% block-bootstrap intervals include zero. The v2/v3 sigma are strong predictors of absolute return, but trailing 36-month volatility is stronger (IC 0.279 vs 0.247 and 0.204). The conditional uncertainty is redundant with the simple benchmark.

**Evidence:**

| Signal | Mean IC | 90% block CI |
|---|---:|---|
| `mom_6m` | 0.020 | [−0.018, 0.061] |
| `vol_12m` | −0.033 | [−0.061, 0.011] |
| `downside_vol_12m` | −0.039 | [−0.069, 0.011] |
| v2 sigma | 0.247 | [0.221, 0.291] |
| v3 sigma | 0.204 | [0.186, 0.236] |
| trailing 36m vol | 0.279 | [0.251, 0.329] |

**Interpretation:** statistical detection is not economic significance. The gate study explains why the original stops were too strict; the effect-size audit explains why a v4 is still not justified. The project is closed for this data. The 2025–2026 holdout remains untouched.

**Review:** 2026-11-30.

---

## Deviation log

| Date | Experiment | Deviation | Reason | Approved by |
|---|---|---|---|---|
| 2026-11-02 | `EXP-DRO-2026-11-01` | Universe changed from 150–200 US stocks to 50–100 ETFs; stock-selection claim withdrawn; project reclassified as a methods study | G1 deadline missed; no PIT stock access (DEC-20261102-001) | Ken Ira Talingting (owner) |
| 2026-11-02 | `EXP-DRO-2026-11-01` | Post-freeze rigor addendum: B0 Ridge baseline, MI screening, conditional robust loss, Bayesian optimization, counter-metric gate, ledger, profiling | Adopt `v1.1-rigor` before the first data run; no change to primary metric, splits, constraints, costs, universe, or claim scope (DEC-20261102-004) | Ken Ira Talingting (owner) |
| 2026-11-02 | `EXP-DRO-2026-11-01` | Snapshot built; B0 null recorded; LightGBM objective changed to `huber`; config hash updated | G1 diagnostics and G-R7 tail rule (DEC-20261102-005); no change to primary metric, splits, constraints, costs, universe, or claim scope | Ken Ira Talingting (owner) |
| 2026-11-02 | `EXP-DRO-2026-11-01` | G-R4 null; LightGBM not fitted; reduced M1 uses Ridge B0 + bootstrap ensemble `sigma` | No feature passed the 80% information rule; complexity is not justified (DEC-20261102-006). Primary metric, splits, constraints, costs, and universe unchanged | Ken Ira Talingting (owner) |
| 2026-11-02 | `EXP-DRO-2026-11-01` | Reduced DRO experiment run; H1/H3 fail, H2 passes; negative result recorded | Pre-registered reduced test completed (DEC-20261102-007). No post-hoc tuning; no capacity added | Ken Ira Talingting (owner) |
| 2026-11-02 | `EXP-DRO-2026-11-01` | Final report added (`docs/13_final_report.md`); cost sensitivity, stress windows, deflated Sharpe recorded; project closed | Complete the reporting obligations without changing the protocol or claim (DEC-20261102-008) | Ken Ira Talingting (owner) |


---

## DEC-20261129-001 - Decision-reliability reframing (v2.0)

**Decision:** Keep the frozen v1 protocol and its verdict. Reframe the public contribution around the *decision* rather than the forecast, and add a post-hoc decision-level audit. The pre-registered tests H1/H2/H3 are unchanged; the new material is labelled post-hoc wherever it appears.

**Rationale:** A negative portfolio result admits two readings: the mechanism is absent, or the experiment could not see it. The v1 report could not distinguish them. The audit does.

**Evidence:** `docs/21_decision_reliability.md` (Propositions 1-3); `scripts/run_decision_reliability_audit.py`; `scripts/analyze_decision_reliability.py`.

**Claim scope:** unchanged. Methods study; no alpha, stock-selection, causal, or deployment claim.

**Review:** 2026-12-06 or at the next external review.

---

## DEC-20261129-002 - Decision-level audit: the penalty is active and directionally uninformative

**Decision:** Record the box ambiguity radius as *active but not informative*. Do not claim that the v1 null was an artifact of an inactive radius; do not claim that the penalty degraded the ranking.

**Evidence (179 months, 2010-2024, 13 features, five date-block bootstrap draws):**

| Quantity | Estimate | 90% block interval |
|---|---:|---|
| Activation ratio A(1) | 0.516 | [0.480, 0.554] |
| Decision divergence at kappa=1 | 5.74% | - |
| Alignment corr(mu, sigma) | -0.042 | [-0.099, +0.014] |
| Paired delta-IC at kappa=1 | +0.0106 | [-0.0039, +0.0259] |
| Paired delta-IC at kappa=5 | +0.0097 | [-0.0213, +0.0419] |
| Decision-dispersion change at kappa=1 (box) | -0.0024 | [-0.0069, +0.0022] |
| Decision-dispersion change at kappa=20 (ellipsoid) | -0.0371 | [-0.0510, -0.0224] |

Realized volatility falls from 13.71% to 13.34% and mean net return from 12.19% to 11.76% as kappa rises from 0 to 20. The box penalty is a low-volatility tilt, not an information channel. The ellipsoidal concentration penalty reduces decision dispersion with an interval excluding zero.

**Interpretation:** The decision-level result is a null, not a degradation. The signed prediction of Proposition 2 has the predicted sign (Spearman -0.08) and is not detectable. No pre-registered verdict changes.

**Review:** 2026-12-06.

---

## DEC-20261129-003 - Inference stress: the verdicts are stable, and the H1 rule is mis-specified

**Decision:** Report the H1 result under an iid bootstrap and under stationary block bootstraps at 3, 6, 12, and 24 months. Keep the verdict. Add the minimum detectable effect and record that the pre-registered conjunction has about 5% power at its own 20% threshold.

**Evidence:** `results/tables/inference_stress_v1clean.json` (staged in `paper/published-results-clean/`). The H1, H2, and H3 verdicts are identical under all five schemes. The MDE for a 20% relative MDD improvement is 24.1% at a mean block of 6; the observed effect is -0.1%.

**Interpretation:** The failure is a specification problem, not a resampling artifact. A rule that requires the lower confidence bound to clear an economic threshold is a different and much stricter test than "is the effect economically large?". This is a design defect of the v1 protocol, recorded rather than repaired retroactively.

**Review:** 2026-12-06.

---

## DEC-20261129-004 - Ellipsoidal comparator added; no strategy claim

**Decision:** Add an ellipsoidal ambiguity set as a diagnostic comparator. Report its decision dispersion and its Sharpe with intervals. Do not select a radius from the results and do not present it as a strategy.

**Rationale:** Proposition 1 shows that a box penalty is invariant to the common component of the forecast error. The ellipsoid is the geometry that matches a fully invested long-only constraint, because it charges concentration. Comparing the two is a structural test, not a model search.

**Constraint:** the radius grid is fixed in advance; no tuning; the Sharpe is reported with an interval and is not claimed as an improvement.

**Review:** 2026-12-06.

---

## DEC-20261129-005 - Publication: v2.0.0; the v1 edition is archived

**Decision:** Publish v2.0.0 with the paper *Robust to what? Direction and power in uncertainty-aware portfolio decisions*. Archive the v1 edition at `paper/archive/v1_holdout_untouched.typ` and its numbers at `paper/archive/v1_numbers.typ`. The v1.0.1 and v1.1.0 releases remain valid records of the earlier framing.

**Claim scope:** unchanged. The 2025-2026 holdout remains untouched; no holdout command was run.

**Review:** 2026-12-06.

---

## DEC-20261208-001 - Model-risk validation framing (v2.1)

**Decision:** Add a model-risk validation layer to the project. Recast the paper as a decision-validation case study while keeping the pre-registered H1/H2/H3 tests and the v1 verdict unchanged. The new layer is labelled post-hoc.

**Rationale:** The v2.0 audit answered the decision-reliability question. A model risk function asks a further question: is the model fit for its intended use, and is the evidence strong enough to support that judgment? The project had the evidence but not the validation structure.

**Scope:** no change to the frozen protocol, universe, metrics, splits, costs, or claim scope. No holdout run.

**Review:** 2026-12-20.

---

## DEC-20261208-002 - Validation adequacy added

**Decision:** Add a validation-adequacy analysis that reports, for every endpoint, the observed effect, standard error, minimum detectable effect at 80% power, power at the observed effect, and the sample multiple needed for 80% power.

**Findings:** the H1 rule has 5% power at its own 20% threshold. The rank-IC endpoint has an MDE of 0.0227 and 31% power at the observed 0.0106; the top-k endpoint has 10% power. The ellipsoidal stability gain at kappa=20 is the one adequately powered decision effect (99.6% power).

**Interpretation:** a null is a bound above the MDE, not proof of absence. The paper's earlier "better powered" phrasing is corrected to "better scaled, not automatically better powered."

**Evidence:** `scripts/run_validation_adequacy.py`; `paper/published-results-clean/validation_adequacy.json`; `docs/22_model_risk_validation.md` §6.

**Review:** 2026-12-20.

---

## DEC-20261208-003 - Model risk rating: reject as a robustness overlay

**Decision:** Rate the model high residual risk for use as a robustness overlay. Accept it, with conditions, as a research diagnostic.

**Basis:** the box penalty is active but directionally uninformative; a trailing-volatility challenger matches the portfolio profile with lower turnover; the ranking endpoint is underpowered; validation is owner-only.

**Conditions:** research only; label as a volatility tilt; no tail-improvement claim; future version needs a directional signal and an adequately powered decision-level endpoint; independent validation before production.

**Evidence:** `docs/22_model_risk_validation.md` §7-§9; paper Tables 11-12.

**Review:** 2026-12-20.

---

## DEC-20261208-004 - Model card corrected to the clean v1 run

**Decision:** Replace the stale model-card result table (M1 0.816, B5 0.798, B1 0.673) with the clean `_v1clean` run used by the paper (M1 0.807, B5 0.802, B1 0.672; MDD -24.70/-24.67/-26.62; CVaR -8.35/-8.40/-9.76).

**Reason:** the earlier table predates the drift correction in `20_v1_drift_correction.md`. Two result tables in the operating record must not disagree.

**Scope:** documentation correction only; no rerun; no verdict change.

**Review:** 2026-12-20.

---

## DEC-20261208-005 - Documentation deviation for the validation edition

**Decision:** Update the frozen charter, model card, risk register, monitoring plan, and documentation register for the v2.1 validation edition. The pre-registered tests are unchanged.

**Deviation:** the charter and model card were frozen. The changes add a validation decision, acceptance criteria, findings, rating, and monitoring triggers. They do not change H1/H2/H3, the primary metric, the split, the constraints, the cost model, or the universe.

**Approved by:** Ken Ira Talingting (owner). Independent review remains outstanding (F-06).

**Review:** 2026-12-20.

---

## Deviation log (v2.1)

| Date | Document | Deviation | Reason | Approved by |
|---|---|---|---|---|
| 2026-12-08 | `00_project_charter.md` | Added validation decision and acceptance criteria; updated status | v2.1 validation framing (DEC-20261208-001) | Ken Ira Talingting (owner) |
| 2026-12-08 | `03_model_card.md` | Updated status, corrected stale result table, added §15 validation rating | Clean-run consistency and validation rating (DEC-20261208-004) | Ken Ira Talingting (owner) |
| 2026-12-08 | `05_risk_register.md` | Added R19-R23; updated monitoring and review | Validation risks and independence gap | Ken Ira Talingting (owner) |
| 2026-12-08 | `08_monitoring_plan.md` | Added decision-reliability review triggers | Validation monitoring (DEC-20261208-003) | Ken Ira Talingting (owner) |
