---
type: Skill
title: battery-mcp-server
description: Diagnose JSON-RPC 2.0 MCP toolpacks, validate inputSchema objects, and detect core or pack tool namespace collisions under harness-pack/v1.
tags: [tqr, battery, mcp, json-rpc, diagnostics]
status: draft
generated: { by: "agent:harness-builder", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
name: battery-mcp-server
license: MIT
---

# `battery-mcp-server` Operational Skill

Run `battery-mcp-server` whenever you register new `harness-pack/v1` MCP tools, audit existing toolpacks, or troubleshoot JSON-RPC 2.0 request envelopes.

## When to Use

* Validating `inputSchema` objects before registering pack MCP tools with `tqr-mcp`.
* Checking whether external pack tools shadow any of the eight reserved core MCP tool names.
* Auditing `tools/list` and `tools/call` JSON-RPC 2.0 payloads before shipping a pack release.

## When Not to Use

* Replacing the core `tqr-mcp` transport runtime itself, because this battery supplies diagnostic checks rather than socket listeners.

## Ordered Procedure

1. Load `McpServerBatteryPlugin` via `PackRegistry.discover()` or direct import from `tqr_battery_mcp_server`.
2. Call `battery_mcp_diagnose` over MCP or `diagnose_mcp_toolpack(tools, envelopes=...)` in Python.
3. Inspect `schema_errors`, `collisions`, and `envelope_errors`; fix every finding until `passed` equals `true`.
4. Confirm host skill and rule files stay at or under `8000` characters before updating `PUBLISH_ALLOWLIST.toml`.

## Diagnostic Contract

| Field | Meaning | Action on Failure |
| :--- | :--- | :--- |
| `passed` | Overall boolean pass indicator | Halt registration when `false` |
| `schema_errors` | Invalid names, descriptions, or `inputSchema` types | Fix schema keys and `required` property names |
| `collisions` | Reserved core shadows or duplicate pack names | Prefix pack tools with `<pack>_` namespace |
| `envelope_errors` | Malformed JSON-RPC 2.0 method or `params` | Emit valid `jsonrpc: "2.0"` envelopes |

## Verification Command

```bash
python3 examples/01_minimal_fixture.py
pytest -q tests/test_battery.py
```
