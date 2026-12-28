---
type: Reference
title: Linguistics CCM Router
status: draft
generated: { by: "agent:w4-packs-gov", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
tags: [ccm, linguistics, orthography, router]
---

# Linguistics CCM Router (`L1`)

Load this compact router before opening detailed specifications so agents stay within lean context budgets.

## Pack Identity

* **Pack Name:** `linguistics` (`tqr-domain-linguistics`, `v2.0.0`)
* **Protocol:** `harness-pack/v1` (tier `public`, `allow_public_release = true`)
* **Entry Module:** `tqr_domain_linguistics.plugin:LinguisticsPackPlugin`
* **Palace Wing:** `linguistics` (tunnels: `eloquence`, `okf`)

## Progressive Disclosure Map

| Layer | Target | When to Load |
| :--- | :--- | :--- |
| `L1` | [README.md](../README.md) | Overview, non-goals, and CLI quickstart |
| `L2` | [methodologies/agent_instructions_linguistics.md](../methodologies/agent_instructions_linguistics.md) | 8-section formal language and invariance protocol |
| `L2` | [SKILL.md](../SKILL.md) | Ordered orthography, CNL, and drift workflow |
| `L2` | [docs/SPECIFICATION.md](../docs/SPECIFICATION.md) | `ORTHO-001..006`, CNL limits, Markov math, APIs |
| `L3` | [rules/linguistics-governance.md](../rules/linguistics-governance.md) | Mandatory ASCII, active-voice, and drift invariants |
| `L3` | [docs/TROUBLESHOOTING_AND_DEBUGGING.md](../docs/TROUBLESHOOTING_AND_DEBUGGING.md) | Fixing rule hits, CLI mount issues, and HTTP 422 |

## Runtime Surfaces

* **CLI Command:** `tqr orthography {check,cnl,drift} [--json]`
* **MCP Tools:** `linguistics_check`, `linguistics_drift`
* **REST Endpoints:** `/api/v1/packs/linguistics/{status,orthography,drift}`
* **Workflow Spec:** [workflows/linguistics_flow.yaml](../workflows/linguistics_flow.yaml)
