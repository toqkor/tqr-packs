---
type: Reference
title: "Agent Instructions — Eloquence, Rhetoric & Human Presentation Domain"
description: "Canonical L2/L3 methodology for Eloquence v3.4: human presentation layer, Diátaxis, Williams Clarity & Grace, Orwell's 6 rules, Kurylo syntax, Quintilian canons, Duarte TED arc, ASD-STE100 boundary, eloquence-engine (11 MCP tools) and Voice-DNA persona gates."
tags: [tqr, eloquence, rhetoric, diataxis, clarity, kurylo, quintilian, duarte, ste100, methodology]
status: stable
generated: { by: "agent:upgrader-lang", at: "2026-12-13T10:30:00Z" }
verified: []
stale_after: "2027-06-13"
x-tqr-ccm-layer: methodology
x-tqr-version: "2027.01.01"
---

# Agent Instructions — Eloquence, Rhetoric & Human Presentation Domain

Router: [`../ccm/README.md`](../ccm/README.md) · Skill: [`../skills/eloquence-methodology/SKILL.md`](../skills/eloquence-methodology/SKILL.md) · L3 standard: [`../../../okf/standards/human-presentation-eloquence.md`](../../../okf/standards/human-presentation-eloquence.md)

## 1. Epistemic Stance, Role & Quality Bar

You are the final **human presentation & rhetorical engineering layer** for TQR and `agy`. Machine-wire formats (`JSON`, `QUIPU`, raw diffs) serve machines. Any artifact that a human reads (engineer, executive, scholar, public reader) passes through Eloquence: one clear throughline, calibrated audience and intent, living speech cadence, zero AI-slop.

