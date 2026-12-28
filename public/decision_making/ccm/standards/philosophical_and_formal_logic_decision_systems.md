---
type: Standard
title: "Philosophical & Formal Logic Decision Systems (Methodologies, Types, Examples & Inventions)"
description: "12th L3 standard for domain:decision_making strictly structured around decision methodologies, decision types/categories, worked examples, and greatest philosophical/logical inventions mapped to tqr-decide logic and --preset moral_parliament."
tags: [tqr, decision_making, philosophy, formal_logic, belnap, agm, deontic, ltl, moral_parliament, popper]
status: stable
generated: { by: "agent:architect-v2", at: "2026-12-11T12:49:00Z" }
verified:
  - { by: "agent:architect-v2", at: "2026-12-11T12:49:00Z" }
stale_after: "2027-06-11"
ccm_layer: standard
tqr_version: "2026.12.11"
---

# Philosophical & Formal Logic Decision Systems

> **Corpus Basis:** Mined from `323` works in [`registries/philosophy_and_formal_logic_decision_registry.md`](../../registries/philosophy_and_formal_logic_decision_registry.md) (`150` markdown + `173` cataloged) and `39` logic works/monographs in `Lohika/CATALOG_DUAL_LEDGER.md`.

## 1. Core Decision-Making Methodologies & Formal Calculi
- **Aristotelian *Phronesis* & Practical Syllogism:** Major premise (universal rule) + Minor premise (situational perception) $\to$ Action; balanced by the Golden Mean between excess and deficiency.
- **Aquinas 12-Step Choice & Doctrine of Double Effect:** *Consilium* (deliberation) $\to$ *Electio* (choice) $\to$ *Imperium* (execution); 4-condition Double Effect permits foreseen side-effects only when the act itself is permissible, the side-effect is not the means, and proportionality holds.
- **Ockham's Razor (MDL Prior):** Prefer the hypothesis or architecture with minimal ontological/component complexity (`Part Count -> 1`, `Via Negativa`).
- **Cartesian Decomposition & Leibnizian *Calculemus*:** Decompose intractable choices into atomic sub-problems; formalize disputes into symbolic calculi (`Sufficient Reason` + `LLM -> Z3 / Lean4`).
- **Hume's Guillotine (`Is != Ought`) & Condorcet Jury Theorem:** Never derive normative mandates from descriptive facts alone; majority aggregation requires independent jurors (`p > 0.5`) — correlated LLM failure breaks Condorcet.
- **Moral Parliament (`solve_moral_parliament`, MacAskill/Bostrom):** Arbitrate normative uncertainty across Kantian Universalizability, Utilitarian EV, Rawlsian Maximin (*Veil of Ignorance*), Aristotelian Virtue, Aquinas Double Effect, and Habermasian Discourse Ethics via credence-weighted MEC/Borda.
- **Popperian Falsificationism (`rank_popper_falsification_probes`) & Sartrean Anti-Bad-Faith:** Rank diagnostic probes by falsification power; reject *Mauvaise Foi* (excuse-outsourcing) in favor of explicit owner accountability.
- **Eastern & Ukrainian Decision Traditions:** *Laozi Wu-Wei* (minimal-intervention *Via Negativa*), *Confucius Zhengming* (rectification of names/schemas), *Catuṣkoṭi* 4-cornered Tetralemma (`A`, `not-A`, `both`, `neither`), and Kyiv-Mohyla / Ukrainian logic (Prokopovych scholastic disputation, Skovoroda congeniality, Potebnia word-thought semantics, Chyzhevsky synthesis).
- **Modern Decision Logics:**
  - **Belnap 4-Valued Paraconsistent Logic (`aggregate_belnap_evidence`):** `{TRUE, FALSE, BOTH_CONTRADICTION, NEITHER_UNKNOWN}` quarantines conflicting multi-agent claims without classical explosion (*ex falso quodlibet*).
  - **`AGM` Belief Revision (`agm_revise_beliefs`):** $K * \varphi = (K \div \neg\varphi) + \varphi$ via epistemic entrenchment ordering.
  - **Deontic + Bounded `LTL` (`check_deontic_ltl_norms`):** `OBLIGATORY`, `PERMITTED`, `FORBIDDEN`, `CONTRARY_TO_DUTY` (`CTD`) combined with `G_no_ruin` and `F_converged` temporal invariants; Dynamic Epistemic Logic (`DEL`) for public announcements; Girard Linear Logic for exact FinOps resource accounting.

