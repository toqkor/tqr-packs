---
type: Reference
title: CCM Router for Battery Gate-0 Security
description: L1 progressive-disclosure router for Gate-0 regex rules, Python AST security auditing, and 8000-char hook budget enforcement.
status: draft
tags: [ccm, battery, gate0, security, ast, harness-pack]
generated: { by: "agent:w10-batteries-12-unify", at: "2026-12-25T10:50:00Z" }
verified: []
stale_after: "2027-06-25"
ccm_layer: domain
---

# Battery Gate-0 Security Router (`battery-gate0-security`)

Use this L1 router to locate Gate-0 rule definitions, AST checks, and hook ceiling controls without loading excess prose.

## Task Routing Matrix

| Task | Target File | Scope |
| :--- | :--- | :--- |
| **Overview & Onboarding** | [../README.md](../README.md) | 30-second quickstart, hooks, and examples |
| **Agent Operations** | [../SKILL.md](../SKILL.md) | Pre-flight security workflow and guardrails |
| **Normative Reference** | [../docs/REFERENCE_AND_TROUBLESHOOTING.md](../docs/REFERENCE_AND_TROUBLESHOOTING.md) | Rule catalog, MCP schema, and remediation |
| **Pack Manifest** | [../pack.toml](../pack.toml) | `harness-pack/v1.1` declaration and entry module |
| **Factory Line Spec** | [../factory.yaml](../factory.yaml) | `ofs/v1` workers, stages, and deterministic scorers |
| **Host Skill & Rule** | [../skills/battery-gate0-security/SKILL.md](../skills/battery-gate0-security/SKILL.md) | Bounded `<= 8000`-char skill and [conditional rule](../rules/battery-gate0-security.md) |
| **Fixture & Tests** | [../examples/01_minimal_fixture.py](../examples/01_minimal_fixture.py) | Zero-mutation demo and [pytest suite](../tests/test_battery.py) |

## Contract Surface

- **Protocol:** `harness-pack/v1.1` (`tier = "battery"`, `max_hook_chars = 8000`)
- **MCP Tool:** `battery_gate0_audit`
- **Gate-0 Rules:** `6` linear-time pre-flight rules via `register_gate0_rules()`
- **Factory Line:** `battery-gate0-security-line` (`factory.yaml`)
