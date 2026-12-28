---
type: Reference
title: "CCM — Decision-Making, Strategic Arbitration & Tail-Risk Governance Router"
description: "L1 Cascade Context Mapping router for domain:decision_making: 15 Constitutional Axioms, Cynefin/Uncertainty-Level/Door-Type FSM, agentic test-time search (MCTS/LATS/EFE), MCDA (BWM/TOPSIS/VIKOR/Choquet) + ideation_core 11 Fire Filters, Dung/ASPIC+ dialectical tribunal, Conformal/Ergodic/Kelly/CVaR risk control, Pearl do(X)/Game Theory, and 4-role Enterprise + EU AI Act governance."
tags: [tqr, ccm, domain, decision_making, mcda, ergodicity, conformal, causal, enterprise]
status: stable
generated: { by: "agent:domain-architect", at: "2026-12-11T12:15:00Z" }
verified: []
stale_after: "2027-06-11"
ccm_layer: domain
tqr_version: "2027.01.07"
---

# Decision-Making Domain Router (`domain:decision_making` v1.0.0)

**Spine:** Constitutional axioms + calibrated uncertainty + ergodic zero-ruin + causal/game-theoretic rigor + attested `TWO_WAY_DOOR`/`ONE_WAY_DOOR` governance.

> **Cascade:** `L0 (AGENTS.md / GEMINI.md)` → `L1 (domains/decision_making/ccm/README.md)` → `L2 (skills / workflows)` → `L3 (ccm/standards/*)` → `L4 (tqr-decide CLI + decision_gate_hook.py + pytest)`

---

## 🧭 Task ↔ JIT File Routing Matrix

