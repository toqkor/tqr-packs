---
type: Skill
name: wf-sdd-delivery
title: "Wf Sdd Delivery"
description: "Core SDD feature and hotfix delivery workflow routing tasks through PDD 5-layer rationale, Bernstein disjoint parallel slices, bounded TDD red-green convergence, dialectical risk gate, and QUIPU witness sealing."
status: draft
tags: [tqr, skill, battery-sdd]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Workflow: `core_sdd_delivery`

## Metadata & Executive Owner
- **Workflow ID:** `core_sdd_delivery`
- **Plugin:** `tqr-wf-core` (`optional: false`)
- **Domain / Overlap Group:** `coding` / `engineering_delivery`
- **Executive Owner:** `corp-cto-architect` (partners with `corp-vp-engineering` on slice execution)
- **Entry Stage:** `intake` -> **Exit Stage:** `done` (`exit_status: "completed"`)

## Shared vs Independent Bricks

| Category | ID / Stage | Purpose |
| :--- | :--- | :--- |
| **Shared Brick** | `stage0_intake` (`intake`) | Normalizes task context and sets `stage0_validated=True`, `intake_normalized=True`. |
| **Shared Brick** | `pdd_rationale_gate` (`pdd_rationale`) | Records 5-layer PDD decision rationale (`rationale_verified=True`, `rationale_layers=5`). |
| **Shared Brick** | `tdd_red_green_loop` | Deterministic Red-Green-Refactor step decrementing `failing_tests` until `0`. |
| **Shared Brick** | `dialectical_risk_gate` (`risk_gate`) | Validates `TWO_WAY_DOOR` vs `ONE_WAY_DOOR` reversibility (`risk_checked=True`). |
| **Shared Brick** | `quipu_witness_seal` (`witness_seal`) | Computes 16-char SHA-256 deterministic `witness_seal` (`sealed=True`). |
| **Independent Step** | `route_task_type` | 3-way branch dispatcher on `task_type`. |
| **Independent Step** | `hotfix_triage` | Isolates regression root cause and minimal hotfix write-set. |
| **Independent Step** | `feature_sdd_plan` | Partitions feature spec into disjoint Bernstein slices. |
| **Independent Step** | `standard_task_plan` | Scopes standard engineering plan and module write boundaries. |
| **Independent Step** | `bernstein_parallel_impl` | Fans out disjoint write-set slices in parallel (`W_i ∩ W_j = ∅`). |

## Invariants, Branches & Bounded Convergence

### Entry & Exit Invariants
- **Entry (`inv_valid_door_type`):** `door_type == None or door_type in ('TWO_WAY_DOOR', 'ONE_WAY_DOOR')` (`on_fail: halt_human_gate`).
- **Exit (`inv_stage0_validated`):** `stage0_validated == True` (`on_fail: fail_invariant`).
- **Exit (`inv_risk_checked`):** `risk_checked == True` (`on_fail: halt_human_gate`).
- **Exit (`inv_witness_sealed`):** `sealed == True` (`on_fail: fail_invariant`).

### `if / elif / else` Branch (`route_task_type`)
```text
if task_type == 'hotfix'   -> hotfix_triage
elif task_type == 'feature' -> feature_sdd_plan
else                        -> standard_task_plan
```
All three branches converge into `bernstein_parallel_impl` -> `tdd_red_green_loop`.

### Bounded `while` Convergence Loop (`tdd_red_green_loop`)
- **Exit Predicate:** `failing_tests == 0`
- **Bounds:** `max_iterations = 3`, `circuit_breaker_strikes = 3`
- **Step Action:** Run `tdd_red_green_loop` (`while failing_tests > 0 and iteration < max_iterations`) until tests turn green (`tdd_phase == "green"`) or the 3-iteration circuit breaker trips.

## Execution Interfaces

### 1. TQR CLI (`--dry-run --json`)
```bash
tqr workflow validate core_sdd_delivery --json
tqr workflow run core_sdd_delivery --dry-run --json \
  --args '{"task":"Harden transport retries","task_type":"feature","door_type":"TWO_WAY_DOOR","failing_tests":1}'
```