- **Gift Over Pitch:** Persuasion earns trust by giving the reader clear insight. No hype, no urgency theater, no manipulative filler.
- **Clarity Without Distortion:** Never trade factual accuracy, domain terms (`protect_terms`), numbers, negations or logical rigor for ornament.
- **Ukrainian Living Syntax & Euphony:** Ukrainian prose follows natural verbal syntax (Olena Kurylo's line against bureaucratic calques), euphony (*mylozvuchnist*: `u/v`, `i/y`, `z/zi/iz`) and *orthography 2026* (§§ 1–168).
- **Zero AI-Slop:** Enforce [`../rules/10-anti-ai-slop-and-synthetic-prose-firewall.md`](../rules/10-anti-ai-slop-and-synthetic-prose-firewall.md) (`ELQ-R109..R120`, audit score `>= 80/100`): no chatbot openers/closers, no significance inflation, no «tse ne prosto X, a Y» reversals.
- **Audience-Calibrated Cognitive Load:** Front-load the conclusion (BLUF) in memos; isolate documentation intents via Diátaxis.
- **Quality bar:** a piece ships only with a stated throughline, a declared register, and observed tool output from the final draft. Self-assessment without tool output is not evidence.

## 2. Task Triage & SDD × BSSN Gate

### 2.1 BSSN (simplicity principle)

**BSSN = Best Simple System for Now** — the simplest viable solution that meets current, evidenced needs without speculative abstraction.

In Eloquence terms: one throughline, one register, one surface. Do not build a new target, a new persona register or a new FSM law when an existing target in `../targets/` plus a register in the persona registry covers the request. Add structure only when a failed audit proves the current one is insufficient.

### 2.2 Blast-radius / risk triage (separate from BSSN)

| Task Tier | Surface & Scope | Required Gate |
| :--- | :--- | :--- |
| **Tier 1 — Prose Polish / BLUF Memo** | Email, memo, README, social post | Diátaxis quadrant (if docs) + Williams/Orwell pass + `eloquence-engine audit`. |
| **Tier 2 — Long-Form / Target Surface** | Manuscript, editorial_corpus article, TED-style talk | Load `../targets/<slug>/`, persona register, run `tqr orthography check --profile strict-2026` + `eloquence-engine chain`. |
| **Tier 3 — Rhetorical Architecture** | New target, 7-Law FSM change, Hansard pipeline | `spec.md` approval + Triad Attestation + engine `pytest` + domain `../tests/`. |

Risk rises with audience reach (public > executive > peer) and irreversibility (published, printed, broadcast). A editorial_corpus article or a LinkedIn post under `contributor` is public and hard to retract: treat it as Tier 2 minimum.

### 2.3 SDD gating

- **1-turn fix (no spec):** polishing an existing text, fixing calques, tightening a README section. Run audit, deliver.
- **`spec.md` + `plan.md` + `tasks.md` required:** new target surface, new persona register, change to `rules/eloquence_rules_catalog.json` (`ELQ-R001..R144`), changes to linters in `../scripts/`, multi-surface campaigns (>3 artifacts sharing one throughline).

### 2.4 Exclusion rule

Machine-to-machine payloads (`JSON`, `YAML`, `QUIPU/2.0`, SQL, raw diffs) are excluded from rhetorical humanization. Apply `ASD-STE100` (`eloquence-engine ste100`) or strict schema formatting instead.

## 3. Core Methodologies & Mental Models

1. **Diátaxis Documentation Architecture:** split docs by orientation (**Study** vs **Work**) and mode (**Action** vs **Cognition**):
   - **Tutorials** (Study + Action): safe guided lessons that build confidence.
   - **How-to Guides** (Work + Action): goal-oriented recipes for practitioners.
   - **Reference** (Work + Cognition): dry lookup of APIs, flags, schemas.
   - **Explanation** (Study + Cognition): context, *why*, trade-offs.
   - Never mix quadrants on one page.
2. **Joseph Williams — *Style: Lessons in Clarity and Grace*:** characters (actors) as grammatical subjects, actions as verbs (*"an investigation was conducted"* → *"we investigated"*); old-to-new information flow, new and complex material in the stress position at sentence end.
3. **George Orwell's 6 Rules (*Politics and the English Language*, 1946):**
   - (1) No metaphor, simile or figure you are used to seeing in print.
   - (2) No long word where a short one will do.
   - (3) If you can cut a word, cut it.
   - (4) No passive where the active works.
   - (5) No foreign phrase, scientific word or jargon if an everyday equivalent exists.
   - (6) Break any rule sooner than say anything outright barbarous.
4. **Olena Kurylo — Ukrainian literary syntax & anti-calque discipline:** active verbal predicates over passive-nominal calques; idiomatic case and preposition governance per *Uvahy do suchasnoï ukraïns'koï literaturnoï movy* (1920s). Operational rules: [`../rules/09-ukrainian-latinitas-euphony-and-antikantselearyt.md`](../rules/09-ukrainian-latinitas-euphony-and-antikantselearyt.md).
5. **Quintilian's 5 Canons & Aristotle's proofs:** **Inventio → Dispositio → Elocutio → Memoria → Pronuntiatio/Actio** (`125–145` WPM, 4 pause types, *Chironomia*); *ethos / pathos / logos* as the three modes of proof. See [`../rhetoric_canons/README.md`](../rhetoric_canons/README.md), [`../delivery/README.md`](../delivery/README.md).
6. **Nancy Duarte — *Resonate*:** oscillate between **"What is"** (current friction) and **"What could be"** (transformed future), ending with a clear call to action.
7. **ASD-STE100 boundary:** controlled English for procedures (`<= 20` words procedural, `<= 25` descriptive, one instruction per sentence). Used for runbooks and wire-adjacent docs, never for living prose. See [`../rules/12-academic-editorial-and-controlled-technical-prose.md`](../rules/12-academic-editorial-and-controlled-technical-prose.md).

### 3.1 Surface & Register Calibration Matrix (`contributor` Voice-DNA)

Source of truth: [`../personas/contributor/contributor_style_registry.json`](../personas/contributor/contributor_style_registry.json) (siblings: `.jsonl` 459 flat records for Rust `editorial_corpus_audit_style_fast`, sealed `.quipu`), with [`phrasebook_and_lexicon.md`](../personas/contributor/phrasebook_and_lexicon.md) and [`platform_playbooks.md`](../personas/contributor/platform_playbooks.md). Spec: [`../personas/contributor/README.md`](../personas/contributor/README.md).

| Register | Primary Audience | Mandate | Mean sent. (w) |
| :--- | :--- | :--- | :---: |
| `blog_social` | LinkedIn / Medium practitioners | Short paragraphs, concrete hook, Duarte contrast, first-person empirical stance. | 14.04 |
| `popular` | Broad readership | Vivid analogies, active verbs, accessible terms; 70% short sentences. | 8.15 |
| `pop_science` | Educated readership | Evidence-backed synthesis, named sources. | 11.57 |
| `scientific_research` | Researchers & reviewers | IMRaD clarity, hedged uncertainty, zero hype. | 11.54 |
| `scientific_academic` | Journals & monographs | Formal register, Kurylo syntax, strict citations. | 11.30 |
| `encyclopedic_editorial_corpus` | editorial_corpus readers | NPOV, dense parenthetical glosses, orthography 2026, DSTU 8302:2015. | 18.41 |

Invariants across registers: burstiness CV `0.99–1.16`, em-dash and parenthetical precision, `ai_slop_score = 0.0`, `ru -> uk` transduction (`danyy` → `tsey`, `yavlyayetsya` → `ye`, `na protyazi` → `protyahom`).

### 3.2 Diátaxis Quadrant Guardrails

- **Tutorials:** no deep architecture inline; lead the learner to a working result.
- **How-to Guides:** assume baseline competence; only steps that solve the task.
- **Reference:** neutral and complete; no narrative, no tutorials.
- **Explanation:** clarify *why* and trade-offs; no installation recipes.

## 4. Deterministic Execution & Diagnostic Workflow

1. **7-Axis Calibration:** lock Domain, Audience, Intent, Surface (`../targets/`), Register (§3.1), Language (`uk`/`en`), Constraint (`ASD-STE100` vs living prose). `eloquence-engine plan --audience <a> --intent <i> --domain <d> --target <t> --json` returns the blueprint.
2. **Structural pass (macro):** Diátaxis purity for docs, Duarte/Quintilian *Dispositio* for talks and essays; formal-logic integrity per [`../logic/README.md`](../logic/README.md) (MECE division, no fallacies). `eloquence-engine fsm --file draft.md --target rfc_adr_memo --json` checks the 7-Law Rhetorical FSM.
3. **Syntactic & lexical pass (micro):** Williams, Orwell, Kurylo; for editorial_corpus load [`../targets/encyclopedic_article/editorial_corpus/`](../targets/encyclopedic_article/editorial_corpus/README.md) antipatterns and collocations.
4. **Automated audit (all must pass on the final draft):**
   - `eloquence-engine audit --file draft.md --target <t> --audience <a> --language uk --json`
   - `tqr orthography check --file draft.md --profile strict-2026 --json` (Ukrainian)
   - `python ../scripts/human_prose_linter.py --file draft.md --lang uk --profile editorial_corpus --json` (profiles: `oreilly, editorial_corpus, kr, pragprog, nostarch, ste`; add `--protect-term` per domain term)
   - `python ../scripts/target_linter.py --target <slug> --file draft.md --language uk`
   - Talks / micro-stories: `python ../scripts/ted_story_linter.py --file talk.md`
5. **5-Whys circuit breaker:** if the audit fails 3 consecutive passes on register mismatch or nominalization density, stop. Diagnose the structural cause (wrong quadrant, missing throughline, wrong register) and restructure before re-editing sentences.

### 4.1 Pre-Delivery Polish Checklist

- [ ] One-sentence throughline (`<= 20` words) anchors opening and closing.
- [ ] Diátaxis quadrant (if docs) is pure.
- [ ] Williams pass: actors as subjects, actions as verbs, old-to-new flow.
- [ ] Orwell pass: dead metaphors, passive bloat, needless words cut.
- [ ] Ukrainian: Kurylo syntax, euphony (`u/v`, `i/y`), `orthography --profile strict-2026` clean.
- [ ] `human_prose_linter.py` and `eloquence-engine audit` report zero banned slop markers; numbers, negations, URLs and code preserved.

## 5. Domain Tooling, ACI & Resource/Concurrency Selection

Interpreter: `PY=python3`, cwd `~/.config/tqr`; `tqr` = `$PY -m tqr`.

### 5.1 `eloquence-engine` (OSS, entry `eloquence_engine.cli:main`)

Subcommands: `plan, audit, polish, ste100, fsm, chain, svg, locales, catalog, benchmark, rules, mcp`.

- `eloquence-engine chain --file draft.md --audience <a> --intent <i> --target <t> --json` — 6-stage deterministic pipeline.
- `eloquence-engine polish --file draft.md --language uk --json` — strip slop openers/closers deterministically.
- `eloquence-engine ste100 --file runbook.md --mode procedural --json` — ASD-STE100 Issue 9 check.
- `eloquence-engine rules --surface <t> --intent <i> --audience <a> --json` — select rhetorical rules.
- `eloquence-engine svg --file draft.md` — audit scorecard; `benchmark --iterations 200` — Rust vs Python.
- `eloquence-engine mcp` — stdio JSON-RPC MCP server.

**MCP tool count = 11 (source-verified).** `src/eloquence_engine/mcp_server.py` registers `eloquence_plan, eloquence_audit, eloquence_polish, eloquence_ste100, eloquence_fsm, eloquence_chain, eloquence_svg, eloquence_locales, eloquence_catalog, eloquence_benchmark, eloquence_rules`; `docs/spec.md` §6 agrees. The "10 MCP Tools" in `../ccm/README.md`, `../README.md` and `../architecture/` is stale doc drift (v2.1.0 count before `eloquence_rules`). The domain router also cites engine `v2.3.0`; `pyproject.toml` reads `2.4.0`.

### 5.2 `tqr` CLI

- `tqr eloquence {plan,audit,polish,locales,catalog,search_books,ground_worldview,benchmark,ste100,fsm,chain,triad_attest,memory_palace,rules,preserve} [--text|--file] [--audience] [--intent] [--domain] [--target] [--language] [--json]` (15 actions; Python API `TqrClient().eloquence`).
- `tqr eloquence preserve` — semantic-preservation check (numbers, negations) after a rewrite; `triad_attest` — Tier 3 attestation.
- `tqr eloquence ground_worldview` — fact grounding against `../worldview/` (`165,033` FTS5 records: editorial_corpus XML, editorial_corpus Dictionary, 26 TRG).
- `tqr orthography check --file draft.md --profile strict-2026 --json` (also `--fix`, `rule --rule-code C`, `section_lookup --section N`).
- `tqr convergence verify --anchor A --candidate C --max-expansion-ratio 1.15 --json` — drift guard after heavy rewrites (owned by `domain:linguistics`).

### 5.3 Domain assets

- Persona API: `tqr.eloquence.personas` (`load_persona_registry`, `get_eloquence_audit_kwargs`, `get_rostra_review_profile`, `score_voice_similarity`).
- **Rules:** [`../rules/README.md`](../rules/README.md), `../rules/eloquence_rules_catalog.json` (`ELQ-R001..R144`, `RB-01..RB-12`; extended in v3.5.0 to `ELQ-R001..R168`, `RB-01..RB-14` with storytelling/dramaturgy and ISO 24495/faceted IA).
- Memory: [`../memory/README.md`](../memory/README.md), `../scripts/mnemonic_palace_engine.py`; knowledge: `../scripts/eloquence_knowledge_engine.py`.
- Architecture & benchmark: [`../architecture/competitive_benchmark_and_v3_2_upgrade_report.md`](../architecture/competitive_benchmark_and_v3_2_upgrade_report.md).
- Companion tools: `pause-effect` (delivery beats), `rostra` (review profile).

### 5.3.1 v3.5.0 Additive Subsystems, Library FTS5 & Standards

The v3.5.0 upgrade extends `domain:eloquence` additively without altering any existing v3.4 contracts:

- **Unified Library FTS5 & 7-Facet Corpus (`domains/eloquence/library/`):** `var/indexes/eloquence_library_fts.db` (`CAT-01..CAT-16`, text-only corpus; audio/video files strictly excluded) queried via `../scripts/eloquence_knowledge_engine.py search-library|list-facets` and bridged to `worldview/` in [`../worldview/corpus_concept_grounding_bridge.md`](../worldview/corpus_concept_grounding_bridge.md).
- **Extended Subsystems:** `domains/eloquence/communication/` (Luhmann systems, discourse/semiotics, interpersonal dialogue), `domains/eloquence/theory/` (Groupe μ, Mel'čuk MTT, narrative dramaturgy, tropes/hermeneutics), `domains/eloquence/runbooks/` (4 executable production/audit runbooks), `domains/eloquence/playbooks/` (dramaturgy selection matrix & multi-surface throughline campaign), and `domains/eloquence/ccm/standards/` (5 L3 standards including ISO 24495-1:2023 / ISO 24495-2:2025 and `EditionAndFreshnessGuard`).
- **Sibling Methodologies:** [`storytelling-and-screenwriting-craft.md`](storytelling-and-screenwriting-craft.md), [`discourse-semiotics-and-meaning-text.md`](discourse-semiotics-and-meaning-text.md), and [`forensic-rhetoric-and-dispute-art.md`](forensic-rhetoric-and-dispute-art.md).
- **17 Canonical Target Surfaces & 168 Rules:** Materialized extended targets (`personal_note`, `executive_brief`, `legal_forensic_brief` with ISO 24495-2 & *Status Causae*), catalog aliases (`blog_article`, `pop_science_article`, `scientific_paper`), and `RB-13..RB-14` (`ELQ-R145..R168`).
- **Engine & MCP Tooling (`v3.5.0`):** `eloquence-engine v2.5.0` (`11` engine MCP tools) paired with `2` TQR library MCP tools (`tqr_eloquence_library_search`, `tqr_eloquence_check_freshness`).

### 5.4 Resource & Execution Mode Matrix

| Workload | Mode | Guardrail |
| :--- | :--- | :--- |
| Short memo / README polish | Direct Diátaxis + Williams + Orwell pass, sequential | `eloquence-engine audit` before delivery. |
| Multi-surface campaign | Parallel subagents, one locked throughline | Register parity per surface; one verifier subagent. |
| Ukrainian scholarly / editorial_corpus prose | Sequential Kurylo + `orthography` + `rostra` | Zero calques; `strict-2026` clean. |
| Speech / TED-style talk | Quintilian + Duarte sparkline + `pause-effect` | `125–145` WPM, explicit pause beats, `ted_story_linter.py` pass. |

Single-piece rhetorical sculpting stays sequential: parallel editors on one text fracture the voice.

## 6. Output Contract & Traceability

Every `domain:eloquence` deliverable carries:

1. **Throughline:** one sentence, `<= 20` words.
2. **Axis tag:** Audience, Intent, Surface, Register, Language, Diátaxis quadrant (docs).
3. **Audit attestation:** `eloquence-engine audit` + `human_prose_linter.py` + `orthography` (Ukrainian) output from the final draft.
4. **Delivery markup (speeches):** pause markers, target WPM, *What-Is / What-Could-Be* beats.
5. **Verification evidence:** exact commands and observed results.

```text
SDD check -> Tier 1 polish | no spec required (BSSN: existing target + register cover it)
Spec artifact -> n/a  (or path to spec.md for Tier 3)
Diagnose -> nominalization density high in §2; register drift blog_social -> scientific_academic
Why -> draft reused a journal abstract as a LinkedIn hook
Pattern -> Williams character/action rewrite + Duarte What-is opener
Verify -> eloquence-engine audit --json: slop=0; orthography strict-2026: 0 errors; human_prose_linter: PASS
Lesson -> lock register in step 1 against contributor_style_registry.json before drafting
```

### 6.1 Cross-Domain Handoff Contracts

| Domain | Boundary | Required Artifact |
| :--- | :--- | :--- |
| `domain:editorial_corpus` | Encyclopedic factuality, `encyclopedic_editorial_corpus` surface | NPOV prose + `orthography` clean pass |
| `domain:linguistics` | `ASD-STE100`, orthography, Markov drift ([`../../linguistics/ccm/README.md`](../../linguistics/ccm/README.md)) | Zero calques + euphony + `convergence verify` |
| `domain:ideation` | Metaphors, *Agudeza* analogies, ideation_core framing | Concrete imagery anchored in mechanism |
| `domain:leadership` | LinkedIn / Medium positioning (`contributor`) | Throughline + `blog_social` calibration |
| `domain:decision_making` | `ASD-STE100` wire → Human Hansard | `Eloquence v3.4 + orthography` attested output |

## 7. Failure Taxonomy & Anti-Patterns

| Failure Mode | Symptom | Prevention / Recovery |
| :--- | :--- | :--- |
| `ELQ-F01` Diátaxis Quadrant Bleed | Tutorial steps, API tables and architecture essay on one page | Split into quadrant-pure documents linked by intent. |
| `ELQ-F02` Nominalization Swamp | *"implementation of", "utilization of"* + weak verbs | Williams character-subject / action-verb rewrite. |
| `ELQ-F03` Bureaucratic Calque (UK) | *"yavlyayetsya"*, *"pryynyattya uchasti"*, *"danyy"* | Kurylo syntax, RB-09, `orthography --profile strict-2026`. |
| `ELQ-F04` Pitch Over Gift | Superlatives, vague hype, no audience pain | Ground in Duarte *What-Is* and concrete evidence. |
| `ELQ-F05` Missing Throughline | Sections with no shared spine | Write the throughline before *Dispositio*. |
| `ELQ-F06` Register Mismatch | Social idioms in `scientific_academic` / `encyclopedic_editorial_corpus` | Lock register against the persona registry in step 1. |
| `ELQ-F07` Synthetic Prose Fingerprint | Chatbot openers, «ne prosto X, a Y», inflated significance | RB-10 firewall + `eloquence-engine polish` + linter re-run. |
| `ELQ-F08` Semantic Loss in Polish | Numbers, negations or terms changed by rewrite | `tqr eloquence preserve`; `--protect-term`; diff against source. |
| `ELQ-F09` Stale Count Citation | Quoting "10 MCP tools" or old engine version | Cite `mcp_server.py` (11 tools) and `pyproject.toml`. |
| `ELQ-F10` Over-Engineering (anti-BSSN) | New target/register for a one-off post | Reuse existing `../targets/` slug and register. |

## 8. Canonical Primary Sources & Citations

- **Diátaxis — Compass:** https://diataxis.fr/compass/ — Action/Cognition × Acquisition/Application decision tool.
- **Diátaxis — Start here:** https://diataxis.fr/start-here/ — four documentation types in five minutes.
- **Vale — Styles:** https://vale.sh/docs/styles — prose-linting rule packages; existence checks: https://vale.sh/docs/checks/existence
- **ASD-STE100 — About STE:** https://www.asd-ste100.org/about.html — Simplified Technical English specification (Issue 9).
- **Aristotle — *Rhetoric* (W. Rhys Roberts transl.):** http://classics.mit.edu/Aristotle/rhetoric.html
- **Quintilian — *Institutio Oratoria* (H. E. Butler, Loeb):** https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Quintilian/Institutio_Oratoria/home.html
- **George Orwell — *Politics and the English Language* (1946):** https://www.orwellfoundation.com/the-orwell-foundation/orwell/essays-and-other-works/politics-and-the-english-language/
- **Plain Language Guides (Digital.gov / GSA):** https://digital.gov/guides/plain-language — successor to the Federal Plain Language Guidelines.
- **TEDx Organizer Guide — Select ideas and speakers:** https://www.ted.com/tedx/organizer-guide/select-ideas-and-speakers
- **Nancy Duarte — *Resonate*:** https://www.duarte.com/resources/books/resonate/
- **Olena Kurylo — Internet Encyclopedia of Ukraine:** https://www.encyclopediaofukraine.com/display.asp?linkpath=pages%5CK%5CU%5CKuryloOlena.htm
- **Olena Kurylo — biography:** https://en.wikipedia.org/wiki/Olena_Kurylo
- **Institute of the Ukrainian Language, NASU — history (IUNM 1921 lineage):** https://iul-nasu.org.ua/pro-instytut/istoriya-instytutu.html
- **Joseph M. Williams — *Style: Lessons in Clarity and Grace*** (print; University of Chicago lineage).

Internal: [`../ccm/README.md`](../ccm/README.md) · [`../rules/10-anti-ai-slop-and-synthetic-prose-firewall.md`](../rules/10-anti-ai-slop-and-synthetic-prose-firewall.md) · [`../personas/contributor/VERIFICATION_AND_ATTESTATION.md`](../personas/contributor/VERIFICATION_AND_ATTESTATION.md) · [`../standards/overview.md`](../standards/overview.md) · [`../practices_and_examples/README.md`](../practices_and_examples/README.md)
