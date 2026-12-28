---
type: Reference
title: "TQR Parliamentary Swarm Chamber — Standing Orders & Faction Charter"
description: "Constitutional charter for TQR's Westminster / British Parliamentary Multi-Faction Protocol: 105-role tqr-enterprise mapping, Sunstein Blind First Reading, Points of Information, Committee Amendments, Dung AF admissibility, Shapley-Shubik/Banzhaf coalition power, Condorcet/Quadratic Division, and Bicameral NO_GO Veto."
tags: [tqr, decision_making, parliament, westminster, dung_af, shapley, banzhaf, condorcet, governance]
status: stable
generated: { by: "agent:speaker-arbiter", at: "2026-12-11T12:18:00Z" }
verified:
  - { by: "agent:speaker-arbiter", at: "2026-12-11T12:18:00Z" }
stale_after: "2027-06-11"
ccm_layer: standard
tqr_version: "2026.12.11"
---

# Standing Orders & Faction Charter (Westminster Parliamentary Protocol)

**Chamber:** TQR Parliamentary Swarm Chamber (`domain:decision_making`)  
**Presiding Officer:** `speaker-arbiter` (Speaker of the House & Bicameral Parliamentary Arbiter)  
**Constitutional Spine:** Sunstein Blind First Reading → Floor Debate & Points of Information (POI) → Committee Amendments & Dung AF Filter → Division (Shapley-Shubik / Banzhaf / Condorcet) & Bicameral Assent.  
**Universal Cookbook & On-Demand Skill:** [`../../../docs/PARLIAMENTARY_DEBATE_ARCHITECTURE.md`](../../../docs/PARLIAMENTARY_DEBATE_ARCHITECTURE.md) | [`../../../skills/parliamentary-debate/SKILL.md`](../../../skills/parliamentary-debate/SKILL.md)

---

## 1. Purpose & Constitutional Scope

When a strategic, architectural, or policy decision in TQR involves competing objectives (e.g., algorithmic autonomy vs. tail-risk safety vs. operational FinOps/human cognitive load), simple majority polling or ungrounded multi-agent chat degrades into **groupthink, herding, or gray compromise**.

This Charter codifies a **Westminster / British Parliamentary Multi-Faction Protocol** that:
1. Enforces **structured adversarial deliberation** across distinct institutional incentives.
2. Prevents **anchoring and cascade bias** via Sunstein Blind First Readings.
3. Filters out **eristic fallacies and circular attacks** using Dung Abstract Argumentation ($AF = (A, R)$).
4. Quantifies **coalition pivotality** via Shapley-Shubik and Banzhaf power indices and aggregates preferences via **Condorcet / Borda / Quadratic Voting**.
5. Guarantees **Zero-Ruin & Regulatory Compliance** through an independent **Upper House (`READ_ONLY`) QA/Security Veto** and **`ONE_WAY_DOOR` Royal/Founder Assent** (`human:maintainer`).

---

## 2. Mapping the `tqr-enterprise` 105-Role Matrix into Parliamentary Benches

The `tqr-enterprise` matrix (`104` AI roles across `corp-*` and `editorial_corpus-*` + `human:maintainer`) is partitioned into five constitutional bodies with strict separation of powers:

