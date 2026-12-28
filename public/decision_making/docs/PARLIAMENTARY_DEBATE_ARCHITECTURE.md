---
type: Architecture
title: "TQR Parliamentary Debate Architecture & On-Demand Faction Cookbook"
description: "Canonical reference and cookbook for summoning TQR Westminster Parliamentary Debates and tqr-enterprise Factions on-demand across any domain (coding, editorial_corpus, enterprise, capital_allocation, ideation, eloquence, general) via 4 invocation surfaces and the 5-package pipeline (roster -> tqr-enterprise -> rostra -> tqr.decision -> eloquence)."
tags: [tqr, parliament, architecture, westminster, roster, rostra, eloquence, tqr-enterprise, decision_making]
status: stable
generated: { by: "agent:speaker-arbiter", at: "2026-12-11T12:25:00Z" }
verified:
  - { by: "agent:speaker-arbiter", at: "2026-12-11T12:25:00Z" }
stale_after: "2027-06-11"
ccm_layer: architecture
tqr_version: "2026.12.11"
---

# TQR Parliamentary Debate Architecture & On-Demand Faction Cookbook

**Spine:** Dynamic `tqr-enterprise` faction seating + `roster` Bernstein waves + `rostra` Dung/STE-100/Pozner-Dodd debate + `tqr.decision` Shapley/Condorcet/Conformal division + `eloquence` Dual-Register Hansard.

> **Canonical Cross-Links:**  
> - **Standing Orders:** [`../domains/decision_making/parliament/standing_orders_and_faction_charter.md`](../domains/decision_making/parliament/standing_orders_and_faction_charter.md)  
> - **Parliament Chamber Index:** [`../domains/decision_making/parliament/README.md`](../domains/decision_making/parliament/README.md)  
> - **On-Demand Skill:** [`../skills/parliamentary-debate/SKILL.md`](../skills/parliamentary-debate/SKILL.md)  
> - **Composable Workflow:** [`../workflows/parliamentary_factions_crucible/workflow_spec.json`](../workflows/parliamentary_factions_crucible/workflow_spec.json)

---

## 1. When to Summon a Parliamentary Debate

Summon the **Westminster Parliamentary Swarm Chamber** whenever a task in **any domain** (`coding`, `editorial_corpus`, `enterprise`, `capital_allocation`, `ideation`, `eloquence`, `automation_line`, `leadership`, or `general`) exhibits:
- **Competing Institutional Objectives** (e.g., speed/ideality vs. tail-risk/ergodicity vs. FinOps/cognitive load).
- **High Epistemic Uncertainty or Strategic Adversaries** (`B2–B3` Complex/Adversarial, $H(x) \ge 0.20$ or $\gamma < 0.85$).
- **Gray Compromise Risk** (VIKOR high-$R_i$ regret where averaging destroys value and ideation_core Invention Bypass is needed).
- **`ONE_WAY_DOOR` Governance** requiring auditable EU AI Act Art. 12/14/15 provenance before `human:maintainer` Royal/Founder Assent.

---

## 2. The 5-Package End-to-End Pipeline

```mermaid
flowchart LR
    R["1. roster\nStage-0 + Flash Recon\nBernstein Waves W_i∩W_j=∅"] --> E["2. tqr-enterprise\nDynamic 5-Bench Seating\nGov / Opp / Cross / Upper / Speaker"]
    E --> O["3. rostra\nSunstein Blind Openings\nASD-STE100 + Pozner-Dodd POI\nrostra_solve_dung"]
    O --> D["4. tqr.decision\nShapley/Banzhaf + Condorcet\nZero-Ruin CVaR + Conformal\nArt. 12 SHA-256 Receipt"]
    D --> L["5. eloquence + orthography\nDual-Register Separation\nHuman Hansard + Dissents"]
```

