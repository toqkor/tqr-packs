---
type: Reference
title: "CCM - Software Factory Public Pack Router"
description: "L1 Cascade Context Mapping router for the domain-agnostic public software_factory harness-pack/v1 pack."
tags: [tqr, ccm, software-factory, ofs-v1, forge, orbit, portfolio]
status: draft
generated: { by: "agent:w4-packs-ops", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
---

# Software Factory Pack Router (`software_factory`)

**Spine:** Domain-agnostic 7-stage `ofs/v1` conveyor, fail-closed 4-surface `egress-gate`, Forge staging, Orbit drift, Portfolio health, Prototype routing, and Elastic Pod DAGs.

## Task Routing Matrix

| Task | Target File | Layer |
| :--- | :--- | :---: |
| **Pack Overview** | [README.md](../README.md) | L1 |
| **Agent Skill Contract** | [SKILL.md](../SKILL.md) | L2 |
| **Host Skill Asset** | [skills/software-factory/SKILL.md](../skills/software-factory/SKILL.md) | L2 |
| **Governance Rule** | [rules/software-factory-governance.md](../rules/software-factory-governance.md) | L3 |
| **Workflow Formula** | [workflows/software_factory_flow.yaml](../workflows/software_factory_flow.yaml) | L2 |
| **Quickstart Tutorial** | [docs/ONBOARDING_AND_QUICKSTART.md](../docs/ONBOARDING_AND_QUICKSTART.md) | L2 |
| **Configuration Keys** | [docs/CONFIGURATION.md](../docs/CONFIGURATION.md) | L3 |
| **Normative Spec** | [docs/SPECIFICATION.md](../docs/SPECIFICATION.md) | L3 |
| **Cookbook Recipes** | [docs/USAGE_AND_EXAMPLES.md](../docs/USAGE_AND_EXAMPLES.md) | L2 |
| **Troubleshooting** | [docs/TROUBLESHOOTING_AND_DEBUGGING.md](../docs/TROUBLESHOOTING_AND_DEBUGGING.md) | L2 |

## Palace Tunnels

- **`artifacts`:** Connects `EvidenceBundle` receipts and release records.
- **`coding`:** Connects Bernstein-disjoint implementation pods and TDD verification.
- **`quality`:** Connects deterministic SPC/FMEA thresholds to holdout QA gates.
