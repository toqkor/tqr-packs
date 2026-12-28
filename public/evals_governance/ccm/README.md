---
type: Reference
title: Evals Governance CCM Router
status: draft
generated: { by: "agent:w4-packs-gov", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
tags: [ccm, evals-governance, router]
---

# Evals Governance CCM Router (`L1`)

Load this compact router before opening detailed schemas so agent context stays focused on the exact verification gate needed.

## Pack Identity

* **Pack Name:** `evals_governance` (`tqr-domain-evals-governance`, `v2.0.0`)
* **Protocol:** `harness-pack/v1` (tier `public`, `allow_public_release = true`)
* **Entry Module:** `tqr_domain_evals_governance.plugin:EvalsGovernancePackPlugin`
* **Palace Wing:** `evals_governance` (tunnels: `quality`, `science`)

## Progressive Disclosure Map

| Layer | Target | When to Load |
| :--- | :--- | :--- |
| `L1` | [README.md](../README.md) | Overview, non-goals, and quickstart commands |
| `L2` | [SKILL.md](../SKILL.md) | Ordered release-gate verification workflow |
| `L2` | [docs/SPECIFICATION.md](../docs/SPECIFICATION.md) | Holdout SHA-256, z-score drift, and risk-tier specs |
| `L3` | [rules/evals-governance.md](../rules/evals-governance.md) | Mandatory `author != verifier` and Goodhart invariants |
| `L3` | [docs/TROUBLESHOOTING_AND_DEBUGGING.md](../docs/TROUBLESHOOTING_AND_DEBUGGING.md) | Tamper alerts, drift triggers, and HTTP 422 fixes |

## Runtime Surfaces

* **MCP Tools:** `evals_audit`, `evals_canary_check`
* **REST Endpoints:** `/api/v1/packs/evals-governance/{status,verify,canary}`
* **Workbench View:** `#view=pack-evals-governance`
* **Workflow Spec:** [workflows/evals_governance_flow.yaml](../workflows/evals_governance_flow.yaml)
