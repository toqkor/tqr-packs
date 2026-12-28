---
type: Rule
title: "Eloquence Governance Full Normative Reference (v3.5.0)"
description: "Complete offloaded normative governance rule for domain:eloquence v3.5.0 covering 7-axis calibration, machine-wire boundary, ISO 24495, context-gated ASD-STE100 Issue 9, EditionAndFreshnessGuard, Ukrainian orthography 2026, anti-slop firewall, 168 ELQ rules, 17 catalog surfaces + book, and FTS5 corpus search."
tags: [tqr, eloquence, rule, governance, iso24495, orthography, anti-slop, ste100, fts5, okf]
status: stable
generated: { by: "agent:elq-core-arch", at: "2026-12-15T10:30:00Z" }
verified: []
stale_after: "2027-06-15"
ccm_layer: domain-rule-full
tqr_version: "2027.01.03"
---

# Eloquence Governance — Full Normative Reference (`domain:eloquence` v3.5.0)

This document is the full offloaded normative specification backing the budget-capped root rule `rules/human-presentation-eloquence.md` (keeping root `rules/*.md + GEMINI.md <= 76,500 B`) and `okf/standards/human-presentation-eloquence.md`.

---

## 1. Scope & Machine-Wire Exclusion Boundary

`domain:eloquence` is the mandatory final human-presentation layer for every artifact read or heard by human beings across TQR and Antigravity (`agy`).

**Hard Exclusion (NEVER route through Eloquence):**
- Machine-to-machine wire formats: `.quipu`, `.qloom`, `.convergence_engine`, `JSON-RPC`, `Protobuf`, SQL DDL, binary payloads, cryptographic digests, raw CLI telemetry, and structured machine logs.
- Any automated parser payload where stylistic variation breaks schema determinism.

---

## 2. Mandatory 7-Axis Calibration Contract

Before drafting, editing, proofreading, or reviewing human-facing prose, resolve the 7-tuple:

1. **Axis 1 — Usage Domain (8):** `engineering_it`, `science_encyclopedia`, `executive_enterprise_ops`, `negotiation_conflict`, `legal_forensic`, `public_media`, `personal_mentorship`, `pedagogy_training`.
2. **Axis 2 — Audience & Relationship (8):** `close_friend`, `peer_colleague`, `executive_board`, `client_stakeholder`, `scientific_reviewer`, `general_web_reader`, `conference_audience`, `self_notes`.
3. **Axis 3 — Intent & Goal (8):** `inform_explain`, `persuade_decide`, `negotiate_align`, `defend_rebut`, `inspire_storytell`, `instruct_guide`, `review_critique`, `synthesise_research`.
4. **Axis 4 — Target Surfaces & Modes:**
   - **17 Catalog Surfaces + `book`** (`17` directory/alias profiles under `targets/`: `email`, `slack_messengers`, `social_media_post`, `article` [aliases: `blog_article`, `pop_science_article`], `book`, `research` [alias: `scientific_paper`], `encyclopedic_article` [with `editorial_corpus/` sub-profile for `encyclopedic_editorial_corpus`], `ai_chat_response`, `speech`, `presentation`, `website`, `github_readme`, `rfc_adr_memo`, `docs_runbook`, `personal_note`, `executive_brief`, `legal_forensic_brief`).
   - **4 Live Interpersonal Modes:** `dialogue`, `negotiation`, `debate_qa`, `facilitation`.
   - **4 Task Modes:** `write`, `edit`, `proofread`, `review`.
5. **Axis 5 — 8 Rhetorical Canons:** 5 Classical (*Inventio, Dispositio, Elocutio, Memoria, Pronuntiatio*) + 3 Meta-Canons (*Kairos, Imitatio, Vir Bonus*).
6. **Axis 6 — Grounding & Verification Pillars:** Worldview FTS5 (`165,033` entries), Eloquence Library FTS5 (`CAT-01..CAT-16`, `var/indexes/eloquence_library_fts.db`), Formal Logic (`logic/`), Editing & Textology (`editing/`), Ukrainian Linguistics (`linguistics/`), Communication Systems (`communication/`), and Rhetorical Theory (`theory/`).
7. **Axis 7 — Formatting & Framing Laws:** `Evidence -> Mechanism -> Human Takeaway / Decision`; tables for parallel comparisons, prose for causality; scannable paragraphs (`<= 95` words); Provost sentence-length cadence (`stddev >= 1.5..3.5` by target).

---

## 3. Plain Language (ISO 24495), Accessibility & Context-Gated ASD-STE100

| Standard | Normative Requirement | Scope Boundary |
| :--- | :--- | :--- |
| **ISO 24495-1:2023** | Enforce 4 principles: **Relevant**, **Findable**, **Understandable**, **Usable** (active actors, conditions before actions, clear headings). | All operational, public, executive, and instructional documents. |
| **ISO 24495-2:2025** | Plain legal communication: separate rights, obligations, and sanctions; name actors explicitly; replace opaque chains of cross-references without weakening legal precision. | `legal_forensic_brief`, policies, compliance memos, contracts. |
| **ISO/DIS 24495-3** | Plain science writing: simplify syntax while strictly preserving epistemic hedges, sample sizes, uncertainty bounds, and scope limits. | `research`, `pop_science_article`, `encyclopedic_article`. |
| **WCAG 2.2 AA / EN 301 549** | Semantic heading hierarchy, descriptive link anchors, scannable tables, cognitive accessibility. | `website`, `docs_runbook`, `github_readme`, portal assets. |
| **ASD-STE100 Issue 9** | Context-gated via `resolve_ste100_policy`: 1 meaning/word, procedural sentences `<= 20` words, descriptive `<= 25` words, noun clusters `<= 3`. | **ONLY** English technical procedures/specs (`docs_runbook`, `rfc_adr_memo`). **DISABLED** for Ukrainian prose, speeches, stories, essays, and books. |

