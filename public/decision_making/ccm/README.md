---
type: Reference
title: Decision Making CCM Router
status: draft
generated: { by: "agent:w4-packs-gov", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
tags: [ccm, decision-making, router]
---

# Decision Making CCM Router (`L1`)

Load this compact router before opening detailed specifications, because progressive disclosure keeps agent context lean and deterministic.

## Pack Identity

* **Pack Name:** `decision_making` (`tqr-domain-decision-making`, `v2.0.0`)
* **Protocol:** `harness-pack/v1` (tier `public`, `allow_public_release = true`)
* **Entry Module:** `tqr_domain_decision_making.plugin:DecisionMakingPackPlugin`
* **Palace Wing:** `decision_making` (tunnels: `eloquence`, `evals_governance`)

## Progressive Disclosure Map

| Layer | Target | When to Load |
| :--- | :--- | :--- |
| `L1` | [README.md](../README.md) | Overview, non-goals, and quickstart commands |
| `L2` | [methodologies/agent_instructions_decision_making.md](../methodologies/agent_instructions_decision_making.md) | 8-section operational methodology and crucible protocol |
| `L2` | [SKILL.md](../SKILL.md) | Agent execution workflow and safety gates |
| `L2` | [docs/SPECIFICATION.md](../docs/SPECIFICATION.md) | Dung, TOPSIS/VIKOR, MCP, and REST schemas |
| `L3` | [rules/decision-making-governance.md](../rules/decision-making-governance.md) | Mandatory reversibility and conflict-free invariants |
| `L3` | [docs/TROUBLESHOOTING_AND_DEBUGGING.md](../docs/TROUBLESHOOTING_AND_DEBUGGING.md) | HTTP 422, matrix errors, and discovery diagnostics |

## Runtime Surfaces

* **MCP Tools:** `decision_adjudicate`, `decision_mcda_rank`
* **REST Endpoints:** `/api/v1/packs/decision-making/{status,adjudicate,mcda}`
* **Workbench View:** `#view=pack-decision-making`
* **Workflow Spec:** [workflows/decision_making_flow.yaml](../workflows/decision_making_flow.yaml)