| Stage | Package / Tool | Responsibility & Hard Invariants |
| :--- | :--- | :--- |
| **1. Recon & Dispatch** | `roster` (`roster-engine` / `roster-orchestrator`) | Stage-0 readiness; Flash-first recon (`ScoutFactSheet <= 2,000` chars); Bernstein-disjoint waves ($W_i \cap W_j = \emptyset$); `<= 8,000` char wire guards. |
| **2. Faction Seating** | `tqr-enterprise` (105-role matrix) | Maps domain-relevant `corp-*` / `editorial_corpus-*` roles into **Government** (Proposition), **Opposition** (Ergodic Risk & Security), **Crossbench** (Value, FinOps & Wellbeing), **UpperHouseVeto** (`READ_ONLY` QA/Security), and **Speaker**. |
| **3. Structured Debate** | `rostra` (`rostra-mcp` / `rostra-debate`) | **Sunstein Blind First Reading** (no cross-bench anchoring); **`ASD-STE100` + `pause-effect`** machine wire compression (`<= 20` words/sentence, `<= 8,000` chars); **Pozner-Dodd single-fact POIs** (`<= 2` rounds); **`rostra_solve_dung`** Grounded/Preferred extensions + Schopenhauer/Povarnin fallacy quarantine. |
| **4. Division & Assent** | `tqr.decision` (`tqr-decide parliament`) | **Shapley-Shubik ($\phi_i$) & Banzhaf ($\beta_i$)** coalition power; **Condorcet / Borda / Quadratic** division; **Non-Ergodic Ruin Override** ($\text{CVaR}_{95}$, Kelly $\le 0.50$) & **Conformal Abstention** ($H \ge 0.5$ or $\gamma < 0.65$); **Bicameral `NO_GO` Veto**; **5-Layer EU AI Act Art. 12 SHA-256 Receipt**. |
| **5. Human Hansard** | `eloquence` (`eloquence-engine` + `orthography`) | **Dual-Register Separation:** machine-to-machine wire stays `ASD-STE100` (`<= 8,000` chars), while human-facing Hansard speeches, verdicts, and dissents run `eloquence_plan -> eloquence_audit -> eloquence_polish` + `orthography_chain` (§§ 1–168 for Ukrainian) + `contributor` 6-register Voice-DNA. |

---

## 3. Domain Presets (Dynamic `tqr-enterprise` Seating)

`tqr-decide parliament --preset <domain>` dynamically seats `tqr-enterprise` roles per domain:

| Preset | Government (Proposition) | Opposition (Ergodic Risk & QA) | Crossbench (Value, Ops & Wellbeing) | Upper House (`READ_ONLY` Veto) |
| :--- | :--- | :--- | :--- | :--- |
| `general` | `corp-cto-architect`, `corp-cco-creative-director`, `corp-ai-ml-llm-engineer` | `corp-ciso-security`, `corp-cfo-treasury`, `corp-ai-governance-officer` | `corp-cpo-product`, `corp-vp-commercial`, `corp-director-pmo`, `corp-trade-union-rep` | `corp-vp-qa-reliability`, `corp-tech-qa-engineer` |
| `coding` | `corp-cto-architect`, `corp-staff-principal-ic`, `corp-rust-developer`, `corp-python-developer` | `corp-ciso-security`, `corp-security-engineer`, `corp-ai-governance-officer` | `corp-devex-platform-lead`, `corp-director-pmo`, `corp-trade-union-rep` | `corp-vp-qa-reliability`, `corp-tech-qa-engineer` |
| `editorial_corpus` | `corp-vp-knowledge-editorial_corpus`, `editorial_corpus-head-stem-dept`, `editorial_corpus-scientific-researcher` | `editorial_corpus-logician`, `editorial_corpus-factchecker`, `editorial_corpus-scientific-reviewer` | `editorial_corpus-editor-in-chief`, `editorial_corpus-proofreader`, `editorial_corpus-bibliographer`, `editorial_corpus-release-editor` | `editorial_corpus-quality-manager`, `editorial_corpus-editorial-board`, `editorial_corpus-verifier` |
| `enterprise` | `corp-cmo-growth`, `corp-chief-inventor`, `corp-vp-commercial` | `corp-cfo-treasury`, `corp-clo-legal`, `corp-ciso-security` | `corp-cpo-product`, `corp-coo-operations`, `corp-director-pmo`, `corp-trade-union-rep` | `corp-vp-qa-reliability`, `corp-ai-governance-officer` |
| `capital_allocation` | `corp-cdo-data-analytics`, `corp-crs-research`, `corp-data-analyst` | `corp-cfo-treasury`, `corp-clo-legal`, `corp-ciso-security` | `corp-enterprise-analyst`, `corp-director-pmo`, `corp-org-psychologist` | `corp-vp-qa-reliability`, `corp-ai-governance-officer` |
| `ideation` | `corp-cco-creative-director`, `corp-chief-inventor`, `corp-ideation-designer` | `corp-ai-governance-officer`, `editorial_corpus-logician`, `corp-ciso-security` | `corp-ideation-manager`, `corp-cpo-product`, `corp-trade-union-rep` | `corp-vp-qa-reliability`, `corp-tech-qa-engineer` |
| `eloquence` | `corp-cco-creative-director`, `editorial_corpus-literary-editor`, `corp-cmo-growth` | `editorial_corpus-logician`, `editorial_corpus-factchecker`, `corp-clo-legal` | `editorial_corpus-proofreader`, `corp-org-psychologist`, `corp-cpo-product` | `editorial_corpus-quality-manager`, `editorial_corpus-verifier` |

