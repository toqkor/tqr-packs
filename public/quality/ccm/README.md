---
type: Reference
title: "CCM - Quality Public Pack Router"
description: "L1 Cascade Context Mapping router for the public quality harness-pack/v1 pack."
tags: [tqr, ccm, quality, spc, fmea, msa, coq, iso]
status: draft
generated: { by: "agent:w4-packs-ops", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
---

# Quality Pack Router (`quality`)

**Spine:** Deterministic SPC, AIAG-VDA FMEA, MSA, CoQ PAF, Kingman flow, and `StandardEditionGuard` (`ISO 9001:2015+Amd 1:2024`).

## Task Routing Matrix

| Task | Target File | Layer |
| :--- | :--- | :---: |
| **Pack Overview** | [README.md](../README.md) | L1 |
| **8-Section Methodology** | [methodologies/agent_instructions_quality.md](../methodologies/agent_instructions_quality.md) | L2 |
| **Agent Skill Contract** | [SKILL.md](../SKILL.md) | L2 |
| **Host Skill Asset** | [skills/quality/SKILL.md](../skills/quality/SKILL.md) | L2 |
| **Governance Rule** | [rules/quality-governance.md](../rules/quality-governance.md) | L3 |
| **Workflow Formula** | [workflows/quality_flow.yaml](../workflows/quality_flow.yaml) | L2 |
| **Quickstart Tutorial** | [docs/ONBOARDING_AND_QUICKSTART.md](../docs/ONBOARDING_AND_QUICKSTART.md) | L2 |
| **Configuration Keys** | [docs/CONFIGURATION.md](../docs/CONFIGURATION.md) | L3 |
| **Normative Spec** | [docs/SPECIFICATION.md](../docs/SPECIFICATION.md) | L3 |
| **Cookbook Recipes** | [docs/USAGE_AND_EXAMPLES.md](../docs/USAGE_AND_EXAMPLES.md) | L2 |
| **Troubleshooting** | [docs/TROUBLESHOOTING_AND_DEBUGGING.md](../docs/TROUBLESHOOTING_AND_DEBUGGING.md) | L2 |

## Palace Tunnels

- **`science`:** Connects metrology, statistical testing, and active edition verification.
- **`software_factory`:** Connects SPC/FMEA release gates to `ofs/v1` conveyor stages.
