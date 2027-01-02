# Changelog

This file records human-facing releases for `battery-enterprise-hub` starting from the clean-genesis `2.0.0` baseline.

## [2.6.0] - 2027-01-02

### Changed

- Synchronized pack version, package `__version__`, compiled `genome/`, and publish allowlist/receipt with `tqr-core v2.6.0`.

## [2.5.0] - 2026-12-28

### Added

* **Job Catalog Inefficiency Auditor (`job_catalog.py`):** Added `audit_job_catalog_inefficiencies()` detecting missing measurable outcomes, duplicate shadow workflows, paved-over multi-role silos, missing deterministic validation tests on Type I/II jobs, and missing escalation rules on `ONE_WAY_DOOR` playbooks.

## [2.4.0] - 2026-12-27

### Added

- Added Outcome-First Agent Job Catalog & SIPOC Playbooks (`job_catalog.py`) with 4-tier automation triage (`JobAutomationTier`), lifecycle horizons (`JobWorkHorizon`), boundary justifications (`BoundaryJustification`), `SipocContract`, `PlaybookSpec`, anti-Conway generalist collapse (`resolve_job_execution_mode`), and catalog audit with Kahn DAG cycle detection (`audit_job_catalog`).
- Added `ent_jobs` and `ent_playbooks` SQLite WAL tables and full CRUD in `GovernanceStore`.
- Added `ent_governance` MCP actions (`upsert_job`, `list_jobs`, `upsert_playbook`, `list_playbooks`, `resolve_job_mode`, `audit_job_catalog`, `plan_workforce_orders`), FastAPI routes (`/jobs`, `/playbooks`, `/jobs/audit`, `/workforce/orders`), `compile_job_automation_plan` 6-pod planner, `enterprise-job-orders-public` skill chain, and status counters (`jobs_catalog_count`, `playbooks_count`).
- Added OKF rule `rules/outcome-job-catalog-and-playbooks.md` and skill `skills/job-catalog-architect/SKILL.md`.

## [2.3.0] - 2026-12-26

### Added

- Added dual-axis org chart & elastic pod composer (<=156 capacity, span <=7), 11-state 7-law governance FSM, SQLite WAL GovernanceStore with Decimal treasury ledger, ent_governance MCP tool, and FastAPI routes.

## [2.0.0] - 2026-12-24

Initial clean-genesis release of the Tier-2 `battery-enterprise-hub` starter battery.

### Added

* **Complementary Workbench View (`register_workbench_views`):** Registers `pack-enterprise-hub-board` (`#view=pack-enterprise-hub-board`, `/api/v1/packs/battery-enterprise-hub/status`) without colliding with core's `enterprise-hub` tab.
* **Optional FastAPI Router (`register_fastapi_routers`):** Exposes `/status`, `/boards`, `/councils`, and `/inbox` under `/api/v1/packs/battery-enterprise-hub` with a clean `ImportError` fallback.
* **Council Sign-Off Guard (`validate_council_signoff`):** Rejects self-approvals (`author == verifier`) and unsupported decision strings.
* **MCP Tool (`battery_enterprise_hub_status`):** Exposes section-filtered governance status over JSON-RPC 2.0.
* **Factory Manifest and Tests:** Added `pack.toml`, `factory.yaml`, `examples/01_minimal_fixture.py`, `tests/test_battery.py` with FastAPI `TestClient` coverage, and federated Pack-Genesis metadata.
