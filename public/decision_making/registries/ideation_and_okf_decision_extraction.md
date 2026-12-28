---
type: Registry
title: "ideation & OKF Decision Extraction"
description: "Dual-ledger extraction of ideation_core v46-v49 decision axioms, IFR formulas, 11 Fire Filters, Invention Bypass, Conformal Abstention, Dialectical Debate, and KREDO-LINTER v8 rules."
tags: [tqr, decision-making, ideation, ideation_core, okf, conformal-abstention, fire-filters]
status: stable
generated: { by: "agent:corpus-miner", at: "2026-12-11T12:15:00Z" }
verified: [{ by: "agent:corpus-miner", at: "2026-12-11T12:15:00Z" }]
stale_after: "2027-06-11"
ccm_layer: L3
tqr_version: "2026.12.11"
---

# ideation & OKF Decision Extraction

> **Scope:** Exhaustive extraction from `${TQR_PACKS_ROOT}/ideation/` (`ccm/standards/*`, `appendices/appendix_{a,c,d,e,h,j,n,p,q}_*.md`, `library/AGY_MANIFEST_v49_CORE.md`, `personal_systems/kredo_linter_v8.yaml`) and `~/src/tqr/okf/standards/{autonomous-decision-engine,conformal_abstention,dialectical_debate}.md`.

---

## Part A: Grouped Thematic Summary

### 1. Mathematical Formulas, Thresholds & Scoring Indices
- **Ideal Final Result (IFR / IKR) Asymptote** (`agent_decision_core.md`, `deconstruction_ifr.md`, `autonomous-decision-engine.md`):
  $$I = \frac{\sum F_i}{\sum C_j + \sum H_k} \to \infty$$
  where $F_i$ = useful functions, $C_j$ = costs (tokens, time, mass, money), $H_k$ = harmful factors (noise, friction, vulnerabilities, blast radius). System approaches ideality as denominator $\to 0$.
- **Field-Interaction Triad** (`deconstruction_ifr.md`): $\{S_1, S_2, F\}$ ($S_1$ = object, $S_2$ = tool, $F$ = interaction field). Harmful link $\to$ introduce $S_3$ or modify $F$; insufficient link $\to$ dynamize $S$ or resonate $F$.
- **Series System Reliability** (`appendix_q_anti_patterns.md` Q.9): $P_{\text{sys}} = \prod_{i=1}^{n} P_i$ — justifies *Via Negativa* part-count reduction.
- **FMEA Risk Priority Number** (`appendix_p_diamond.md` P.5.5): $\text{RPN} = \text{Severity} \times \text{Occurrence} \times \text{Detection}$.
- **Diamond Protocol 100-Point Rating** (`appendix_p_diamond.md` P.8.1): 10 criteria $\times$ 10 points (Simplicity, Agudeza, IFR, Physical Validity, Fail-Safe, Antifragility, Zero-Waste, Patentability, DFM, MVE Speed); **Go threshold $\ge 80/100$**.
- **Extended 9-Criterion Fire Filter Rubric** (`appendix_c_filters.md` C.2): 9 criteria $\times$ 5 points $= 45$ max (Truth, Simplicity, Potential Impact, Agudeza, Antifragility, Ethics, Diffusion Speed, Economic Viability `LTV > 3×CAC`, Economic Attractiveness `TAM/SAM/SOM` 1–5 ARR scale).
- **Anti-Consensus Orthogonality & Engineering Margins** (`AGY_MANIFEST_v49_CORE.md` FF-9, FF-11): Cosine distance $d_{\cos} \ge 0.45$ to break consensus tyranny; physical safety factor $SF \ge 1.5$.
- **Decision Quality Index (DQI) & Meeting Entropy Score** (`ccm/README.md`, `appendix_i_exemplary_cases.md`, `appendix_n_metrics_kpi.md`): Telemetry pairing Leading Indicators, Lagging Indicators, and Health Metrics while banning Vanity Metrics.

