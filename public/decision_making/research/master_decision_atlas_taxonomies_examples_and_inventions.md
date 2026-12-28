---
type: Reference
title: "Master Unified Decision-Making Atlas: Taxonomies, Methodologies, Worked Examples & Top 30 Inventions"
description: "Unified synthesis across AI Dec-2026, ideation, enterprise (89 books), Communication (305 books), Ancient Rome (114 works), Philosophy (323 works), and Logic (39 monographs): 10-axis taxonomy, methodologies matrix, Top 30 Greatest Inventions, and 12 worked end-to-end examples with tqr-decide commands."
tags: [decision-making, master-atlas, taxonomy, methodologies, inventions, worked-examples, tqr-decide]
status: stable
generated: { by: "agent:research-v2", at: "2026-12-11T13:00:00Z" }
verified: [{ by: "agent:research-v2", at: "2026-12-11T13:00:00Z" }]
stale_after: "2027-06-11"
ccm_layer: domain-research
tqr_version: "2026.12.11"
---

# Master Unified Decision-Making Atlas

> **Corpus Coverage:** Synthesizes **892+ cataloged works** and TQR production standards across **7 pillars**: (1) AI Dec-2026 SOTA & 22 open-access ML/decision works, (2) ideation ideation_core v46–v49 & OKF, (3) enterprise 89 books & `F500-01..46`, (4) Communication & Negotiation 305 works, (5) Ancient Rome 114 works, (6) Philosophy 323 works, and (7) Logic 39 monographs (21 classic + 18 modern).

---

## 1. The 10-Axis Taxonomy of Decision Types, Varieties & Categories

| # | Axis | Varieties / Categories | Routing & Governance Implication |
| :-: | :--- | :--- | :--- |
| **1** | **Reversibility (Door Type)** | `TWO_WAY_DOOR` (reversible, bounded blast radius) · `ONE_WAY_DOOR` (irreversible Rubicon, high switching cost) | `TWO_WAY_DOOR` → fast autonomous execution; `ONE_WAY_DOOR` → Pre-Mortem + 4-role `tqr-enterprise` + `WAITING_HUMAN`. |
| **2** | **Cynefin Epistemic Regime** | `Clear` (SOP) · `Complicated` (Expert/MCDA) · `Complex` (Probe–Sense–Respond) · `Chaotic` (Crisis containment) | Never use waterfall forecasting in `Complex`; run safe-to-fail probes (`MVE`/`EFE`). |
| **3** | **Uncertainty Level (L1–L4)** | `L1` (Single forecast) · `L2` (Discrete scenarios) · `L3` (Bounded range) · `L4` (Knightian ambiguity) | `L1–L2` → `EMV`/`EVPI`; `L3` → Minimax Regret / Conformal; `L4` → Barbell + Optionality + Abstention. |
| **4** | **Ergodicity & Tail Risk** | **Ergodic** (ensemble $\approx$ time average) · **Non-Ergodic** (multiplicative, absorbing barrier / ruin) | Non-ergodic bets forbid naive EV; enforce Fractional Kelly, CVaR, and Axiom `A01` Zero-Ruin. |
| **5** | **Causal & Strategic Coupling** | **Parametric** (nature fixed) · **Causal** ($\mathrm{do}(X)$ intervention) · **Game-Theoretic** (Nash/Stackelberg/FDT) | Correlated LLM agents require `FDT` over naive `CDT`; counterfactuals require `causal-do`. |
| **6** | **Logical & Epistemic Modality** | **Classical (`T/F`)** · **Paraconsistent (`Belnap 4-Valued`)** · **Belief-Updating (`AGM/DEL`)** · **Temporal (`LTL/CTL`)** · **Deontic (`CTD`)** · **Linear (FinOps)** | Conflicting agent telemetry → Belnap `BOTH`; ordered safety policies → `LTL`; SLA fallbacks → `CTD`. |
| **7** | **Normative & Social Topology** | **Individual** · **Dyad (BATNA/ZOPA)** · **Committee (RAPID/DACI)** · **Parliamentary (Factions + Veto)** · **Moral Parliament** | High-conflict/multi-stakeholder → Parliamentary blind pre-commit + `Dividere Sententiam`. |
| **8** | **Dilemma & Synthesis Mode** | **Trade-off Optimization (`MCDA`)** vs. **Invention Bypass (`Catuṣkoṭi` / `Contradiction Matrix` / `Agudeza`)** | Reject Gray Compromise (`Q.10`/`Q.11`); if options score `< 8.0/10`, synthesize orthogonal 3rd path. |
| **9** | **Horizon & Cadence** | **Runtime/OODA** (ms–hrs) · **48h MVE / 12-Wk** · **Quarterly OKR** · **Multi-Year Strategic** · **5-Yr *Lustrum*** | Match feedback latency to cadence; run periodic *Censura* roster/debt purges. |
| **10** | **Verification & Compliance** | **Heuristic (`B0`)** · **Solver-Verified (`Z3`/`Lean 4`)** · **Conformal ($\mathbb{E}[\mathcal{L}] \le \alpha$)** · **EU AI Act Art. 12/14/15** | High-stakes AI decisions require machine-checkable receipts + Art. 14 human oversight. |

