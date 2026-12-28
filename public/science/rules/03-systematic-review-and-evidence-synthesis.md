---
type: Rule
trigger: "On any literature review, meta-analysis, or evidence synthesis task"
description: "SRB-03: 20 rules (SCI-R041..SCI-R060) enforcing PRISMA 2020, Cochrane RoB 2, GRADE, heterogeneity, and publication-bias checks."
tags: [science, rules, prisma, systematic-review, grade, meta-analysis]
status: stable
generated: { by: "agent:sci-domain-core", at: "2026-12-15T14:15:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: rules
x-tqr-version: "2027.01.03"
---

# SRB-03: Systematic Review & Evidence Synthesis (`SCI-R041..SCI-R060`)

- `SCI-R041`: Formulate structured search questions using PICO, PECO, or SPIDER frameworks.
- `SCI-R042`: Register systematic review protocols (PROSPERO/OSF) before formal screening.
- `SCI-R043`: Search >= 2 independent bibliographic databases plus grey literature/registries.
- `SCI-R044`: Log exact search strings, database interfaces, and execution dates per PRISMA 2020.
- `SCI-R045`: Perform dual independent title/abstract and full-text screening with conflict resolution.
- `SCI-R046`: Record explicit exclusion reasons for every full-text article rejected.
- `SCI-R047`: Assess risk of bias per study using design-matched tools (`RoB 2`, `ROBINS-I`, `QUADAS-2`).
- `SCI-R048`: Separate study-level risk of bias from outcome-level `GRADE` certainty of evidence.
- `SCI-R049`: Downgrade `GRADE` certainty for risk of bias, inconsistency, indirectness, imprecision, or publication bias.
- `SCI-R050`: Use random-effects meta-analysis (`REML`/`Hartung-Knapp`) when clinical or methodological heterogeneity exists.
- `SCI-R051`: Quantify heterogeneity via `I^2`, `tau^2`, and 95% prediction intervals, not `I^2` alone.
- `SCI-R052`: Assess small-study effects and publication bias (funnel plot, Egger's test) when `k >= 10`.
- `SCI-R053`: Screen all included studies for retractions, expressions of concern, and errata.
- `SCI-R054`: Deduplicate overlapping cohorts across multiple publications from the same trial.
- `SCI-R055`: Never pool incompatible effect metrics or unadjusted with adjusted estimates without sensitivity checks.
- `SCI-R056`: Verify primary outcome definitions across studies before pooling to avoid outcome-switching bias.
- `SCI-R057`: Report PRISMA 2020 flow counts deterministically (`identified -> screened -> sought -> assessed -> included`).
- `SCI-R058`: Conduct leave-one-out sensitivity analysis to detect single-study dominance.
- `SCI-R059`: Flag narrative vote-counting (counting significant vs. non-significant `p`-values) as invalid.
- `SCI-R060`: Abstain from meta-analytic pooling when heterogeneity or bias renders summary estimates meaningless.
