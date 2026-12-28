---
type: Runbook
title: "RB-COG-12: Pre-AI Publishing & Response Architecture"
description: "Operational playbook for structuring AI/LLM/Agent responses and technical books/articles using pre-AI editorial house profiles, Before/After rewrites, Williams Topic/Stress checklists, and Ukrainian/English bilingual precision."
tags: [okf, ccm, cognitive-os, publishing, pedagogy, diataxis, bilingual, runbook]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-28T21:00:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-28T21:00:00Z" }
stale_after: "2027-05-28"
ccm_layer: runbooks
domain: coding
subdomain: cognitive-os
tqr_version: "2026.11.28"
---

# RB-COG-12: Pre-AI Publishing & Response Architecture

## Purpose

Replace flat, filler-heavy AI output with publication-grade technical prose modeled on six pre-AI editorial houses. Use this runbook when drafting architecture memos, book chapters, API references, editorial_corpus encyclopedia entries, or high-stakes agent responses.

## When NOT to Use

- Do not apply narrative house profiles (`oreilly`, `nostarch`) to machine-parsed JSON/QLOOM wire payloads or terse `git commit` one-liners.
- Do not rewrite immutable historical quotes or primary-source legal/standard excerpts into a different house style.

---

## 1. Editorial House Profile Matrix

Select one profile per artifact (or per Diataxis section):

| Profile | House / Tradition | Diataxis Fit | Defining Constraint |
| :--- | :--- | :--- | :--- |
| `kr` | Kernighan & Ritchie | `reference` | Zero wasted words; exact types, invariants, and minimal complete examples. |
| `oreilly` | O'Reilly Media | `explanation` | Architecture-first mental models, trade-off tables, and production war stories. |
| `nostarch` | No Starch Press | `explanation` / lab | Concrete hands-on curiosity; step-by-step discovery without condescension. |
| `pragprog` | Pragmatic Programmers | `how-to` | Actionable recipes, orthogonal design, explicit receipts, and failure recovery. |
| `editorial_corpus` | editorial_corpus (*Velyka ukrayinska entsyklopediya*) | `reference` / encyclopedic | Normative Ukrainian terminology, verified dates/attributions, zero colloquialisms. |
| `ste` | ASD-STE100 | `spec-ste` | Controlled vocabulary, one word per concept, imperative active voice, <= 20 words/sentence. |

---

## 2. Standard Operating Procedure

### Step 1: Classify Quadrant & House
1. Identify the reader's job-to-be-done: **verify a contract** (`kr`), **follow a procedure** (`pragprog`), **build a mental model** (`oreilly` / `nostarch`), **comply with a safety spec** (`ste`), or **publish encyclopedic Ukrainian** (`editorial_corpus`).
2. State the **"When NOT to Use"** boundary before drafting the body.

### Step 2: Draft with Friction-First Lead & Concrete Actors
1. Write a 1–2 sentence lead naming the exact failure mode or constraint.
2. Replace every `foo`/`bar`/`baz` with a domain entity (`session_token`, `retry_budget`, `article_slug`).
3. Keep Two-Track Epistemic Fidelity: label observed tool/test facts separately from proposed designs.

### Step 3: Apply the Williams Topic/Stress Checklist
Run this 5-point pass on every paragraph:
- [ ] **Concrete Subject**: Is the grammatical subject of each sentence a real actor (`parser`, `kernel`, `index`) rather than an abstract nominalization (`"the parsing of..."`)?
- [ ] **Old→New Chain**: Does the first 5–7 words (Topic) echo the previous sentence's Stress or section theme?
- [ ] **Stress Position**: Does the newest, most important technical term sit at the *end* of the sentence?
- [ ] **Provost Rhythm**: Do sentence lengths alternate (short punch + medium explanation + synthesis) so `sigma >= 3.5`?
- [ ] **Epistemic Hedges**: Are uncertainty qualifiers ("under 100 concurrent writers", "observed on CPython 3.12") preserved rather than smoothed into false absolutes?

### Step 4: Verify Deterministically
```bash
tqr battery run publishing-craft --file path/to/draft.md --profile pragprog
```

---

## 3. Before / After Rewrites

### Example A: AI Slop -> `pragprog` (How-To)
- **Before (Slop):** *"In modern distributed systems, rate limiting is crucial for ensuring stability. Let's explore how to implement a token bucket using `foo` and `bar` parameters."*
- **After (`pragprog`):** *"Unbounded client retries amplify transient 503s into full cluster outages. Gate every outbound endpoint with a `TokenBucket(capacity=50, refill_per_sec=10)` so burst traffic sheds cleanly at the edge."*

### Example B: Nominalization -> `kr` (Reference)
- **Before (Nominalized):** *"The validation of the signature is performed by the verifier before the execution of the handler."*
- **After (`kr`):** *"The verifier checks the HMAC-SHA256 signature before invoking the handler. Invalid signatures return `401` and log zero payload bytes."*

---

## 4. Ukrainian / English Bilingual Precision

1. **Zero Calque Rule**: Translate English technical collocations into idiomatic Ukrainian engineering prose, not word-for-word calques (e.g., use *«potokobezpechnyy»* or *«bezpechnyy shchodo potokiv»*, not *«nytka-bezpechnyy»*; *«stan honytvy»* / *«stan zmahannya»* with English term `race condition` in parentheses on first mention).
2. **Active Voice in Ukrainian**: Prefer active verbs (*«kompilyator pereviryaye»*, *«servis vidkhylyaye»*) over passive *-no/-to* or *«zdiysnyuyetsya perevirka»* chains.
3. **Bilingual Headword Pairing**: On first appearance of a contested term in `editorial_corpus` or `oreilly` bilingual docs, pair canonical Ukrainian with the English anchor: *«arkhitektura nulovoyi doviry (`Zero Trust Architecture`)»*.
4. **Cross-Check Terminology**: Resolve contested CS/SE terms via `tqr cs-lexicon dossier "<term>"` before finalizing bilingual drafts.
