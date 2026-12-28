---
type: Rule
title: MCP Namespace and Schema Hygiene Rule
description: Enforce MCP JSON Schema input validation, reserved core tool namespace protection, and JSON-RPC 2.0 envelope hygiene.
trigger: model_decision
globs: "**/mcp/**/*.py, **/mcp_config.json, **/plugin.py"
status: draft
tags: [rule, battery, mcp, json-rpc, diagnostics]
generated: { by: "agent:w10-batteries-12-unify", at: "2026-12-25T10:50:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Rule: `battery-mcp-server` MCP Namespace and Schema Hygiene

Follow these mandatory invariants whenever you author or register MCP tools under `harness-pack/v1.1`.

1. **Reserve Core Tool Names:** Never shadow `harness_status`, `harness_doctor`, `config_inspect`, `packs_list`, `batteries_list`, `gate0_check`, `quipu_verify`, or `qloom_verify`.
2. **Validate Every Tool Schema:** Declare `inputSchema.type = "object"`, map every property explicitly, and ensure `required` keys exist in `properties`.
3. **Require JSON-RPC 2.0 Envelopes:** Emit `"jsonrpc": "2.0"` and restrict methods to `initialize`, `notifications/initialized`, `ping`, `tools/list`, and `tools/call`.
4. **Block Dynamic Eval Directives:** Never emit `mcp_unsafe_eval(` inside tool handlers or hook payloads.
5. **Respect the 8000-Character Ceiling:** Keep host skill, rule, and hook payloads at or below `8000` characters because larger strings trigger truncation.
