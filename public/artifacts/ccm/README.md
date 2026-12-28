---
type: Reference
title: CCM Router for Artifacts Domain Pack
description: L1 progressive-disclosure router for SDD epic trackers, evidence validation, and SHA-256 artifact ledgers.
status: draft
tags: [ccm, artifacts, sdd, ledger, harness-pack]
generated: { by: "agent:w4-packs-eng", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
ccm_layer: domain
---

# Artifacts Domain Pack Router (`artifacts`)

Use this L1 router to reach the exact specification, playbook, or asset without loading unrelated files.

## Task Routing Matrix

| Task | Target File | Scope |
| :--- | :--- | :--- |
| **Overview & Architecture** | [../README.md](../README.md) | Capabilities, surface table, quickstart |
| **Agent Operations** | [../SKILL.md](../SKILL.md) | Ordered workflow and critical invariants |
| **Five-Minute Setup** | [../docs/ONBOARDING_AND_QUICKSTART.md](../docs/ONBOARDING_AND_QUICKSTART.md) | Install, discovery, first validation |
| **Manifest & Factory Config** | [../docs/CONFIGURATION.md](../docs/CONFIGURATION.md) | `pack.toml`, `factory.yaml`, env knobs |
| **Normative Contracts** | [../docs/SPECIFICATION.md](../docs/SPECIFICATION.md) | Stage taxonomy, Merkle math, HTTP/MCP schema |
| **Code & API Recipes** | [../docs/USAGE_AND_EXAMPLES.md](../docs/USAGE_AND_EXAMPLES.md) | Python, MCP JSON-RPC, FastAPI examples |
| **Failure Diagnostics** | [../docs/TROUBLESHOOTING_AND_DEBUGGING.md](../docs/TROUBLESHOOTING_AND_DEBUGGING.md) | Symptom, root cause, deterministic fix |
| **Host Skill & Rule** | [../skills/artifacts/SKILL.md](../skills/artifacts/SKILL.md) | Bounded `<= 8000`-char skill and [governance rule](../rules/artifacts-governance.md) |
| **Workflow Formula** | [../workflows/artifacts_flow.yaml](../workflows/artifacts_flow.yaml) | Index, validate, and seal stages |

## Palace Connectivity

- **Wing ID:** `artifacts`
- **Dynamic Tunnels:** `okf`, `software_factory`
- **Runtime Endpoints:** `artifacts_inspect` (MCP) and `/api/v1/packs/artifacts/{status,validate}` (HTTP)
