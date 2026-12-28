---
type: Reference
title: "Modern Logic Monographs & Decision Calculi Digest (18 Open-Access Works)"
description: "Distillation of all 18 modern open-access logic textbooks and monographs (2,549 pages) in Lohika/modern_monographs_2026/ into formal decision calculi, runtime shields, argumentation solvers, and neuro-symbolic verification pipelines."
tags: [decision-making, formal-logic, open-logic-project, belnap, agm, del, deontic, ltl, lean4, z3, aspic, aba]
status: stable
generated: { by: "agent:research-v2", at: "2026-12-11T12:55:00Z" }
verified: [{ by: "agent:research-v2", at: "2026-12-11T12:55:00Z" }]
stale_after: "2027-06-11"
ccm_layer: domain-library
tqr_version: "2026.12.11"
---

# Modern Logic Monographs & Decision Calculi Digest (18 / 18 Works)

> **Corpus Anchor:** `${USER_HOME}/ideation/literatura/Lohika/modern_monographs_2026/` (`18` PDFs + `18` Markdowns, `2,549` pages), indexed in [`CATALOG_DUAL_LEDGER.md`](${USER_HOME}/ideation/literatura/%D0%9B%D0%BE%D0%B3%D1%96%D0%BA%D0%B0/CATALOG_DUAL_LEDGER.md) alongside `21` untouched classical/Ukrainian/juridical logic works (`39/39` total).

---

## 1. Open Logic Project Foundational Calculi (4 Textbooks, 2,207 pp.)

| Slug | Authors / Source | Pages | Core Decision Calculus & Formal Guarantees |
| :--- | :--- | :---: | :--- |
| `forall_x_calgary_magnus_zach` | Magnus, Button, Trueman, Zach (`forallx.openlogicproject.org`) | 437 | **TFL & FOL Natural Deduction:** Fitch-style proof rules, truth-table/model counterexample construction, and formalization of natural-language constraints without ambiguity. |
| `boxes_and_diamonds_modal_logic_zach` | Zach et al. (`bd.openlogicproject.org`) | 315 | **Kripke Modal Semantics ($\square, \lozenge$):** Frame conditions (`K`, `T`, `S4`, `S5`) for necessity/possibility, epistemic knowledge ($\mathbf{S5}$), and provability logic (`GL`) governing multi-world decision contingencies. |
| `incompleteness_and_computability_zach` | Zach et al. (`ic.openlogicproject.org`) | 329 | **Turing Computability & Gödelian Limits:** Formalizes the Halting Problem, Rice's Theorem, and Gödel's Incompleteness Theorems — establishing hard decidability boundaries for automated verification gates. |
| `open_logic_text_complete_zach` | Zach et al. (`builds.openlogicproject.org`, Rev `2026-11-30`) | 1,126 | **Complete Proof & Model Theory:** Sequent calculus (cut-elimination), intuitionistic logic, second-order logic, and set-theoretic foundations for sound symbolic decision engines. |

---

## 2. Non-Classical, Epistemic, Deontic & Argumentation Calculi (8 Monographs, 204 pp.)

