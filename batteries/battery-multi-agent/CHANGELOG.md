# Changelog

This changelog records human-facing releases for `battery-multi-agent` starting from the clean-genesis `2.0.0` baseline.

## [2.6.0] - 2027-01-02

### Added

* **Sandbox vs Coordinator Rollup Split (`rules/battery-multi-agent.md`):** Expanded Rule 7 to isolate cross-worker scratch, tombstoned names, and scripts under `/tmp/<task>/`, and added Rule 8 splitting sandbox worker stdlib checks from coordinator host-MCP rollup.
* **Dual-Parser YAML FSM Contract (`skills/skill-chaining/SKILL.md`):** Added Rule 4 and normalized `states`/`terminals` to bracketed flow lists so `fsm-engine` and `skill-chain fuzz` parse and verify identically.

### Changed

* **v2.6.0 Release Alignment:** Bumped pack metadata, plugin `PACK_VERSION`, and README badge to `2.6.0`.

## [2.5.1] - 2026-12-30

### Added

* **Swarm Handoff & Reply Hygiene (`rules/battery-multi-agent.md`):** Added Rule 7 enforcing shared temporary cross-worker handoff directories, pre-`kill` output rescue, and clean user-reply turns without `swarm_wait`.

## [2.5.0] - 2026-12-28

### Added

* **Parallel Tripwires, Edge-Supervisor Routing & Isolation Tiers (`supervisor_and_guardrails.py`):** Added `evaluate_parallel_tripwire_guardrails()`, `plan_edge_supervisor_handoff()`, `build_adversarial_review_and_rescue()` (strict cross-author and optional cross-model review/rescue envelopes), and `classify_workspace_isolation_tier()` (4-tier shared-readonly -> git-worktree -> container -> microVM classification), wired into `battery_multi_agent_check`.

## [2.4.0] - 2026-12-27

### Added

- **Vendor-Neutral Fleet Orchestrator (`fleet_orchestrator.py`):** Replaced legacy vendor-specific orchestration with `FleetOrchestrator`, `FleetRoleArchetype`, `WorkUnitScope`, `ControlUnitKind`, `WorkerPoolConfig`, `reconcile_worker_pool()`, `verify_fleet_fsm_statefuzz()`, `team_fleet` MCP tool, `team-fleet` CLI, and `/pools` + `/fsm/verify` FastAPI routes.
- **Handoff-Tax and Role-Boundary Auditing (`handoff_topology.py`):** Added `HandoffJustification(StrEnum)` and `audit_handoff_topology()` computing cross-wave handoff hops, exponential context retention `(1.0 - context_loss_per_hop) ** sequential_handoffs`, `latency_overhead_ms`, Bernstein per-wave conflict checks, `CONWAY_VIRTUAL_EMPLOYEE_HANDOFF` detection, and `recommended_mode` (`"single_generalist_with_playbook"` vs `"justified_multi_agent"`).
- **MCP, FastAPI, and CLI Surfaces:** Extended `battery_multi_agent_check` with optional `handoff_steps` validation, added `audit_topology` to `team_fleet`, mounted `POST /topology/audit`, and registered `team-fleet audit-topology`.
- **OKF Rule and Skill Refinement:** Added `rules/handoff-tax-and-role-boundaries.md` and refined `skills/parallel-agent-orchestration/SKILL.md` (Law 3) and `skills/battery-multi-agent/SKILL.md` to default Type I/II playbooks to one generalist plus an independent `READ_ONLY` verifier.

## [2.3.0] - 2026-12-26

### Added

- Added AgentTeamCoordinator SQLite WAL DAG/mailbox, convoy/hook/lease/patrol/merge-gate orchestration, MCP tool, CLI, and FastAPI routes.

## [2.0.0] - 2026-12-24

Initial clean-genesis release of the `battery-multi-agent` (`tqr-battery-multi-agent`) starter battery.

### Added

* **Bernstein Conflict Detector (`detect_write_set_conflicts`):** Added wave-scoped POSIX prefix overlap detection covering `write_write`, `write_read`, and `read_write` hazards across subagent pairs.
* **Author-Verifier Separation Guard (`verify_author_verifier_separation`):** Added strict case-insensitive non-empty identity checks blocking self-approval across primary verifiers and reviewer lists.
* **YAML Summary Contract Validator (`validate_yaml_summary_contract`):** Added a pure-stdlib YAML summary parser verifying required handoff fields, status enumerations, changed-file lists, and independent verifier separation.
* **HarnessPack v1 Integration (`BatteryMultiAgentPlugin`):** Registered `battery_multi_agent_check` via `register_mcp_tools()`, bounded host assets (`<= 8000` chars) via `register_host_assets()`, and factory metadata via `register_factory_lines()`.
* **Verification and Federated Genesis:** Added `examples/01_minimal_fixture.py`, `tests/test_battery.py`, `factory.yaml`, `PUBLISH_ALLOWLIST.toml`, and `genesis/` reconstruction specs.
