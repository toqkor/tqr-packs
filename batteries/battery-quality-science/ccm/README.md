---
type: Reference
title: CCM Router for Battery Quality and Science
description: L1 progressive-disclosure router for SPC Cp/Cpk capability, AIAG-VDA 2019 FMEA Action Priority, and Popperian SCI-R001 checks.
status: draft
tags: [ccm, battery, quality, spc, fmea, science, harness-pack]
generated: { by: "agent:w10-batteries-12-unify", at: "2026-12-25T10:50:00Z" }
verified: []
stale_after: "2027-06-25"
ccm_layer: domain
---

# Battery Quality and Science Router (`battery-quality-science`)

Use this L1 router to locate SPC equations, AIAG-VDA 2019 FMEA Action Priority rules, and SCI-R001 falsifiability gates without loading excess prose.

## Task Routing Matrix

| Task | Target File | Scope |
| :--- | :--- | :--- |
| **Overview & Onboarding** | [../README.md](../README.md) | 30-second quickstart, hooks, and examples |
| **Agent Operations** | [../SKILL.md](../SKILL.md) | Quantitative quality and falsifiability workflow |
| **Normative Reference** | [../docs/REFERENCE_AND_TROUBLESHOOTING.md](../docs/REFERENCE_AND_TROUBLESHOOTING.md) | SPC formulas, AIAG-VDA 2019 FMEA table, MCP schema |
| **Pack Manifest** | [../pack.toml](../pack.toml) | `harness-pack/v1.1` declaration and entry module |
| **Factory Line Spec** | [../factory.yaml](../factory.yaml) | `ofs/v1` workers, stages, and deterministic scorers |
| **Host Skill & Rule** | [../skills/battery-quality-science/SKILL.md](../skills/battery-quality-science/SKILL.md) | Bounded `<= 8000`-char skill and [conditional rule](../rules/battery-quality-science.md) |
| **Fixture & Tests** | [../examples/01_minimal_fixture.py](../examples/01_minimal_fixture.py) | Zero-mutation demo and [pytest suite](../tests/test_battery.py) |

## Contract Surface

- **Protocol:** `harness-pack/v1.1` (`tier = "battery"`, `max_hook_chars = 8000`)
- **MCP Tool:** `battery_quality_science_check`
- **FMEA Parity:** Strict AIAG-VDA 2019 Action Priority aligned with `public/quality`
- **Factory Line:** `battery-quality-science-line` (`factory.yaml`)