| Slug | Authors / arXiv | Pages | Decision Calculus & Operational Mechanism |
| :--- | :--- | :---: | :--- |
| `belnap_four_valued_logic_cs_jakl_2025` | Tomáš Jakl (`arXiv:2503.20679`) | 21 | **Belnap–Dunn `FDE` & Linear Twist Products:** Synthesizes 4 CS imprints of $\{\mathbf{t}, \mathbf{f}, \mathbf{b}, \mathbf{n}\}$: databases with conflicting/missing tuples, bilattice/paraconsistent reasoning, and **linear-logic twist products** modeling resource-bounded FinOps consumption. |
| `del_agm_belief_base_change_souza_2019` | Marlo Souza, Álvaro Moreira (`arXiv:1912.10515`) | 16 | **DEL + `AGM` Belief Base Revision:** Integrates prioritised syntactic belief bases ($K * \varphi = (K \div \neg\varphi) + \varphi$) with Dynamic Epistemic Logic action models so multi-agent teams update beliefs and higher-order knowledge consistently. |
| `deontic_logic_normative_mas_braga_2017` | Braga, Haeusler, Santos (`arXiv:1709.02018`) | 15 | **Kelsenian Normative MAS:** Replaces Standard Deontic Logic (which fails on Chisholm's Paradox) with a Kelsenian *norm-as-dereferenceable-validity* calculus capable of representing **Contrary-to-Duty (CTD)** obligations in multi-agent systems. |
| `defeasible_deontic_ctd_pragmatic_oddity_2022` | Governatori, Colombo Tosatto, Rotolo (`arXiv:2209.04553`) | 34 | **Bottom-Up Defeasible Deontic Logic:** Solves the **Pragmatic Oddity** problem ($O(\neg p) \land p \land O(q) \not\vdash O(\neg p \land q)$) via non-monotonic reparative chains in polynomial time — ideal for SLA/policy fallback rules. |
| `aba_incremental_asp_solving_lehtonen_2021` | Lehtonen, Wallner, Järvisalo (`arXiv:2108.04192`) | 19 | **Incremental ASP for `ABA`:** Uses incremental Answer Set Programming to compute grounded/preferred/stable extensions in Assumption-Based Argumentation (`ABA`) under dynamic evidence updates. |
| `structured_argumentation_uncertain_aspic_aba_2026` | De Angelis, Fioravanti, Meo, Pettorossi, Proietti, Toni (`arXiv:2602.13135`) | 16 | **Constrained `ABA` Frameworks:** Extends `ABA` with explicit hard constraints over assumptions, bridging structured argumentation (`ASPIC+`/`ABA`) with constraint-satisfaction over uncertain multi-agent claims. |
| `logicguard_ltl_critics_embodied_llm_2025` | Gokhale, Srivastava, Bullo (`arXiv:2507.03293`) | 34 | **`LTL` Temporal Critics (`LogicGuard`):** Synthesizes Linear Temporal Logic ($\square, \lozenge, \mathcal{U}$) critics that score and prune embodied/agentic action plans violating safety-critical trajectory invariants. |
| `ltl_runtime_shield_agent_c_2025` | Kamath, Zhang, Xu, Ugare, Singh, Misailovic (`arXiv:2512.23738`) | 49 | **`Agent-C` LTL Runtime Shield:** Compiles temporal security policies (e.g., *authenticate before PII access*, *authorization before refund*) into deterministic finite-state shields that intercept unsafe tool calls at runtime. |

---

## 3. Neuro-Symbolic Solvers & Lean 4 Autoformalization (6 Monographs, 138 pp.)

| Slug | Authors / arXiv | Pages | Decision Calculus & Verification Pipeline |
| :--- | :--- | :---: | :--- |
| `proofwriter_logical_deduction_tafjord_2020` | Tafjord, Mishra, Clark (`arXiv:2012.13048`) | 14 | **Proof & Abductive Generation:** Demonstrates iterative natural-language deduction, explicit proof-tree generation, and abductive missing-premise discovery over rule bases. |
| `logic_lm_empowering_llms_symbolic_solvers_2023` | Pan, Albalak, Wang, Wang (`arXiv:2305.12295`) | 19 | **Problem Formulator → Symbolic Solver → Self-Refiner:** Decouples LLM semantic parsing from deterministic FOL/LP/CSP/SAT execution, using solver error traces for iterative self-correction. |
| `satlm_satisfiability_aided_lm_reasoning_2023` | Ye, Chen, Dillig, Durrett (`arXiv:2305.09656`) | 33 | **Declarative SAT/SMT Prompting:** Instead of imperative CoT, LLMs emit declarative constraints solved by an external SAT/Z3 solver, eliminating multi-step arithmetic/logic drift. |
| `linc_neurosymbolic_logical_reasoning_2023` | Olausson, Gu, Lipkin, Zhang, Solar-Lezama, Tenenbaum, Levy (`arXiv:2310.15164`) | 24 | **LLM → FOL Prover (`Prover9`):** Translates natural-language premises into First-Order Logic expressions verified by an automated theorem prover with majority voting over parse candidates. |
| `process_driven_autoformalization_lean4_lu_2024` | Lu, Wan, Liu, Huang, Xiong et al. (`arXiv:2406.01940`) | 32 | **Process-Driven Lean 4 Synthesis:** Replaces one-shot translation with compiler-feedback-driven step-by-step formalization in `Lean 4`, achieving verifiable kernel-checked proofs. |
| `autoformalization_llms_survey_weng_2025` | Weng, Du, Li, Lu, Sun, Liu, Zhang (`arXiv:2505.23486`) | 16 | **Autoformalization Survey:** Taxonomizes LLM-to-formal-spec pipelines (Isabelle, Coq, Lean 4, Z3), retrieval-augmented premise selection, and formal verification benchmarks. |

---

## 4. Integration Matrix: Logic Calculi → TQR Decision Stack

| TQR Layer / Tool | Imported Logic Calculus | Concrete Runtime Role |
| :--- | :--- | :--- |
| `tqr-decide argue` / `rostra` | `ABA` (`Lehtonen 2021`), `Constrained ABA` (`De Angelis 2026`), `Belnap FDE` (`Jakl 2025`) | Resolves contested multi-agent claims without classical explosion; computes grounded/preferred extensions. |
| `decision_gate_hook.py` | `LTL Runtime Shield` (`Agent-C 2025`, `LogicGuard 2025`) | Enforces temporal action-ordering invariants (`PreToolUse` / `ONE_WAY_DOOR` gates) before tool execution. |
| `rationale-engine` / `Z3` | `SATLM` (`Ye 2023`), `Logic-LM` (`Pan 2023`), `Lean 4` (`Lu 2024`) | Verifies `decision_spec.yaml` constraints and detects hidden contradictions in 5-layer ADRs. |
| `tqr-decide` FinOps & SLA | `Linear Logic` (`Jakl 2025`), `Defeasible Deontic CTD` (`Governatori 2022`) | Enforces non-duplicable token budgets and deterministic CTD fallback actions on budget/SLA breach. |
