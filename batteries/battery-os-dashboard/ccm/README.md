---
type: Reference
title: CCM Router for Battery OS Dashboard
description: L1 progressive-disclosure router for read-only live OS telemetry aggregation across XDG config, generations/WAL, packs, and kernel health.
status: draft
tags: [ccm, battery, dashboard, telemetry, workbench, harness-pack]
generated: { by: "agent:w10-batteries-12-unify", at: "2026-12-25T10:50:00Z" }
verified: []
stale_after: "2027-06-25"
ccm_layer: domain
---

# Battery OS Dashboard Router (`battery-os-dashboard`)

Use this L1 router to locate read-only live OS telemetry aggregation, Workbench view hooks, and FastAPI status routes without loading excess prose.

## Task Routing Matrix

| Task | Target File | Scope |
| :--- | :--- | :--- |
| **Overview & Onboarding** | [../README.md](../README.md) | 30-second quickstart, routes, and examples |
| **Agent Operations** | [../SKILL.md](../SKILL.md) | Workbench inspection and HTTP/MCP verification |
| **Normative Reference** | [../docs/REFERENCE_AND_TROUBLESHOOTING.md](../docs/REFERENCE_AND_TROUBLESHOOTING.md) | Telemetry contracts, sanitization, and fixes |
| **Pack Manifest** | [../pack.toml](../pack.toml) | `harness-pack/v1.1` declaration and entry module |
| **Factory Line Spec** | [../factory.yaml](../factory.yaml) | `ofs/v1` workers, stages, and deterministic scorers |
| **Host Skill & Rule** | [../skills/battery-os-dashboard/SKILL.md](../skills/battery-os-dashboard/SKILL.md) | Bounded `<= 8000`-char skill and [conditional rule](../rules/battery-os-dashboard.md) |
| **Fixture & Tests** | [../examples/01_minimal_fixture.py](../examples/01_minimal_fixture.py) | Zero-mutation demo and [pytest suite](../tests/test_battery.py) |

## Contract Surface

- **Protocol:** `harness-pack/v1.1` (`tier = "battery"`, `max_hook_chars = 8000`)
- **HTTP Routes:** `/api/v1/packs/battery-os-dashboard/{status,widgets,telemetry}`
- **Workbench View:** `pack-battery-os-dashboard` (`#view=pack-battery-os-dashboard`)
- **MCP Tool:** `battery_os_dashboard_status`
- **Factory Line:** `battery-os-dashboard-line` (`factory.yaml`)
