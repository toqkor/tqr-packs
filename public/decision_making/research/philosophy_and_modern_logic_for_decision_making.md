---
type: Reference
title: "Philosophy and Modern Logic for Decision-Making: Methodologies, Varieties, Worked Examples & Inventions"
description: "Decision-centric synthesis of classical/Eastern/Kyiv-Mohyla philosophy (Aristotle, Aquinas, Ockham, Descartes/Leibniz, Pascal, Hume, Condorcet, Moral Parliament, Popper, Wu-Wei, Zhengming, Catuskoti, Prokopovych/Potebnia) and modern decision logics (Belnap 4-Valued, AGM, DEL, Deontic CTD, LTL/CTL, Girard Linear FinOps, LLM->Z3/Lean4)."
tags: [decision-making, philosophy, formal-logic, belnap, agm, del, deontic, ltl, linear-logic, lean4, z3, moral-parliament]
status: stable
generated: { by: "agent:research-v2", at: "2026-12-11T12:50:00Z" }
verified: [{ by: "agent:research-v2", at: "2026-12-11T12:50:00Z" }]
stale_after: "2027-06-11"
ccm_layer: domain-research
tqr_version: "2026.12.11"
---

# Philosophy and Modern Logic for Decision-Making

> **Scope:** Grounds TQR `domain:decision_making` in the 323-work Philosophy corpus ([`philosophy_and_formal_logic_decision_registry.md`](../registries/philosophy_and_formal_logic_decision_registry.md)) and the 39-work Logic corpus ([`CATALOG_DUAL_LEDGER.md`](${USER_HOME}/ideation/%D0%BB%D1%96%D1%82%D0%B5%D1%80%D0%B0%D1%82%D1%83%D1%80%D0%B0/%D0%9B%D0%BE%D0%B3%D1%96%D0%BA%D0%B0/CATALOG_DUAL_LEDGER.md)), strictly framed around **decision-making methodologies, varieties, categories, worked examples, and greatest inventions**.

---

## 1. Classical, Enlightenment, Eastern & Kyiv-Mohyla Decision Methodologies

### 1.1 Aristotelian *Phronesis* & the Practical Syllogism
- **Mechanism:** Unlike *episteme* (invariant scientific deduction) or *techne* (craft production), ***Phronesis*** (practical wisdom) governs contingent, irreversible human/system choices via the **Practical Syllogism**:
  1. **Major Premise (Universal Norm/Goal):** $\forall x\,(\text{ActionType}(x) \land \text{Invariant}(x) \to \text{Good}(x))$
  2. **Minor Premise (Situational Perception / *Aisthesis*):** $\text{Context}(s) \models \text{ActionType}(a_i)$
  3. **Conclusion:** Direct execution of $a_i$ (not merely a proposition).
- **Golden Mean (*Mesotes*):** Optimal decision parameters sit between two failure modes — *deficiency* (under-acting / analysis paralysis) and *excess* (over-leveraging / premature `ONE_WAY_DOOR` commitment).

### 1.2 Aquinas 12-Step Choice & Doctrine of Double Effect (DDE)
- **Aquinas 12-Step Act Structure (*Summa Theologiae* I-II, q. 8–17):** Separates cognitive deliberation from volitional commitment across three phases:
  1. ***Consilium* (Deliberation):** Multi-option inquiry into means (maps to Cynefin `Complicated` / `Complex` exploration).
  2. ***Electio* (Choice):** Binding selection of one means over alternatives (`tqr-decide` gate).
  3. ***Imperium* (Command & Execution):** Ordered dispatch of execution steps (`Use` → `Fruition`).
- **Doctrine of Double Effect (4-Condition Permissibility Gate):** An action with both an intended good effect $E^+$ and a foreseen harmful side-effect $E^-$ is permissible *iff*:
  1. The act itself is morally/constitutionally permissible (passes hard invariants).
  2. $E^+$ is intended; $E^-$ is merely foreseen, never intended.
  3. $E^-$ is **not the causal means** to $E^+$ (prevents "break-glass-to-fix-metrics" Goodharting).
  4. **Proportionality:** $U(E^+) \gg C(E^-)$ with no zero-harm alternative available.

