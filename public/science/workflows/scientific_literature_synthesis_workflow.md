---
type: Workflow
title: "Workflow: Scientific Literature Synthesis (PRISMA 2020)"
description: "End-to-end workflow for systematic literature retrieval, retraction screening, dual extraction, GRADE certainty, and independent verification."
tags: [science, workflow, prisma, synthesis, grade, rob2]
status: stable
generated: { by: "agent:sci-domain-core", at: "2026-12-15T14:25:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: workflows
x-tqr-version: "2027.01.03"
---

# Workflow: Scientific Literature Synthesis

1. **Triage (`SDD × BSSN`):** Trigger 4-layer SDD for multi-study synthesis; lock `PICO`/`PECO` and inclusion criteria.
2. **Search & Deduplicate:** Query `>= 2` databases + registries; log exact queries and deduplicate overlapping trial cohorts (`SCI-R043..R044`, `SCI-R054`).
3. **Screen & Retraction Gate:** Run dual independent screening and screen all DOIs against Crossref/Retraction Watch (`SCI-R045..R046`, `SCI-R053`).
4. **Extract & Grade:** Extract `N`, effect sizes (95% CI), `RoB 2` bias, and `GRADE` certainty separately (`SCI-R047..R049`).
5. **Synthesize & Verify (`author != verifier`):** Run `REML` meta-analysis + leave-one-out sensitivity only when heterogeneity permits; independent verifier checks PRISMA flow counts and `[1..N]` citation bijection (`SCI-R050..R060`, `SCI-R101`, `SCI-R109`).
