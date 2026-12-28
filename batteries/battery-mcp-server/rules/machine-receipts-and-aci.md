---
type: Rule
title: "Machine-Readable Receipts and Agent-Computer Interface (ACI) Ergonomics Rule"
description: "Emit deterministic JSON envelopes, actionable error codes, and bounded outputs across CLI commands, MCP servers, and lifecycle hooks."
trigger: model_decision
globs: "**/cli/**/*.py, **/mcp/**/*.py, **/hooks/**/*.py"
status: draft
tags: [rule, battery, mcp, aci, receipts]
generated: { by: "agent:w12-agents-skills-mcp", at: "2026-12-25T13:00:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Rule: Machine-Readable Receipts and Agent-Computer Interface (ACI) Ergonomics Rule (`battery-mcp-server`)

Emit deterministic JSON envelopes, actionable error codes, and bounded outputs across CLI commands, MCP servers, and lifecycle hooks.

1. **Return Deterministic JSON Envelopes:** Ensure `--json` CLI outputs and MCP `structuredContent` fields serialize cleanly with ASCII-safe keys.
2. **Use Standard JSON-RPC Error Codes:** Emit `-32700` (parse), `-32600` (envelope), `-32601` (method), `-32602` (params), and `-32002` (missing resource).
3. **Respect the 8000-Character Hook Ceiling:** Enforce hard truncation budgets on all lifecycle hook payloads so host clients never reject oversized output.
4. **Support Universal Dry-Run Parity:** Preview planned file actions without disk mutation whenever `--dry-run` is supplied.
