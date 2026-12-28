---
type: Reference
title: "SCI-EX-09: Multiverse Analysis & CONSORT 2025 / PRISMA-trAIce Audit"
description: "Worked end-to-end case study auditing an AI-assisted behavioral intervention trial and observational follow-up using CONSORT 2025, PRISMA-trAIce citation firewall, and DML Multiverse Specification-Curve analysis."
tags: [science, practices, example, consort-2025, prisma-traice, multiverse, dml]
status: draft
generated: { by: "agent:sci-sota-webgap", at: "2026-12-15T16:10:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: practices_and_examples
x-tqr-version: "2027.01.03"
---

# SCI-EX-09: Multiverse Analysis & CONSORT 2025 / PRISMA-trAIce Audit

## 1. Traceability Header
- `SDD check ->` 4-Layer SDD triggered: multi-component clinical trial + observational DML follow-up + LLM synthesis audit.
- `Diagnose ->` Draft manuscript cites legacy CONSORT 2010, omits LLM screening logs, and reports a single OLS specification ($p = 0.031$).
- `Why ->` Pre-2025 trial checklists omit open-science disclosures; unlogged LLM screening risks hallucinated exclusions; single-model OLS ignores high-dimensional confounding and specification fragility.
- `Hypothesis ->` Re-auditing under `CONSORT 2025`, `PRISMA-trAIce`, and a 48-specification `DML` multiverse will reveal whether the treatment effect survives Neyman-orthogonal cross-fitting.
- `Verify ->` `CONSORT 2025` (30/30 items), `verify-citations` (2 phantom DOIs quarantined), `DML` 5-fold cross-fitting + 48-spec curve.
- `Lesson ->` `SCI-R147..R153`: never promote single-specification `p < 0.05` claims without multiverse bounds and PID-verified citations.

## 2. Audit Execution Summary
1. **CONSORT 2025 & SPIRIT 2025 Alignment:** Mapped protocol (`OSF` registration) to 34-item `SPIRIT 2025` and trial report to 30-item `CONSORT 2025`, adding explicit data-sharing repository DOI and `RoB 2` domain disclosures.
2. **PRISMA-trAIce & Citation Firewall:** Logged LLM model version, prompt template, and human-AI agreement ($\kappa = 0.89$); flagged and quarantined 2 phantom DOIs via `verify-citations` (`SCI-R150`).
3. **DML & Multiverse Curve:** Estimated ATE across 48 defensible specifications (3 nuisance learners $\times$ 4 covariate sets $\times$ 2 outlier rules $\times$ 2 missing-data imputations) using 5-fold cross-fitting (`SCI-R151`, `SCI-R153`). Median ATE = $-0.18$ SD (IQR $[-0.23, -0.14]$); 44/48 (91.7%) specifications remained consistent.
4. **FAIR4RS & RO-Crate 1.2:** Packaged analysis code (`SWHID` + `CITATION.cff` + MIT) and `ro-crate-metadata.json` (`w3id.org/ro/crate/1.2`).