---

## 2. Methodologies Comparison Matrix

| Methodology / Paradigm | Core Mechanism | Formal Guarantee | Primary Failure Mode | Best Cynefin / Door Fit |
| :--- | :--- | :--- | :--- | :--- |
| **SOP / Policy-as-Code (`DMN/OPA`)** | Deterministic rule matching | Zero variance on known inputs | Brittle under novel edge cases | `Clear` / `TWO_WAY_DOOR` |
| **MCDA (`BWM + TOPSIS/VIKOR/Choquet`)** | Weighted multi-criteria ranking + interaction | Explicit trade-off auditability | Goodharting / correlated criteria | `Complicated` / Both |
| **Causal `do(X)` (`Pearl` / `causal-do`)** | Backdoor/frontdoor SCM intervention | Eliminates confounding bias | Unobserved confounders | `Complicated` / `ONE_WAY_DOOR` |
| **Ergodic / Kelly / CVaR** | Maximize $\mathbb{E}[\Delta \ln x]$; cap tail loss | Zero-ruin survival guarantee | Parameter estimation error | Non-ergodic / `ONE_WAY_DOOR` |
| **Conformal Risk Control (`CRC`)** | Finite-sample quantile calibration | $\mathbb{E}[\mathcal{L}] \le \alpha$ distribution-free | Exchangeability violation | `L2–L3` / Any |
| **LATS / MCTS / Active Inference (`EFE`)** | Tree search + PRM + epistemic/pragmatic value | Balances explore vs. exploit | Compute overthinking / cost | `Complex` / `TWO_WAY_DOOR` |
| **ideation_core Invention Bypass (`Contradiction Matrix + IFR`)** | Separation in time/space/condition; $I \to \infty$ | Escapes false binary compromise | Over-engineering (`FF-1` check) | Wicked Dilemmas / Both |
| **Dialectical Tribunal (`rostra` / `ABA`)** | Dung AF + `In Utramque Partem` + fallacy shield | Byzantine/eristic resilience | Correlated LLM groupthink | `Complex` / `ONE_WAY_DOOR` |
| **Parliamentary & Moral Parliament** | Faction debate + Veto + Credence-weighted MEC | Normative & coalition legitimacy | Deadlock without *Dividere* | Multi-stakeholder / `ONE_WAY` |
| **Neuro-Symbolic (`LLM -> Z3/Lean 4`)** | NL → formal spec → solver/kernel proof | Soundness (zero deductive hallucination) | Autoformalization translation gap | Invariant-critical / Both |

---

## 3. Top 30 Greatest Inventions in Decision-Making

