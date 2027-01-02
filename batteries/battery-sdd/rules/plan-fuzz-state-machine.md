---
type: Rule
title: "Plan-Mode State Machine Declaration and Path Fuzzing Rule"
description: "Require explicit finite-state transitions, failure edges, and rollback invariants in multi-step implementation plans."
trigger: model_decision
globs: "**/plan.md, **/workflows/*.yaml, **/state*.py"
status: draft
tags: [rule, battery, sdd, state-machine, plan-fuzz]
generated: { by: "agent:w12-agents-skills-mcp", at: "2026-12-25T13:00:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Rule: Plan-Mode State Machine Declaration and Path Fuzzing Rule (`battery-sdd`)

Require explicit finite-state transitions, failure edges, and rollback invariants in multi-step implementation plans.

1. **Declare Explicit States and Transitions:** Enumerate every valid lifecycle state and terminal outcome (`COMMITTED`, `ROLLED_BACK`, `BLOCKED`, `WAITING_HUMAN`) before coding.
2. **Fuzz Edge Transitions Early:** Verify behavior on empty inputs, duplicate triggers, interrupted writes, and invalid state jumps inside the plan.
3. **Bound Retry Loops Deterministically:** Pair every retry or self-healing edge with an explicit max-attempt breaker and escalation path.
4. **Keep Rollback Idempotent:** Ensure any failed transition restores prior durable state without corrupting lockfiles or symlinks.
5. **Verify Umbrella SSoT Before Sizing:** Query `tqr paths show --json` and sibling packs or vaults during recon so standalone fallback stubs are never mistaken for the full corpus.
6. **Gate Both Plan and Build with Skill-Chaining and StateFuzz:** Embed a bracketed-list YAML FSM (`states: [...]` with `2..32` states, `terminals: [...]` with zero outgoing edges, strict `- { from: STATE_A, to: STATE_B }` dicts with zero extra inline keys such as `event:`) so bare-stdlib `plan_fuzz.py`, `fsm-engine validate --trials 1000`, and `skill-chain fuzz --trials 1000` parse and pass identically alongside Rostra adjudication and Eloquence audits (`score >= 80.0`), then pair the build with a seeded multi-walk runtime StateFuzz test.
7. **Clear Stop-Hook Write Latches Fast Before Ending a Turn:** After writing or editing any artifact, JSON state file (`plan.json`), or code file, run a Stop-hook-recognized verification command (`verify_conformance.py`, `publish-audit`, `pytest`, `ruff`, `mypy`, or `<slug>-maintenance drift`) as the last tool call; inside a standard sandbox where host virtualenv binaries are unmounted, run stdlib `python3 <slug>-genesis/scripts/verify_conformance.py --target <slug>-core --suite B --strict --json` (`< 2s`) for metadata/artifact latch clearance and reserve full `--suite all` for code/core changes.
