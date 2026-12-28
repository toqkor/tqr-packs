---
type: Skill
name: battery-multi-agent
title: Battery Multi-Agent Operational Skill
description: Detect Bernstein write-set conflicts across parallel subagents, enforce strict author!=verifier separation, and validate YAML handoff summary contracts via battery_multi_agent_check.
tags: [tqr, battery, multi-agent, bernstein, orchestration]
status: draft
generated: { by: "agent:w4-batteries-a", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
pack_protocol: harness-pack/v1.1
license: MIT
---

# `battery-multi-agent` Operational Guide (`v2.0.0`)

Use `battery-multi-agent` before launching concurrent subagent waves and before accepting any peer handoff summary.

## Core Capabilities

1. **Bernstein Write-Set Conflict Detector (`detect_write_set_conflicts`):** Groups subagent assignments by `wave` and checks every concurrent pair for `write_write`, `write_read`, and `read_write` overlaps using normalized POSIX path prefixes.
2. **Author vs. Verifier Separation (`verify_author_verifier_separation`):** Enforces case-insensitive `author != verifier` identity checks across both single verifiers and optional reviewer rosters.
3. **YAML Summary Contract Validator (`validate_yaml_summary_contract`):** Parses compact YAML handoff summaries in pure stdlib Python, checks required fields (`task_id`, `author`, `verifier`, `status`, `files_changed`), validates status values (`pass`, `fail`, `blocked`, `pending`), and enforces `author != verifier` automatically.

## Ordered Workflow

1. Declare explicit `agent`, `wave`, `read_set`, and `write_set` maps for every planned worker.
2. Invoke `battery_multi_agent_check` before dispatching workers; abort dispatch whenever `disjoint` returns `false`.
3. Collect each worker's YAML handoff summary and pass `summary_yaml` to `battery_multi_agent_check` before advancing to the next wave.

## Operational Invariants

- Never dispatch two workers in the same wave whose `write_set` entries share a parent directory.
- Never allow an author identity to appear as its own `verifier` or sole approving reviewer.
- Require concrete `files_changed` entries in every closing handoff summary.

Read [docs/REFERENCE_AND_TROUBLESHOOTING.md](docs/REFERENCE_AND_TROUBLESHOOTING.md) for contract schemas and diagnostics.
