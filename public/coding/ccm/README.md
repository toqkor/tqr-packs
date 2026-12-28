---
type: Reference
title: CCM Router for Coding Domain Pack
description: L1 progressive-disclosure router for Python/Rust AST complexity, CRAP scoring, refactoring safety, and CS lexicon CLI.
status: draft
tags: [ccm, coding, ast, crap, lexicon, harness-pack]
generated: { by: "agent:w4-packs-eng", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
ccm_layer: domain
---

# Coding Domain Pack Router (`coding`)

Use this L1 router to locate exact specifications, CLI usage, and diagnostic rules without loading unnecessary prose.

## Task Routing Matrix

| Task | Target File | Scope |
| :--- | :--- | :--- |
| **Overview & Surfaces** | [../README.md](../README.md) | CLI, MCP, HTTP routes, quickstart |
| **Agent Operations** | [../SKILL.md](../SKILL.md) | Workflow and complexity invariants |
| **Setup & CLI Mount** | [../docs/ONBOARDING_AND_QUICKSTART.md](../docs/ONBOARDING_AND_QUICKSTART.md) | Install, `cs-lexicon` CLI, first scan |
| **Manifest & Factory Config** | [../docs/CONFIGURATION.md](../docs/CONFIGURATION.md) | `pack.toml`, `factory.yaml`, entry points |
| **Normative Specification** | [../docs/SPECIFICATION.md](../docs/SPECIFICATION.md) | CRAP formula, smell codes, refactor diff rules |
| **Code & API Recipes** | [../docs/USAGE_AND_EXAMPLES.md](../docs/USAGE_AND_EXAMPLES.md) | CLI, Python, MCP, and FastAPI calls |
| **Failure Diagnostics** | [../docs/TROUBLESHOOTING_AND_DEBUGGING.md](../docs/TROUBLESHOOTING_AND_DEBUGGING.md) | Symptom, root cause, deterministic fix |
| **Host Skill & Rule** | [../skills/coding/SKILL.md](../skills/coding/SKILL.md) | Bounded `<= 8000`-char skill and [governance rule](../rules/coding-governance.md) |
| **Workflow Formula** | [../workflows/coding_flow.yaml](../workflows/coding_flow.yaml) | Analyze, verify-refactor, and report stages |

## Palace Connectivity

- **Wing ID:** `coding`
- **Dynamic Tunnels:** `commands`, `quality`
- **CLI Subcommand:** `tqr cs-lexicon {lookup,list} [--json]`
