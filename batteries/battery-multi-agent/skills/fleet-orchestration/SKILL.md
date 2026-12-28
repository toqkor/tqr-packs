---
type: Skill
name: fleet-orchestration
title: "Fleet Orchestration"
description: "Vendor-neutral Fleet orchestration with convoys, bounded worker pools, lease patrols, idempotency checkpoints, merge queue disjointness, and hash-chained ledger."
tags: [tqr, skill, battery-multi-agent, fleet, orchestration]
status: draft
generated: { by: "agent:fleet-core-multi-agent", at: "2026-12-27T22:30:00Z" }
verified: []
stale_after: "2027-06-27"
---

# Fleet Orchestration

Use this skill for durable multi-agent Fleet coordination on top of SQLite WAL state (`AgentTeamCoordinator` + `FleetOrchestrator`).

## Core Primitives

1. **Fleet Role Archetypes (`FleetRoleArchetype`):** `sovereign`, `coordinator`, `patrol`, `verifier`, `integrator`, `ephemeral_worker`, and `steward`. Resolve dynamically via `resolve_fleet_archetype()`.
2. **Work Unit Hierarchy (`WorkUnitScope`):** Use `hq-<slug>` for fleet-level convoys (`WorkUnitScope.FLEET`) and `<workspace>-<slug>` for workspace-scoped tasks (`WorkUnitScope.WORKSPACE`).
3. **Bounded Worker Pools (`WorkerPoolConfig`):** Configure `min_active`, `max_active`, `isolation` (`worktree`), and `cooldown_seconds`. Reconcile capacity with `reconcile_worker_pool()`.
4. **Control Units (`ControlUnitKind`):** Schedule `work`, `check`, `retry`, `fan_out`, `tally`, `drain`, and `scope_check` records in `control_units`.
5. **Durable Leases, Checkpoints & Capsules:** Bind tasks with `assign_work()`, record replay-safe steps via `record_idempotency_checkpoint()`, and hand off context with `handoff()`.
6. **Patrols, Merge Queue & Capability Ledger:** Reclaim expired leases via `run_lease_patrol()`, enforce Bernstein path disjointness in `process_merge_queue()`, and audit SHA-256 chain integrity with `verify_capability_ledger()`.
7. **StateFuzz Lifecycle Verification:** Run `verify_fleet_fsm_statefuzz()` (`team_fleet(action="verify_fsm")` or `team-fleet verify-fsm`) to prove `valid: True` and `unreachable_states: []`.
