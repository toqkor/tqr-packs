---
type: Reference
title: "Runbook - Prospective Hindsight Pre-Mortem and Kill-Criteria"
description: "Operational runbook for running a Klein Pre-Mortem and encoding objective kill-switches prior to ONE_WAY_DOOR execution."
tags: [tqr, decision-making, runbook, premortem, kill-criteria, risk]
status: draft
generated: { by: "agent:w11-pub-corpora-b", at: "2026-12-25T12:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Runbook: Prospective Hindsight Pre-Mortem and Kill-Criteria

## Procedure

1. **Set the retrospective frame:** Assume 12 months have passed and the candidate choice failed catastrophically.
2. **Collect independent failure histories:** Ask each reviewer to write 3-5 concrete failure mechanisms without viewing peer lists.
3. **Map top failure modes to objective tripwires:**
   - Assign an observable early-warning metric and exact numerical threshold to each top failure mode.
   - Define the immediate rollback or halt action (`TWO_WAY_DOOR` automatic revert vs. `ONE_WAY_DOOR` human escalation).
4. **Attach kill-criteria to L4 of the 5-layer ADR** (`materials/templates/decision_adr_5layer_template.md`) before submitting for approval.
