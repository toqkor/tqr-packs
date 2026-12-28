---
type: Rule
title: "Quality Engineering Governance Rule"
description: "Mandatory deterministic thresholds and ISO 9001:2015+Amd 1:2024 StandardEditionGuard gates."
trigger: model_decision
globs: "**/*.md, **/*.py, **/factory.yaml"
tags: [tqr, quality, governance, rule]
status: draft
generated: { by: "agent:w4-packs-ops", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
---

# Quality Governance Rule

1. **StandardEditionGuard:** Cite active 2015-2024+ ISO standards, including `ISO 9001:2015+Amd 1:2024` Climate Action Clauses 4.1 and 4.2. Reject `ISO 9001:2008`, `ISO 19011:2003`, and `OHSAS 18001` fail-closed.
2. **Statistical Capability Gate:** Require `Cpk >= 1.33` for standard release acceptance and `Cpk >= 1.67` for critical characteristics.
3. **Metrology Gate:** Require AIAG MSA `%GRR < 10%` and `ndc >= 5` before approving measurement pipelines.
4. **FMEA Action Priority Gate:** Block automated promotion on any failure mode with Action Priority `H` until engineering controls lower risk.
5. **Flow Stability Gate:** Keep arrival-to-service ratio `rho <= 0.85` so Kingman queue latency stays bounded.
6. **Independence Invariant:** Enforce `author != verifier` on every audit record and retain `verified: []` until an independent reviewer signs off.
