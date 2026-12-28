---
type: Reference
title: "Runbook - PRISMA Synthesis, Edition Check, and TOST Abstention"
description: "Step-by-step runbook for checking active scientific standard editions and classifying equivalence results with TOST."
tags: [tqr, science, runbook, prisma, tost, abstention]
status: draft
generated: { by: "agent:w11-pub-corpora-b", at: "2026-12-25T12:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Runbook: PRISMA Synthesis, Edition Check, and TOST Abstention

## Procedure

1. **Screen reporting and diagnostic editions:**
   ```bash
   tqr science edition-check --text "Review follows PRISMA 2020, CONSORT 2025, ICD-11, and DSM-5-TR." --json
   ```
   Quarantine any study relying on superseded baselines (`PRISMA 2009`, `CONSORT 2010`, `ICD-10`, `DSM-IV`).
2. **Evaluate null or near-zero results via TOST equivalence:**
   ```bash
   tqr science tost --diff 0.02 --se 0.05 --lower -0.2 --upper 0.2 --primary-sources 2 --json
   ```
3. **Apply 4-state abstention verdict:** Emit `VERIFIED`, `UNVERIFIED`, `INCONCLUSIVE`, or `QUARANTINED` directly from the deterministic JSON output.
