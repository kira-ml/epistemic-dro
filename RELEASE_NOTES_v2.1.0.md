# Release Notes — v2.1.0 (2026-12-08)

**Model-risk validation and decision-validation edition.** The pre-registered v1 verdict is unchanged
(H1 FAIL, H2 PASS, H3 FAIL). The 2025–2026 holdout remains untouched. This release adds the validation
layer that turns the v2.0 decision audit into a model-risk decision.

## What is new

- **Validation framing.** The paper is recast as a model-risk validation case study. It maps the project
  to the elements of SR 11-7 and PRA SS1/23: conceptual soundness, implementation, outcomes analysis,
  benchmarking, sensitivity, monitoring, and independent challenge. The mapping is structural, not a
  compliance attestation.
- **Model inventory and tiering.** A named model, intended use, potential Tier 2 / current Tier 3 status,
  dependencies, materiality, and a validation disposition (`docs/22_model_risk_validation.md`).
- **Validation adequacy.** A new `src/epistemic_dro/validation.py` and
  `scripts/run_validation_adequacy.py` compute, for every endpoint, the observed effect, standard error,
  MDE at 80% power, power at the observed effect, and the sample multiple needed for 80% power. Artifact:
  `paper/published-results-clean/validation_adequacy.json`.
- **Findings register and rating.** Seven findings (F-01–F-07) with severity, evidence, and disposition; a
  residual model-risk profile; a validation decision; conditions for use; a stop rule; and monitoring
  triggers.
- **Paper v2.1.** New title/subtitle, abstract, validation-lens section, validation-adequacy section,
  findings/rating section, updated limitations, claim ledger, and references.
- **Documentation alignment.** `docs/00`, `docs/03`, `docs/05`, `docs/08`, `docs/13`, `docs/21`,
  `docs/22`, the documentation register, README, citation metadata, and the project state are updated.
  The model card's stale 0.816/0.798/0.673 table is corrected to the clean `_v1clean` run
  (0.807/0.802/0.672).

## The validation result

- The box penalty is **active but directionally uninformative**: $A(1)=0.516$, 5.7% of the book changed per
  month, alignment −0.042 [−0.099, +0.014], paired $\Delta$IC +0.0106 [−0.0039, +0.0259].
- The pre-registered H1 rule needed a true 24.1% drawdown improvement to have 80% power at its own 20%
  threshold; a true 20% effect has 5% power.
- The rank-IC endpoint is better scaled but still underpowered: MDE 0.0227, power 31% at the observed
  0.0106, about 822 months for 80% power. The top-$k$ endpoint is worse (MDE 0.0018, power 10%).
- The ellipsoidal stability gain at $\kappa=20$ is the one adequately powered decision effect (power 99.6%,
  about 60 months for 80% power).
- A model-free trailing-volatility tilt matches the portfolio profile with lower turnover (2.13 vs 2.41).

**Validation decision:** reject the model for use as a robustness overlay; accept it, with conditions, as a
research diagnostic. Residual model risk is **high** for the intended use.

## Non-claims

No alpha claim, no stock-selection claim, no causal claim, no live-deployment claim, no survivorship-free
claim, and no regulatory compliance claim. The owner is the sole reviewer; independent validation remains
outstanding (F-06).

## Reproduce

```bash
python scripts/run_validation_adequacy.py --published paper/published-results-clean
python scripts/build_paper.py
python scripts/verify_results.py
pytest -q
ruff check .
```
