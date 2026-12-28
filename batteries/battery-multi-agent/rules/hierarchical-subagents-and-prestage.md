---
type: Rule
title: "Hierarchical Subagents, Flash Scouting, and Stage-0 Pre-Staging Rule"
description: "Bound nested subagent depth to <= 2, route multi-file reconnaissance to fast scout tiers, and verify Stage-0 readiness before fan-out."
trigger: model_decision
globs: "**/agents/*.md, **/workflows/*.yaml"
status: draft
tags: [rule, battery, multi-agent, hierarchy, scouting]
generated: { by: "agent:w12-agents-skills-mcp", at: "2026-12-25T13:00:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Rule: Hierarchical Subagents, Flash Scouting, and Stage-0 Pre-Staging Rule (`battery-multi-agent`)

Bound nested subagent depth to <= 2, route multi-file reconnaissance to fast scout tiers, and verify Stage-0 readiness before fan-out.

1. **Cap Delegation Depth at Two:** Prevent unbounded recursive agent spawning by enforcing `depth <= 2` across orchestrators and helpers.
2. **Use Fast-Tier Scouts for Broad Recon:** Dispatch compact read-only scouts (returning fact sheets <= 2000 chars) before invoking reasoning-tier builders.
3. **Run Stage-0 Readiness Checks First:** Confirm scripts, schemas, lockfiles, and clean-room paths exist before launching parallel workers.
4. **Retire Completed Helpers Cleanly:** Integrate helper outputs, verify results independently, and terminate temporary helpers before closing the wave.
