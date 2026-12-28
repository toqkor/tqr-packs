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
