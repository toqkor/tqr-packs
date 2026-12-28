---
type: Standard
title: "Dialectical Argumentation, Tribunal & Negotiation"
description: "Dung Argumentation Frameworks, ASPIC+, rostra Tribunal, Multi-Agent Debate, Schopenhauer/Povarnin fallacy shields, and Voss BATNA/ZOPA."
tags: [tqr, decision_making, dung, aspic, rostra, debate, batna, zopa]
status: stable
generated: { by: "agent:domain-architect", at: "2026-12-11T12:15:00Z" }
verified:
  - { by: "agent:domain-architect", at: "2026-12-11T12:15:00Z" }
stale_after: "2027-06-11"
ccm_layer: standard
tqr_version: "2026.12.11"
---

# Dialectical Argumentation & Negotiation

## 1. Formal Argumentation (Dung AF & ASPIC+)
- Model competing claims as an Abstract Argumentation Framework $\text{AF} = \langle \mathcal{A}, \mathcal{R} \rangle$ where $\mathcal{R} \subseteq \mathcal{A}\times\mathcal{A}$ is the attack relation.
- Compute **Grounded** (skeptical, unique) and **Preferred** (credulous, maximal admissible) extensions.
- Use **ASPIC+** to distinguish strict rules ($\to$, deductive) from defeasible rules ($\Rightarrow$, rebuttable/undercuttable) and enforce preference orderings over arguments.

## 2. `rostra` Tribunal & Multi-Agent Debate
- Follow [`okf/standards/dialectical_debate.md`](../../../../okf/standards/dialectical_debate.md):
  1. **Sunstein Blind Pre-Commit (`A08`):** Each debater commits independent opening priors before seeing peers.
  2. **Pozner–Dodd Cross-Examination:** Targeted falsification queries on causal links and hidden assumptions.
  3. **Wire Compression:** Strip fluff via `STE-100` + `pause-effect` before `rostra` Dung/MCDA adjudication.
  4. **1-Round `dialectical-arbiter`:** Auto-resolve `TWO_WAY_DOOR` stalemates in 1 round; escalate `ONE_WAY_DOOR` to human.

## 3. Eristic Immunity (Schopenhauer & Povarnin Fallacy Shields)
- Every tribunal turn is scanned for eristic stratagems (ad-hominem, strawman, false dilemma, motte-and-bailey, appeal to authority/novelty, shifting goalposts).
- Stripped claims are normalized into `[Premise] -> [Inference] -> [Claim] + [Evidence]` before Dung extension computation.

## 4. Strategic Negotiation (Voss BATNA / ZOPA)
- Quantify **BATNA** (Best Alternative To a Negotiated Agreement) and **Reservation Price** before opening.
- Map **ZOPA** (Zone of Possible Agreement) and use calibrated questions ("How am I supposed to do that?") + tactical empathy + accusation audits without conceding non-negotiable `A01` bounds.
