---
type: Workflow
title: "Workflow: Causal & Experimental Audit"
description: "End-to-end workflow for auditing causal DAGs, experimental power, TOST equivalence, missing-data handling, and unmeasured confounding sensitivity."
tags: [science, workflow, causality, experimental-design, power, tost]
status: stable
generated: { by: "agent:sci-domain-core", at: "2026-12-15T14:25:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: workflows
x-tqr-version: "2027.01.03"
---

# Workflow: Causal & Experimental Audit

1. **Stage-0 Pre-Flight:** Verify pre-registration ID, locked primary endpoint, and SESOI (`SCI-R021..R023`).
2. **DAG & Identification Audit:** Construct/audit causal DAG; verify backdoor/IV/RDD/DiD assumptions and flag collider or post-treatment bias (`SCI-R003..R012`).
3. **Statistical & Power Audit:** Recompute power (`>= 0.80`), verify `TOST` for null claims, check multiplicity control, and audit `MCAR`/`MAR`/`MNAR` handling (`SCI-R024..R036`).
4. **Sensitivity & Arithmetic Check:** Compute `E-value` / Rosenbaum bounds and run GRIM/consistency checks (`SCI-R013`, `SCI-R112`).
5. **Independent Verification (`author != verifier`):** Second pass confirms pinned seeds/scripts in `scratch/` and emits structured `SDD check ->`..`Lesson ->` receipt.