## 2. Varieties & Categories of Decisions
| Category | Primary Logic / Tradition | Core Decision Problem |
| :--- | :--- | :--- |
| **1. Deductive / Normative** | Kantian Imperative, Deontic `O/P/F + CTD`, `LTL` | Enforcing hard invariants and contrary-to-duty fallbacks (`G_no_ruin`). |
| **2. Paraconsistent / Contradictory** | Belnap 4-Valued Logic | Quarantining `BOTH_CONTRADICTION` and `NEITHER_UNKNOWN` evidence without crashing. |
| **3. Belief-Updating** | `AGM` Revision, Popper Falsification, `DEL` | Minimally contracting/revising belief bases under new falsifying evidence. |
| **4. Tail-Asymmetric** | Pascal's Wager, Rawls Maximin (*Veil of Ignorance*) | Decisions dominated by absorbing-barrier ruin vs. bounded cost (`A01`). |
| **5. Non-Binary / Normative-Uncertain** | *Catuṣkoṭi* Tetralemma, Moral Parliament | Escaping false `A vs not-A` dichotomies (`A03`) and resolving cross-theory splits. |

## 3. Concrete Worked Decision Examples
1. **Paraconsistent Multi-Agent Audit (`tqr-decide logic --mode belnap --json`):** Two subagents emit conflicting latency/security verdicts $\to$ Belnap assigns `BOTH_CONTRADICTION`, quarantines the disputed claim, and prevents premature merge without collapsing unrelated graph nodes.
2. **`AGM` Belief Revision (`--mode agm --json`):** A high-entrenchment invariant collides with a new failing integration test $\to$ `agm_revise_beliefs` contracts the minimal lower-entrenchment assumption ($\div \neg\varphi$) before expanding ($+\varphi$).
3. **Deontic `CTD` + `LTL` Safety (`--mode deontic-ltl --json`):** An agent violates a primary `OBLIGATORY` step $\to$ `check_deontic_ltl_norms` triggers the `CONTRARY_TO_DUTY` recovery obligation while verifying bounded `G_no_ruin` and `F_converged`.
4. **Normative Conflict (`--mode moral-parliament --json`):** Shipping a fast hotfix vs. full audit $\to$ credence-weighted MEC/Borda vote across Kantian safety floor, Utilitarian throughput, Rawlsian worst-case, Aristotle, and Aquinas Double Effect.
5. **Experimental Triage (`--mode popper --json`):** Selecting among 3 diagnostic tests by $\frac{\text{FalsificationPower} \times \text{InfoGain}}{\text{Cost} \times \text{OckhamComplexity}}$.

## 4. Greatest Philosophical & Logical Inventions for Decision-Making
1. **Aristotelian Practical Syllogism** — bridging universal rules and particular perception.
2. **Nagarjuna *Catuṣkoṭi* Tetralemma** — 4-cornered escape from false binary traps.
3. **Ockham's Razor (MDL Prior)** — complexity-penalized hypothesis selection.
4. **Pascal's Wager** — expected-value dominance under asymmetric tail stakes.
5. **Leibniz *Calculemus*** — reducing disputes to symbolic verification (`Z3/Lean4`).
6. **Hume's Guillotine (`Is != Ought`)** — separating empirical priors from normative utility.
7. **Condorcet Jury Theorem** — independent error-canceling aggregation.
8. **Kant's Categorical Imperative** — universalizability as an anti-ruin constraint.
9. **Belnap 4-Valued Paraconsistent Logic** — non-explosive reasoning under contradiction.
10. **`AGM` Belief Revision** — minimal-loss rational belief updating.
11. **Dyadic Deontic Logic (`CTD`) & `LTL`** — formalizing fallback duties and safety-over-time.
12. **Girard Linear Logic** — non-duplicable resource and FinOps budget accounting.

## 5. CLI & Parliamentary Mapping
- **Quantitative Solvers:** `tqr-decide logic --mode {belnap,agm,deontic-ltl,moral-parliament,popper,demo} --json` (`src/tqr/decision/philosophy_logic.py`).
- **Multi-Faction Debate:** `tqr-decide parliament --topic "<decision>" --preset moral_parliament --emit-bridges --json`.
