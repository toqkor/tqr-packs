# battery-mcp-server

[![Version: 2.6.0](https://img.shields.io/badge/version-2.6.0-blue.svg)](CHANGELOG.md)
[![Protocol: harness-pack/v1](https://img.shields.io/badge/protocol-harness--pack%2Fv1.1-10b981.svg)](pack.toml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**`battery-mcp-server`** delivers deterministic JSON-RPC 2.0 Model Context Protocol toolpack diagnostics, JSON Schema validation, and namespace collision detection for `harness-pack/v1` packs.

## The Problem

Composable MCP servers merge tools from core and external packs at startup. Invalid input schemas or duplicate tool names break host clients silently, so teams need pre-flight checks before mounting new packs. This battery inspects every tool descriptor and request envelope deterministically with zero external dependencies.

## Quickstart

Install the battery alongside `tqr-core` or let `PackRegistry.discover()` load `pack.toml` directly from disk.

```bash
# Run the zero-mutation minimal diagnostic fixture
python3 examples/01_minimal_fixture.py

# Enable this battery in a TQR workspace
tqr battery enable battery-mcp-server
tqr-mcp --list-tools
```

Read [docs/REFERENCE_AND_TROUBLESHOOTING.md](docs/REFERENCE_AND_TROUBLESHOOTING.md) for schema rules, configuration keys, and failure fixes. Inspect [SKILL.md](SKILL.md) for agent operating procedures.

## Key Capabilities

### Configuration Keys

Operators enable this battery inside `~/.config/<slug>/config.toml` under `[batteries]`.

| Key | Type | Default | Role |
| :--- | :--- | :--- | :--- |
| `batteries.enabled` | `list[str]` | `["battery-mcp-server"]` | Activates MCP toolpack diagnostics at startup |
| `pack.max_hook_chars` | `int` | `8000` | Enforces the Gate-0 hook payload ceiling |
| `server.port` | `int` | `8010` | Serves `/mcp` on `<bind_host>:8010` alongside stdio |
| `TQR_SESSION_SCOPE` | env path (`.json`) | unset | Optional compact per-session JSON (`<= 262144` bytes) scoping exposed MCP tools and resources (`<ENV_PREFIX>_SESSION_SCOPE` takes precedence; fail-open) |

### HarnessPackSpec Contract Summary

`McpServerBatteryPlugin` implements three `harness-pack/v1` hooks while keeping zero static coupling to core internals.

| Hook | Export | Behavior |
| :--- | :--- | :--- |
| `register_mcp_tools` | `battery_mcp_diagnose` | Checks tool schemas, core shadows, duplicates, and envelopes |
| `register_gate0_rules` | `MCP_NO_UNSAFE_EVAL_DIRECTIVE` | Blocks unsafe `mcp_unsafe_eval(` payloads in Gate-0 scans |
| `register_host_assets` | `skills/`, `rules/` | Registers host skill and rule files under `8000` characters |

### Quick Example

```python
from tqr_battery_mcp_server import McpServerBatteryPlugin, diagnose_mcp_toolpack

plugin = McpServerBatteryPlugin()
report = diagnose_mcp_toolpack(plugin.register_mcp_tools())
assert report["passed"] is True
```

## When NOT to Use

* **Running standalone HTTP API servers without MCP clients:** Skip this battery when your workspace exposes REST routes only. Use it when connecting stdio or HTTP JSON-RPC 2.0 MCP hosts.

* **Executing arbitrary code inside tool payloads:** This package inspects schemas and envelopes statically; it never runs untrusted expressions or mutates host state.

## Docs & License

MIT License. Read [LICENSE](LICENSE) for full terms.
