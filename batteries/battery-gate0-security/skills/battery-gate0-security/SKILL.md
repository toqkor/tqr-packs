---
type: Skill
name: battery-gate0-security
title: Gate-0 Pre-Flight Security Host Skill
description: Enforce Gate-0 regex rules, Python AST safety checks, and the 8000-character hook budget before tool execution.
tags: [tqr, battery, gate0, security]
status: draft
generated: { by: "agent:w4-batteries-a", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
pack_protocol: harness-pack/v1.1
---

# Battery Gate-0 Security Host Skill

Run pre-flight Gate-0 scans on generated code and hook payloads before execution.

## Steps

1. Call `battery_gate0_audit` with `text` and `mode: "python"` on every new or edited Python snippet.
2. Call `battery_gate0_audit` with `max_chars: 8000` on hook responses to verify the output ceiling.
3. Inspect `findings` and eliminate every `CRITICAL` and `HIGH` issue before continuing.

## Guardrails

- Reject dynamic code evaluation and dynamic statement execution builtins in production modules.
- Pass explicit argument sequences to subprocess APIs without enabling shell interpretation.
- Keep all host skill, rule, and hook payloads strictly at or below `8000` characters.
