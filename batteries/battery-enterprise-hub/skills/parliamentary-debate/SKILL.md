---
type: Skill
name: parliamentary-debate
title: "Parliamentary Debate"
description: "On-demand Westminster Multi-Faction Parliamentary Debate across any TQR domain (general, coding, quality, science, okf, software_factory, eloquence, roman_senate, moral_parliament) uniting roster, tqr-enterprise, rostra, tqr decision parliament, and Eloquence + Linguistics."
status: draft
tags: [tqr, skill, battery-enterprise-hub]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Parliamentary Debate (`parliamentary-debate`)

Summon a bounded, bicameral **Westminster Multi-Faction Debate** for any high-stakes or contested task across TQR domains (`general`, `coding`, `quality`, `science`, `okf`, `software_factory`, `eloquence`, `roman_senate`, `moral_parliament`).

**Canonical Architecture:** `docs/PARLIAMENTARY_DEBATE_ARCHITECTURE.md` · `domains/decision_making/parliament/README.md`

## 1. 4 Invocation Surfaces
1. **Live `/swarm` Chamber Mode:** Spawn `faction-gov` (Proposition), `faction-opp` (Ergodic Risk & Security + `corp-vp-qa-reliability` `READ_ONLY` safety whip), `faction-cross` (Real-Economy Value, FinOps & Wellbeing + `corp-trade-union-rep` `READ_ONLY` whip), and `speaker-arbiter` with Bernstein-disjoint caucus files.
2. **Subagent Squad Mode:** Plan waves via `roster-orchestrator` (`roster_plan_waves`, `W_i ∩ W_j = ∅`) or escalate from `/corp-boardroom` when a decision splits across engineering, risk, and product.
3. **Composable Workflow Mode:** Run `tqr workflow run parliamentary_factions_crucible` (`workflows/parliamentary_factions_crucible/workflow_spec.json`).
4. **CLI & Python SDK Mode:**
   ```bash
   tqr decision parliament --topic "<task>" --preset <domain> --emit-bridges --json
   ```

## 2. 5-Package End-to-End Pipeline
1. **`roster` (`roster-orchestrator`):** Stage-0 readiness, Flash-first recon, Bernstein waves (`W_i ∩ W_j = ∅`), `<= 8,000` char wire guards.
2. **`tqr-enterprise`:** Dynamic preset seating (`Government`, `Opposition`, `Crossbench`, `UpperHouseVeto`, `Speaker`).
3. **`rostra` (`rostra-debate`):** Sunstein blind First Reading (`A08`), `ASD-STE100` + `pause-effect` wire compression (`<= 20` words/sentence), Pozner–Dodd single-fact POIs (`<= 2` rounds), `rostra_solve_dung` grounded/preferred extensions, Schopenhauer/Povarnin fallacy quarantine (`A12`).
4. **`tqr.decision` (`tqr-decide parliament`):** Shapley–Shubik ($\phi$) & Banzhaf ($\beta$) coalition power, Condorcet/Borda/Quadratic division, Non-Ergodic Ruin (`A01`) & Conformal Abstention (`A05`: $H \ge 0.5$ or $\gamma < 0.65$), EU AI Act Art. 12 SHA-256 receipt.
5. **`eloquence` (`eloquence-engine` + `domain`):** Dual-register separation (`ASD-STE100` machine wire vs `eloquence_plan` -> `eloquence_audit` -> `eloquence_polish` + `domain_chain` §§ 1–168 + `maintainer` Voice-DNA for human Hansard speeches, verdicts & dissents).

## 3. Westminster 3-Stage Protocol & Governance
- **Stage 1 — Blind First Reading:** Each bench commits its opening motion before seeing peers.
- **Stage 2 — Floor Debate & POIs:** Speaker issues 2 targeted POIs per bench; benches submit Right-of-Reply + amendments + Whip Vote.
- **Stage 3 — Division & Assent:** Compute Dung AF + Shapley/Banzhaf + Condorcet. Upper-House `NO_GO` vetoes unsafe bills; `TWO_WAY_DOOR` executes; `ONE_WAY_DOOR` pauses in `WAITING_HUMAN` with 4-Question packet (`<= 8,000` chars).
