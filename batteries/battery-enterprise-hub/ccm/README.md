---
type: Reference
title: CCM Router for Battery Enterprise Hub
description: L1 progressive-disclosure router for enterprise governance boards, council review queues, inbox endpoints, and author!=verifier sign-offs.
status: draft
tags: [ccm, battery, enterprise, governance, workbench, harness-pack]
generated: { by: "agent:w10-batteries-12-unify", at: "2026-12-25T10:50:00Z" }
verified: []
stale_after: "2027-06-25"
ccm_layer: domain
---

# Battery Enterprise Hub Router (`battery-enterprise-hub`)

Use this L1 router to locate enterprise governance routes, Workbench view hooks, and council sign-off gates without loading excess prose.

## Task Routing Matrix

| Task | Target File | Scope |
| :--- | :--- | :--- |
| **Overview & Onboarding** | [../README.md](../README.md) | 30-second quickstart, routes, and examples |
| **Agent Operations** | [../SKILL.md](../SKILL.md) | Governance inspection and sign-off procedure |
| **Normative Reference** | [../docs/REFERENCE_AND_TROUBLESHOOTING.md](../docs/REFERENCE_AND_TROUBLESHOOTING.md) | Endpoint contracts, door policies, and fixes |
| **Pack Manifest** | [../pack.toml](../pack.toml) | `harness-pack/v1.1` declaration and entry module |
| **Factory Line Spec** | [../factory.yaml](../factory.yaml) | `ofs/v1` workers, stages, and deterministic scorers |
| **Host Skill & Rule** | [../skills/battery-enterprise-hub/SKILL.md](../skills/battery-enterprise-hub/SKILL.md) | Bounded `<= 8000`-char skill and [conditional rule](../rules/battery-enterprise-hub.md) |
| **Fixture & Tests** | [../examples/01_minimal_fixture.py](../examples/01_minimal_fixture.py) | Zero-mutation demo and [pytest suite](../tests/test_battery.py) |

## Contract Surface

- **Protocol:** `harness-pack/v1.1` (`tier = "battery"`, `max_hook_chars = 8000`)
- **HTTP Routes:** `/api/v1/packs/battery-enterprise-hub/{status,boards,councils,inbox}`
- **Workbench View:** `pack-enterprise-hub-board` (`#view=pack-enterprise-hub-board`)
- **MCP Tool:** `battery_enterprise_hub_status`
- **Factory Line:** `battery-enterprise-hub-line` (`factory.yaml`)
