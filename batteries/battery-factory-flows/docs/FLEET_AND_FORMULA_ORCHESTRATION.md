---
type: Architecture
title: "Fleet and Formula v2 Orchestration"
description: "Vendor-neutral multi-agent orchestration uniting Outcome Fleets, Formula v2 DAGs, Elastic Worker Pools, Automation Orders, Bounded Convergence, and StateFuzz conveyor verification."
tags: [tqr, fleet, formula-v2, multi-agent, orchestration, meow, orders, convergence, architecture]
status: stable
generated: { by: "human:pack", at: "2026-12-27T22:30:00Z" }
verified:
  - { by: "human:pack", at: "2026-12-27T22:30:00Z" }
stale_after: "2027-06-27"
ccm_layer: core-harness
tqr_version: "2.4.0"
---

# Fleet and Formula v2 Orchestration

TQR layers **Outcome Fleet** orchestration primitives on top of `tqr.teams` (`AgentTeamCoordinator`), `tqr.enterprise` (`CORPORATE_ROLES`), `taxis` BWM role taxonomy, and `agy_hooks` lifecycle enforcement. This architecture enables durable, restart-safe, multi-workspace agent fleets that dispatch work through persistent hooks and verified formulas rather than fragile chat memory.

## 1. End-to-End Fleet Propulsion and Merge Topology

```mermaid
flowchart TB
    OVERSEER["Overseer (human:pack / BOARD_FOUNDER)"] -->|"Strategy & ONE_WAY_DOOR"| LEAD["Fleet Lead (C_SUITE / Coordinator)"]
    LEAD -->|"Orders -> Convoy -> Sling"| HOOK["Persistent HookSlot (SQLite WAL)"]
    HOOK -->|"SessionStart / PreInvocation Propulsion"| WORKER["Elastic Worker Pool (Isolated Worktree)"]
    WORKER -->|"Checkpoint & Handoff"| HOOK
    PATROL["Fleet Lease & Convergence Patrol"] -->|"Stall Detect & Bounded Retry"| WORKER
    WORKER -->|"Verified Branch"| MERGE["Serialized Merge Queue"]
    MERGE -->|"Gate-0 + StateFuzz + Seal"| LEDGER["Hash-Chained Capability Ledger"]
```

## 2. Fleet and Formula v2 Primitive Matrix

| # | Fleet Primitive | TQR Counterpart and Enforcement | Operational Invariant |
| :--- | :--- | :--- | :--- |
| **1** | **Pool Archetypes** (`coordinator`, `worker`, `verifier`, `patrol`, `merge_queue`) | `tqr.enterprise` + `taxis` phases + `CustomAgentSpec` | Separation of `Discovery != Plan != Execute != Verify` and `author != verifier`; `patrol` is `write_access: false`. |
| **2** | **Formula v2 DAG** (`FormulaStepSpec`, `compile_formula_v2_graph`) | Topological wave planner + Bernstein disjointness + `verify_formula_fsm_statefuzz` | Concurrent steps in a wave satisfy `W_i & W_j = empty` and `W_i & R_j = empty`, and emit Work + Control nodes (`scope_check`, `fan_out`, `work`, `check`, `retry`, `tally`, `drain`). |
| **3** | **Propulsion Hooks** | `agy_hooks` (`evaluate_gupp_propulsion`, `evaluate_session_start`, `evaluate_preinvocation`, `evaluate_stop`) | When an agent holds an active `HookSlot`, lifecycle hooks inject bounded context (`<= 800` chars) and prevent premature exit. |
| **4** | **MEOW 4 States of Matter** | `tqr_battery_factory_flows.meow_engine` (`Beads` -> `Formula` -> `Protomolecule` -> `Molecule`) | Durable SQLite WAL checkpoints enable nondeterministic idempotence (NDI) across crashes or context compaction. |
| **5** | **Automation Orders** (`OrderSpec`, `evaluate_order_dispatch`) | `OrderTriggerKind` (`schedule`, `event`, `condition`, `manual`) + `evaluate_condition` | The dispatcher blocks `ONE_WAY_DOOR` orders from autonomous execution and enforces cooldowns and condition expressions deterministically. |
| **6** | **Bounded Convergence** (`ConvergencePolicy`, `evaluate_convergence_step`) | `max_iterations`, `max_stall_turns`, `circuit_breaker_strikes` | Prevents infinite repair loops by returning `converged`, `retry_refine`, or `halt_andon_quarantine`. |
| **7** | **StateFuzz Conveyor Verification** | `bridge_statefuzz_verify` with stdlib BFS fallback | Verifies 100% state reachability and valid transitions before any conveyor or formula executes. |
| **8** | **Hash-Chained Capability Ledger** | Tamper-evident SHA-256 hash chain + `QUIPU` attestation records | Every completed molecule and merge appends a prev-hash-linked ledger entry with verification digest. |

## 3. Formula v2, Orders, and Convergence API

1. **Formula v2 Compilation (`compile_formula_v2_graph`)**:
   - Topologically sorts `FormulaStepSpec` nodes into execution waves and rejects dependency cycles.
   - Verifies Bernstein write-write and write-read disjointness within every wave.
   - Emits Work and Control nodes and validates the resulting graph with `verify_formula_fsm_statefuzz`.
2. **Automation Orders (`evaluate_order_dispatch`)**:
   - Blocks autonomous execution when `door_type == "ONE_WAY_DOOR"` or `enabled is False`.
   - Enforces `cooldown_seconds`, `event_match`, and `condition_expr` via `evaluate_condition`.
3. **Bounded Convergence (`evaluate_convergence_step`)**:
   - Returns `converged` when `gate_passed` is true, `halt_andon_quarantine` when an execution hits `circuit_breaker_strikes`, `max_iterations`, or `max_stall_turns`, and `retry_refine` otherwise.
