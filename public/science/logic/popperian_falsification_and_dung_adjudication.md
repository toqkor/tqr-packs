---
type: Reference
title: "Popperian Falsification and Dung Argumentation Adjudication"
description: "Formal demarcation via falsifiability, Lakatosian protective belts, and Dung Abstract Argumentation Framework semantics."
tags: [science, logic, popper, lakatos, dung, argumentation]
status: stable
generated: { by: "sci-subsystems", at: "2026-12-15T14:00:00Z" }
verified: []
stale_after: "2027-06-15"
---

# Popperian Falsification & Dung Argumentation Adjudication

## 1. Popperian Demarcation & Severe Testing
- **Asymmetry of Verification vs. Falsification:** Universal statements ($\forall x\, P(x) \to Q(x)$) cannot be verified by finite observations, but a single corroborated counter-instance ($\exists x\, P(x) \land \neg Q(x)$) falsifies them deductively via *modus tollens*.
- **Duhem–Quine Underdetermination:** Empirical tests evaluate a conjunction $H \land A_1 \land \dots \land A_k$ (hypothesis plus auxiliary assumptions). Rejecting $A_i$ *ad hoc* without independent empirical content is **degenerating**.
- **Lakatosian Research Programmes:** Distinguish the **Hard Core** from the **Protective Belt**; a programme is *progressive* iff each theoretical shift predicts novel, corroborated facts (Mayo's *Severe Testing*).

## 2. Dung Abstract Argumentation Frameworks (AF)
Represent competing scientific claims and empirical rebuttals as a directed graph $AF = \langle \mathcal{A}, \mathcal{R} \rangle$, where $\mathcal{A}$ is a set of arguments (claims + evidence) and $\mathcal{R} \subseteq \mathcal{A} \times \mathcal{A}$ is the attack relation:
- **Conflict-Free ($S \subseteq \mathcal{A}$):** No $a, b \in S$ such that $(a, b) \in \mathcal{R}$.
- **Admissible:** Conflict-free and defends every $a \in S$ against all attackers.
- **Grounded Extension:** Unique minimal complete extension—captures **skeptical consensus** (only claims surviving all unrefuted attacks).
- **Preferred Extensions:** Maximal admissible sets—captures **credulous competing paradigms** when evidence underdetermines a single winner.

## 3. Operational Gate
Every scientific claim in TQR must state: (1) its explicit falsifier, (2) its auxiliary assumptions, and (3) its surviving status under Dung grounded semantics.
