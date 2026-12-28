---
type: Skill
title: battery-os-dashboard
description: Inspect and configure white-labeled OS dashboard telemetry widgets, Workbench views, FastAPI routes, and MCP status checks under harness-pack/v1.
tags: [tqr, battery, dashboard, fastapi, telemetry]
status: draft
generated: { by: "agent:harness-builder", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
name: battery-os-dashboard
license: MIT
---

# `battery-os-dashboard` Operational Skill

Use `battery-os-dashboard` to inspect white-labeled `<Display Name> OS` telemetry widgets, verify FastAPI route mounting, and query status over MCP.

## When to Use

* Auditing dynamic Workbench view registration (`#view=pack-battery-os-dashboard`).
* Verifying FastAPI router endpoints under `/api/v1/packs/battery-os-dashboard/{status,widgets,telemetry}`.
* Checking white-label HTML escaping and `<= 8000`-character hook budget telemetry before release.

## When Not to Use

* Exposing unauthenticated endpoints on non-loopback interfaces, because core binds strictly to `<bind_host>:8010`.

## Ordered Procedure

1. Confirm `pack.toml` validates cleanly against `pack_manifest.schema.json`.
2. Discover the battery via `PackRegistry.discover()` and inspect `collect_workbench_views()`.
3. Mount `create_app()` and call `/api/v1/packs/battery-os-dashboard/status` through `TestClient`.
4. Call `battery_os_dashboard_status` via MCP to confirm widget JSON matches HTTP output.

## Endpoint and Tool Surface

| Surface | Path or Name | Output |
| :--- | :--- | :--- |
| **HTTP GET** | `/api/v1/packs/battery-os-dashboard/status` | Brand title, profile, route, and 4 widgets |
| **HTTP GET** | `/api/v1/packs/battery-os-dashboard/widgets` | List of 4 sanitized telemetry widget cards |
| **HTTP GET** | `/api/v1/packs/battery-os-dashboard/telemetry` | Loopback flag and `8000`-char ceiling status |
| **MCP Tool** | `battery_os_dashboard_status` | Structured JSON telemetry status payload |

## Verification Command

```bash
python3 examples/01_minimal_fixture.py
pytest -q tests/test_battery.py
```