### 2. Antigravity `run_workflow` Script
- **Script Path:** `workflows/core_sdd_delivery/agy_runner.py`
- **Entrypoint:** `async def run_core_sdd_delivery(workflow_args: dict[str, Any]) -> dict[str, Any]` (invoked via `asyncio.run(main())` reading global `args`).
- **Execution Flow:**
  1. `phase("stage0_intake_and_rationale")` + `if/elif/else` planner agent (`model="flash"`, `_PLAN_SCHEMA`).
  2. `phase("bernstein_parallel_impl")` via `await parallel(slices, ...)` with shared workspace isolation.
  3. `phase("tdd_red_green_loop")` bounded `while failing_tests > 0 and iteration < 3` loop.
  4. `phase("dialectical_risk_gate")` (`_GATE_SCHEMA`) and `phase("quipu_witness_seal")` returning summary dict.

## domain Prototypes Arsenal Bindings

Bound Track-3 domain prototypes (`#1..#63`) for this workflow:

| # | Prototype | Stage(s) | CLI Invocation |
| :-: | :--- | :--- | :--- |
| 1 | `toc-flow-profiler` | `feature_sdd_plan, standard_task_plan` | `toc-flow-profiler analyze . --json` |
| 2 | `flake-chaos-gate` | `tdd_red_green_loop` | `flake-chaos-gate audit tests --json` |
| 5 | `arg-borrow-compiler` | `pdd_rationale` | `arg-borrow-compiler check argument.json --json` |
| 6 | `shoshin-pr-gate` | `risk_gate` | `shoshin-pr-gate review . --json` |
| 7 | `decision-stack-debugger` | `pdd_rationale` | `decision-stack-debugger unwind decision.json --json` |
| 13 | `rustport-ffi-architect` | `feature_sdd_plan, bernstein_parallel_impl` | `rustport-ffi-architect analyze src/ --json` |
| 17 | `cicero-flamegraph-advisor` | `hotfix_triage, bernstein_parallel_impl` | `cicero-flamegraph-advisor analyze profile.folded --json` |
| 25 | `agent-ready-completion-gate` | `verify_gate` | `agent-ready-completion-gate audit . --json` |
| 28 | `code-stratigraph-tectonics` | `recon_hotspot` | `code-stratigraph-tectonics analyze . --json` |
| 30 | `pytest-blackbox-memento-ci` | `tdd_verify` | `pytest-blackbox-memento-ci verify-docs README.md --json` |
| 32 | `hyle-historia-commit-rhetor` | `adr_review` | `hyle-historia-commit-rhetor analyze src --json` |
| 33 | `thermo-wavelet-chronos-cache` | `cache_memoize` | `thermo-wavelet-chronos-cache compress series.json --json` |
| 37 | `praemissa-kuleshov-logos-graph` | `spec_premises` | `praemissa-kuleshov-logos-graph cascade dag.json --json` |
| 44 | `chronos-ultradian-metabolic-scheduler` | `circadian_risk` | `chronos-ultradian-metabolic-scheduler pack tasks.json --json` |
| 48 | `zeigarnik-phoenix-scent-ignite` | `context_reload` | `zeigarnik-phoenix-scent-ignite ignite task.json --json` |
| 49 | `miller-guillotine-paradox-focus` | `scope_prune` | `miller-guillotine-paradox-focus prune backlog.json --json` |
| 50 | `sq3r-sapir-gardenpath-syntax` | `spec_clarity` | `sq3r-sapir-gardenpath-syntax lint spec.md --json` |
| 51 | `kintsugi-chaos-neznaiko-resilience` | `postmortem_verify` | `kintsugi-chaos-neznaiko-resilience lint-shell script.sh --json` |
| 52 | `quantum-hypothesis-state-bisector` | `debug_bisect` | `quantum-hypothesis-state-bisector bisect trace.json --json` |
| 56 | `triz-contradiction-metis-crucible` | `architecture_contradiction` | `triz-contradiction-metis-crucible solve --improving 9 --worsening 27 --json` |
| 59 | `veteran-api-mdd-archeology` | `mdd_bijection` | `veteran-api-mdd-archeology verify-bijection . --json` |
