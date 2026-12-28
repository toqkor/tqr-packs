---
type: Reference
title: CCM Router for Battery SDD
description: L1 progressive-disclosure router for Spec-Driven Development templates, ISO-29148 EARS validation, and 5-ON/4-OFF gating.
status: draft
tags: [ccm, battery, sdd, ears, iso-29148, harness-pack]
generated: { by: "agent:w10-batteries-12-unify", at: "2026-12-25T10:50:00Z" }
verified: []
stale_after: "2027-06-25"
ccm_layer: domain
---

# Battery SDD Router (`battery-sdd`)

Use this L1 router to locate exact specifications, EARS rules, and verification fixtures without loading excess prose.

## Task Routing Matrix

| Task | Target File | Scope |
| :--- | :--- | :--- |
| **Overview & Onboarding** | [../README.md](../README.md) | 30-second quickstart, hooks, and examples |
| **Agent Operations** | [../SKILL.md](../SKILL.md) | EARS workflow and 5-ON/4-OFF gate rules |
| **Normative Reference** | [../docs/REFERENCE_AND_TROUBLESHOOTING.md](../docs/REFERENCE_AND_TROUBLESHOOTING.md) | Grammar matrix, MCP schema, and remediation |
| **Pack Manifest** | [../pack.toml](../pack.toml) | `harness-pack/v1.1` declaration and entry module |
| **Factory Line Spec** | [../factory.yaml](../factory.yaml) | `ofs/v1` workers, stages, and deterministic scorers |
| **Host Skill & Rule** | [../skills/battery-sdd/SKILL.md](../skills/battery-sdd/SKILL.md) | Bounded `<= 8000`-char skill and [conditional rule](../rules/battery-sdd.md) |
| **Fixture & Tests** | [../examples/01_minimal_fixture.py](../examples/01_minimal_fixture.py) | Zero-mutation demo and [pytest suite](../tests/test_battery.py) |

## Contract Surface

- **Protocol:** `harness-pack/v1.1` (`tier = "battery"`, `max_hook_chars = 8000`)
- **MCP Tool:** `battery_sdd_validate_ears`
- **Factory Line:** `battery-sdd-line` (`factory.yaml`)
