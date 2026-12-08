# Deployment Runbook — Epistemic-Aware DRO

**Status:** N/A — research prototype, no deployment<br>
**Authority:** `04_decision_log.md` DEC-20261027-005 ("No live deployment") and DEC-20261208-003
("reject for use as a robustness overlay")<br>
**Last updated:** 2026-12-08

This project does not deploy a model. There is no live trading, no execution, no capital allocation, and no user-facing decision. The v1 universe is ETFs and the claim is a methods study, which does not change the no-deployment scope. This file exists so that the absence is documented rather than forgotten, and so that any future pivot to deployment has a starting checklist.

## 1. If the scope ever changes

The following would be required **before any deployment** (mapped to standard pre-deployment safety practice). None of these are met today.

- [ ] G4 readiness checklist from the local operating manual complete.
- [ ] Risk class re-classified from **Medium** (research) to **High** (live capital); new safeguards required.
- [ ] The validation decision in `22_model_risk_validation.md` reversed by evidence, not by preference. The
      current decision is **reject for use as a robustness overlay**.
- [ ] Independent validation on data the model has never seen.
- [ ] A pre-registered decision-level endpoint with a declared MDE and at least 80% power at the economic
      threshold.
- [ ] A challenger benchmark that the model beats on decision quality, not only on portfolio profile.
- [ ] Execution model (slippage, market impact) beyond the linear 10 bps assumption.
- [ ] Model registry and versioned artifact.
- [ ] Shadow mode with logged predictions compared against outcomes.
- [ ] Canary rollout with a hard capital cap.
- [ ] Feature-flag kill switch, tested.
- [ ] Monitoring dashboard live (see `08_monitoring_plan.md`, extended for production).
- [ ] Rollback plan tested end-to-end.
- [ ] Incident owner and escalation path assigned.
- [ ] Legal / compliance review (investment advice, fiduciary, licensing).
- [ ] Human-in-the-loop or abstention design for low-confidence cases.

## 2. Why this file exists

Standard operating practice expects a deployment runbook when a model ships. This project has none because it has no deployment. A placeholder that says so is more honest than a runbook for a system that does not exist, and it prevents a future reader from assuming deployment readiness.