### 1.3 Ockham's Razor (MDL Prior) & *Via Negativa*
- **Method:** *Entia non sunt multiplicanda praeter necessitatem.* Formalized in modern decision theory as **Minimum Description Length (MDL)** and **Solomonoff Induction**: among hypotheses or architectures explaining the same evidence, assign strictly higher prior $P(h) \propto 2^{-K(h)}$ to the simplest program/design.
- **TQR Mapping:** ideation_core `FF-1` (*Via Negativa* / part-count reduction) and series-system reliability $P_{\text{sys}} = \prod_{i=1}^n P_i$ — every unnecessary component or approval layer multiplies failure probability.

### 1.4 Cartesian Decomposition & Leibnizian *Calculemus*
- **Descartes (*Discours de la méthode*):** Four-rule decision hygiene: (1) *Clear & Distinct* evidence floor (reject unverified claims), (2) *Decomposition* into atomic sub-decisions, (3) *Ordered Synthesis* from simple to complex, (4) *Exhaustive Enumeration* (zero omitted edge cases).
- **Leibniz (*Calculemus!*):** Resolve disputes not by rhetoric (*eristic*), but by translating premises into a **Characteristica Universalis** and computing validity via a **Calculus Ratiocinator** under the **Principle of Sufficient Reason** (*nihil est sine ratione*). Direct ancestor of `LLM -> Z3/Lean 4` autoformalization and `tqr-decide` deterministic audits.

### 1.5 Pascal's Wager, Hume's Guillotine & Condorcet Jury Theorem
- **Pascal's Wager (Tail-Asymmetric Dominance):** When an outcome carries unbounded/existential stakes (absorbing-barrier ruin $-\infty$ or unbounded upside $+\infty$) and the cost of hedging/mitigation $c$ is bounded and finite, expected utility is dominated by the tail term regardless of small non-zero probability $p > 0$. Grounds TQR Axiom `A01` (Zero-Ruin / Ergodicity) and Taleb's Barbell.
- **Hume's Guillotine (`Is != Ought`):** No set of purely descriptive statements (*"latency is 120ms"*) logically entails a normative prescription (*"we ought to rewrite in Rust"*) without an explicit value/utility bridge premise. Forces `decision_spec.yaml` to declare explicit weights and constraints separately from telemetry.
- **Condorcet Jury Theorem (1785):** For $n$ **independent** voters each with accuracy $p > 0.5$, majority accuracy $P_{\text{maj}}(n) \to 1$ as $n \to \infty$; if $p < 0.5$, $P_{\text{maj}}(n) \to 0$.
  - **Critical LLM Failure Mode:** Correlated LLM agents sharing weights/prompts violate **independence** ($\rho > 0$), collapsing effective $n_{\text{eff}}$ and amplifying shared hallucinations. Requires orthogonal personas ($d_{\cos} \ge 0.45$, `FF-9`) and independent tool verification.

### 1.6 MacAskill Moral Parliament (Normative Uncertainty Arbitration)
- **Problem:** Decision-makers face not only *empirical* uncertainty ($P(s)$) but *normative* uncertainty across competing ethical/architectural theories $T_1, \dots, T_m$.
- **Moral Parliament Protocol (MacAskill / Bostrom):** Assign credences $w_k$ ($\sum w_k = 1$) to competing normative doctrines and aggregate via **Credence-Weighted Maximize Expected Choice-Worthiness (MEC)** or **Borda / Variance-Normalized Voting**:
  1. **Kantian Deontology:** Universalizability & categorical side-constraints (hard safety floors, zero deception).
  2. **Utilitarian / Consequentialist EV:** Aggregate net utility $\sum P(s) U(a, s)$.
  3. **Rawlsian Maximin (*Veil of Ignorance*):** Maximize the welfare of the worst-off stakeholder/slice ($\max_a \min_s U(a, s)$).
  4. **Habermasian Discourse Ethics:** Procedural legitimacy — a norm/decision is valid only if all affected parties could rationally assent in coercion-free discourse.

### 1.7 Popperian Falsificationism & Sartrean Anti-Bad-Faith
- **Popper (*Logik der Forschung*):** Verification is asymmetric; a single counterexample falsifies a universal claim. Rank diagnostic probes and experiments by **Falsification Power** $\times$ **Information Gain / Cost** (preferring bold, risky predictions over unfalsifiable post-hoc excuses).
- **Sartre (*Mauvaise Foi*):** Reject "the model/committee forced me" (*bad faith*). Every `ONE_WAY_DOOR` decision requires an explicit, named **Single-Threaded Owner (STO)**.

