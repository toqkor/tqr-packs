---
type: Standard
title: "Parliamentary Factions & Coalition Debate (Westminster Protocol)"
description: "TQR Westminster Multi-Faction Parliamentary Protocol mapping tqr-enterprise 105 roles into Government, Opposition, Crossbench, Upper-House Veto, and Speaker with Dung AF, Shapley-Shubik/Banzhaf, and Condorcet/Quadratic division."
tags: [tqr, decision_making, parliament, factions, coalition, shapley, banzhaf, condorcet]
status: stable
generated: { by: "agent:domain-architect", at: "2026-12-11T12:19:00Z" }
verified:
  - { by: "agent:domain-architect", at: "2026-12-11T12:19:00Z" }
stale_after: "2027-06-11"
ccm_layer: standard
tqr_version: "2026.12.11"
---

# Parliamentary Factions & Coalition Debate (`tqr-decide parliament`)

## 1. Bicameral Faction Architecture (`tqr-enterprise` 105 Roles)
- **Government / Proposition (`faction-gov`):** `corp-cto-architect`, `corp-cco-creative-director`, `corp-ai-ml-llm-engineer`. Champions ideation_core IFR ($I \to \infty$), Invention Bypass, Test-Time Compute (LATS/MCTS/EFE), and algorithmic autonomy.
- **Official Opposition (`faction-opp`):** `corp-ciso-security`, `corp-cfo-treasury`, `corp-ai-governance-officer`, `corp-vp-qa-reliability` (`READ_ONLY` safety whip). Champions Ole Peters Ergodicity & Zero-Ruin, Conformal Abstention, CVaR limits, EU AI Act Art. 12/14/15, and fallacy shields.
- **Crossbench / Pivot (`faction-cross`):** `corp-cpo-product`, `corp-vp-commercial`, `corp-director-pmo`, `corp-trade-union-rep` (`READ_ONLY` cognitive-load whip). Champions JTBD ($\text{Pain} \ge 5\times$), token FinOps ($\le 5\%$), Goldratt TOC, Kanban WIP, and Voss BATNA.
- **Upper-House QA/Security Veto:** Independent `NO_GO` safety veto on `A01` Zero-Ruin, security, or compliance violations.
- **Speaker / Arbiter (`speaker-arbiter`):** `corp-ceo-chief-of-staff` / `dialectical-arbiter` / `corp-executive-secretary` + `rostra-mcp`.

## 2. Westminster 4-Stage FSM (`BLIND_FIRST_READING -> FLOOR_DEBATE_POI -> COMMITTEE_AMENDMENTS -> DIVISION_AND_ASSENT`)
1. **`BLIND_FIRST_READING`:** Sunstein blind pre-commit (`A08`) of Government Motion, Opposition Counter-Motion, and Crossbench Pivot Motion before cross-exposure.
2. **`FLOOR_DEBATE_POI`:** Speaker synthesizes dialectics and issues 2 sharp Points of Information (POIs) per bench; factions cross-examine and table replies.
3. **`COMMITTEE_AMENDMENTS`:** Friendly & binding safety/FinOps amendments are folded into the bill.
4. **`DIVISION_AND_ASSENT`:**
   - **Dung AF Filter:** Compute Grounded & Preferred extensions over tabled motions/rebuttals.
   - **Coalition Power Indices:** Compute **Shapley–Shubik** and **Banzhaf** voting power across benches.
   - **Division Solver:** Tally **Condorcet**, **Borda**, and **Quadratic** votes.
   - **Bicameral Assent:** Verify Upper-House QA/Security Veto (`TWO_WAY_DOOR` $\to$ Ratified Act; `ONE_WAY_DOOR` $\to$ Royal/Founder Assent in `WAITING_HUMAN`).

## 3. Cross-Links
- Canonical Cookbook: [`docs/PARLIAMENTARY_DEBATE_ARCHITECTURE.md`](../../../../docs/PARLIAMENTARY_DEBATE_ARCHITECTURE.md)
- On-Demand Skill: [`skills/parliamentary-debate/SKILL.md`](../../../../skills/parliamentary-debate/SKILL.md)
- Composable Workflow: [`workflows/parliamentary_factions_crucible/workflow_spec.json`](../../../../workflows/parliamentary_factions_crucible/workflow_spec.json)
- Parliament Chambers & Hansard: [`domains/decision_making/parliament/README.md`](../../parliament/README.md)
- Standing Orders & Charter: [`domains/decision_making/parliament/standing_orders_and_faction_charter.md`](../../parliament/standing_orders_and_faction_charter.md)
- CLI Engine: `tqr-decide parliament --topic "<task>" --preset <domain> --emit-bridges --json` (`src/tqr/decision/parliament.py`)
