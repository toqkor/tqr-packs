---
type: Standard
title: "Computational Argumentation, Walton Schemes, Dung Semantics & Eristic Defense"
description: "L3 standard governing ArgBench 5-skill discipline, Key Point Analysis, Walton argumentation schemes + Critical Questions, Dung acceptability semantics, and goal-aware fallacy anti-hallucination guardrails."
tags:
  - tqr
  - eloquence
  - standard
  - argumentation
  - walton
  - dung
  - fallacy-detection
status: stable
generated: { by: "agent:elq-deep-research", at: "2026-12-15T10:15:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: standards
x-tqr-domain: eloquence
x-tqr-version: "3.5.0"
sources:
  - id: argbench-2026
    resource: "https://arxiv.org/abs/2604.17366"
  - id: kpa-2020
    resource: "https://aclanthology.org/2020.emnlp-main.3/"
  - id: walton-llm-2025
    resource: "https://aclanthology.org/2025.findings-acl.702/"
  - id: cqot-2024
    resource: "https://arxiv.org/abs/2412.15177"
  - id: cqg-shared-2025
    resource: "https://aclanthology.org/2025.argmining-1.23/"
  - id: fallacy-naacl-2025
    resource: "https://aclanthology.org/2025.findings-naacl.384/"
  - id: fallacy-arxiv-2025
    resource: "https://arxiv.org/abs/2506.11128"
  - id: dung-1995
    resource: "https://doi.org/10.1016/0004-3702(94)00041-X"
---

# Computational Argumentation, Walton Schemes, Dung Semantics & Eristic Defense

**Spine:** Persuasive prose MUST NEVER mask invalid logic; every high-stakes claim MUST survive quantitative Key Point Analysis, Walton Critical Questions, Dung acceptability semantics, and goal-aware fallacy screening.

## 1. ArgBench Five-Skill Separation & Key Point Analysis (KPA)

1. **Five-Skill Discipline (ArgBench, ACL 2026):** Because LLMs exhibit sharp transfer drops across unseen argumentation tasks (33 datasets / 46 tasks), separate **mining**, **perspective**, **quality assessment**, **reasoning**, and **generation** into explicit verification passes rather than one-shot prompting.[^argbench-2026]
2. **Key Point Analysis (KPA):** When synthesizing multi-agent debates, reviews, or stakeholder feedback, extract canonical atomic key points and report explicit support/attack prevalence counts—never hand-wavy consensus prose.[^kpa-2020]

## 2. Walton Argumentation Schemes & Critical-Questions-of-Thought

LLMs default to surface lexical heuristics rather than genuine scheme structure unless explicitly steered.[^walton-llm-2025] Every major defeasible claim (e.g., *Argument from Expert Opinion*, *Practical Reasoning*, *Argument from Consequences*, *Analogy*) MUST undergo **Critical-Questions-of-Thought (CQoT)** interrogation:[^cqot-2024][^cqg-shared-2025]
- Identify the active Walton scheme and its explicit premises.
- Generate and answer at least `2` scheme-specific **Critical Questions (CQs)** (source competence, bias, alternative means, unintended side effects).
- Unanswered CQs downgrade the claim from *proven* to *provisional hypothesis* or trigger removal.

## 3. Dung Abstract Argumentation Semantics (`AF = <A, R>`)

Adjudicate conflicting claims symbolically using Dung acceptability semantics (`rostra` / `parliamentary-debate`), never by rhetorical volume:[^dung-1995]
- **Grounded Semantics (Skeptical):** Mandatory for security audits, scientific/medical claims, and irreversible One-Way Doors—accept only undefeated, recursively defended arguments.
- **Preferred Semantics (Credulous):** Use for strategic options analysis and ADRs to surface maximal conflict-free coherent positions.
- **Stable Semantics:** Use for binary pass/fail policy gates where every rejected claim must be explicitly attacked by an accepted claim.

## 4. Fallacy Detection as an Anti-Hallucination Guardrail

Apply **goal-aware fallacy screening** requiring three outputs per flagged claim: (a) explicit **counterargument**, (b) named **logical rule violated** (Povarnin `♥♥♥` + Walton taxonomy: straw man, false dilemma, motte-and-bailey, ungrounded authority, post hoc), and (c) speaker **persuasive goal**.[^fallacy-naacl-2025][^fallacy-arxiv-2025] Any claim failing grounded acceptability or carrying an unresolved eristic trick is blocked from final human presentation.
