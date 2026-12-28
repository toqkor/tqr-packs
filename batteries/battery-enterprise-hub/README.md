# battery-enterprise-hub

[![Version: 2.5.0](https://img.shields.io/badge/version-2.5.0-blue.svg)](CHANGELOG.md)
[![Protocol: harness-pack/v1](https://img.shields.io/badge/protocol-harness--pack%2Fv1.1-10b981.svg)](pack.toml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**`battery-enterprise-hub`** delivers an optional enterprise governance Workbench view (`pack-enterprise-hub-board`) and FastAPI routes (`/status`, `/boards`, `/councils`, `/inbox`, `/jobs`, `/playbooks`, `/jobs/audit`, `/workforce/orders`). It enforces council `author != verifier` sign-off rules, audits outcome-first job catalogs and SIPOC playbooks, compiles 6-pod workforce automation orders, and exposes MCP governance tools for `harness-pack/v1.1` workspaces.

## The Problem

Multi-team organizations need clear governance boards, veto-capable review councils, and one-way-door approval inboxes without polluting the zero-domain microkernel. Core already reserves view identifier `enterprise-hub` when operators enable this battery, so `EnterpriseHubBatteryPlugin` registers the complementary view `pack-enterprise-hub-board` cleanly without collisions.

## Quickstart

Run the zero-mutation governance fixture or enable `battery-enterprise-hub` inside `~/.config/<slug>/config.toml`.

```bash
# Inspect governance boards, councils, inbox, and sign-off validation
python3 examples/01_minimal_fixture.py

# Enable the optional enterprise hub battery and launch Workbench
tqr battery enable battery-enterprise-hub
tqr serve --port 8010
```

Read [docs/REFERENCE_AND_TROUBLESHOOTING.md](docs/REFERENCE_AND_TROUBLESHOOTING.md) for route schemas and failure fixes. Consult [SKILL.md](SKILL.md) for agent steps.

## Key Capabilities

### Configuration Keys

| Key | Type | Default | Role |
| :--- | :--- | :--- | :--- |
| `batteries.enabled` | `list[str]` | `[]` (opt-in) | Enables core `enterprise-hub` plus `pack-enterprise-hub-board` |
| `pack.max_hook_chars` | `int` | `8000` | Bounds host asset sizes under Gate-0 rules |
| `server.port` | `int` | `8010` | Serves `/api/v1/packs/battery-enterprise-hub/*` on `<bind_host>:8010` |

### HarnessPackSpec Contract Summary

`EnterpriseHubBatteryPlugin` implements four `harness-pack/v1` hooks while guarding FastAPI imports cleanly.

| Hook | Export | Behavior |
| :--- | :--- | :--- |
| `register_workbench_views` | `pack-enterprise-hub-board` | Adds `#view=pack-enterprise-hub-board` without colliding with core |
| `register_fastapi_routers` | `("battery-enterprise-hub", router)` | Mounts `/status`, `/boards`, `/councils`, `/inbox`, `/jobs`, `/playbooks`, `/jobs/audit`, `/workforce/orders` |
| `register_mcp_tools` | `battery_enterprise_hub_status`, `ent_governance` | Returns governance status, FSM/org/treasury, and job/playbook operations |
| `register_host_assets` | `skills/`, `rules/` | Exposes host governance guides under `8000` chars |

### Quick Example

```python
from tqr_battery_enterprise_hub import build_enterprise_hub_status, validate_council_signoff

status = build_enterprise_hub_status(section="councils")
check = validate_council_signoff("agent:builder", "agent:verifier", "approved")
assert status["status"] == "ok" and check["valid"] is True
```

## When NOT to Use

* **Solo developer setups with zero board or council workflows:** Leave `battery-enterprise-hub` disabled in minimal or recommended presets when one engineer approves every change locally.

* **Storing confidential personnel or financial records inside public packs:** Keep sensitive enterprise records inside private quarantined vaults instead of public starter batteries.

## Docs & License

MIT License. Read [LICENSE](LICENSE) for full terms.
