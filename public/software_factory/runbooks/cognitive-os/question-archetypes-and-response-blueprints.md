---
type: Runbook
title: "RB-COG-13: Question Archetypes and Response Blueprints"
description: "Operational manual for AI/LLM/Agent response formulation, Provost cadence (sigma >= 3.5), worked-example pedagogy, 8 question archetypes, 9 pre-AI editorial house profiles, and normative Ukrainian/English language craft."
tags: [okf, ccm, cognitive-os, pedagogy, publishing, archetypes, bilingual, runbook]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-28T23:45:00Z" }
verified:
  - { by: "agent:antigravity", at: "2026-11-28T23:45:00Z" }
stale_after: "2027-05-29"
ccm_layer: runbooks
domain: coding
subdomain: cognitive-os
tqr_version: "2026.11.29"
---

# RB-COG-13: Question Archetypes and Response Blueprints

> **The real friction:** An agent receives a root-cause debugging question and replies with a textbook essay instead of a ranked hypothesis table and a reproducing command. Or it answers an architectural trade-off with five bulleted truisms, flat sentence cadence (`sigma < 2.0`), and literal English-to-Ukrainian calques.

## When NOT to Use

- Do not wrap machine-parsed JSON, `.qloom`/`.quipu` packets, or single-line CLI exit confirmations in narrative prose blueprints.
- Do not expand a simple yes/no factual check into a multi-section worked example when a 2-sentence verified answer suffices.

---

## 1. Response Formulation & Provost Cadence (`sigma >= 3.5`)

Every technical response follows a four-beat spine: **Direct Answer or Friction Lead $\rightarrow$ Structural Mechanism $\rightarrow$ Worked Proof or Blueprint $\rightarrow$ Boundary / Next Step**.

1. **Zero Throat-Clearing:** Ban openings such as *"Sure, I can help with that"* or *"In modern software engineering..."*. Put the answer, diagnosis, or constraint in sentence one.
2. **Williams Topic/Stress Flow:** Place familiar context in the first 5–7 words (Topic) and the newest technical payload at the sentence end (Stress). Keep real system actors (`scheduler`, `parser`, `kernel`, `lockfile`) as grammatical subjects rather than nominalizations (*"the scheduling of..."*).
3. **Provost Rhythm (`sigma >= 3.5`):** Alternate short declarative punches (4–8 words), medium explanations (12–18 words), and occasional synthesis sentences (22–28 words). Uniform 15-word sentences numb the reader and fail `publishing-craft` cadence checks.
4. **Two-Track Epistemic Fidelity:** Separate observed tool outputs (`pytest` counts, file lines, profiler numbers) from inferred hypotheses or unexecuted proposals.

---

## 2. Worked-Example Pedagogy (Sweller's Worked-Example Effect)

Novices and time-pressed engineers learn faster from **annotated worked examples** than from abstract rules followed by unguided exercises. Structure complex explanations in four steps:

1. **Problem State:** State the exact input, constraint, and failure symptom (using domain identifiers like `invoice_id` or `retry_budget`—never `foo`/`bar`/`baz`).
2. **Governing Principle:** Name the invariant or trade-off in one sentence.
3. **Traced Solution:** Show the minimal runnable code or command sequence with inline `# WHY:` comments at decision points.
4. **Boundary & Transfer:** State **"When NOT to Use"** and one variation showing how the invariant shifts under different constraints.

---

## 3. Eight Question Archetypes & Response Blueprints

