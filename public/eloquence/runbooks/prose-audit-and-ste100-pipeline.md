---
type: Reference
title: "Runbook - Prose Audit and ASD-STE100 Verification Pipeline"
description: "Step-by-step operational runbook for running Eloquence 21-category anti-slop audits and ASD-STE100 procedural checks."
tags: [tqr, eloquence, runbook, audit, ste100, quipu]
status: draft
generated: { by: "agent:w11-pub-corpora-b", at: "2026-12-25T12:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Runbook: Prose Audit and ASD-STE100 Verification Pipeline

## Procedure

1. **Run full Eloquence prose audit:**
   ```bash
   tqr eloquence audit --file README.md --mode descriptive --strict --json
   ```
   Confirm `passed == true`, `score >= 80.0`, `passive_voice_hits == 0`, and `ai_slop_hits == 0`.
2. **Run ASD-STE100 check on operational runbooks:**
   ```bash
   tqr eloquence ste100 --file runbooks/prose-audit-and-ste100-pipeline.md --mode procedural --strict --json
   ```
   Confirm zero over-length sentences (`<= 20` words) and zero unapproved verbs.
3. **Archive the SHA-256 `quipu_receipt`** emitted in the JSON output alongside the publication check record.
