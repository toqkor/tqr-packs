---
type: Standard
title: "Eloquence Domain — Core Overview & Invariants (v3.5.0)"
description: "Foundational principles and operational invariants of domain:eloquence v3.5.0 covering Throughline, Gift-Over-Pitch, living speech cadence, ISO 24495 Plain Language, Edition & Freshness Guard, Ukrainian orthography 2026, 168 ELQ rules, and FTS5 corpus governance."
tags: [eloquence, standard, ted, storytelling, persuasion, iso24495, orthography, okf]
status: stable
generated: { by: "agent:elq-core-arch", at: "2026-12-15T10:30:00Z" }
verified: []
stale_after: "2027-06-15"
ccm_layer: standard
tqr_version: "2027.01.03"
---

# Eloquence Domain — Core Overview & Invariants (`v3.5.0`)

1. **The Throughline Law:** Every talk, essay, or post must serve one clear throughline (`<= 15` words). Secondary facts that do not advance that single thread are cut.
2. **The Gift-Over-Pitch Law:** Communicate to give the reader or listener a memorable insight, mental model, or relief—never to boast or beg for attention.
3. **Curiosity-Before-Definition Law:** Open with a concrete human moment, paradox, or *Agudeza* metaphor before introducing technical architecture or numbers.
4. **Living Speech Cadence Law:** Vary sentence length naturally (`stddev >= 2.5` words for narrative/public prose; `>= 1.5..3.5` per surface contract). Short punchy lines create pauses; medium lines carry story warmth.
5. **Emotional Intelligence & Humility Law:** Acknowledge mistakes with gentle irony, respect the reader's time (`600–1150` chars for feed micro-stories), and invite dialogue rather than lecturing.
6. **Heart-Ranked Corpus Priority Law:** When consulting `Nauka spilkuvannya/markdown/` or `var/indexes/eloquence_library_fts.db`, prioritize sources by maintainer's verified heart rating (`♥♥♥` > `♥♥` > `♥`): **Povarnin** `♥♥♥` for argumentation/theses/proofs, **Panda** `♥♥♥` for clear persuasive text, **Levy (PIXAR)** `♥♥♥` for narrative & feedback, **Cabane / Kohlrieser / Bungay Stanier / Schafer / Goulston** `♥♥` for charisma, conflict, and coaching, and **Voss / Camp / Anderson** `♥` for tactical empathy and stage delivery.
7. **Gate 0 Compliance & Deterministic Verification:** All scripts and workflows inside `domain:eloquence` import `tqr` and enforce deterministic verification via `ted_story_linter.py`, `target_linter.py` (17 catalog surfaces + `book`), `eloquence_knowledge_engine.py`, and the 13-tool MCP surface (**11 MCP Tools** in `eloquence-engine v2.5.0` + **2 TQR Library MCP Tools**: `tqr_eloquence_library_search`, `tqr_eloquence_check_freshness`).
8. **Plain Language & Context-Gated Controlled English Law:** Apply **ISO 24495-1:2023** (relevant, findable, understandable, usable), **ISO 24495-2:2025** (legal clarity), and **ISO/DIS 24495-3** (science writing with preserved epistemic hedges). Activate **ASD-STE100 Issue 9** strictly on English technical `docs_runbook` / `rfc_adr_memo` surfaces (`resolve_ste100_policy`); keep it disabled on Ukrainian and narrative/oratorical surfaces.
9. **Edition & Freshness Precedence Law:** Run `tqr_eloquence_check_freshness` before citing orthographic or documentation standards. Active Ukrainian prose follows **Ukrainian orthography 2026 (`§§ 1–168`)** (`orthography`); pre-2019 orthographies are tagged `historical_reference` and never override active rules.
10. **168-Rule Anti-Slop & Voice-DNA Law:** Enforce `ELQ-R001..ELQ-R168` (`RB-01..RB-14`, including `RB-13` storytelling dramaturgy and `RB-14` ISO 24495 / faceted IA) alongside `personas/contributor` 6-register Voice-DNA and Protect-Lists.
11. **Text-Only Corpus Hygiene Law:** The unified FTS5 library pipeline (`CAT-01..CAT-16`, 7 facets) indexes text documents only; **video and audio files are completely ignored** by extension during traversal and executables are quarantined without execution.
12. **Machine-Wire Boundary & Independence Law:** Never route `.quipu`, `.qloom`, `.convergence_engine`, `JSON-RPC`, or raw CLI telemetry through `eloquence`. Agent-authored OKF documents always carry `verified: []` (`author != verifier`); external publications and legal briefs halt at `ONE_WAY_DOOR -> WAITING_HUMAN`.
