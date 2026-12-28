---
type: Reference
title: CCM Router for Commands Domain Pack
description: L1 progressive-disclosure router for the deterministic CLI/MCP command atlas, prefix checker, and 17 Gate-0 quarantine rules.
status: draft
tags: [ccm, commands, gate0, quarantine, atlas, harness-pack]
generated: { by: "agent:w4-packs-eng", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
ccm_layer: domain
---

# Commands Domain Pack Router (`commands`)

Use this L1 router to locate curated recipes, the 17 quarantine rules, and diagnostic playbooks cleanly.

## Task Routing Matrix

| Task | Target File | Scope |
| :--- | :--- | :--- |
| **Overview & Architecture** | [../README.md](../README.md) | Surface table, quickstart, boundaries |
| **Agent Operations** | [../SKILL.md](../SKILL.md) | Known-first lookup and screening workflow |
| **Five-Minute Setup** | [../docs/ONBOARDING_AND_QUICKSTART.md](../docs/ONBOARDING_AND_QUICKSTART.md) | Demo, discovery, live Gate-0 hook check |
| **Manifest & Factory Config** | [../docs/CONFIGURATION.md](../docs/CONFIGURATION.md) | `pack.toml`, `factory.yaml`, hook mounting |
| **17-Rule Normative Spec** | [../docs/SPECIFICATION.md](../docs/SPECIFICATION.md) | Full `CMD_Q01`..`CMD_Q17` table and prefix rules |
| **Code & API Recipes** | [../docs/USAGE_AND_EXAMPLES.md](../docs/USAGE_AND_EXAMPLES.md) | Python, `tqr-hook`, MCP, and FastAPI examples |
| **Failure Diagnostics** | [../docs/TROUBLESHOOTING_AND_DEBUGGING.md](../docs/TROUBLESHOOTING_AND_DEBUGGING.md) | Symptom, root cause, deterministic fix |
| **Host Skill & Rule** | [../skills/commands/SKILL.md](../skills/commands/SKILL.md) | Bounded `<= 8000`-char skill and [governance rule](../rules/commands-governance.md) |
| **Workflow Formula** | [../workflows/commands_flow.yaml](../workflows/commands_flow.yaml) | Advise, quarantine-check, and approve stages |

## Palace Connectivity

- **Wing ID:** `commands`
- **Dynamic Tunnels:** `coding`, `software_factory`
- **Gate-0 Hook:** `register_gate0_rules()` exporting `17` regex rule dicts