### 1.8 Eastern & Kyiv-Mohyla Decision Traditions
- **Laozi *Wu-Wei* (Non-Forcing / Minimal Intervention):** Act along natural system gradients; avoid brittle over-control in Cynefin `Complex` regimes.
- **Confucius *Zhengming* (Rectification of Names):** If names/schemas do not match reality, commands fail and execution collapses. Grounds strict type/schema contracts (`decision_spec.yaml`, OKF frontmatter).
- **Nāgārjuna *Catuṣkoṭi* (4-Cornered Tetralemma):** Evaluates any proposition $A$ across four corners: $(1)\ A,\ (2)\ \neg A,\ (3)\ A \land \neg A,\ (4)\ \neg(A \lor \neg A)$ (*neither*). Escapes false binary dilemmas (`Invention Bypass`: reject both $A$ and $\neg A$ to synthesize an orthogonal third path).
- **Kyiv-Mohyla Academy & Ukrainian Philosophical Tradition:**
  - **Feofan Prokopovych:** Scholastic disputation rigor (*status quaestionis*, syllogistic proof trees, separating *ratio* from sophistry).
  - **Hryhorii Skovoroda:** *Srodnist* (congeniality / role-fit) — matching agent/human capability to task nature avoids systemic friction.
  - **Oleksandr Potebnia:** *Inner Form of the Word* — semantic drift between signifier and operational concept corrupts collective reasoning (bridges *Zhengming* and `STE-100`).
  - **Dmytro Chyzhevsky & `FES`:** Historical-dialectical synthesis preserving cultural/institutional context across paradigm shifts.

---

## 2. Modern Formal Decision Logics (2017–2026)

| Logic Family | Formalism / Operators | Decision Pathology Solved | Primary Corpus Anchor |
| :--- | :--- | :--- | :--- |
| **Belnap 4-Valued (`FDE`)** | $\mathcal{F}_4 = \{\mathbf{t}, \mathbf{f}, \mathbf{b}\ (\text{both}), \mathbf{n}\ (\text{neither})\}$ | Prevents classical explosion ($A \land \neg A \vdash B$) when multi-agent telemetry conflicts | Jakl 2025 (`arXiv:2503.20679`) |
| **`AGM` Belief Revision** | $K * \varphi = (K \div \neg\varphi) + \varphi$ (Levi Identity) | Minimal-loss belief updating under new contradicting evidence via epistemic entrenchment | Souza & Moreira 2019 (`arXiv:1912.10515`) |
| **Dynamic Epistemic (`DEL`)** | $[\varphi!]\psi$, action models $(\mathsf{E}, \sim_i, \text{pre})$ | Tracks higher-order beliefs ("agent $A$ knows that $B$ knows...") in multi-agent coordination | Souza & Moreira 2019 (`arXiv:1912.10515`) |
| **Defeasible Deontic (`CTD`)** | $O(\alpha \mid \beta)$, $\otimes$ (reparative chain) | Consistent **Contrary-to-Duty** fallback norms without Chisholm/Pragmatic Oddity paradoxes | Braga 2017; Governatori 2022 (`arXiv:2209.04553`) |
| **`LTL / CTL` Runtime Shields** | $\square$ (always), $\lozenge$ (eventually), $\mathcal{U}$ (until) | Enforces temporal action-ordering policies (e.g. *auth before data access*) on LLM agents | `Agent-C` 2025; `LogicGuard` 2025 |
| **Girard Linear Logic (FinOps)** | $A \multimap B$ (consume $A$ once), $!A$ (reusable) | Exact accounting of non-duplicable resources (token budgets, API locks, escrow capital) | Jakl 2025 (linear-logic twist products) |
| **`LLM -> Z3 / Lean 4`** | NL $\xrightarrow{\text{LLM}}$ FOL/SMT/Lean4 $\xrightarrow{\text{Solver}}$ Proof | Eliminates LLM arithmetic/deductive hallucinations via external sound symbolic verifiers | `Logic-LM`, `SATLM`, `LINC`, Lu 2024, Weng 2025 |

---

## 3. Varieties & Categories of Decisions in Philosophy & Logic