| Parliamentary Body | Constitutional Role | Whip / Lead Seats | Mapped `tqr-enterprise` Roles (105-Role Matrix) |
| :--- | :--- | :--- | :--- |
| **1. Government / Proposition Coalition** (*Techno-Rational & Invention Caucus*) | Proposes Bills; champions ideation_core IFR ($I \to \infty$), Invention Bypass over Gray Compromise, Test-Time Compute (LATS/MCTS/EFE), and high-autonomy execution ($\text{Det} \ge 85\%$, $K_{\text{manual}}=0$). | `faction-gov` (`corp-cto-architect`, `corp-cco-creative-director`, `corp-ai-ml-llm-engineer`) | `corp-cto-architect`, `corp-cco-creative-director`, `corp-ai-ml-llm-engineer`, `corp-chief-inventor`, `corp-vp-engineering`, `corp-staff-principal-ic`, `corp-ideation-manager`, `corp-ideation-designer`, `corp-devex-platform-lead`, `corp-tech-lead-engineer`, `corp-python-developer`, `corp-rust-developer`, `corp-backend-engineer`, `corp-frontend-engineer`, `corp-database-engineer`, `corp-server-engineer`, `corp-sysadmin-devops`, `corp-cdo-data-analytics`, `corp-data-analyst`, `corp-crs-research`, `corp-cmo-growth`, `editorial_corpus-head-stem-dept`, `editorial_corpus-scientific-researcher`, `editorial_corpus-mod-exact-tech-defense`, `editorial_corpus-mod-natural-life-med` (25 seats). |
| **2. Official Opposition Coalition** (*Prudential Risk, Ergodicity & Security Caucus*) | Audits bills for ruin, gray compromises, and uncalibrated confidence; champions Ole Peters Ergodicity, Taleb *Via Negativa*, Conformal Abstention ($H(x)/\gamma$), $\text{CVaR}_{95}$ limits, EU AI Act Art. 12/14/15, and Schopenhauer/Povarnin fallacy shields. | `faction-opp` (`corp-ciso-security`, `corp-cfo-treasury`, `corp-ai-governance-officer`) | `corp-ciso-security`, `corp-cfo-treasury`, `corp-ai-governance-officer` (`READ_ONLY`), `corp-clo-legal`, `corp-security-engineer`, `editorial_corpus-logician` (`READ_ONLY`), `editorial_corpus-factchecker` (`READ_ONLY`), `editorial_corpus-scientific-reviewer` (`READ_ONLY`), `editorial_corpus-mod-legal-science`, `editorial_corpus-mod-philosophy-logic-religion`, `editorial_corpus-mod-political-science` (11 seats). |
| **3. Crossbench / Pivot Coalition** (*Real-Economy Value, Operations & Wellbeing Caucus*) | Holds the swing vote; champions customer JTBD ($\text{Pain} \ge 5\times$), token FinOps ($\le 5\%$), Goldratt TOC throughput, Kanban WIP caps, human cognitive-load sustainability, and Voss BATNA/ZOPA pragmatism. | `faction-cross` (`corp-cpo-product`, `corp-vp-commercial`, `corp-director-pmo`, `corp-trade-union-rep`) | `corp-cpo-product`, `corp-vp-commercial`, `corp-director-pmo`, `corp-trade-union-rep` (`READ_ONLY`), `corp-coo-operations`, `corp-chro-talent`, `corp-product-manager`, `corp-project-manager`, `corp-enterprise-analyst`, `corp-org-psychologist` (`READ_ONLY`), `corp-agile-facilitator` (`READ_ONLY`), `corp-operations-coordinator`, `corp-vp-knowledge-editorial_corpus`, `editorial_corpus-director`, `editorial_corpus-editor-in-chief`, `editorial_corpus-head-scientific-dept`, `editorial_corpus-head-editorial-dept`, `editorial_corpus-academic-secretary`, `editorial_corpus-scientific-editor`, `editorial_corpus-literary-editor`, `editorial_corpus-proofreader`, `editorial_corpus-etymologist`, `editorial_corpus-bibliographer`, `editorial_corpus-release-editor`, `editorial_corpus-wiki-typesetter`, `editorial_corpus-document-typesetter`, `editorial_corpus-media-illustrator`, `editorial_corpus-archivist-corpus-curator`, `editorial_corpus-editorial-coordinator`, `editorial_corpus-editorial-secretary`, `editorial_corpus-mod-historical-science`, `editorial_corpus-mod-social-behavioral-econ`, `editorial_corpus-mod-philology-arts-arch`, `editorial_corpus-encyclopedist` (34 seats; 28 active + 6 editorial/support). |
| **4. Upper House / Lords of Safety & QA Veto** (*Bicameral Constitutional Chamber*) | `READ_ONLY` non-partisan chamber. Holds absolute **`NO_GO` Bicameral Safety Veto** over any bill violating Zero-Ruin, Conformal Abstention, Gate-0 security/PII, or verification invariants. | `corp-vp-qa-reliability` (`READ_ONLY`) | `corp-vp-qa-reliability` (`READ_ONLY`), `corp-tech-qa-engineer` (`READ_ONLY`), `editorial_corpus-quality-manager` (`READ_ONLY`), `editorial_corpus-editorial-board` (`READ_ONLY`), `editorial_corpus-verifier` (`READ_ONLY`) (5 seats; plus 27 editorial_corpus branch/specialist sub-seats mapped to Crossbench/Upper-House review pools totaling 104 AI roles). |
| **5. Speaker & Royal/Founder Assent** | Presides over debate, enforces Standing Orders, runs Dung AF + Shapley/Banzhaf + Condorcet math, arbitrates `TWO_WAY_DOOR` stalemates, and escalates `ONE_WAY_DOOR` acts to `human:maintainer`. | `speaker-arbiter` | `speaker-arbiter` (advised by `corp-ceo-chief-of-staff`, `corp-executive-secretary`, `dialectical-arbiter`) + **`human:maintainer`** (Royal/Founder Assent for `ONE_WAY_DOOR` acts). |