### I. Classical, Philosophical & Institutional Inventions (Antiquity – 19th Century)
1. **Aristotelian Practical Syllogism & *Phronesis*** — Bridging universal rules and situated perception into action.
2. **Nāgārjuna's *Catuṣkoṭi* (Tetralemma)** — 4-cornered logic (`A`, `not-A`, `both`, `neither`) escaping false dichotomies.
3. **SPQR *Collegialitas* & Tribunician *Intercessio*** — Mutual co-magistrate veto + `READ_ONLY` safety brake.
4. **Senatorial *Dividere Sententiam*** — Mandatory splitting of bundled gray-compromise motions before voting.
5. **Fabian *Cunctatio* vs. Caesarean *Celeritas*** — Asymmetric attrition survival vs. decisive high-edge OODA tempo.
6. **Ciceronian *In Utramque Partem* & *Honestum > Utile*** — Mandatory two-sided adversarial briefing + integrity dominance.
7. **Stoic Dichotomy of Control & *Praemeditatio Malorum*** — Controllable-action filtering + pre-mortem rehearsal.
8. **Aquinas's Doctrine of Double Effect** — Distinguishing intended means from foreseen proportional side-effects.
9. **Ockham's Razor (MDL Prior)** — Complexity-penalized hypothesis/architecture selection.
10. **Pascal's Wager** — Tail-asymmetric dominance under absorbing-barrier ruin.
11. **Leibniz's *Calculemus* & Calculus Ratiocinator** — Symbolic calculation replacing verbal dispute.
12. **Hume's Guillotine (`Is != Ought`)** — Separating empirical telemetry from normative utility bridges.
13. **Condorcet's Jury Theorem** — Mathematical conditions for collective wisdom (requiring voter independence).

### II. Modern Mathematical, Strategic & Cognitive Inventions (20th Century – 2023)
14. **Bayes' Theorem & `EVPI` / `EVSI`** — Quantifying the exact dollar/token value of acquiring information before acting.
15. **Bellman Optimality & MDP / Bandits (`UCB1`/`EXP3`)** — Sequential value decomposition and logarithmic regret bounds.
16. **Nash Equilibrium & `VCG` / Shapley Attribution** — Incentive-compatible strategic equilibrium and fair credit assignment.
17. **Pearl's `do`-Calculus & Causal Hierarchy** — Distinguishing observation, intervention, and counterfactuals.
18. **Belnap's 4-Valued Paraconsistent Logic (`FDE`)** — Isolating contradictions (`BOTH`) and gaps (`NEITHER`) without explosion.
19. **`AGM` Belief Revision & `DEL`** — Minimal-loss belief base updating and higher-order multi-agent knowledge.
20. **Girard's Linear Logic** — Resource-bounded reasoning where budgets/tokens cannot be freely cloned or discarded.
21. **Structured Contradiction Resolution & Ideal Final Result (`IFR`)** — Systematic contradiction resolution ($I \to \infty$) without compromise.
22. **Two-Way vs. One-Way Door & Real Options** — Reversibility-gated autonomy and staged capital commitment.
23. **Voss Tactical Empathy, `BATNA` & `ZOPA`** — No-oriented autonomy preservation, walk-away floors, and Black Swan discovery.

### III. Dec-2026 Frontier & Agentic Inventions (2024 – 2026)
24. **Ole Peters's Ergodicity Economics & Fractional Kelly** — Time-average growth ($\mathbb{E}[\Delta \ln x]$) preventing sequential ruin.
25. **Conformal Risk Control (`CRC`)** — Distribution-free, finite-sample safety guarantees ($\mathbb{E}[\mathcal{L}] \le \alpha$) over black-box models.
26. **Functional Decision Theory (`FDT`)** — Counterfactual policy-function optimization resolving correlated-agent dilemmas.
27. **Active Inference `EFE` Unification** — Principled unification of epistemic exploration and pragmatic risk minimization.
28. **Dung `AF` / Constrained `ABA` + Byzantine Debate Shields** — Formal argumentation immunity against persuasive LLM hallucinations.
29. **`LTL` Runtime Shields (`Agent-C` / `LogicGuard`)** — Temporal finite-state guards enforcing action-ordering safety invariants.
30. **`LLM -> Z3 / Lean 4` Autoformalization** — Binding neural reasoning to sound SMT/theorem-prover kernels.