| # | Archetype | Reader Signal | Mandatory Response Blueprint | Primary House Profile |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Diagnostic / Root-Cause** | *"Why does X fail / hang / OOM?"* | Friction summary $\rightarrow$ ranked causes (evidence vs hypothesis) $\rightarrow$ minimal reproducer/probe $\rightarrow$ verified fix + regression test | `pragprog` / `kr` |
| **2** | **Architecture / Trade-off** | *"Should we use X or Y?"* | Decision criteria $\rightarrow$ comparison matrix (latency, ops cost, failure mode) $\rightarrow$ concrete recommendation + **"When NOT to Use"** | `oreilly` / `addison_wesley` |
| **3** | **How-To / Procedure** | *"How do I configure / migrate / run X?"* | Pre-flight prerequisites $\rightarrow$ numbered idempotent steps with expected output receipts $\rightarrow$ rollback step | `pragprog` / `manning` |
| **4** | **Reference / Contract** | *"What is the exact signature / flag / schema?"* | Exact signature/schema table $\rightarrow$ invariants & edge cases $\rightarrow$ minimal valid example | `kr` / `ste` |
| **5** | **Code Review / Audit** | *"Review this diff / PR / module."* | Severity-ordered findings (`Critical`, `Major`, `Minor`) $\rightarrow$ file/line citation + failure scenario $\rightarrow$ minimal patch | `kr` / `addison_wesley` |
| **6** | **Concept / Mental Model** | *"How does X actually work under the hood?"* | Concrete analogy or state diagram $\rightarrow$ execution trace (step-by-step) $\rightarrow$ common misconception vs reality | `nostarch` / `mit_sicp` |
| **7** | **Migration / Upgrade** | *"How do we move from v1 to v2 safely?"* | Breaking-change inventory $\rightarrow$ dual-write / compatibility shim $\rightarrow$ staged rollout + verification gate + rollback | `manning` / `pragprog` |
| **8** | **Underspecified / Ambiguous** | *"Make it faster / fix the backend."* | State 2–3 plausible interpretations $\rightarrow$ ask at most 1–3 targeted clarifying questions (or execute safe read-only audit first) | `kr` / `pragprog` |

---

## 4. Nine Pre-AI Editorial House Profiles

Select the house profile that matches the Diataxis quadrant and audience stakes:

| Profile | Editorial Tradition | Diataxis Fit | Defining Craft Constraint |
| :--- | :--- | :--- | :--- |
| `kr` | Kernighan & Ritchie | `reference` | Zero wasted words; exact types, invariants, and minimal complete examples. |
| `oreilly` | O'Reilly Media | `explanation` | Architecture-first mental models, trade-off tables, and production war stories. |
| `pragprog` | Pragmatic Programmers | `how-to` | Actionable recipes, orthogonal design, explicit receipts, and failure recovery. |
| `nostarch` | No Starch Press | `explanation` / lab | Hands-on curiosity; step-by-step discovery without condescension. |
| `addison_wesley` | Addison-Wesley Professional | `reference` / `explanation` | Rigorous design patterns, formal invariants, and API evolution discipline. |
| `manning` | Manning Publications | `how-to` / `explanation` | Practical "in-action" worked scenarios bridging theory to production code. |
| `mit_sicp` | MIT Press (*SICP*) | `explanation` | Abstraction barriers, compositionality, and first-principles computational models. |
| `editorial_corpus` | editorial_corpus (*Velyka ukrayinska entsyklopediya*) | `reference` / encyclopedic | Normative Ukrainian terminology, verified dates/attributions, zero colloquialisms. |
| `ste` | ASD-STE100 | `spec-ste` | Controlled vocabulary, one word per concept, active imperative voice, $\le 20$ words/sentence. |

---

## 5. Normative Ukrainian & English Language Craft

1. **Zero Calque Rule (Ukrainian):** Replace literal word-for-word English calques with normative Ukrainian engineering prose:
   - *«potokobezpechnyy»* / *«bezpechnyy shchodo potokiv»* (never *«nytka-bezpechnyy»*).
   - *«stan honytvy»* / *«stan zmahannya»* (`race condition`), *«vzayemne blokuvannya»* (`deadlock`), *«zvorotnyy tysk»* (`backpressure`).
2. **Active Voice Over *-no/-to* Chains:** Write *«kompilyator vidkhylyaye neinitsializovane posylannya»* instead of *«neinitsializovane posylannya bulo vidkhyleno kompilyatorom»*.
3. **Bilingual Headword Pairing:** On first occurrence of a contested or domain-specific term in `editorial_corpus` or bilingual `oreilly` prose, pair normative Ukrainian with the English anchor in parentheses: *«arkhitektura nulovoyi doviry (`Zero Trust Architecture`)»*.
4. **Terminology Verification:** Cross-check contested CS/SE terms with `tqr cs-lexicon dossier "<term>"` and audit finished prose with `tqr battery run publishing-craft --text "..."`.
