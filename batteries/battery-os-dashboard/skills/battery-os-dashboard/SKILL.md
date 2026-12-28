---
type: Skill
title: battery-os-dashboard-host-skill
description: Host skill guiding AI agents to inspect white-labeled OS telemetry widgets, Workbench views, and FastAPI pack routes safely.
tags: [tqr, battery, dashboard, host-skill]
status: draft
generated: { by: "agent:harness-builder", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
name: battery-os-dashboard
license: MIT
---

# Host Skill: `battery-os-dashboard`

Verify white-labeled OS telemetry views through `TestClient` and MCP before publishing dashboard updates, because unescaped brand strings or broken routes fail Workbench checks.

## Mandatory Steps

1. Run `battery_os_dashboard_status` with a non-default `display_name` to confirm dynamic white-label propagation.
2. Verify `/api/v1/packs/battery-os-dashboard/{status,widgets,telemetry}` return HTTP `200` when FastAPI runs.
3. Confirm `register_fastapi_routers()` returns `[]` cleanly when `fastapi` lacks installation.
4. Keep every host skill and rule file at or below `8000` characters.

## Pass Gate

Accept dashboard edits only when `pytest -q tests/test_battery.py` exits `0` and `examples/01_minimal_fixture.py` prints four sanitized widgets.