---

## 4. Twelve Concrete Worked End-to-End Examples (`tqr-decide`)

| # | Domain / Scenario | Methodology & Logic Applied | Concrete `tqr-decide` Command | Expected Output / Decision Gate |
| :-: | :--- | :--- | :--- | :--- |
| **1** | **Production DB Schema Migration** | Cynefin `Complicated`, `ONE_WAY_DOOR`, Pre-Mortem | `tqr-decide triage --id db-mig-01 --title "Migrate auth schema" --door ONE_WAY_DOOR --cynefin COMPLICATED --probs 0.85,0.15 --alpha 0.1 --json` | Routes to `Budget B3` + `WAITING_HUMAN` + rollback/snapshot gate. |
| **2** | **Multi-Criterion Vendor / LLM Selection** | Rezaei `BWM` consistency + sensitivity | `tqr-decide bwm --json` | Outputs optimal criterion weights, consistency ratio ($\text{CR} < 0.1$), and stable ranking. |
| **3** | **Architecture Trade-off (`Latency vs Cost`)** | `MCDA` (`TOPSIS` + `VIKOR` + `Choquet`) | `tqr-decide mcda --json` | Computes compromise ranking; triggers `Invention Bypass` if no option clears `8.0/10`. |
| **4** | **Knightian `L4` Market Entry Choice** | Savage `Minimax Regret` + Hurwicz $\alpha$ | `tqr-decide regret --json` | Selects the option minimizing maximum worst-case regret across uncalibrated futures. |
| **5** | **Conflicting Security Audit Claims** | Dung `AF` + `ASPIC+` + Belnap `BOTH` quarantine | `tqr-decide argue --json` | Computes grounded extension, quarantines defeated/contradictory claims, blocks premature merge. |
| **6** | **Cache Rollout Uplift Attribution** | Pearl `do(X)` backdoor adjustment + Shapley | `tqr-decide causal --json` | Separates true causal lift $P(Y \mid \mathrm{do}(X))$ from traffic-spike confounding. |
| **7** | **Full ideation_core 5-Stage Invention Crucible** | `JTBD` + `Via Negativa` + `Contradiction Matrix` + `IFR` + `11 Fire Filters` | `tqr-decide crucible --json` | Rejects gray compromise; outputs high-ideality synthesis passing `FF-1..FF-11`. |
| **8** | **Uncertain Classifier Auto-Abstention** | Split Conformal Prediction ($1 - \alpha \ge 0.90$) | `tqr-decide conformal --probs 0.9,0.1 --alpha 0.1 --threshold 2.0 --json` | Abstains (`WAITING_HUMAN`) whenever prediction set size $> 1$ or nonconformity exceeds $\hat{q}$. |
| **9** | **Leveraged Treasury / Compute Sizing** | Ole Peters Ergodicity + Fractional Kelly | `tqr-decide ergodic --outcomes 0.5,-0.4 --json` | Flags negative time-average growth under over-leverage; caps stake at half-Kelly. |
| **10** | **Multi-Faction Platform Governance Act** | Westminster 4-Stage + `Dividere Sententiam` + Veto | `tqr-decide parliament --topic "API Breaking Change Policy" --preset engineering --door ONE_WAY_DOOR --veto --emit-bridges --json` | Runs Gov/Opp/Crossbench debate, Upper-House veto check, and emits bridge artifacts. |
| **11** | **Research Diligence Budget Cap (`EVPI`)** | `EMV` / `EVPI` + Reinertsen `WSJF` | `tqr-decide enterprise --mode evpi --json` | Caps diligence spend strictly below `EVPI` (zero sunk-cost over-research). |
| **12** | **Executive Participation & Staging** | `Vroom-Yetton` (`AI–GII`) + Real Options + `KT` | `tqr-decide enterprise --mode real-option --json` | Prices staged `48h MVE` tranche over all-in commitment; pairs with `tqr-decide bridge --status --json` for 23-repo dispatch. |