1. **Deductive / Invariant-Constrained (`Leibniz` / `Kantian` / `Z3`):** Deterministic satisfaction of hard axioms ($C \models \Phi$).
2. **Defeasible & Normative (`Aquinas DDE` / `Deontic CTD`):** Rules with explicit exceptions and reparative fallback obligations when primary norms are violated.
3. **Paraconsistent / Contradictory (`Belnap 4-Valued`):** Reasoning under conflicting sensor/agent reports (`BOTH`) or missing evidence (`NEITHER`) without halting the whole system.
4. **Sequential Belief-Updating (`AGM` + `DEL`):** Revising an agent's belief base $K$ while preserving maximally entrenched invariants.
5. **Temporal / Trajectory-Constrained (`LTL` / `CTL`):** Decisions whose validity depends on *ordering over time* ($\square(\text{read\_pii} \to \text{authenticated\_before})$).
6. **Resource-Linear (`Girard Linear Logic`):** Decisions where tokens, budget, or single-use capability tokens cannot be implicitly cloned or discarded.
7. **Tail-Asymmetric / Normatively Uncertain (`Pascal` / `Moral Parliament`):** High-stakes choices arbitrated across competing ethical/utility doctrines.
8. **Non-Binary / Dialectical (`Catuṣkoṭi` / `Invention Bypass`):** Escaping false dichotomies by constructing a third orthogonal option.

---

## 4. Worked Decision Examples

### Example A: Paraconsistent Multi-Agent Security Audit (`Belnap 4-Valued`)
- **Scenario:** Agent A reports `sql_injection_safe = true` (static linter); Agent B reports `sql_injection_safe = false` (dynamic fuzzer).
- **Classical Logic Failure:** $p \land \neg p \vdash \bot \implies$ entire pipeline crashes or accepts arbitrary false claims.
- **Belnap Resolution:** Assign `truth_value = BOTH_CONTRADICTION` to `sql_injection_safe`, quarantine only the affected module for `ONE_WAY_DOOR` human/Z3 review, and continue evaluating independent modules whose values remain $\mathbf{t}$ or $\mathbf{f}$.

### Example B: Contrary-to-Duty Incident Escalation (`Defeasible Deontic CTD`)
- **Scenario:** Primary norm $O(\neg \text{exceed\_token\_budget})$. Due to a retry loop, the agent exceeds the budget.
- **Standard Deontic Logic Failure:** $O(\neg p) \land p \land (p \to O(q))$ triggers Pragmatic Oddity ($O(\neg p \land q)$).
- **Bottom-up Defeasible Deontic Resolution (`Governatori 2022`):** The primary obligation is marked *violated*, activating the reparative CTD obligation $O_{\text{CTD}}(\text{downgrade\_to\_flash} \land \text{emit\_alert})$ without logical explosion.

### Example C: Moral Parliament Hotfix Arbitration (`MacAskill` + `Aquinas DDE`)
- **Scenario:** Production auth bug affects 5% of users. Option 1: Immediate hotfix without full regression suite. Option 2: 24-hour full verification hold.
- **Parliament Votes:** Utilitarian (0.35 credence) favors Option 1; Rawlsian Maximin (0.25) checks worst-case breach blast radius; Kantian (0.25) blocks unverified PII exposure; Aquinas DDE (0.15) requires proportionality + side-effect not used as means.
- **Outcome:** If hotfix touches PII invariants, Kantian + DDE veto Option 1 → triggers *Catuṣkoṭi* `neither` **Invention Bypass**: deploy read-only feature-flag circuit breaker (0 PII risk, <5 min).

---

## 5. Greatest Philosophical & Logical Inventions in Decision-Making

1. **Aristotelian Practical Syllogism & *Phronesis*** — Bridging universal rules and situated perception into action.
2. **Nāgārjuna's *Catuṣkoṭi* (Tetralemma)** — Formal escape hatch from false binary dichotomies.
3. **Ockham's Razor (MDL Prior)** — Complexity-penalized hypothesis and architecture selection.
4. **Aquinas's Doctrine of Double Effect** — Distinguishing intended means from foreseen side-effects.
5. **Pascal's Wager** — Dominance reasoning under absorbing-barrier tail asymmetry.
6. **Leibniz's *Calculemus* & Calculus Ratiocinator** — Replacing verbal dispute with symbolic verification.
7. **Hume's Guillotine (`Is != Ought`)** — Clean separation of empirical state from normative utility.
8. **Condorcet's Jury Theorem** — Formal conditions for collective intelligence (and correlated-error failure).
9. **Belnap's 4-Valued Paraconsistent Logic (`FDE`)** — Graceful reasoning under contradiction and ignorance.
10. **`AGM` Belief Revision & `DEL`** — Minimal-loss rational belief updating in dynamic multi-agent worlds.
11. **Girard's Linear Logic** — Resource-aware logic for budgets, locks, and FinOps.
12. **`LLM -> Z3 / Lean 4` Autoformalization** — Binding neural intuition to machine-checked soundness.
