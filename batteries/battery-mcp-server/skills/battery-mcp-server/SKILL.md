---
type: Skill
title: battery-mcp-server-host-skill
description: Host skill guiding AI agents to validate JSON-RPC 2.0 MCP tool schemas and namespace hygiene before registering pack tools.
tags: [tqr, battery, mcp, host-skill]
status: draft
generated: { by: "agent:harness-builder", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
name: battery-mcp-server
license: MIT
---

# Host Skill: `battery-mcp-server`

Validate every new MCP tool descriptor before mounting a pack into `tqr-mcp`, because silent namespace collisions drop pack handlers during startup.

## Mandatory Steps

1. Run `battery_mcp_diagnose` with the candidate `tools` list and sample JSON-RPC 2.0 `envelopes`.
2. Confirm `schema_errors`, `collisions`, and `envelope_errors` all return empty arrays.
3. Prefix every pack tool name with `<pack>_` so no pack tool ever shadows the eight core reserved tools.
4. Keep tool descriptions concise (`<= 512` characters) and keep every host skill or rule file under `8000` characters.

## Pass Gate

Accept a toolpack only when `diagnose_mcp_toolpack(...)["passed"]` returns `true` and `pytest -q tests/test_battery.py` exits `0`.