> **Note on Coalition Seat Weights for Chamber Divisions:** In formal 3-bench floor divisions (e.g., `tqr-decide parliament`), coalition weights may be configured either by **institutional caucus weight** (e.g., Government = 40, Opposition = 35, Crossbench = 25, quota $q = 51$) or **active delegate count** so that no single bench can pass a contested bill without Crossbench or bipartisan support.

---

## 3. Strictly Bounded 4-Stage Westminster Procedure

The chamber FSM transitions strictly through four states:

$$\texttt{BLIND\_FIRST\_READING} \longrightarrow \texttt{FLOOR\_DEBATE\_POI} \longrightarrow \texttt{COMMITTEE\_AMENDMENTS} \longrightarrow \texttt{DIVISION\_AND\_ASSENT}$$

### Stage 1: Sunstein Blind First Reading (`BLIND_FIRST_READING`)
- **Rule (Anti-Herding):** Government (`@faction-gov`), Opposition (`@faction-opp`), and Crossbench (`@faction-cross`) MUST independently inspect primary evidence and convene their `tqr-enterprise` caucuses **without reading or anchoring on rival benches' First Reading drafts**.
- **Deliverable:** Each bench writes its charter/motion to its owned file under `parliament/factions/` and posts a concise `[First Reading - ...]` summary ($\le 1200$ chars) tagging ONLY `@speaker-arbiter`.

### Stage 2: Second Reading — Floor Debate & Points of Information (`FLOOR_DEBATE_POI`)
- **Speaker's Synthesis:** Once all three `[First Reading]` posts arrive, `@speaker-arbiter` posts **ONE** `[Second Reading - Floor Debate & Cross-Examination]` message tagging all three benches.
- **Points of Information (POI):** The Speaker poses **2 sharp, falsifiable POIs** to each bench, targeting contradictions, unstated assumptions, missing mathematical bounds, or operational trade-offs.
- **Right of Reply & Cross-Examination:** Each bench convenes its whip reply, answers the Speaker's POIs directly, tables concrete **Safety / FinOps / Invention Amendments**, and declares its **Whip Vote** (`AYE`, `NO`, or `AYE_WITH_AMENDMENTS`), tagging ONLY `@speaker-arbiter`.

