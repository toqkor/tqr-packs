---
type: Reference
title: "TQR Parliamentary Swarm Chamber — Directory & Session Index"
description: "L2/L3 entry point for TQR's Westminster Parliamentary Swarm Chamber: Standing Orders, Faction Charters, Hansard Sessions, and CLI/Engine integration."
tags: [tqr, decision_making, parliament, hansard, governance]
status: stable
generated: { by: "agent:speaker-arbiter", at: "2026-12-11T12:18:00Z" }
verified:
  - { by: "agent:speaker-arbiter", at: "2026-12-11T12:18:00Z" }
stale_after: "2027-06-11"
ccm_layer: domain-subrouter
tqr_version: "2026.12.11"
---

# TQR Parliamentary Swarm Chamber (`domains/decision_making/parliament/`)

**Presiding Officer:** `speaker-arbiter`  
**Parent Router:** [`../ccm/README.md`](../ccm/README.md)  
**Constitutional Charter:** [`standing_orders_and_faction_charter.md`](standing_orders_and_faction_charter.md)

---

## 🏛️ Chamber Architecture

This directory houses the constitutional rules, faction position papers, and official Hansard transcripts of TQR's **Westminster / British Parliamentary Multi-Faction Chamber**. Itoperationalizes multi-agent dialectical governance across the `tqr-enterprise` 105-role matrix (`104` AI roles + `human:maintainer`), preventing herding, gray compromises, and uncalibrated risk-taking.

---

## 📂 Directory Index

| Artifact | Owner | Role / Purpose |
| :--- | :--- | :--- |
| [`standing_orders_and_faction_charter.md`](standing_orders_and_faction_charter.md) | `speaker-arbiter` | Constitutional rules: 105-role bench mapping, 4-stage Westminster FSM, Dung AF grounded-extension filter, Shapley-Shubik/Banzhaf coalition power, Condorcet/Quadratic division, Upper-House `NO_GO` veto, and `ONE_WAY_DOOR` Royal/Founder Assent. |
| [`hansard_session_01_decision_domain.md`](hansard_session_01_decision_domain.md) | `speaker-arbiter` | Official Hansard transcript, Dung AF graph, coalition power & Condorcet division tally, and ratified amendments for Session 01 (`domain:decision_making` architecture & `tqr-decide` engine). |
| [`factions/government_invention_caucus.md`](factions/government_invention_caucus.md) | `faction-gov` | Government / Proposition Coalition (*Techno-Rational & Invention Caucus*) Bill, POI replies, and Whip Vote. |
| [`factions/opposition_ergodic_risk_caucus.md`](factions/opposition_ergodic_risk_caucus.md) | `faction-opp` | Official Opposition Coalition (*Prudential Risk, Ergodicity & Security Caucus*) Counter-Bill, safety audits, and Whip Vote. |
| [`factions/crossbench_value_wellbeing_caucus.md`](factions/crossbench_value_wellbeing_caucus.md) | `faction-cross` | Crossbench / Pivot Coalition (*Real-Economy Value, Operations & Wellbeing Caucus*) Pivot Charter, FinOps/OODA/wellbeing amendments, and Swing Whip Vote. |

---

## ⚙️ Engine & CCM Cross-Links

- **Universal Architecture & Cookbook:** [`../../../docs/PARLIAMENTARY_DEBATE_ARCHITECTURE.md`](../../../docs/PARLIAMENTARY_DEBATE_ARCHITECTURE.md) (4 invocation surfaces & 5-package pipeline: `roster` → `tqr-enterprise` → `rostra` → `tqr.decision` → `eloquence`).
- **On-Demand Skill:** [`../../../skills/parliamentary-debate/SKILL.md`](../../../skills/parliamentary-debate/SKILL.md)
- **Composable Workflow:** [`../../../workflows/parliamentary_factions_crucible/workflow_spec.json`](../../../workflows/parliamentary_factions_crucible/workflow_spec.json)
- **Python Engine (`@engine-builder`):** `~/src/tqr/src/tqr/decision/parliament.py` & `tqr-decide parliament --preset <domain> --emit-bridges` CLI subcommand.
- **CCM Standards & SOPs (`@domain-architect`):**
  - `domains/decision_making/ccm/standards/parliamentary_factions_and_coalition_debate.md`
  - `domains/decision_making/ccm/workflows/parliamentary_swarm_factions_sop.md`
- **Verification Gate (`@qa-verifier`):** `tests/test_decision_engine.py` + Upper-House `READ_ONLY` safety audit.
