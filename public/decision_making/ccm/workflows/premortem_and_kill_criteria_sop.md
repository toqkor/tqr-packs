---
type: Reference
title: "SOP: Pre-Mortem & Kill-Criteria"
description: "Gary Klein Pre-Mortem inversion, Pearl L3 counterfactual failure tracing, and quantitative kill-switch triggers."
tags: [tqr, decision_making, sop, premortem, kill_criteria, tail_risk]
status: stable
generated: { by: "agent:domain-architect", at: "2026-12-11T12:18:00Z" }
verified:
  - { by: "agent:domain-architect", at: "2026-12-11T12:18:00Z" }
stale_after: "2027-06-11"
ccm_layer: workflow
tqr_version: "2026.12.11"
---

# Pre-Mortem & Kill-Criteria SOP

1. **Temporal Inversion:** Assume it is 6–12 months post-launch and the decision **failed catastrophically** (not merely underperformed).
2. **Independent Failure Brainstorm:** List $\ge 5$ distinct causal failure modes across Technical, Market/User, Tail-Risk/Ergodic, and Governance/Regulatory axes.
3. **Early-Warning Leading Indicators:** Map each failure mode to an observable leading metric (not a lagging outcome) and a concrete measurement cadence.
4. **Hard Kill-Switches & Rollback:** Define unambiguous numeric thresholds (`metric < threshold for N days`) that automatically trigger rollback (`TWO_WAY_DOOR`) or wind-down (`ONE_WAY_DOOR`) without sunk-cost renegotiation.
5. **Record:** Populate [`premortem_kill_sheet.md`](../../materials/templates/premortem_kill_sheet.md) and attach to the 5-Layer ADR.
