# Changelog

This file records human-facing release milestones for `tqr-domain-software-factory` starting from the clean-genesis `2.0.0` baseline.

## [2.6.0] - 2027-01-02

### Changed

* Synchronized pack version, `genesis/` blueprints, `PUBLISH_ALLOWLIST.toml`, and `PUBLISH_RECEIPT.json` with `tqr-core v2.6.0`.
* Aligned `harness-pack/v1.1` compatibility with the v2.6.0 mode-scoped task brief and session-scope release.

## [2.5.0] - 2026-12-28

### Added

* **7-Phase DDD Event Storming Validator & Facilitator Trigger (`event_storming.py`, `plugin.py`):** Added `EVENT_STORMING_PHASES`, `validate_event_storming_board()` (timeline monotonicity, pivotal events, actor/command linkage, policy triggers, hotspot tracking, unique aggregate bounded-context ownership), and `evaluate_facilitator_autonomy_trigger()` (anti-dominance cooldown, gentle probe, hotspot escalation, phase advance), wired into `sf_forge_kanban` (`event_storming_validate`, `event_storming_facilitator`) and `POST /api/v1/packs/software-factory/event-storming/validate`.

### Fixed

* **Legacy Blueprint & Skill Links:** Repaired stale relative import paths across `skills/` and `architecture/ai_software_factory_blueprint.md`.

## [2.4.0] - 2026-12-27

### Added

- Added `WorkspaceTargetSpec`, `validate_workspace_target()`, and `verify_conveyor_fsm_statefuzz()` in `forge_crm.py` verifying both the 8-state `ofs/v1` + `andon_quarantine` FSM and the 14-state Forge Release Conveyor FSM via `bridge_statefuzz_verify` with stdlib BFS fallback.
- Exposed `register_workspace` and `verify_conveyor_fsm` actions in `_tool_sf_forge_kanban`, `POST /workspaces/validate` and `GET /conveyor/fsm` FastAPI routes, and `factory fsm-check --json` CLI subcommand.
- Implemented `register_skill_chains()` with `forge-conveyor-statefuzz-internal` and `forge-release-dossier-public` (`["rostra-debate", "eloquence-plain-language-ia"]`, `eloquence_gate=True`).
- Added Knowledge Palace v2 tunnel `tunnel_software_factory_okf_git_cortex_fleet_memory`.

## [2.3.0] - 2026-12-26

### Added

- Added ForgeDatabase CRM with Little's Law Kanban metrics, UTRE/SROS/OpenLineage envelopes, AST diff delta & formal interleaving checker, sf_forge_kanban MCP tool, CLI, and FastAPI routes.

## [Unreleased]

- Ready for federated public fleet verification under `harness-pack/v1`.

## [2.0.0] - 2026-12-24

Initial clean-genesis release of the public domain-agnostic `software_factory` pack (`tqr-domain-software-factory`).

### Added

- **7-Stage `ofs/v1` Conveyor and Egress Gate (`tqr_domain_software_factory.plugin`):** Added `evaluate_conveyor()`, `evaluate_egress_gate()`, `AndonQuarantine`, and SHA-256 `EvidenceBundle` primitives with strict fail-closed quarantine locks.
- **Forge, Orbit, Portfolio, Prototype, and Elastic Pod Engines:** Added `validate_forge_stage()`, `analyze_orbit_drift()`, `score_portfolio_health()`, `route_prototype_catalog()`, and Kahn/Bernstein `coordinate_elastic_pod()` with zero hardcoded domain lines.
- **Five Dynamic CLI Subcommands:** Mounted `factory`, `forge`, `orbit`, `portfolio`, and `prototypes` (`status`, `check`, `--json`) via `register_cli_commands`.
- **Full HarnessPack v1 Integration:** Added MCP tools (`factory_conveyor_status`, `forge_stage_check`, `factory_egress_gate`), FastAPI routes (`/api/v1/packs/software-factory/{status,conveyor,egress}`), Workbench view, Palace wing, `packs-public-fleet` line descriptor, `harness_pack_conveyor` workflow, and isolated evidence data vault.
