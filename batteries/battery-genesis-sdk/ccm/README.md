---
type: Reference
title: CCM Router for Battery Genesis SDK
description: L1 progressive-disclosure router for zero-mutation harness-pack/v1.1 scaffolding previews and clean-room manifest conformance checks.
status: draft
tags: [ccm, battery, genesis, sdk, conformance, harness-pack]
generated: { by: "agent:w10-batteries-12-unify", at: "2026-12-25T10:50:00Z" }
verified: []
stale_after: "2027-06-25"
ccm_layer: domain
---

# Battery Genesis SDK Router (`battery-genesis-sdk`)

Use this L1 router to locate zero-mutation pack scaffolding templates, CLEAN-002 checks, and quarantine validation rules without loading excess prose.

## Task Routing Matrix

| Task | Target File | Scope |
| :--- | :--- | :--- |
| **Overview & Onboarding** | [../README.md](../README.md) | 30-second quickstart, hooks, and examples |
| **Agent Operations** | [../SKILL.md](../SKILL.md) | Scaffolding procedure and conformance table |
| **Normative Reference** | [../docs/REFERENCE_AND_TROUBLESHOOTING.md](../docs/REFERENCE_AND_TROUBLESHOOTING.md) | Naming conventions, CLEAN-002 rules, and fixes |
| **Pack Manifest** | [../pack.toml](../pack.toml) | `harness-pack/v1.1` declaration and entry module |
| **Factory Line Spec** | [../factory.yaml](../factory.yaml) | `ofs/v1` workers, stages, and deterministic scorers |
| **Host Skill & Rule** | [../skills/battery-genesis-sdk/SKILL.md](../skills/battery-genesis-sdk/SKILL.md) | Bounded `<= 8000`-char skill and [conditional rule](../rules/battery-genesis-sdk.md) |
| **Fixture & Tests** | [../examples/01_minimal_fixture.py](../examples/01_minimal_fixture.py) | Zero-mutation demo and [pytest suite](../tests/test_battery.py) |

## Contract Surface

- **Protocol:** `harness-pack/v1.1` (`tier = "battery"`, `max_hook_chars = 8000`)
- **MCP Tool:** `battery_genesis_scaffold_preview`
- **Factory Line:** `battery-genesis-sdk-line` (`factory.yaml`)
