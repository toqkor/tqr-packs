---
type: Reference
title: CCM Router for Battery Factory Flows
description: L1 progressive-disclosure router for ofs/v1 validation, Bernstein worker disjointness, and the battery_factory_conveyor workflow.
status: draft
tags: [ccm, battery, factory, ofs, qloom, conveyor, harness-pack]
generated: { by: "agent:w10-batteries-12-unify", at: "2026-12-25T10:50:00Z" }
verified: []
stale_after: "2027-06-25"
ccm_layer: domain
---

# Battery Factory Flows Router (`battery-factory-flows`)

Use this L1 router to locate Open Factory Spec validators, worker isolation checks, and conveyor waves without loading excess prose.

## Task Routing Matrix

| Task | Target File | Scope |
| :--- | :--- | :--- |
| **Overview & Onboarding** | [../README.md](../README.md) | 30-second quickstart, hooks, and examples |
| **Agent Operations** | [../SKILL.md](../SKILL.md) | Conveyor stage table and OFS check procedure |
| **Normative Reference** | [../docs/REFERENCE_AND_TROUBLESHOOTING.md](../docs/REFERENCE_AND_TROUBLESHOOTING.md) | Quarantine lock, scorer ordering, and fixes |
| **Workflow Formula** | [../workflows/harness_pack_conveyor.yaml](../workflows/harness_pack_conveyor.yaml) | 7-stage `battery_factory_conveyor` DAG |
| **Pack Manifest** | [../pack.toml](../pack.toml) | `harness-pack/v1.1` declaration and entry module |
| **Factory Line Spec** | [../factory.yaml](../factory.yaml) | `ofs/v1` workers, stages, and deterministic scorers |
| **Host Skill & Rule** | [../skills/battery-factory-flows/SKILL.md](../skills/battery-factory-flows/SKILL.md) | Bounded `<= 8000`-char skill and [conditional rule](../rules/battery-factory-flows.md) |
| **Fixture & Tests** | [../examples/01_minimal_fixture.py](../examples/01_minimal_fixture.py) | Zero-mutation demo and [pytest suite](../tests/test_battery.py) |

## Contract Surface

- **Protocol:** `harness-pack/v1.1` (`tier = "battery"`, `max_hook_chars = 8000`)
- **MCP Tool:** `battery_factory_ofs_check`
- **Workflow ID:** `battery_factory_conveyor`
- **Factory Line:** `harness-pack-conveyor-line` (`factory.yaml`)
