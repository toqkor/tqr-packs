---
type: Reference
title: CCM Router for Battery Triad Protocols
description: L1 progressive-disclosure router for QUIPU hash-chained receipts, ContextCodec headers, and QLOOM Kahn DAG wave checks.
status: draft
tags: [ccm, battery, quipu, ContextCodec, qloom, harness-pack]
generated: { by: "agent:w10-batteries-12-unify", at: "2026-12-25T10:50:00Z" }
verified: []
stale_after: "2027-06-25"
ccm_layer: domain
---

# Battery Triad Protocols Router (`battery-triad-protocols`)

Use this L1 router to locate QUIPU receipt chaining, ContextCodec atom syntax, and QLOOM Bernstein wave rules without loading excess prose.

## Task Routing Matrix

| Task | Target File | Scope |
| :--- | :--- | :--- |
| **Overview & Onboarding** | [../README.md](../README.md) | 30-second quickstart, hooks, and examples |
| **Agent Operations** | [../SKILL.md](../SKILL.md) | Triad verification workflow and invariants |
| **Normative Reference** | [../docs/REFERENCE_AND_TROUBLESHOOTING.md](../docs/REFERENCE_AND_TROUBLESHOOTING.md) | Wire formats, MCP schema, and remediation |
| **Pack Manifest** | [../pack.toml](../pack.toml) | `harness-pack/v1.1` declaration and entry module |
| **Factory Line Spec** | [../factory.yaml](../factory.yaml) | `ofs/v1` workers, stages, and deterministic scorers |
| **Host Skill & Rule** | [../skills/battery-triad-protocols/SKILL.md](../skills/battery-triad-protocols/SKILL.md) | Bounded `<= 8000`-char skill and [conditional rule](../rules/battery-triad-protocols.md) |
| **Fixture & Tests** | [../examples/01_minimal_fixture.py](../examples/01_minimal_fixture.py) | Zero-mutation demo and [pytest suite](../tests/test_battery.py) |

## Contract Surface

- **Protocol:** `harness-pack/v1.1` (`tier = "battery"`, `max_hook_chars = 8000`)
- **MCP Tool:** `battery_triad_check`
- **Factory Line:** `battery-triad-protocols-line` (`factory.yaml`)