---

## 4. Edition & Freshness Guard (`tqr_eloquence_check_freshness`)

Never cite superseded orthographic rules, repealed documentation standards, or obsolete software manuals as active requirements:

1. **Active Ukrainian Orthography:** **Ukrainian orthography 2026 (`§§ 1–168`)** (continuing and codifying the 2019 norm). Pre-2019 orthography guides (`orthography 1993`, `2007`, `2012`, `2015`) are tagged `historical_reference` with `superseded_by: "Ukrainian orthography 2026"` and MUST NOT override active spelling/euphony rules.
2. **Active Plain-Language & Bibliographic Standards:** ISO 24495-1:2023, ISO 24495-2:2025, WCAG 2.2, ASD-STE100 Issue 9, DSTU 8302:2015 (Ukrainian academic citations).
3. **Timeless Classics (`timeless_classic`):** Primary rhetorical, logical, linguistic, and literary works (Aristotle, Cicero, Quintilian, Kyiv-Mohyla rhetorics, Kurylo, Povarnin, Groupe μ, Mel'čuk, Luhmann, Bakhtin) remain permanently active as foundational methodology while dated technical/orthographic details are checked against active standards.
4. **Verification Command:** Run `tqr_eloquence_check_freshness` before relying on any historical handbook or standard citation.

---

## 5. Ukrainian orthography 2026 & Anti-Slop Firewall (`168` ELQ Rules)

1. **168 Modular Rules (`RB-01..RB-14`, `ELQ-R001..ELQ-R168`):**
   - `RB-01..RB-12` (`ELQ-R001..R144`): Classical canons, forensic oratory, formal logic, storytelling/keynotes, negotiation/dialogue, copywriting, visual rhetoric, prose mechanics, Ukrainian *Latinitas*, anti-AI-slop firewall, *Ars Memoriae*/delivery, academic/STE-100.
   - `RB-13` (`ELQ-R145..R156`): Storytelling dramaturgy, value-charge conflict turns, 5-Second Moment, scene objectives.
   - `RB-14` (`ELQ-R157..R168`): ISO 24495 Plain Language, Diátaxis × DITA 2.0 modular topic typing, polyhierarchical 7-facet IA.
2. **Ukrainian Prose Gate:** Every Ukrainian human-facing deliverable MUST pass `orthography` (`TqrClient().orthography` / `ukrainian-orthography` or `editorial_corpus-orthography` for editorial_corpus): strict euphony (`u/v`, `i/y/ta`, `z/iz/zi`), verbal syntax (Kurylo), zero Russianisms/calques (`yavlyayetsya`, `pryymaty uchast`, `na danyy moment`, `u yakosti`, `spivpadaty`).
3. **Anti-AI-Slop Firewall (`RB-10`):** Zero RLHF throat-clearing, zero hollow intensifiers (`delve`, `tapestry`, `unlock`, `seamlessly`, `game-changer`, `u suchasnomu dynamichnomu sviti`), zero false antitheses (`It's not X, it's Y`), zero unrequested filler conclusions. Preserve author's `Protect-List` and `personas/contributor` 6-register Voice-DNA.

---

## 6. FTS5 Corpus Governance, Tooling & Independence Gates

1. **Unified Eloquence Library FTS5 (`var/indexes/eloquence_library_fts.db`):**
   - Indexed across **16 categories (`CAT-01..CAT-16`)** and **7 facets** (`source_collection`, `category_id`, `primary_domain`, `secondary_domains`, `rhetorical_canon`, `target_surfaces`, `freshness_status`, plus `language` and `user_hearts`).
   - **Strict Media Exclusion Policy:** Video and audio files (`.mp4`, `.avi`, `.mkv`, `.mov`, `.mp3`, `.wav`, `.flac`, `.ogg`, `.m4a`, etc.) are **completely ignored** in the text corpus ingestion pipeline — never opened, hashed, transcribed, or cataloged. Executables are quarantined without execution.
2. **MCP & CLI Verification Surface (v3.5.0):**
   - **11 MCP Tools (`eloquence-engine v2.5.0`)** + **2 TQR Library MCP Tools** (`tqr_eloquence_library_search`, `tqr_eloquence_check_freshness`).
   - **Python SDK & CLI:** `TqrClient().eloquence`, `tqr eloquence plan|audit|rules|catalog`, `domains/eloquence/scripts/target_linter.py`, `domains/eloquence/scripts/eloquence_knowledge_engine.py search-library|list-facets`.
3. **Independence & Door Types:**
   - Agents always set `verified: []` on agent-authored OKF documents (`author != verifier`).
   - Public external publications, legal filings (`legal_forensic_brief`), and editorial_corpus portal deployments are `ONE_WAY_DOOR -> WAITING_HUMAN`.
   - Mask all PII, bot accounts, and secrets as `[REDACTED_*]`.
