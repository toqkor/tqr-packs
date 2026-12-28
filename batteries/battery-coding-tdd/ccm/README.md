---
type: Reference
title: CCM Router for Battery Coding TDD
description: L1 progressive-disclosure router for Plan-Gated Classic TDD ledgers, Python AST cyclomatic metrics, and defensive Rust rules.
status: draft
tags: [ccm, battery, tdd, ast, python, rust, harness-pack]
generated: { by: "agent:w10-batteries-12-unify", at: "2026-12-25T10:50:00Z" }
verified: []
stale_after: "2027-06-25"
ccm_layer: domain
---

# Battery Coding TDD Router (`battery-coding-tdd`)

Use this L1 router to locate Classic TDD state rules, Python AST complexity formulas, and Rust safety checks without loading excess prose.

## Task Routing Matrix

| Task | Target File | Scope |
| :--- | :--- | :--- |
| **Overview & Onboarding** | [../README.md](../README.md) | 30-second quickstart, hooks, and examples |
| **Agent Operations** | [../SKILL.md](../SKILL.md) | Red-Green-Refactor workflow and complexity caps |
| **Normative Reference** | [../docs/REFERENCE_AND_TROUBLESHOOTING.md](../docs/REFERENCE_AND_TROUBLESHOOTING.md) | Thresholds, MCP schema, and diagnostics |
| **Pack Manifest** | [../pack.toml](../pack.toml) | `harness-pack/v1.1` declaration and entry module |
| **Factory Line Spec** | [../factory.yaml](../factory.yaml) | `ofs/v1` workers, stages, and deterministic scorers |
| **Host Skill & Rule** | [../skills/battery-coding-tdd/SKILL.md](../skills/battery-coding-tdd/SKILL.md) | Bounded `<= 8000`-char skill and [conditional rule](../rules/battery-coding-tdd.md) |
| **Fixture & Tests** | [../examples/01_minimal_fixture.py](../examples/01_minimal_fixture.py) | Zero-mutation demo and [pytest suite](../tests/test_battery.py) |

## Contract Surface

- **Protocol:** `harness-pack/v1.1` (`tier = "battery"`, `max_hook_chars = 8000`)
- **MCP Tool:** `battery_tdd_check`
- **AST Parity:** Cyclomatic complexity matches `public/coding` identically
- **Factory Line:** `battery-coding-tdd-line` (`factory.yaml`)
