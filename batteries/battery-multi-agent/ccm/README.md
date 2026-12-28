---
type: Reference
title: CCM Router for Battery Multi-Agent
description: L1 progressive-disclosure router for Bernstein write-set conflict detection, author!=verifier checks, and YAML handoff contracts.
status: draft
tags: [ccm, battery, multi-agent, bernstein, harness-pack]
generated: { by: "agent:w10-batteries-12-unify", at: "2026-12-25T10:50:00Z" }
verified: []
stale_after: "2027-06-25"
ccm_layer: domain
---

# Battery Multi-Agent Router (`battery-multi-agent`)

Use this L1 router to locate wave write-set isolation rules, independent verification checks, and handoff contracts without loading excess prose.

## Task Routing Matrix

| Task | Target File | Scope |
| :--- | :--- | :--- |
| **Overview & Onboarding** | [../README.md](../README.md) | 30-second quickstart, hooks, and examples |
| **Agent Operations** | [../SKILL.md](../SKILL.md) | Wave coordination and separation workflow |
| **Normative Reference** | [../docs/REFERENCE_AND_TROUBLESHOOTING.md](../docs/REFERENCE_AND_TROUBLESHOOTING.md) | Contract fields, MCP schema, and diagnostics |
| **Pack Manifest** | [../pack.toml](../pack.toml) | `harness-pack/v1.1` declaration and entry module |
| **Factory Line Spec** | [../factory.yaml](../factory.yaml) | `ofs/v1` workers, stages, and deterministic scorers |
| **Host Skill & Rule** | [../skills/battery-multi-agent/SKILL.md](../skills/battery-multi-agent/SKILL.md) | Bounded `<= 8000`-char skill and [conditional rule](../rules/battery-multi-agent.md) |
| **Fixture & Tests** | [../examples/01_minimal_fixture.py](../examples/01_minimal_fixture.py) | Zero-mutation demo and [pytest suite](../tests/test_battery.py) |

## Contract Surface

- **Protocol:** `harness-pack/v1.1` (`tier = "battery"`, `max_hook_chars = 8000`)
- **MCP Tool:** `battery_multi_agent_check`
- **Factory Line:** `battery-multi-agent-line` (`factory.yaml`)
