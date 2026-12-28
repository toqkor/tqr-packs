---
type: Reference
title: "Runbook - End-to-End Decision Crucible"
description: "Operational runbook executing door classification, Dung argumentation, TOPSIS/VIKOR MCDA ranking, and 5-layer ADR validation."
tags: [tqr, decision-making, runbook, crucible, mcda, dung]
status: draft
generated: { by: "agent:w11-pub-corpora-b", at: "2026-12-25T12:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Runbook: End-to-End Decision Crucible

## Procedure

1. **Classify door reversibility:**
   ```bash
   tqr decision door --action "Migrate schema layout" --blast-radius organization --rollback-hours 48 --json
   ```
   If `door_type == "ONE_WAY_DOOR"`, enforce human approval (`WAITING_HUMAN`).
2. **Adjudicate contested claims:**
   ```bash
   tqr decision argue --arguments a,b,c --attacks c:b,b:a --json
   ```
   Verify `conflict_free == true` and record `receipt_sha256`.
3. **Rank alternatives with TOPSIS and VIKOR:**
   ```bash
   tqr decision mcda --json
   ```
   Inspect both `recommended_alternative` (TOPSIS) and `vikor_best_alternative` (VIKOR).
4. **Validate 5-layer rationale contract:**
   ```bash
   tqr pdd rationale --action "Migrate schema layout" --door ONE_WAY_DOOR --json
   ```
