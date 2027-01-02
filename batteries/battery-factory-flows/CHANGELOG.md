# Changelog

This file records human-facing releases for `battery-factory-flows` starting from the clean-genesis `2.0.0` baseline.

## [2.6.0] - 2027-01-02

### Changed

- Expanded `skills/oss-portfolio-upgrader/SKILL.md` with hybrid Python + Safe Rust acceleration, IPC worker-loop, benchmark parity, and defense-in-depth hardening gates.
- Synchronized pack version, package `__version__`, compiled `genome/`, and publish allowlist/receipt with `tqr-core v2.6.0`.

## [2.5.0] - 2026-12-28

### Added

* **Declarative Board Workflow & Authority Envelope (`board_workflow.py`):** Added `parse_and_validate_workflow_md()` (validating `tracker`, `polling`, `workspace`, `agent` limits, exact `Decimal` `daily_budget_usd` rejecting floats/booleans, secret hygiene, and issue prompt variables) and `validate_board_authority_envelope()` (`Ticket != Session != PR` decoupling, stage escalation blocking, `ONE_WAY_DOOR` human approval, and host-brokered worker credential isolation), wired into `factory_meow` (`workflow_contract`, `board_authority`).

### Changed

* **Issue-Board Control Plane Skill (`skills/symphony-board/SKILL.md`):** Updated skill to reference vendor-neutral `board_workflow` primitives while preserving the stable skill slug and `CONVEYOR_VERSION = "2.3.0"` wire contract.

## [2.4.0] - 2026-12-27

### Added

- Added Formula v2 DAG compilation (`FormulaStepSpec`, `compile_formula_v2_graph`), Automation Orders (`OrderTriggerKind`, `OrderSpec`, `evaluate_order_dispatch`), Bounded Convergence (`ConvergencePolicy`, `evaluate_convergence_step`), and StateFuzz FSM verification (`verify_formula_fsm_statefuzz`).
- Wired `compile_formula`, `evaluate_order`, and `evaluate_convergence` into `factory_meow`, FastAPI routes, CLI `meow`, and `fleet-formula-conveyor-internal` skill chain.
- Replaced legacy orchestration doc with vendor-neutral `docs/FLEET_AND_FORMULA_ORCHESTRATION.md`.

## [2.3.0] - 2026-12-26

### Added

- Added MEOW SQLite WAL engine, LoopDoctor/TieredRubricFunnel/EarnedAutonomyPolicy/HoldoutOracleGuard/SlopEntropyGuard, factory_meow MCP tool, CLI, and interactive FastAPI routes.

## [2.0.0] - 2026-12-24

Initial clean-genesis release of the Tier-2 `battery-factory-flows` starter battery.

### Added

* **Open Factory Spec Validator (`validate_ofs_manifest`):** Validates `ofs/v1` headers, `single|fleet` modes, private quarantine locks, monotonic stage order, and deterministic-before-LLM scorer ordering.
* **Bernstein Write-Set Checker (`check_worker_write_sets`):** Detects direct and nested directory write overlaps across concurrent worker definitions.
* **Line Builder (`build_factory_line_descriptor`):** Constructs normalized domain-agnostic production line descriptors enforcing private quarantine caps.
* **Declarative Conveyor (`harness_pack_conveyor`):** Added `workflows/harness_pack_conveyor.yaml` and dynamic `register_workflows()` plus `register_factory_lines()` hooks.
* **MCP Tool and Tests:** Added `battery_factory_ofs_check`, `examples/01_minimal_fixture.py`, `tests/test_battery.py`, and federated Pack-Genesis metadata.
