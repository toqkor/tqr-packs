---
type: Reference
title: Eloquence CCM Router
status: draft
generated: { by: "agent:w4-packs-gov", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
tags: [ccm, eloquence, router]
---

# Eloquence CCM Router (`L1`)

Read this compact router first so agents load only the exact specification or rule needed for prose auditing.

## Pack Identity

* **Pack Name:** `eloquence` (`tqr-domain-eloquence`, `v2.0.0`)
* **Protocol:** `harness-pack/v1` (tier `public`, `allow_public_release = true`)
* **Entry Module:** `tqr_domain_eloquence.plugin:EloquencePackPlugin`
* **Palace Wing:** `eloquence` (tunnels: `decision_making`, `linguistics`)

## Progressive Disclosure Map

| Layer | Target | When to Load |
| :--- | :--- | :--- |
| `L1` | [README.md](../README.md) | Overview, non-goals, and CLI quickstart |
| `L2` | [methodologies/agent_instructions_eloquence.md](../methodologies/agent_instructions_eloquence.md) | 8-section editorial and human presentation protocol |
| `L2` | [SKILL.md](../SKILL.md) | Ordered publication audit workflow |
| `L2` | [docs/SPECIFICATION.md](../docs/SPECIFICATION.md) | Scoring formulas, 21 categories, CLI/MCP/HTTP schemas |
| `L3` | [rules/eloquence-governance.md](../rules/eloquence-governance.md) | Active-voice, zero-slop, and QUIPU receipt rules |
| `L3` | [docs/TROUBLESHOOTING_AND_DEBUGGING.md](../docs/TROUBLESHOOTING_AND_DEBUGGING.md) | Score drops, passive flags, and CLI debugging |

## Runtime Surfaces

* **CLI Command:** `tqr eloquence {audit,ste100} [--json]`
* **MCP Tools:** `eloquence_audit`, `eloquence_ste100`
* **REST Endpoints:** `/api/v1/packs/eloquence/{status,audit,ste100}`
* **Workflow Spec:** [workflows/eloquence_flow.yaml](../workflows/eloquence_flow.yaml) (`pack_doc_publication_flow`)