### Stage 3: Committee Amendments & Dung AF Admissibility Filter (`COMMITTEE_AMENDMENTS`)
- Every tabled motion, rebuttal, and amendment is represented as a node $a \in A$ in a **Dung Abstract Argumentation Framework** $AF = (A, R)$, where $(a, b) \in R$ denotes that argument $a$ attacks argument $b$.
- **Eristic & Fallacy Shield:** Attacks relying on circular reasoning, *ad hominem*, strawman, or ungrounded assertions (per Schopenhauer's 38 Stratagems & Povarnin's *Art of Controversy*) are flagged and pruned before extension computation.
- **Grounded Extension ($GE(AF)$):** Computed via deterministic fixed-point iteration of the characteristic function $F_{AF}(S) = \{a \in A \mid a \text{ is defended by } S\}$:
  $$S_0 = \emptyset, \quad S_{k+1} = F_{AF}(S_k)$$
  Only claims and amendments surviving in $GE(AF)$ (and verified against Preferred/Admissible extensions if ties occur) advance to the Division of the House.

### Stage 4: Division of the House & Bicameral Assent (`DIVISION_AND_ASSENT`)
1. **Coalition Power Indices:** For a weighted voting game $[q; w_1, w_2, \dots, w_n]$:
   - **Shapley-Shubik Power Index ($\phi_i$):** Fraction of all $n!$ permutations in which faction $i$ is the pivotal voter turning a losing coalition into a winning one:
     $$\phi_i = \sum_{S \subseteq N \setminus \{i\},\, w(S) < q \le w(S \cup \{i\})} \frac{|S|!\,(n - |S| - 1)!}{n!}$$
   - **Normalized Banzhaf Power Index ($\beta_i$):** Fraction of all winning coalitions $S$ containing $i$ where $i$'s removal makes $S \setminus \{i\}$ losing (a "swing"), normalized across all players.
2. **Social-Choice Division Solver:**
   - **Condorcet Pairwise Matrix:** Evaluates all tabled options/amendments head-to-head; selects the **Condorcet Winner** if one exists.
   - **Borda / Quadratic Tie-Breaker:** If a Condorcet cycle (paradox) occurs, breaks ties using Borda count or Quadratic Voting ($\text{cost}(v) = v^2$ credits) to capture preference intensity without tyranny of the majority.
3. **Bicameral Upper-House Safety Veto (`NO_GO` Gate):**
   - `corp-vp-qa-reliability` / `corp-ciso-security` / `corp-ai-governance-officer` (`READ_ONLY` safety seats) verify that the surviving Act satisfies:
     - Zero-Ruin ($\text{CVaR}_{95}$ within floor, no unhedged ruin),
     - Conformal Abstention gate ($H(x)/\gamma$),
     - EU AI Act Art. 12/14/15 provenance & SHA-256 auditability,
     - Zero Gate-0 / PII / secret leakage.
   - Any violation triggers an immediate **`NO_GO` Bicameral Veto**, returning the Act to Committee.
4. **Door-Type Classification & Assent:**
   - **`TWO_WAY_DOOR`:** Reversible architectural/process acts are ratified immediately upon Upper-House Assent (`[Division Passed - Ratified Parliamentary Act]`) with 4-role `tqr-enterprise` traceability.
   - **`ONE_WAY_DOOR`:** Irreversible, high-stakes, or external-capital/production acts enter `WAITING_HUMAN` for **Royal/Founder Assent** by `human:maintainer`.

---

## 4. Hansard & Reproducibility Standards

- Every Parliamentary Session MUST produce an immutable **Hansard Record** (`hansard_session_XX_<topic>.md`) containing:
  1. Session metadata, Door Type, and Participating Benches.
  2. Verbatim First Reading motions, Second Reading POIs, and Whip Replies.
  3. Formal Dung AF graph ($A, R$) and computed Grounded Extension $GE(AF)$.
  4. Shapley-Shubik ($\phi_i$), Banzhaf ($\beta_i$), and Condorcet/Borda Division tallies.
  5. Ratified Amendments binding downstream builders (`@engine-builder`, `@domain-architect`, `@qa-verifier`).
  6. Upper-House Safety Assent & SHA-256 / EU AI Act Art. 12–15 attestation note.
