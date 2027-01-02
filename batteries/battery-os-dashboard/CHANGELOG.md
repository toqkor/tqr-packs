# Changelog

This file records human-facing release milestones for `battery-os-dashboard` starting from the clean-genesis `2.0.0` baseline.

## [2.6.0] - 2027-01-02

### Added

* **Frontend Privacy, Overflow & CSP WebMCP Rules (`rules/modern-frontend-and-xss-hygiene.md`):** Added Rules 5-7 covering zero local-filesystem coupling for client-only privacy tools, mobile/desktop (`1280px`) zero-overflow with `<pre>` containment and visual settle, and CSP-safe declarative WebMCP with same-origin telemetry and recursive CI audits.

### Changed

* **v2.6.0 Release Alignment:** Bumped pack metadata, plugin `BATTERY_VERSION`, and README badge to `2.6.0` while preserving `conveyor_version = "2.3.0"`.

## [2.5.0] - 2026-12-28

### Changed

* **v2.5.0 Core Telemetry Alignment (`ecosystem_studio.py`, `plugin.py`):** Synchronized fallback core version telemetry to `2.5.0` and aligned starter battery manifests with `VERSIONS.toml` while preserving `CONVEYOR_VERSION = "2.3.0"`.

## [2.4.0] - 2026-12-27

### Fixed

- Added `options.bypassResolver` support and automatic `404` core fallback in `static/os-store.js` (`apiFetch` and `cachedApiFetch`) so overlay resolvers never block `/api/v1/` core routes.
- Updated `requestJson()` in `studio_js.py` to pass `bypassResolver: opts.bypassResolver !== false` so public Workbench views (`#view=plugins`, `#view=observability`, `#view=evolution`) call `tqr-core` endpoints directly.
- Replaced legacy patrol and flow identifiers in `operations_panel.py` with `proc-fleet-patrol` ("Fleet Lease & Convergence Patrol") and `fleet-orchestration`.

## [2.3.0] - 2026-12-26

### Added

- Added operations_panel.py ProcessRegistry, Kanban lane summary, and XSS-safe interactive controls across /status, /processes, /kanban, and /flows.

## [2.0.0] - 2026-12-24

Initial clean-genesis release of the Tier-2 `battery-os-dashboard` starter battery.

### Added

* **White-Label Widget Builder (`build_telemetry_widgets`):** Emits four HTML-escaped telemetry cards covering kernel health, generation timeline, pack inventory, and the `8000`-character hook budget meter.
* **Workbench View Hook (`register_workbench_views`):** Registers view `pack-battery-os-dashboard` with route `#view=pack-battery-os-dashboard` and endpoint `/api/v1/packs/battery-os-dashboard/status`.
* **Optional FastAPI Router (`register_fastapi_routers`):** Mounts `/status`, `/widgets`, and `/telemetry` under `/api/v1/packs/battery-os-dashboard` and falls back to an empty list when FastAPI lacks installation.
* **MCP Tool (`battery_os_dashboard_status`):** Exposes white-labeled dashboard status and widget descriptors over JSON-RPC 2.0.
* **Factory Manifest and Tests:** Added `pack.toml`, `factory.yaml`, `examples/01_minimal_fixture.py`, `tests/test_battery.py` with FastAPI `TestClient` coverage, and federated Pack-Genesis metadata.