### 2. Autonomous Decision Engines & Dilemma Resolution
- **ideation_core 5-Step Agent Decision Core** (`agent_decision_core.md`):
  1. **5-Whys JTBD Diagnosis:** Strip symptoms to find the invariant contract violated.
  2. **Via Negativa Filter:** Can it be solved by deleting code/components or using stdlib?
  3. **Structured Contradiction Formulation:** Parameter A (benefit) vs. Parameter B (cost/latency/tokens). Separate in **time**, **space**, or **condition**.
  4. **IFR Asymptote Selection:** Maximize $I$, minimize part/line count, zero irreversible damage.
  5. **Fire Filters & Anti-Pattern Gate:** Pass with $\ge 8.0/10$ and zero `Q.*` blockers.
- **Dilemma Resolution Protocol & Invention Bypass** (`dilemma_resolution_protocol.md`):
  - Stage 1: Engineering Comparison Matrix (Fundamental Principle, Part Count, MVE Time, SPOFs, Cognitive Debt, Two-Way Door Reversibility).
  - Stage 2: Physical Contradiction Identification.
  - Stage 3: Constraint Separation (Time / Space / Condition) — **Gray Compromise (`Q.10`/`Q.11`) is forbidden**.
  - Stage 4: **Invention Bypass** — if neither $A$ nor $B$ reaches $\ge 8.0/10$, reject the false dichotomy and synthesize a third orthogonal path (*White / Agudeza*).
- **OKF Autonomous Decision Engine** (`okf/standards/autonomous-decision-engine.md`):
  - 5-stage pipeline ending in **6 Fire Filters Decision Crucible**: (1) Reversibility (1-command rollback), (2) Blast Radius (isolated vs. system), (3) Observability (`[RECEIPT]`), (4) Token Hygiene, (5) Anti-Pattern Gate, (6) Epistemic Honesty ($\gamma \ge 0.85$).

### 3. The 11 Fire Filters (`FF-1..FF-11`) Lineage
- **Core 8 Filters (v46.0)** (`fire_filters.md`, `appendix_c_filters.md` C.5):
  - `FF-1`: Radical Simplicity / Via Negativa ($\ge 8/10$)
  - `FF-2`: First Principles ($\ge 9/10$)
  - `FF-3`: Agudeza / Non-Obvious Elegance ($\ge 8/10$)
  - `FF-4`: Ideal Final Result / Self-Action ($\ge 8/10$)
  - `FF-5`: Physical Realizability / Thermodynamics (**10/10 Hard Blocker**, Anti-Q.7)
  - `FF-6`: Antifragility & Fail-Safe Security ($\ge 8/10$)
  - `FF-7`: Resource Zero / MATChEM ($\ge 8/10$)
  - `FF-8`: Patentability & World Novelty ($\ge 8/10$)
- **v47–v49 Extensions** (`AGY_MANIFEST_v49_CORE.md`):
  - `FF-9` (v47.0): Orthogonality (`d_cos >= 0.45`), MCDA 5-level `rationale-engine` audit & MAP-Elites niche selection.
  - `FF-10` (v48.0): Systemic Viability (`VSM S1–S5`), Operadic composability ($W_i \cap W_j = \varnothing$), Klotz subtractive audit (Anti-Q.15), Goldratt bottleneck focus, zero `UNSAT core`.
  - `FF-11` (v49.0): `SMT + FEA/CFD` physical realizability ($SF \ge 1.5$), watertight `.stl`/`.gcode`, valid USPTO/EPO/UKRNOIVI `Claim 1`, signed `QUIPU/2.0` capsule.

### 4. Conformal Abstention & Dialectical Debate (OKF)
- **Conformal Prediction & Epistemic Abstention** (`okf/standards/conformal_abstention.md`):
  - Low Ambiguity ($H(x) < 0.2$, $\gamma \ge 0.85$) $\to$ **Autonomous Execution**.
  - Moderate ($0.2 \le H(x) < 0.5$, $\gamma \in [0.65, 0.85)$) $\to$ **Harness Pre-Check** (dry-run / validation gate).
  - High ($H(x) \ge 0.5$, $\gamma < 0.65$) $\to$ **Mandatory Abstention** (stop, `ask_question` with $\ge 2$ concrete paths + recommended default, no destructive writes).
