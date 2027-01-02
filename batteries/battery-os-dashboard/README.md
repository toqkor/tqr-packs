# battery-os-dashboard

[![Version: 2.6.0](https://img.shields.io/badge/version-2.6.0-blue.svg)](CHANGELOG.md)
[![Protocol: harness-pack/v1](https://img.shields.io/badge/protocol-harness--pack%2Fv1.1-10b981.svg)](pack.toml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**`battery-os-dashboard`** delivers white-labeled `<Display Name> OS` telemetry widget descriptors, a Workbench navigation tab, a FastAPI status router, and an MCP status tool for `harness-pack/v1` workspaces.

## The Problem

Operators inspecting local harness health need unified visibility across kernel status, generation history, pack inventory, and hook budgets. Hardcoding brand strings inside telemetry cards breaks downstream forks, so this battery escapes every display name dynamically and mounts endpoints under `/api/v1/packs/battery-os-dashboard/`.

## Quickstart

Run the zero-mutation example directly or mount the battery through `PackRegistry.discover()`.

```bash
# Preview white-labeled widgets and status JSON with zero disk writes
python3 examples/01_minimal_fixture.py

# Enable the dashboard battery and serve the local Workbench
tqr battery enable battery-os-dashboard
tqr serve --port 8010
```

Read [docs/REFERENCE_AND_TROUBLESHOOTING.md](docs/REFERENCE_AND_TROUBLESHOOTING.md) for route schemas and failure recovery. Consult [SKILL.md](SKILL.md) for agent workflows.

## Key Capabilities

### Configuration Keys

Configure this battery in `~/.config/<slug>/config.toml` under `[batteries]` and `[server]`.

| Key | Type | Default | Role |
| :--- | :--- | :--- | :--- |
| `batteries.enabled` | `list[str]` | `["battery-os-dashboard"]` | Activates Workbench view and FastAPI routes |
| `identity.display_name` | `str` | `"TQR"` | Labels telemetry widget titles dynamically |
| `server.port` | `int` | `8010` | Serves `/os` and `/api/v1/packs/*` on `<bind_host>:8010` |

### HarnessPackSpec Contract Summary

`OsDashboardBatteryPlugin` implements four `harness-pack/v1` hooks while keeping FastAPI optional through a graceful `ImportError` guard.

| Hook | Export | Behavior |
| :--- | :--- | :--- |
| `register_workbench_views` | `pack-battery-os-dashboard` | Adds tab `#view=pack-battery-os-dashboard` |
| `register_fastapi_routers` | `("battery-os-dashboard", router)` | Mounts `/status`, `/widgets`, and `/telemetry` |
| `register_mcp_tools` | `battery_os_dashboard_status` | Returns JSON telemetry snapshot over MCP |
| `register_host_assets` | `skills/`, `rules/` | Exposes host guidance files under `8000` characters |

### Quick Example

```python
from tqr_battery_os_dashboard import build_dashboard_status

payload = build_dashboard_status(display_name="Acme", profile="default", packs_count=3)
assert payload["widget_count"] == 4
assert payload["endpoint"] == "/api/v1/packs/battery-os-dashboard/status"
```

## When NOT to Use

* **Headless CLI-only deployments without FastAPI or Workbench UI:** Skip this battery when operators run shell commands strictly and never launch `tqr serve` on `<bind_host>:8010`.

* **Public internet-facing observability portals:** Core serves the Workbench strictly over loopback (`<bind_host>:8010/os`), so deploy a dedicated metrics collector for multi-host production monitoring.

## Docs & License

MIT License. Read [LICENSE](LICENSE) for full terms.