| Intent / Task | Target File (JIT) | Layer | Focus |
| :--- | :--- | :---: | :--- |
| **Domain Methodology (L2)** | [`../methodologies/agent_instructions_decision_making.md`](../methodologies/agent_instructions_decision_making.md) | L2 | Cynefin × Door-Type FSM, Ole Peters Ergodicity, Tetlock Brier, Klein Pre-Mortem, Rezaei BWM. |
| **Decision Crucible Skill** | [`../skills/decision-crucible-methodology/SKILL.md`](../skills/decision-crucible-methodology/SKILL.md) | L2 | Executable skill for Cynefin triage, zero-ruin filtering, BWM weighting, and Pre-Mortem kill-sheets. |
| **15 Constitutional Axioms** | [`standards/axioms_and_first_principles.md`](standards/axioms_and_first_principles.md) | L3 | Ergodicity, Door Type, Invention Bypass, IFR, Conformal Abstention, `do(X)`, Calibration, Blind Priors, CFR, EFE, BATNA, Eristic Immunity, OODA, VSM, EU AI Act. |
| **Taxonomy & Routing FSM** | [`standards/decision_taxonomy_and_routing_fsm.md`](standards/decision_taxonomy_and_routing_fsm.md) | L3 | Cynefin (Clear/Complicated/Complex/Chaotic) × Uncertainty Levels 1–4 × Door Type × Compute Budget → `tqr-decide`. |
| **Agentic Test-Time Search** | [`standards/agentic_test_time_and_sequential_search.md`](standards/agentic_test_time_and_sequential_search.md) | L3 | LATS/MCTS, Process Reward Models (PRM), POMDP, Thompson Sampling / LinUCB, Active Inference EFE, 5-Whys breaker. |
| **MCDA & Fire Filters Crucible** | [`standards/mcda_bwm_and_fire_filters_crucible.md`](standards/mcda_bwm_and_fire_filters_crucible.md) | L3 | Rezaei BWM, TOPSIS, VIKOR, Choquet Integral + ideation_core 11 Fire Filters + enterprise Unit-Economics & Kill-Switch. |
| **Dialectical Tribunal & Negotiation** | [`standards/dialectical_argumentation_and_negotiation.md`](standards/dialectical_argumentation_and_negotiation.md) | L3 | Dung AF, ASPIC+, `rostra` Tribunal, Multi-Agent Debate, Schopenhauer/Povarnin fallacy shields, Voss BATNA/ZOPA. |
| **Eristic Defense & Argument Mining** | [`standards/eristic_defense_and_computational_argument_mining.md`](standards/eristic_defense_and_computational_argument_mining.md) | L3 | Schopenhauer 38 stratagems, Povarnin dispute defense, Walton schemes & Critical Questions, KPA, ArgBench. |
| **Behavioral Psychology & Ethology** | [`standards/behavioral_psychology_and_ethological_game_theory.md`](standards/behavioral_psychology_and_ethological_game_theory.md) | L3 | Kahneman-Tversky prospect theory, Gigerenzer fast-and-frugal trees, Maynard Smith ESS, forensic debiasing. |
| **Rostra Scientific & Legal Playbook** | [`../playbooks/rostra_scientific_and_legal_adjudication_playbook.md`](../playbooks/rostra_scientific_and_legal_adjudication_playbook.md) | L2 | 5-stage `solve_dung_raw` (`rostra`) tribunal for competing scientific hypotheses, editions, and legal evidence. |
| **Uncertainty, Ergodicity & Tail Risk** | [`standards/uncertainty_ergodicity_and_tail_risk.md`](standards/uncertainty_ergodicity_and_tail_risk.md) | L3 | Conformal Risk Control, Brier/Log proper scoring, Ole Peters Ergodicity, Fractional Kelly, Taleb Barbell, CVaR. |
| **Causal & Game-Theoretic Arbitration** | [`standards/causal_and_game_theoretic_arbitration.md`](standards/causal_and_game_theoretic_arbitration.md) | L3 | Pearl `do(X)` L1–L3, CDT vs FDT, Nash/Stackelberg/CFR, VCG & Shapley attribution. |
| **Enterprise Governance & EU AI Act** | [`standards/enterprise_governance_and_eu_ai_act.md`](standards/enterprise_governance_and_eu_ai_act.md) | L3 | 4-Role `tqr-enterprise` chain, VSM `S1–S5`, 5-Layer Proposal Rationale `L1–L5`, EU AI Act Art. 12/14/15. |
| **enterprise & Executive Decision Systems** | [`standards/enterprise_and_executive_decision_systems.md`](standards/enterprise_and_executive_decision_systems.md) | L3 | 8-Axis enterprise Taxonomy, RAPID/DACI/Vroom-Yetton/Believability, Rumelt/Martin/Wardley/Real-Options/EVPI/WSJF/KT, MAP/WRAP $\to$ `tqr-decide enterprise`. |
| **Skin in the Game, Checklists & Negotiation** | [`standards/skin_in_the_game_checklists_and_strategic_negotiation.md`](standards/skin_in_the_game_checklists_and_strategic_negotiation.md) | L3 | Taleb Skin-in-the-Game (`A01`), DeMarco-Lister Riskology & Transition Indicators, Gawande `DO-CONFIRM`/`READ-DO`, Dixit-Nalebuff Backward Induction, Camp/Kennedy `IF-THEN`/Patterson `STATE`. |
| **Deming Variation, Anti-Tampering & MSA Gates** | [`standards/deming_variation_tampering_and_msa_gates.md`](standards/deming_variation_tampering_and_msa_gates.md) | L3 | Deming SoPK & 4 Funnel Rules anti-tampering, Enumerative vs Analytic studies, AIAG MSA `%GRR < 10%/30%` & `ndc >= 5` data-trust gate before MCDA, AIAG-VDA 2019 Action Priority (`H/M/L`) vs RPN. |
| **Ancient Roman & Stoic Decision Systems** | [`standards/ancient_roman_institutional_and_stoic_decision_systems.md`](standards/ancient_roman_institutional_and_stoic_decision_systems.md) | L3 | SPQR *Collegialitas*/*Intercessio*/*Dividere Sententiam*/Time-Boxed *Dictatura*/*Censura*, Caesar vs Fabius, Cicero *In Utramque Partem*/*Honestum > Utile*, Pliny-Trajan, Stoic *ta eph' hemin*, Vitruvian Triad $\to$ `tqr-decide roman`. |
| **Philosophical & Formal Logic Systems** | [`standards/philosophical_and_formal_logic_decision_systems.md`](standards/philosophical_and_formal_logic_decision_systems.md) | L3 | Methodologies, 5 decision categories, worked examples, 12 inventions (Aristotle, Aquinas, Ockham, Belnap, `AGM`, Deontic `CTD`+`LTL`, Moral Parliament, Popper) $\to$ `tqr-decide logic`. |
| **Parliamentary Factions & Coalition** | [`standards/parliamentary_factions_and_coalition_debate.md`](standards/parliamentary_factions_and_coalition_debate.md) · [`../../../docs/PARLIAMENTARY_DEBATE_ARCHITECTURE.md`](../../../docs/PARLIAMENTARY_DEBATE_ARCHITECTURE.md) | L3 | Westminster 4-stage FSM, 9 presets (incl. `roman_senate`, `moral_parliament`), `faction-gov`/`opp`/`cross` + Upper-House Veto, Dung AF, Shapley-Shubik/Banzhaf, Condorcet $\to$ `tqr-decide parliament --preset ... --emit-bridges`. |
| **Operational Workflows (SOPs)** | [`workflows/README.md`](workflows/README.md) · [`../../../workflows/parliamentary_factions_crucible/workflow_spec.json`](../../../workflows/parliamentary_factions_crucible/workflow_spec.json) | L2/L3 | End-to-end crucible, multi-agent tribunal, parliamentary swarm factions (`parliamentary_factions_crucible`), pre-mortem & kill-criteria SOPs. |
| **Parliamentary Chambers & Hansard** | [`../parliament/README.md`](../parliament/README.md) | L2 | Standing orders, faction charters, and ratified Hansard session transcripts. |
| **Specs, ADR & Kill-Sheet Templates** | [`../materials/templates/decision_spec.yaml`](../materials/templates/decision_spec.yaml) | L2 | `decision_spec.yaml`, `decision_adr_5layer_template.md`, `premortem_kill_sheet.md`. |
| **Reference Crucible Showcase** | [`../materials/examples/friday_family_real_option_crucible.py`](../materials/examples/friday_family_real_option_crucible.py) | L4 | End-to-end runnable showcase: BWM, TOPSIS/VIKOR/Choquet, EVPI/Real-Option, Roman/Moral/Parliamentary division & SHA-256 ADR. |
| **Primary Research & SOTA** | [`../research/README.md`](../research/README.md) | L2/L3 | 2024–2027 SOTA synthesis, domain papers, and corpus reconnaissance. |
| **Curated Literature Library** | [`../library/README.md`](../library/README.md) · [`../library/enterprise_ops_STRATEGY_DECISION_CORPUS_CATALOG.md`](../library/enterprise_ops_STRATEGY_DECISION_CORPUS_CATALOG.md) · [`../library/QUALITY_VARIATION_AND_RISK_DECISION_CATALOG.md`](../library/QUALITY_VARIATION_AND_RISK_DECISION_CATALOG.md) · [`../library/ARGUMENTATION_ERISTICS_AND_FORENSIC_RHETORIC_CATALOG.md`](../library/ARGUMENTATION_ERISTICS_AND_FORENSIC_RHETORIC_CATALOG.md) · [`../library/COGNITIVE_PSYCHOLOGY_LAW_AND_ETHOLOGY_CATALOG.md`](../library/COGNITIVE_PSYCHOLOGY_LAW_AND_ETHOLOGY_CATALOG.md) | L2/L3 | Distilled decision-science books, PDFs, enterprise Strategy, Quality Variation/Risk, Argumentation/Eristics, and Cognitive Psychology/Law/Ethology (`1,406` docs) Dual-Ledger catalogs. |
| **Model & Tool Registries** | [`../registries/README.md`](../registries/README.md) | L2/L3 | Formal registries of solvers, axioms, heuristics, and empirical parameters. |

