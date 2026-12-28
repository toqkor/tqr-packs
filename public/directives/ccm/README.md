---
type: Reference
title: CCM Router for Directives Domain Pack
description: L1 progressive-disclosure router for the 240-entry typed uppercase control directive lexicon, wire codec, and 80-entry bidirectional phrasebook.
status: draft
tags: [ccm, directives, opcodes, phrasebook, codec, harness-pack]
generated: { by: "agent:directives-builder", at: "2026-12-28T12:55:00Z" }
verified: []
stale_after: "2027-06-28"
ccm_layer: domain
---

# Directives Domain Pack Router (`directives`)

Use this L1 router to locate the typed directive lexicon, wire framing specification, and phrasebook playbooks quickly.

## Task Routing Matrix

| Task | Target File | Scope |
| :--- | :--- | :--- |
| **Overview & Surfaces** | [../README.md](../README.md) | Architecture, hooks, quickstart, boundaries |
| **Agent Operations** | [../SKILL.md](../SKILL.md) | Lookup, transduce, and prompt-block workflow |
| **Five-Minute Setup** | [../docs/ONBOARDING_AND_QUICKSTART.md](../docs/ONBOARDING_AND_QUICKSTART.md) | Demo, discovery, and live CLI check |
| **Manifest & Factory Config** | [../docs/CONFIGURATION.md](../docs/CONFIGURATION.md) | `pack.toml`, `factory.yaml`, codec gateway |
| **Normative Wire Spec** | [../docs/SPECIFICATION.md](../docs/SPECIFICATION.md) | 12 categories, 11 scalar types, `@@TOKEN` FSM |
| **Code & API Recipes** | [../docs/USAGE_AND_EXAMPLES.md](../docs/USAGE_AND_EXAMPLES.md) | Python, CLI, MCP, and FastAPI examples |
| **Failure Diagnostics** | [../docs/TROUBLESHOOTING_AND_DEBUGGING.md](../docs/TROUBLESHOOTING_AND_DEBUGGING.md) | Parse errors, type mismatches, FSM warnings |
| **Host Assets** | [../skills/directives/SKILL.md](../skills/directives/SKILL.md) | Bounded skills (`directives`, `verbwire-stdio`) and [governance rule](../rules/directives-governance.md) |
| **Workflow Formula** | [../workflows/directives_flow.yaml](../workflows/directives_flow.yaml) | Lookup, transduce, verify, and emit stages |

## Palace Connectivity

- **Wing ID:** `directives`
- **Dynamic Tunnels:** `commands`, `coding`, `linguistics`, `okf`, `software_factory`, `evals_governance`
- **Context Codec:** `control-directives-v1` (`.dirc`, `text/x-control-directives`)
