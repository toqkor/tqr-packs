---
type: Reference
title: "Eloquence Domain Workflows Index (v3.5.0)"
description: "Operational workflows for TED-style storytelling, longform speeches/books, forensic argument and linguistic text expertise, inbound authority funnels, and deterministic corpus/linter verification."
tags: [eloquence, workflows, storytelling, forensic, speech, okf, ccm]
status: stable
generated: { by: "agent:elq-core-arch", at: "2026-12-15T10:30:00Z" }
verified: []
stale_after: "2027-06-15"
ccm_layer: domain
tqr_version: "2027.01.03"
---

# Eloquence Domain Workflows (`v3.5.0`)

## Core End-to-End Pipelines

- [`inbound_executive_storytelling_funnel.md`](./inbound_executive_storytelling_funnel.md) — Unified 4-surface inbound pull funnel connecting 29 LinkedIn micro-stories, 38 Medium deep-dives (19 single-topic flagships), `contributor.github.io`, and `github.com/contributor`.
- [`parliamentary_ideation_story_crucible_workflow.md`](./parliamentary_ideation_story_crucible_workflow.md) — 5-stage multi-domain workflow uniting `domain:ideation` (*Agudeza*, McKee/Snyder/trade-off synthesis), `tqr-enterprise` Westminster blind parliamentary debate, deterministic 9-engine + `decision_making` voting (`qloom`/`quipu`), and 1:1 prose-visual sync.
- [`longform_storytelling_and_speech_pipeline.md`](./longform_storytelling_and_speech_pipeline.md) — 6-stage pipeline from 7-axis calibration and McKee/Duarte/Dicks dramaturgy through Voice-DNA drafting, deterministic linting, *Ars Memoriae* rehearsal, and multi-surface campaign transcoding.
- [`forensic_argument_and_text_expertise_workflow.md`](./forensic_argument_and_text_expertise_workflow.md) — 6-stage forensic linguistic and argument-audit pipeline (*Status Causae*, Baranov fact/opinion/presupposition triage, Povarnin + Walton schemes, `rostra` cross-examination, ISO 24495-2:2025 brief synthesis, and `ONE_WAY_DOOR -> WAITING_HUMAN`).

---

## Connected Subsystems & Operational Pillars

- [`../runbooks/README.md`](../runbooks/README.md) — 4 executable operational runbooks (keynote/speech production, longform book/monograph editing, forensic linguistic & argument audit, modular Diátaxis × ISO 24495 migration).
- [`../playbooks/README.md`](../playbooks/README.md) — Strategic playbooks (storytelling & dramaturgy selection matrix, multi-surface throughline campaign playbook).
- [`../communication/README.md`](../communication/README.md) — Luhmann systems theory, semiotics & discourse analysis, and Buber/Bohm/Rogers/Grice interpersonal dialogue.
- [`../theory/README.md`](../theory/README.md) — Groupe μ General Rhetoric metaboles, Mel'čuk Meaning-Text Theory, Narrative Dramaturgy, and de Man / Bakhtin hermeneutics.
- [`../library/README.md`](../library/README.md) — Unified 7-facet FTS5 text corpus (`CAT-01..CAT-16`, `EditionAndFreshnessGuard`; video and audio files are completely ignored in the text corpus pipeline).
- [`../targets/README.md`](../targets/README.md) — Target-routed writing rules, pre-2022 exemplars, curated books/guides, and verified PDF batches across **17 catalog surfaces + `book`** (`17` directory/alias profiles).
- [`../worldview/README.md`](../worldview/README.md) — Universal encyclopedic worldview (`SLOVNYK editorial_corpus.md`, 26 TRH `.md` registers, `editorial_corpus_corpus_xml`, `165,033` FTS5 entries).
- [`../editing/README.md`](../editing/README.md) — Multi-target editing, proofreading (`orthography 2026 §§ 1–168`, DSTU 8302:2015), textology, forensic attribution, and peer-review workflows.
- [`../architecture/README.md`](../architecture/README.md) — Eloquence v3.5.0 7-Axis Master Architecture, Faceted IA, and Human Presentation Laws.
- [`../ccm/standards/README.md`](../ccm/standards/README.md) & [`../ccm/rules_full/eloquence-governance-full.md`](../ccm/rules_full/eloquence-governance-full.md) — 5 concise L3 standards and full offloaded v3.5.0 governance rule.
- [`../practices_and_examples/README.md`](../practices_and_examples/README.md) — Methodologies, pre-2022 living exemplars (`EX-01..12`), and bilingual `UK`/`EN` training labs.
- [`../rhetoric_canons/README.md`](../rhetoric_canons/README.md) — 5 Classical + 3 Meta-Canons, Attic/Hispanic/Kyiv-Mohyla traditions, and 68-term `LA↔UK↔EN` lexicon.
- [`../delivery/README.md`](../delivery/README.md) — Canon V (*Pronuntiatio / Actio*) voice prosody, pauses, and *Chironomia*.
- [`../memory/README.md`](../memory/README.md) — *Ars Memoriae*, Yates loci, speech-thread retention, and `MemPalace` `AAAK` integration.
- [`../linguistics/README.md`](../linguistics/README.md) — Izbornyk Ukrainian linguistics catalog (47 works), euphony rules, translator training, and lexical functions.
- [`../logic/README.md`](../logic/README.md) — Formal logic laws, Povarnin dispute art, MECE division, proof architectures, and fallacy auditing.

---

## Deterministic CLI Scripts & MCP Verification

- `scripts/eloquence_knowledge_engine.py` — Unified CLI & Python engine for `sync-corpus`, `search-library`, `list-facets`, `lookup-worldview`, `get-editorial_corpus-article`, `query-canon`, `audit-draft`, and `verify-all`.
- `scripts/target_linter.py` — Multi-target prose linter and corpus verifier across all **17 catalog surfaces + `book`** (`17` directory/alias profiles including `personal_note`, `executive_brief`, `legal_forensic_brief`).
- `scripts/ted_story_linter.py` — Automated brevity, living-rhythm, and zero-slop story auditor.
- `scripts/ingest_anderson_ted.py` — Deterministic downloader and structural TOC inspector for Chris Anderson's TED Talks book.
- `scripts/ingest_target_resources.py` — Atomic downloader, PyMuPDF page/header validator, and SHA-256 manifest builder for target PDFs.
- **MCP Surface:** **11 MCP Tools (`eloquence-engine v2.5.0`) + 2 TQR Library MCP Tools** (`tqr_eloquence_library_search`, `tqr_eloquence_check_freshness`).
