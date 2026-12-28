---
type: Skill
title: Eloquence Host Skill
name: eloquence
description: Audit prose with eloquence_audit and eloquence_ste100 to enforce active voice, zero slop, ASD-STE100 sentence bounds, and QUIPU SHA-256 receipts.
license: MIT
status: draft
generated: { by: "agent:w4-packs-gov", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
tags: [eloquence, ste100, mcp, skill]
---

# Eloquence Host Skill

Run `eloquence_audit` and `eloquence_ste100` before finalizing any user-facing report, specification, or README.

Verbose phrasing slows readers down and obscures concrete actions. Therefore, audit every draft until passive hits, slop hits, and em-dash counts reach zero.

## Steps

1. Classify the target document into one Diataxis quadrant (`tutorial`, `howto`, `reference`, or `explanation`).
2. Run `eloquence_audit` (MCP) or `tqr eloquence audit --json` on the draft.
3. Run `eloquence_ste100` in `procedural` mode for runbooks and checklists.
4. Fix every reported line and preserve the final `quipu_receipt.sha256` digest.
