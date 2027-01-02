---
type: Rule
title: Multi-Agent Isolation and Independent Verification Rule
description: Enforce Bernstein write-set disjointness, strict author!=verifier separation, and structured YAML handoff summaries across parallel agents.
trigger: model_decision
globs: "**/agents/*.md, **/workflows/*.yaml, **/factory.yaml"
status: draft
tags: [rule, battery, multi-agent, bernstein, orchestration]
generated: { by: "agent:w10-batteries-12-unify", at: "2026-12-25T10:50:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Rule: Multi-Agent Isolation and Independent Verification (`battery-multi-agent`)

1. **Prove Bernstein Disjointness Before Fan-Out:** Confirm zero overlapping `write_set` or `write_read` path prefixes among workers scheduled in the same wave.
2. **Sequence Dependent Workers Across Waves:** Increment `wave` whenever a downstream agent reads artifacts that an upstream worker writes.
3. **Enforce `author != verifier` Strictly:** Block self-approval by rejecting matching `author` and `verifier` identifiers (case-insensitive) in both direct checks and YAML summaries.
4. **Emit Structured YAML Handoff Summaries:** Close every delegated slice with `task_id`, `author`, `verifier`, `status` (`pass|fail|blocked|pending`), and `files_changed`.
5. **Respect the 8000-Character Asset Ceiling:** Keep coordination briefs and host rules compact so every emitted hook stays at or below `8000` characters.
6. **Retain Sleeping Authors Until Holdout Sign-Off:** In `/swarm` sessions, keep completed artifact authors in `waiting` state (zero token cost) rather than calling `kill` before the independent `READ_ONLY` verifier posts `PASS`; premature termination orphans `[FAIL]` rework handoffs and triggers `[stall]` escalations.
7. **Isolate Cross-Worker Scratch, Tombstoned Names, and Scripts in Swarm:** Exchange cross-worker handoff JSON and helper Python scripts through a shared `/tmp/<task>/` directory rather than another agent's private brain folder or inline multiline `python3 -c` (`RULE_10_INLINE_PYTHON_C`), never reuse killed worker names across follow-up waves in the same conversation (mint fresh `<role>-v2` names), copy required outputs before calling `kill`, and never invoke `swarm_wait` in a turn that replies directly to the user.
8. **Split Sandbox Worker Checks from Coordinator Host-MCP Rollup:** In `/swarm` runs, assign workers running under Standard Sandbox (`BypassSandbox: false`) strictly in-tree stdlib checks (`unittest`, `plan_fuzz.py`, `verify_conformance.py`, local package imports) and instruct them to flag unavailable host sidecars honestly instead of simulating output. Execute host-only MCP sidecars (`statefuzz`, `skill-chaining`, `exact-lens`, `trifecta-guard`, `witness-parity`, `rostra`, `expel`) from `@coordinator` during Wave-3 rollup, and strip shell metacharacters (`; < > { }`) from CLI sidecar string arguments such as `expel record`.
