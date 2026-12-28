---
type: Rule
title: "Scientific Epistemology Governance Rule"
description: "Mandatory Popperian SCI-R001, causal E-value, active edition freshness, and 4-state abstention invariants."
trigger: model_decision
globs: "**/*.md, **/research/**/*, **/experiments/**/*"
tags: [tqr, science, governance, rule]
status: draft
generated: { by: "agent:w4-packs-ops", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
---

# Scientific Governance Rule

1. **Popperian Refutation (`SCI-R001`):** State an explicit `modus tollens` refutation criterion and measurable observable for every empirical hypothesis; quarantine tautological claims.
2. **Causal Identification (`SCI-R003` to `SCI-R013`):** Separate `P(Y|X)` associations from `P(Y|do(X))` interventions, declare causal DAGs before covariate adjustment, avoid collider bias, and quantify confounding via VanderWeele `E-value`.
3. **Edition Freshness Guard:** Cite active baselines (`ICD-11`, `DSM-5-TR`, `PRISMA 2020`, `CONSORT 2025`, `RO-Crate 1.2`, `FAIR4RS`) and flag superseded editions (`ICD-10`, `DSM-IV`, `PRISMA 2009`, `CONSORT 2010`) fail-closed.
4. **Abstention Discipline:** Classify every empirical evaluation strictly as `VERIFIED`, `UNVERIFIED`, `QUARANTINED`, or `INCONCLUSIVE`.
5. **Independence Invariant:** Enforce `author != verifier` on every research artifact and keep `verified: []` until independent review finishes.
