---
type: Reference
title: CCM Router for Battery MCP Server
description: L1 progressive-disclosure router for MCP tool schema validation, namespace collision checks, and JSON-RPC 2.0 envelope diagnostics.
status: draft
tags: [ccm, battery, mcp, json-rpc, diagnostics, harness-pack]
generated: { by: "agent:w10-batteries-12-unify", at: "2026-12-25T10:50:00Z" }
verified: []
stale_after: "2027-06-25"
ccm_layer: domain
---

# Battery MCP Server Router (`battery-mcp-server`)

Use this L1 router to locate MCP schema validators, reserved core tool checks, and JSON-RPC 2.0 envelope rules without loading excess prose.

## Task Routing Matrix

| Task | Target File | Scope |
| :--- | :--- | :--- |
| **Overview & Onboarding** | [../README.md](../README.md) | 30-second quickstart, hooks, and examples |
| **Agent Operations** | [../SKILL.md](../SKILL.md) | Toolpack diagnostic procedure and contract table |
| **Normative Reference** | [../docs/REFERENCE_AND_TROUBLESHOOTING.md](../docs/REFERENCE_AND_TROUBLESHOOTING.md) | Schema constraints, collision rules, and fixes |
| **Pack Manifest** | [../pack.toml](../pack.toml) | `harness-pack/v1.1` declaration and entry module |
| **Factory Line Spec** | [../factory.yaml](../factory.yaml) | `ofs/v1` workers, stages, and deterministic scorers |
| **Host Skill & Rule** | [../skills/battery-mcp-server/SKILL.md](../skills/battery-mcp-server/SKILL.md) | Bounded `<= 8000`-char skill and [conditional rule](../rules/battery-mcp-server.md) |
| **Fixture & Tests** | [../examples/01_minimal_fixture.py](../examples/01_minimal_fixture.py) | Zero-mutation demo and [pytest suite](../tests/test_battery.py) |

## Contract Surface

- **Protocol:** `harness-pack/v1.1` (`tier = "battery"`, `max_hook_chars = 8000`)
- **MCP Tool:** `battery_mcp_diagnose`
- **Gate-0 Rule:** `MCP_NO_UNSAFE_EVAL_DIRECTIVE` via `register_gate0_rules()`
- **Factory Line:** `battery-mcp-server-line` (`factory.yaml`)
