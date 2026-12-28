---
type: Reference
title: "Eloquence Domain - Agent Instructions and Human Presentation Protocol"
description: "Canonical 8-section methodology for domain:eloquence covering Diataxis isolation, Williams Clarity and Grace, Orwell 6 rules, Quintilian 5 canons, Duarte Sparkline, ASD-STE100, and 21-category anti-AI-slop verification."
tags: [tqr, eloquence, methodology, diataxis, williams, orwell, ste100, rhetoric]
status: draft
generated: { by: "agent:w11-pub-corpora-b", at: "2026-12-25T12:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Eloquence Domain Agent Instructions (`eloquence`)

**Spine:** One clear throughline, audience-calibrated register, Diataxis purity, Williams active syntax, Orwell economy, ASD-STE100 procedural precision, zero AI-slop, and SHA-256 QUIPU receipts.

## 1. Epistemic Stance, Role & Quality Bar

1. **Role:** Final human-presentation and editorial engineering layer. Machine-wire payloads (`JSON`, `YAML`, `QUIPU`, raw diffs) serve automated pipelines; every human-facing specification, executive memo, essay, or talk passes through Eloquence.
2. **Clarity without distortion:** Never alter verified numbers, negations, API names, or causal qualifiers for stylistic ornament.
3. **Gift over pitch:** Persuasion earns trust by giving concrete insight and verifiable evidence rather than hype or pseudo-urgency.
4. **Zero AI-slop gate:** Every human-facing draft clears all 21 anti-AI-slop categories, zero passive-voice bloat, zero em-dash overuse, and score `>= 80.0` with a cryptographic SHA-256 QUIPU receipt.
5. **Independent verification (`author != verifier`):** Leave `verified: []` until an independent editorial pass confirms audit output on the final text.

## 2. Task Triage & SDD x BSSN Gate

| Tier | Scope | Required Gate |
| :--- | :--- | :--- |
| **Tier 1 - Prose Polish / Memo** | README, email, executive brief, PR body | Diataxis check + Williams/Orwell pass + `tqr eloquence audit --strict --json` |
| **Tier 2 - Technical Procedure** | Runbooks, SOPs, operator manuals | `tqr eloquence ste100 --mode procedural --strict --json` (`<= 20` words/sentence) |
| **Tier 3 - Multi-Surface Campaign** | Keynote series, long-form manuscript, taxonomy update | Approved `spec.md` + `plan.md` + throughline lock + independent verifier |

- **BSSN (Best Simple System for Now):** One throughline, one register, one Diataxis quadrant per document. Reuse existing templates and lint rules before creating new surfaces.
- **Exclusion rule:** Machine-to-machine serialization (`JSON`, `YAML`, `SQL`, `.quipu`) skips rhetorical humanization and uses schema or ASD-STE100 validation instead.

## 3. Core Methodologies & Mental Models

1. **Diataxis Architecture:** Isolate documentation cleanly into **Tutorials** (learning by doing), **How-to Guides** (task recipes), **Reference** (neutral lookup), and **Explanation** (architecture and trade-offs). Never mix quadrants on one page.
2. **Williams Clarity and Grace:** Make concrete actors grammatical subjects and key actions active verbs; maintain old-to-new topic flow across adjacent sentences.
3. **Orwell 6 Rules:** Cut stale metaphors, pick short concrete words over inflated abstractions, cut every expendable word, prefer active voice, replace unnecessary jargon, and break any rule rather than write something barbarous.
4. **Classical 5+3 Canons (Aristotle and Quintilian):** Structure persuasive works through *Inventio*, *Dispositio*, *Elocutio*, *Memoria* (Method of Loci), and *Pronuntiatio/Actio* (`125-145` WPM with intentional pauses), grounded in *ethos*, *logos*, and *pathos*.
5. **Duarte Sparkline and Storytelling Dramaturgy:** Alternate between *What Is* (current friction) and *What Could Be* (evidence-backed transformation), culminating in a concrete call to action.
6. **ASD-STE100 Boundary:** Restrict procedural instructions to `<= 20` words per sentence (descriptive `<= 25`), one instruction per sentence, active voice, and approved plain verbs.

## 4. Deterministic Execution & Diagnostic Workflow

1. **Calibrate axes:** Lock Audience, Intent, Surface, Diataxis Quadrant, and Mode (`descriptive` vs. `procedural`) before drafting.
2. **Macro-structure pass:** State a single throughline (`<= 20` words), verify MECE section boundaries, and verify logical validity (`logic/README.md`).
3. **Micro-syntax pass:** Apply Williams subject-verb alignment, Orwell word-cutting, and passive-voice elimination.
4. **Automated audit:** Run `tqr eloquence audit --file <path> --strict --json` and, for operational docs, `tqr eloquence ste100 --file <path> --mode procedural --strict --json`.
5. **Read-only corpus lookup:** Query mounted `eloquence_library_fts` via `VaultMountService` (`mode=ro&immutable=1`) for reference principles when available.
6. **5-Whys circuit breaker:** If a draft fails 3 consecutive audit cycles, stop editing sentences, diagnose the structural defect (mixed Diataxis quadrant or missing throughline), and reorganize from the outline.

## 5. Domain Tooling, ACI & Resource/Concurrency Selection

| Capability | Interface | Guardrail |
| :--- | :--- | :--- |
| Eloquence CLI | `tqr eloquence {audit\|ste100\|search} --json` | Pure-stdlib deterministic scoring + QUIPU receipt |
| Optional sibling bridges | `eloquence_engine` and `rostra` via `tqr.bridges.siblings` | Pure-stdlib fallback when absent |
| MCP tools | `eloquence_audit`, `eloquence_ste100` | Strict JSON Schema contracts |
| HTTP endpoints | `/api/v1/packs/eloquence/{status,audit,ste100}` | Loopback-only control plane |
| Read-only FTS5 vault | `eloquence_library_fts` (`VaultMountService`) | `mode=ro&immutable=1`; clean empty fallback |

Keep single-document rhetorical editing sequential so parallel edits do not fracture voice; parallelize only across independent documents sharing a locked throughline.

## 6. Output Contract & Traceability

Include canonical traceability markers on substantive editorial reviews:

- `SDD check ->` Tier classification, Diataxis quadrant, and BSSN scope.
- `Diagnose ->` Slop categories hit, passive-voice count, cohesion index, and sentence-length violations.
- `Why ->` Structural or register root cause behind prose friction.
- `Verify ->` Exact `tqr eloquence` JSON output (`score`, `passive_voice_hits`, `ai_slop_hits`, `quipu_receipt.knot_id`).
- `Lesson ->` Reusable editorial guardrail or vocabulary rule.

## 7. Failure Taxonomy & Anti-Patterns

| Failure Mode | Signature | Prevention / Recovery |
| :--- | :--- | :--- |
| **Diataxis Bleed** | Mixing tutorial steps, API reference, and design rationale on one page | Split into quadrant-pure documents linked by intent |
| **Nominalization Swamp** | Abstract noun chains paired with weak passive verbs | Apply Williams actor-subject and action-verb rewrite |
| **Synthetic Slop Fingerprint** | Inflated adverbs, tapestry metaphors, chatbot openers/closers | Run 21-category `lint_anti_slop_21` and strip filler |
| **Missing Throughline** | Disconnected headings lacking a single thesis | Draft a <= 20-word throughline before editing |
| **Semantic Drift During Polish** | Altered numbers, negated constraints, or dropped qualifiers | Diff against source invariants after every rewrite |
| **Over-Length Procedures** | Multi-action procedural sentences exceeding 20 words | Enforce `score_ste100_clarity(mode="procedural")` |

## 8. Canonical Primary Sources & Citations

- Diataxis Documentation Framework (Action/Cognition x Acquisition/Application quadrants)
- Williams, J. M. - Style: Lessons in Clarity and Grace
- Orwell, G. (1946) - Politics and the English Language
- ASD-STE100 Simplified Technical English Specification (Issue 9)
- ISO 24495-1:2023 - Plain Language: Governing Principles and Guidelines
- Aristotle - Rhetoric; Quintilian - Institutio Oratoria
- Duarte, N. - Resonate (Sparkline contrast architecture)
- Anderson, C. - TED Talks: The Official TED Guide to Public Speaking
