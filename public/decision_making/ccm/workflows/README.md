---
type: Reference
title: "Decision-Making Workflows & SOPs Index"
description: "L2/L3 operational Standard Operating Procedures for the decision_making domain."
tags: [tqr, decision_making, workflows, sop]
status: stable
generated: { by: "agent:domain-architect", at: "2026-12-11T12:18:00Z" }
verified:
  - { by: "agent:domain-architect", at: "2026-12-11T12:18:00Z" }
stale_after: "2027-06-11"
ccm_layer: workflow
tqr_version: "2026.12.11"
---

# Decision-Making Workflows (`ccm/workflows/`)

| SOP | File | When to Use |
| :--- | :--- | :--- |
| **End-to-End Decision Crucible** | [`end_to_end_decision_crucible_sop.md`](end_to_end_decision_crucible_sop.md) | Any non-trivial strategic, architectural, or capital decision (`decision_spec.yaml` $\to$ `tqr-decide` $\to$ 5-Layer ADR). |
| **Multi-Agent Tribunal** | [`multi_agent_tribunal_sop.md`](multi_agent_tribunal_sop.md) | Contested choices, `B2/B3` compute budgets, or `TWO_WAY_DOOR` stalemates (`rostra` + Sunstein blind priors). |
| **Parliamentary Swarm Factions** | [`parliamentary_swarm_factions_sop.md`](parliamentary_swarm_factions_sop.md) | Westminster 4-stage multi-faction debate (`faction-gov`/`opp`/`cross` + `speaker-arbiter` + `tqr-decide parliament`). |
| **Pre-Mortem & Kill-Criteria** | [`premortem_and_kill_criteria_sop.md`](premortem_and_kill_criteria_sop.md) | Mandatory before any `ONE_WAY_DOOR` commitment or high-stakes venture/architecture launch. |
