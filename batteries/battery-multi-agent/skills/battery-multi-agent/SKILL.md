---
type: Skill
name: battery-multi-agent
title: Multi-Agent Bernstein and Verification Host Skill
description: Enforce Bernstein-disjoint subagent write sets, strict author!=verifier separation, and structured YAML handoff summaries.
tags: [tqr, battery, multi-agent, bernstein]
status: draft
generated: { by: "agent:w4-batteries-a", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
pack_protocol: harness-pack/v1.1
---

# Battery Multi-Agent Host Skill

Coordinate parallel subagents safely using deterministic pre-flight checks.

## Steps

1. Collect every concurrent worker's `agent`, `wave`, `read_set`, and `write_set`, then pass `assignments` to `battery_multi_agent_check`.
2. Pass `handoff_steps` to `battery_multi_agent_check` (or run `team-fleet audit-topology`) to quantify handoff tax and block `CONWAY_VIRTUAL_EMPLOYEE_HANDOFF` role silos.
3. Resolve every `write_write`, `write_read`, `read_write`, and unjustified sequential writer overlap before launching parallel tasks.
4. Verify independent sign-off by passing `author` and `verifier` (or `summary_yaml`) to `battery_multi_agent_check`.

## Guardrails

- Default Type I/II playbooks to one generalist agent plus an independent `READ_ONLY` verifier (`single_generalist_with_playbook`) unless justified by parallel disjoint slices, permission boundaries, or `author != verifier`.
- Partition concurrent workers across disjoint directories or explicit Git worktrees.
- Reject self-approval immediately whenever `author` matches `verifier` case-insensitively.
- Keep handoff summary contracts concise and parseable with all five required keys.