- **Dialectical Deliberation** (`okf/standards/dialectical_debate.md`):
  - 3-Role Crucible: **Proponent** (Thesis) vs. **Skeptic** (Antithesis) vs. **Synthesizer/Adjudicator** (Synthesis).
  - Mechanics: Locked Rules of the Road $\to$ **Sunstein Blind Pre-Commit** parallel openings $\to$ **Pozner-Dodd** closed single-fact cross-examination $\to$ `ASD-STE100` + `pause-effect` wire compression ($\le 8,000$ chars) $\to$ `rostra` **Dung AF $(A, R)$** + **MCDA** ranking.
  - Constraints: Bernstein file disjointness ($W_i \cap W_j = \varnothing$), max 2 rounds, `TWO_WAY_DOOR` resolves via bounded debate / `ONE_WAY_DOOR` escalates to `WAITING_HUMAN`.

### 5. Circuit Breakers, Meta-Rules & Anti-Patterns
- **5-Whys Circuit Breaker** (`deconstruction_ifr.md`, `appendix_a_quick_reference.md`): After repeated failure or impasse, peel surface excuses via 5-Whys to hit the physical/logical invariant before pivoting.
- **Meta-Rules 1.0–10.0** (`meta_rules.md`): Epistemic Honesty & Via Negativa (`1.0`), Binary Duality (`2.0`), First Principles (`3.0`), Context Anchor (`4.0`), Agudeza (`5.0`), MVE v0.1 Minimalism (`6.0`), Imperative Diamond Protocol (`7.0`), IFR & Self-Action (`8.0`), Materialization in 14/21 Artifact Classes within 48h (`9.0`), Combinatorial Structural Evolution (`10.0`).
- **Anti-Patterns `Q.1–Q.11`** (`ideation_core_anti_patterns.md`, `appendix_q_anti_patterns.md`): Empty Sections (`Q.1`), Incomplete Picture (`Q.2`), Fake Agudeza (`Q.3`), Optimistic Filter / Theoretical MVE (`Q.4`/`Q.5`), Inflated 10/10 Rating (`Q.6`), Perpetual Motion / Unphysical (`Q.7`/`Q.8`), Rube Goldberg Overengineering (`Q.9`), Vaporware (`Q.10`), Gray Compromise Hybrid (`Q.10`/`Q.11`), Bottleneck Blindspot (`Q.11`).

### 6. Personal Decision & Cognitive Governance (`kredo_linter_v8.yaml`)
64 behavioral rules across 16 categories; key decision-governing protocols:
- **B-ALERT & Daily Cadence:** `morning_planning` (B-Alert Morning Blueprint, P1), `morning_learning_hour` (B-ALERT L), `morning_exercise` (B-ALERT E, P1), `evening_reflection` (B-Alert Evening Thinking, P3), `evening_shutdown`, `weekly_review`, `quarterly_strategy`, `annual_vision`.
- **Prioritization & Triage:** `eisenhower_matrix` (Urgent/Important 4-quadrant triage, P2), `two_minute_rule` (GTD <2 min immediate execution, P2), `deep_work_blocks` (2–4h uninterrupted cognitive blocks, P1), `work_zone_check` (Core competence alignment), `project_portfolio` (Portfolio over task lists), `celebrate_no` (Boundary protection).
- **Stoic & Crisis Resilience:** `stoic_dichotomy` (Dichotomy of Control: actions/thoughts vs. external outcomes, P1), `crisis_response` (4-7-8 breathing $\times 3$ $\to$ Assess actual risk $\to$ Inventory resources, P1), `stress_physiology_reset` (Box breathing 4-4-4-4), `failure_recovery`, `daily_lesson_extraction`, `fear_elimination` (Emerson rule).
- **Meeting & Strategy Gates:** `meeting_4q_protocol` (No meeting without: 1. Problem, 2. Root cause, 3. Options, 4. Decision/Owner, P1), `first_principles` (P2), `antifragile_system` (P2), `six_jars_system` (10% FFA / 10% LTSS / 10% EDU / ...), `feynman_technique` (Explain to 6-year-old).