---

## 🔗 Cross-Domain Semantic Tunnels

| Linked Domain | Target Router | Integration Boundary |
| :--- | :--- | :--- |
| **`ideation`** | [`../../ideation/ccm/README.md`](../../ideation/ccm/README.md) | Invention Bypass (`C5`), IFR $I \to \infty$, Diamond Protocol, ideation_core 11 Fire Filters. |
| **`enterprise`** | [`../../enterprise/ccm/README.md`](../../enterprise/ccm/README.md) | Venture kill-switches, unit economics, market-sizing under uncertainty, BATNA/ZOPA. |
| **`quality`** | [`../../quality/ccm/README.md`](../../quality/ccm/README.md) | Deming 4 Funnel Rules anti-tampering, Enumerative vs Analytic studies, MSA `%GRR`/`ndc` data-trust gate, AIAG-VDA Action Priority (`tqr quality msa|spc`, `tqr enterprise quality-library --domain decision_making`). |
| **`capital_allocation`** | [`../../capital_allocation/ccm/README.md`](../../capital_allocation/ccm/README.md) | Ergodic growth, Fractional Kelly, Taleb Barbell, CVaR tail-risk budgeting. |
| **`coding`** | [`../../coding/ccm/README.md`](../../coding/ccm/README.md) | ADR 5-Layer specs, `TWO_WAY_DOOR` refactoring, 5-Whys circuit breaker, deterministic CI. |
| **`evals_governance`** | [`../../evals_governance/ccm/README.md`](../../evals_governance/ccm/README.md) | Conformal calibration, Brier/Log proper scoring, EU AI Act Art. 12/14/15 provenance. |
| **`linguistics`** | [`../../linguistics/ccm/README.md`](../../linguistics/ccm/README.md) | Eristic immunity, fallacy shields, wire compression (`STE-100`), semantic invariance. |
| **`eloquence`** | [`../../eloquence/ccm/README.md`](../../eloquence/ccm/README.md) · [`../../eloquence/logic/README.md`](../../eloquence/logic/README.md) | Dual-register `ASD-STE100` wire $\to$ `Eloquence v3.4 + orthography` Hansard presentation, plus formal logic monographs & `tqr-decide logic`. |
| **`okf`** | [`../../../okf/index.md`](../../../okf/index.md) | OKF v0.3 provenance, `dialectical_debate.md`, schema validation, QUIPU attestation. |
| **`tqr-enterprise`** | [`../../../plugins/tqr-enterprise/README.md`](../../../plugins/tqr-enterprise/README.md) | 4-role `TWO_WAY_DOOR` sign-off (`corp-ceo-chief-of-staff`, `corp-vp-engineering`, `corp-cpo-product`, `corp-director-pmo` + `corp-vp-qa-reliability`). |