---

## 4. Four Invocation Surfaces (Copy-Pasteable Cookbook)

### Surface 1: Live `/swarm` Chamber Mode
Use when a decision requires deep multi-turn caucus research and adversarial debate across persistent swarm workers:
1. Spawn **4 Bernstein-disjoint workers** (`W_i ∩ W_j = ∅`):
   - `faction-gov` → owns `parliament/factions/government_<topic>.md`
   - `faction-opp` → owns `parliament/factions/opposition_<topic>.md`
   - `faction-cross` → owns `parliament/factions/crossbench_<topic>.md`
   - `speaker-arbiter` → owns `parliament/hansard_<topic>.md`
2. Run **Westminster 3-Stage Protocol**:
   - **Stage 1 (Sunstein Blind First Reading):** Each bench invokes its `tqr-enterprise` subagents, writes its charter, and posts `[First Reading - ...]` (`<= 1,200` chars, `ASD-STE100` wire) tagging ONLY `@speaker-arbiter`.
   - **Stage 2 (Floor Debate & Pozner-Dodd POIs):** `@speaker-arbiter` posts ONE `[Second Reading - Floor Debate & Cross-Examination]` with 2 single-fact POIs per bench (`<= 2` rounds). Each bench posts `[Second Reading - ...]` with amendments & Whip Vote.
   - **Stage 3 (Division & Assent):** `@speaker-arbiter` runs `rostra_solve_dung` / `tqr-decide parliament`, checks Upper-House `READ_ONLY` safety assent (`TWO_WAY_DOOR` vs `ONE_WAY_DOOR`), writes the Human Hansard via `eloquence` + `orthography`, and posts `[Division Passed - Ratified Parliamentary Act]`.

### Surface 2: Subagent Squad Mode (`roster` + `tqr-enterprise` + `/corp-boardroom`)
Use inside a single coordinator turn without `/swarm` overhead:
1. Plan disjoint recon & caucus waves with `roster_plan_waves` (`MAX_SPAN_OF_CONTROL <= 7`).
2. Invoke the 3 bench leads via `invoke_subagent` in parallel (blind first-reading briefs).
3. Escalate contested `TWO_WAY_DOOR` stalemates to `dialectical-arbiter` or `/corp-boardroom`; escalate `ONE_WAY_DOOR` acts to `human:maintainer`.

### Surface 3: Composable Workflow Mode (`parliamentary_factions_crucible`)
Execute the 7-Law FSM workflow uniting `stage0_intake`, `pdd_rationale_gate`, `prose_convergence_loop`, `dialectical_risk_gate`, and `quipu_witness_seal`:
```bash
tqr workflow run parliamentary_factions_crucible
```

### Surface 4: CLI & Python SDK Mode (`tqr-decide parliament`)
Generate deterministic Dung AF extensions, Shapley-Shubik/Banzhaf indices, Condorcet/Borda tallies, and ready-to-run `roster`/`rostra`/`tqr-enterprise`/`eloquence` bridge payloads in `<1s`:
```bash
tqr-decide parliament \
  --topic "Adopt Rust zero-copy parser vs Python fallback" \
  --preset coding \
  --emit-bridges \
  --json
```