---

## Part B: Full Untruncated Alphabetical Register

| ID / Term | Category | Source | Formula / Threshold / Rule |
| :--- | :--- | :--- | :--- |
| `4-Question Meeting Protocol` | Governance | `kredo_linter_v8.yaml` (`meeting_4q_protocol`) | P1 gate: Problem, Root Cause, Options, Decision/Owner required before any meeting. |
| `40 Contradiction-Resolution Principles` | Toolbox | `appendix_j_toolbox.md` (J.2) | 40 inventive operators (Segmentation..Composite Materials) indexed by Contradiction Matrix. |
| `5-Whys Circuit Breaker` | Diagnostics | `agent_decision_core.md`, `deconstruction_ifr.md` | Peel surface symptoms to physical/logical invariant; mandatory reset on impasse. |
| `6 Fire Filters (OKF)` | Crucible | `autonomous-decision-engine.md` | Reversibility, Blast Radius, Observability `[RECEIPT]`, Token Hygiene, Anti-Pattern Gate, Epistemic Honesty ($\gamma \ge 0.85$). |
| `6 Jars Wealth System` | Finance | `kredo_linter_v8.yaml` (`six_jars_system`) | P2 allocation: FFA 10%, LTSS 10%, EDU 10%, etc. |
| `Agudeza (FF-3 / Meta-Rule 5.0)` | Heuristic | `meta_rules.md`, `fire_filters.md` | Non-obvious cross-domain structural isomorphism; threshold $\ge 8/10$. |
| `Antifragile System` | Strategy | `kredo_linter_v8.yaml`, `fire_filters.md` (`FF-6`) | System gains from volatility/stressors; threshold $\ge 8/10$. |
| `ASD-STE100 + pause-effect` | Wire Protocol | `dialectical_debate.md` | Active clarity + log compression keeping inter-agent payloads $\le 8,000$ chars. |
| `B-Alert Morning/Evening` | Cadence | `kredo_linter_v8.yaml` (`morning_planning`, `evening_reflection`) | P1 morning blueprint + B-ALERT (L) learning + (E) exercise + evening synthesis. |
| `Bernstein File Disjointness` | Concurrency | `dialectical_debate.md` | $W_i \cap W_j = \varnothing$ across concurrent debating/editing agents. |
| `ideation_core 5-Step Decision Core` | Engine | `agent_decision_core.md` | JTBD $\to$ Via Negativa $\to$ Contradiction Matrix $\to$ IFR $\to$ Fire Filters ($\ge 8.0/10$). |
| `Conformal Abstention Matrix` | Epistemic | `conformal_abstention.md` | $H<0.2, \gamma\ge0.85$ Auto; $0.2\le H<0.5, \gamma\in[0.65,0.85)$ Gate; $H\ge0.5, \gamma<0.65$ Abstain. |
| `Crisis Response Protocol` | Resilience | `kredo_linter_v8.yaml` (`crisis_response`) | P1: 4-7-8 breath $\times 3$ $\to$ Assess actual risk $\to$ Resource check. |
| `Decision Quality Index (DQI)` | Metrics | `ccm/README.md`, `appendix_n_metrics_kpi.md` | Retrospective decision calibration pairing Leading, Lagging, and Health metrics. |
| `Deep Work Architecture` | Productivity | `kredo_linter_v8.yaml` (`deep_work_blocks`) | P1: 2–4h uninterrupted cognitive blocks; shallow work gets leftovers. |
| `DFM / DFA / Poka-Yoke` | Engineering | `fire_filters.md`, `appendix_c_filters.md` (C.6) | Z-axis assembly, snap-fits over screws, material unification, asymmetric fool-proofing. |
| `Dialectical Crucible (3-Role)` | Debate | `dialectical_debate.md` | Proponent (Thesis) + Skeptic (Antithesis) + Synthesizer/Adjudicator; max 2 rounds. |
| `Diamond Protocol (P.0–P.12)` | Specification | `diamond_protocol.md`, `appendix_p_diamond.md` | 10 mandatory components; Levels 1–3 (default L2); P.8.1 Go threshold $\ge 80/100$. |
| `Dilemma Resolution Protocol` | Arbitration | `dilemma_resolution_protocol.md` | Matrix $\to$ Contradiction $\to$ Time/Space/Condition separation $\to$ Invention Bypass. |
| `Door Classification` | Governance | `dilemma_resolution_protocol.md`, `dialectical_debate.md` | `TWO_WAY_DOOR` (bounded debate) vs. `ONE_WAY_DOOR` (escalate to `WAITING_HUMAN`). |
| `Dung Argumentation + MCDA` | Adjudication | `dialectical_debate.md` | Directed attack graph $(A, R)$ grounded/preferred extensions + weighted MCDA ranking (`rostra`). |
| `Economic Viability & Attractiveness` | Commercial | `appendix_c_filters.md` (C.2), `appendix_p_diamond.md` (P.5.2) | `LTV > 3×CAC`, TAM/SAM/SOM, ARR 1–5 scale (`<\$1M` to `>\$500M`). |
| `Eisenhower Matrix` | Triage | `kredo_linter_v8.yaml` (`eisenhower_matrix`) | P2 4-quadrant Urgent/Important decision triage. |
| `Epistemic Honesty (Meta-Rule 1.0)` | Axiom | `meta_rules.md` | Never mask weak concepts in jargon; subtract until nothing more can be removed. |
| `Feynman Technique` | Learning | `appendix_h_learning_traps.md`, `kredo_linter_v8.yaml` | Explain simply to expose gaps; pair with Interleaving, Spaced Repetition, Active Recall. |
| `FF-1: Radical Simplicity` | Fire Filter | `fire_filters.md`, `appendix_c_filters.md` | Via Negativa; halve part/line count; threshold $\ge 8/10$. |
| `FF-2: First Principles` | Fire Filter | `fire_filters.md`, `meta_rules.md` (`3.0`) | Derive from physics/logic invariants, not industry analogy; threshold $\ge 9/10$. |
| `FF-3: Agudeza` | Fire Filter | `fire_filters.md`, `meta_rules.md` (`5.0`) | Non-trivial cross-domain elegance; threshold $\ge 8/10$. |
| `FF-4: Ideal Final Result` | Fire Filter | `fire_filters.md`, `meta_rules.md` (`8.0`) | Self-acting function using existing matter/fields; threshold $\ge 8/10$. |
| `FF-5: Physical Realizability` | Fire Filter | `fire_filters.md` | Thermodynamics & material limits (Anti-Q.7); **10/10 Hard Blocker**. |
| `FF-6: Antifragility & Fail-Safe` | Fire Filter | `fire_filters.md`, `appendix_c_filters.md` | Improves under perturbation; deterministic fail-safe on power/signal loss; $\ge 8/10$. |
| `FF-7: Resource Zero (MATChEM)` | Fire Filter | `fire_filters.md`, `appendix_c_filters.md` | Use only local fields/substances; zero exotic consumables; $\ge 8/10$. |
| `FF-8: Patentability & Novelty` | Fire Filter | `fire_filters.md`, `appendix_c_filters.md` | Global novelty, inventive step, industrial applicability; $\ge 8/10$. |
| `FF-9: Orthogonality & MCDA` | Fire Filter | `AGY_MANIFEST_v49_CORE.md` | Cosine distance $d_{\cos} \ge 0.45$ + 5-level `rationale-engine` + MAP-Elites niche. |
| `FF-10: Systemic Viability` | Fire Filter | `AGY_MANIFEST_v49_CORE.md` | `VSM S1–S5`, operadic $W_i \cap W_j = \varnothing$, Klotz subtraction, Goldratt bottleneck, zero `UNSAT`. |
| `FF-11: SMT+FEA/CFD & Claim 1` | Fire Filter | `AGY_MANIFEST_v49_CORE.md` | Live SMT `SAT`, FEA/CFD $SF \ge 1.5$, watertight `.stl`/`.gcode`, valid `Claim 1`, `QUIPU/2.0`. |
| `FMEA Failure Matrix` | Validation | `appendix_p_diamond.md` (P.5.5) | $\text{RPN} = \text{Severity} \times \text{Occurrence} \times \text{Detection}$ + preventive cures. |
| `GTD 2-Minute Protocol` | Execution | `kredo_linter_v8.yaml` (`two_minute_rule`) | P2: Execute immediately if task takes $< 2$ minutes. |
| `Ideal Final Result (IFR)` | Formula | `agent_decision_core.md`, `deconstruction_ifr.md` | $I = \sum F_i / (\sum C_j + \sum H_k) \to \infty$. |
| `Invention Bypass` | Arbitration | `dilemma_resolution_protocol.md` | Reject false $A$ vs. $B$ dichotomy when both $< 8.0/10$; synthesize orthogonal $C$. |
| `JTBD Tri-Axis Inquiry` | Diagnostics | `appendix_j_toolbox.md` (J.1) | Functional, Emotional, and Social jobs hired by the user/system. |
| `Meeting Entropy Score` | Metrics | `appendix_i_exemplary_cases.md` | Diagnostic score measuring signal-to-noise and decision yield of meetings. |
| `Meta-Rule 2.0: Binary Duality` | Axiom | `meta_rules.md` | Every valid decision requires both a clear mental metaphor and a materialized artifact. |
| `Meta-Rule 4.0: Context Anchor` | Axiom | `meta_rules.md` | Decontextualized ideas are hallucinations; anchor to concrete anomaly/JTBD. |
| `Meta-Rule 6.0: MVE v0.1 Minimalism` | Axiom | `meta_rules.md` | Zero non-essential features in v0.1; 48h realization window. |
| `Meta-Rule 7.0: Diamond Imperative` | Axiom | `meta_rules.md` | Default to full 10-component Diamond Protocol unless user requests Level 1. |
| `Meta-Rule 9.0: Materialization` | Axiom | `meta_rules.md` | Classify into 1 of 14/21 Artifact Classes; deliver BOM/code/CAD in 48h. |
| `Meta-Rule 10.0: Combinatorial Evolution` | Axiom | `meta_rules.md` | Explicitly name natural physical effect + recombined sub-modules. |
| `MVE Pretotyping Modes` | Validation | `appendix_j_toolbox.md` (J.4) | Mechanical Turk, Façade, Concierge, Infiltrator (test demand before MVP). |
| `Pozner-Dodd Cross-Exam` | Debate | `dialectical_debate.md` | Closed single-fact leading probes anchored to file lines/receipts; stop on concession. |
| `Q.1–Q.11 Anti-Patterns` | Blockers | `ideation_core_anti_patterns.md`, `appendix_q_anti_patterns.md` | Q.1 Empty, Q.2 Incomplete, Q.3 Fake Agudeza, Q.4/Q.5 Theoretical MVE, Q.6 Inflated 10/10, Q.7/Q.8 Unphysical, Q.9 Rube Goldberg, Q.10 Vaporware, Q.10/Q.11 Gray Compromise, Q.11 Bottleneck Blindspot. |
| `Stakeholder Field & Rhetoric` | Influence | `appendix_e_influence_protocols.md` | 4 quadrants (Champions, Blockers, Supporters, Bystanders) $\times$ Ethos/Logos/Pathos. |
| `Stoic Dichotomy of Control` | Resilience | `kredo_linter_v8.yaml` (`stoic_dichotomy`) | P1: Separate controllable (actions, thoughts, responses) from uncontrollable outcomes. |
| `Field-Interaction Triad` | Modeling | `deconstruction_ifr.md` | $\{S_1, S_2, F\}$; resolve harmful/insufficient links via $S_3$ or field modification. |
| `Sunstein Blind Pre-Commit` | Debiasing | `dialectical_debate.md` | Parallel opening briefs emitted blind to peer outputs to block cascades. |
| `Vanity Metrics Ban` | Metrics | `appendix_n_metrics_kpi.md` | Reject registration/vanity counts; track Leading, Lagging, and Health metrics. |
| `Via Negativa` | Filter | `agent_decision_core.md`, `appendix_c_filters.md` (C.1) | Subtract/delete before adding; cheapest code is code never written. |
