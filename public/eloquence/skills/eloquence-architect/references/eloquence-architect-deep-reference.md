---
type: Skill
name: eloquence-architect
description: Fundamental final human-presentation layer of TQR & agy. Crafts, edits, proofreads, and reviews human-facing outputs across 8 usage domains, 8 audience archetypes, 8 intents, 17 target surfaces (including encyclopedic_article), 4 live interpersonal modes, 8 rhetorical canons, and a fast Python + Rust C-ABI engine.
skill_kind: workflow
freedom: medium
version: 3.6.0
status: stable
tags:
  - tqr
  - eloquence
  - human-presentation
  - rhetoric
  - ted
  - storytelling
  - persuasion
  - negotiation
  - dialogue
  - editing
  - logic
  - memory
  - pronuntiatio
  - linguistics
  - anti-slop
ccm_layer: eloquence
tqr_version: '2027.01.03'
generated:
  by: agent:antigravity
  at: '2026-11-28T23:54:00Z'
verified:
  - by: human:maintainer
    at: '2026-11-29T23:05:00Z'
stale_after: '2027-05-29'
---

# Eloquence Architect

## 📐 TQR Concept Contract

```yaml
routing:
  when:
    - eloquence
    - human-presentation
    - ted
    - speech
    - rhetoric
    - oratory
    - storytelling
    - persuasion
    - negotiation
    - debate
    - dialogue
    - argumentation
    - logic
    - editing
    - proofreading
    - review
    - memory-palace
    - pronuntiatio
    - euphony
    - humanizer
    - anti-slop
    - krasnomovstvo
    - rytoryka
    - peremovyny
    - dialoh
    - redahuvannya
    - lohika
    - mylozvuchnist
    - palats pam'yati
    - vyholoshennya
    - inventsiya
    - dyspozytsiya
    - email
    - slack
    - linkedin-story
    - article
    - book
    - research
    - encyclopedic-article
    - entsyklopedychna stattya
    - presentation
    - website
    - github-readme
    - rfc
    - runbook
  reads:
    - okf/standards/human-presentation-eloquence.md
    - domains/eloquence/README.md
    - domains/eloquence/ccm/README.md
    - domains/eloquence/architecture/README.md
    - domains/eloquence/architecture/competitive_benchmark_and_v3_2_upgrade_report.md
    - domains/eloquence/architecture/final_dual_role_review_and_ideation_core_decisions.md
    - domains/eloquence/architecture/master_taxonomy_and_routing_matrix.md
    - domains/eloquence/architecture/human_presentation_and_formatting_laws.md
    - domains/eloquence/practices_and_examples/README.md
    - domains/eloquence/targets/README.md
    - domains/eloquence/rhetoric_canons/README.md
    - domains/eloquence/delivery/README.md
    - domains/eloquence/memory/README.md
    - domains/eloquence/linguistics/README.md
    - domains/eloquence/worldview/README.md
    - domains/eloquence/editing/README.md
    - domains/eloquence/logic/README.md
    - domains/eloquence/rules/README.md
    - domains/eloquence/references/communication_science_corpus_registry.md
    - domains/eloquence/personas/contributor/contributor_style_registry.json
    - okf/standards/asd-ste100.md
    - skills/asd-ste100/SKILL.md
    - skills/human-prose-craft/SKILL.md
  never_load:
    - okf/ccm-playbook.md
  tools: [read_file, write_file, edit_file, run_command, tqr_eloquence]
  computations:
    - domains/eloquence/scripts/sync_communication_library.py
    - domains/eloquence/scripts/eloquence_knowledge_engine.py
    - domains/eloquence/scripts/mnemonic_palace_engine.py
    - domains/eloquence/scripts/ingest_rhetoric_and_litopys_canon.py
    - domains/eloquence/scripts/target_linter.py
    - domains/eloquence/scripts/human_prose_linter.py
    - domains/eloquence/scripts/ted_story_linter.py
  artifact: optional
```

# Skill: Eloquence Architect (`v3.6.0`)

**Role in TQR & Antigravity (`agy`):** `eloquence` is the **fundamental final human-presentation and representation layer** for every AI, LLM, ML, or agentic workflow whose output will be read **exclusively by humans** — from close friends and colleagues to executives, scientific reviewers, website visitors, social readers, technical docs, books, research reports, memos, emails, and notes.

```mermaid
flowchart LR
    CTX["7-Axis Context (Domain, Audience, Intent, Surface)"] --> PLAN["compose_human_blueprint()"]
    PLAN --> GROUND["Orbital Grounding (Worldview, Logic, Editing, Linguistics, Memory)"]
    GROUND --> POLISH["polish_prose() + Draft"]
    POLISH --> RUST["Rust C-ABI Audit (libeloquence_rs.so, 10+ Locales)"]
    RUST --> OUT["Human-Ready Output"]
```

> **Machine-Only Exclusion:** Never apply prose rhythm, metaphor, or rhetorical rewriting to machine-to-machine wire formats (`.quipu`, `.qloom`, `.convergence_engine`, JSON-RPC, Protobuf, SQL, or raw CLI telemetry).

## 1. Unified 7-Axis Routing Architecture

Resolve all 7 axes before drafting or editing (`domains/eloquence/architecture/master_taxonomy_and_routing_matrix.md`):

| Axis | Coverage | Where to JIT-Read |
| :--- | :--- | :--- |
| **1. Usage Domains (8)** | `engineering_it`, `science_encyclopedia`, `executive_enterprise_ops`, `negotiation_conflict`, `legal_forensic`, `public_media`, `personal_mentorship`, `pedagogy_training` | [`architecture/master_taxonomy_and_routing_matrix.md`](../../domains/eloquence/architecture/master_taxonomy_and_routing_matrix.md) |
| **2. Audience & Relationship (8)** | `close_friend`, `peer_colleague`, `executive_board`, `client_stakeholder`, `scientific_reviewer`, `general_web_reader`, `conference_audience`, `self_notes` | [`architecture/master_taxonomy_and_routing_matrix.md`](../../domains/eloquence/architecture/master_taxonomy_and_routing_matrix.md) |
| **3. Intent & Goal (8)** | `inform_explain`, `persuade_decide`, `negotiate_align`, `defend_rebut`, `inspire_storytell`, `instruct_guide`, `review_critique`, `synthesise_research` | [`architecture/master_taxonomy_and_routing_matrix.md`](../../domains/eloquence/architecture/master_taxonomy_and_routing_matrix.md) |
| **4. Surfaces & Modes** | **17+1 targets** (`17` catalog surfaces + `book`) · **4 live modes** (`dialogue`, `negotiation`, `debate_qa`, `facilitation`) · **4 task modes** (`write`, `edit`, `proofread`, `review`) | [`targets/README.md`](../../domains/eloquence/targets/README.md) · [`editing/README.md`](../../domains/eloquence/editing/README.md) |
| **5. 5+3 Rhetorical Canons** | *Inventio, Dispositio, Elocutio, Memoria, Pronuntiatio/Actio* + *Kairos, Imitatio, Vir Bonus* (Quintilian 68-term `LA↔UK↔EN` + Kyiv-Mohyla Prokopovych & Dovhalevskyi) | [`rhetoric_canons/README.md`](../../domains/eloquence/rhetoric_canons/README.md) · [`delivery/README.md`](../../domains/eloquence/delivery/README.md) · [`memory/README.md`](../../domains/eloquence/memory/README.md) |
| **6. Factual & Linguistic Grounding** | `worldview/` (`165,033` deduplicated FTS5 entries: editorial_corpus XML > Slovnyk-2015 > 26 TRH), `logic/` (20 textbooks), `editing/` (31 manuals), `linguistics/` (47 Izbornyk works + euphony) | [`worldview/README.md`](../../domains/eloquence/worldview/README.md) · [`logic/README.md`](../../domains/eloquence/logic/README.md) · [`linguistics/README.md`](../../domains/eloquence/linguistics/README.md) |
| **7. Visual Formatting & Conclusions** | `Evidence -> Mechanism -> Human Takeaway / Decision`, prose vs table vs list selection, `<= 95` words/paragraph, Provost cadence `sigma >= 2.8–4.0` | [`architecture/human_presentation_and_formatting_laws.md`](../../domains/eloquence/architecture/human_presentation_and_formatting_laws.md) |

## 2. 14 Rulebooks (`168` Rules), Subordinate Skills & Corpus

- **14 Modular Rulebooks (`ELQ-R001..ELQ-R168`):** Routed JIT via [`domains/eloquence/rules/README.md`](../../domains/eloquence/rules/README.md) (`RB-01..RB-14`, mined from `CAT-01..CAT-16` Communication Science & offline_intake corpus and `128` anti-AI-slop Markdown files).
- **Subordinate & Specialized Skills:**
  - [`eloquence-forensic-debate`](../eloquence-forensic-debate/SKILL.md) (`RB-01..03`) · [`eloquence-negotiation-dialogue`](../eloquence-negotiation-dialogue/SKILL.md) (`RB-05`)
  - [`eloquence-story-keynote`](../eloquence-story-keynote/SKILL.md) (`RB-04,08,11`) · [`eloquence-persuasive-copy`](../eloquence-persuasive-copy/SKILL.md) (`RB-06,07`)
  - [`eloquence-ukrainian-latinitas`](../eloquence-ukrainian-latinitas/SKILL.md) (`RB-09`) · [`eloquence-academic-editorial`](../eloquence-academic-editorial/SKILL.md) (`RB-12`)
  - [`eloquence-storytelling-dramaturgy`](../eloquence-storytelling-dramaturgy/SKILL.md) (`RB-13`, `ELQ-R145..R156`) · [`eloquence-discourse-and-text-expertise`](../eloquence-discourse-and-text-expertise/SKILL.md) (`RB-09,10`) · [`eloquence-plain-language-ia`](../eloquence-plain-language-ia/SKILL.md) (`RB-14`, `ELQ-R157..R168`)
  - Plus companion skills [`human-prose-craft`](../human-prose-craft/SKILL.md) (`RB-10`, `v1.2.0`) and [`asd-ste100`](../asd-ste100/SKILL.md) (`v1.1.0`).
- **Library & Practices:** All primary books (`.pdf`/`.epub`/`.djvu`) and synchronized Markdown (`markdown/`) live in `${USER_HOME}/ideation/literatura/Nauka spilkuvannya/` with Dual-Ledger registries (`communication_science_corpus_registry.md` + `communication_science_alphabetical_ledger.md`), 14 methodologies, and 10 bilingual `UK`/`EN` labs ([`practices_and_examples/README.md`](../../domains/eloquence/practices_and_examples/README.md)).

## 3. Fast Python + Rust C-ABI Package, MCP, SDK, CLI & FastAPI

Use the `tqr` package (`from tqr import TqrClient`) or standalone `eloquence-engine v2.5.0` (`Python` + zero-dependency `Rust cdylib` `libeloquence_rs.so`, featuring `ASD-STE100`, `ISO 24495` plain-language checks, `7-Law Rhetorical FSM`, `6-Stage Tool Chain`, `Triad Attestation`, and `11 MCP Tools`):

```python
from tqr import TqrClient

client = TqrClient()
blueprint = client.eloquence.plan(
    audience="executive_board",
    intent="persuade_decide",
    target_surface="rfc_adr_memo",
    usage_domain="executive_enterprise_ops",
    language="uk",
)
audit = client.eloquence.audit(draft_text, target_surface="rfc_adr_memo", audience="executive_board")
books = client.eloquence.search_books("perehovory", min_hearts=2)
facts = client.eloquence.ground_worldview("rytoryka")
```

- **CLI:** `tqr eloquence plan|audit|polish|rules|preserve|ste100|fsm|chain|triad_attest|memory_palace|catalog|search_books|ground_worldview|benchmark` (or `eloquence-engine ...`)
- **Battery:** `tqr battery run eloquence`
- **MCP Tool:** `tqr_eloquence` (15 actions), `tqr_eloquence_library_search`, `tqr_eloquence_check_freshness` (plus standalone 11-tool `eloquence-engine-mcp`)
- **FastAPI Endpoints:** `POST /api/v1/eloquence/plan`, `/audit`, `/polish`, `/rules`, `/preserve`, `/ste100`, `/fsm`, `/chain`, `/triad`, `/books/search`, `/worldview`, `/benchmark`, `GET /catalog`, `/locales`

### Context-Gated `ASD-STE100` Integration

ASD-STE100 Issue 9 ([`skills/asd-ste100/SKILL.md`](../asd-ste100/SKILL.md)) activates **only in English technical/operational contexts** via `resolve_ste100_policy()`:
- **Active (`Strict <= 20w` / `STE-Flavored <= 25w`):** `en` + `docs_runbook`, `rfc_adr_memo`, or `engineering_it` specs/instructions.
- **Automatically Disabled:** `uk`/non-EN prose, `speech`, `presentation`, `book`, `article`, `social_media_post`, `personal_note`, `close_friend`, `inspire_storytell`, `negotiate_align` (to preserve Provost burstiness `sigma`, imagery, and euphony).

## 4. Mandatory 4-Step Execution Workflow

1. **Resolve Context (Axes 1–4):** Call `TqrClient().eloquence.plan(...)` (or `tqr_eloquence(action="plan", ...)`), inspect `recommended_subskill` + `ste100_policy`, and JIT-read the target `rules.md` + `examples.md`.
2. **Ground & Structure (Axes 5–6):** Lock one **throughline** (`<= 15` words); verify facts via `ground_worldview` and proofs via `logic/`; use `mnemonic_palace_engine.py` + `MemPalace` (`compile_palace_to_aaak`) for speeches and long-form recall.
3. **Draft & Format (Axis 7):** Lead with concrete hook, scene, or BLUF decision; frame results as `Evidence -> Mechanism -> Human Takeaway / Decision`; use tables for parallel trade-offs and active voice throughout.
4. **Rust C-ABI Audit Gate:** Run `TqrClient().eloquence.audit(...)` (and `target_linter.py` / `human_prose_linter.py`) to verify zero AI-slop, zero Ukrainian *kantselyaryt* calques, zero `u/v`/`i/y` euphony clashes, and target cadence `sigma`.

## 5. Specialized Sub-Skill & Context-Gated `ASD-STE100` Routing Matrix

| Context / 7-Axis Trigger | Specialized Sub-Skill | `ASD-STE100` Gate |
| :--- | :--- | :---: |
| **EN `docs_runbook`, `engineering_it` + `instruct_guide` / `rfc_adr_memo`** | [`asd-ste100`](../asd-ste100/SKILL.md) | **Active** (`procedural` / `descriptive`) |
| **`science_encyclopedia`, `research`, `scientific_reviewer`** | [`eloquence-scientific-manuscript`](../eloquence-scientific-manuscript/SKILL.md) | **Disabled** (hedges are content) |
| **`encyclopedic_editorial_corpus` (`editorial_corpus`, Ukrainian editorial_corpus articles)** | [`targets/encyclopedic_article/editorial_corpus/README.md`](../../domains/eloquence/targets/encyclopedic_article/editorial_corpus/README.md) + `editorial_corpus_style_registry` MCP + `tqr battery run lint_editorial_corpus_style` + `contributor` 6-register Voice-DNA (`encyclopedic_editorial_corpus`) + `rostra` (`medium="editorial_board"`, `target_kind="encyclopedic_article"` via `audit_ste_bridge(..., target_surface="encyclopedic_article")`) | **Disabled** (pull `data/style_registry/cartridges/branch_<...>.quipu`, audit via `tqr.core_rs`) |
| **`executive_brief`, `executive_board`, BLUF decision ADRs** | [`eloquence-executive-memo`](../eloquence-executive-memo/SKILL.md) | **Disabled** (or `descriptive` RFC) |
| **`public_media`, `article`, `book`, `speech`, `inspire_storytell`** | [`eloquence-voice-ghostwriter`](../eloquence-voice-ghostwriter/SKILL.md) | **Disabled** (living cadence) |
| **`website`, `github_readme`, `email` + `persuade_decide`** | [`eloquence-persuasive-copy`](../eloquence-persuasive-copy/SKILL.md) | **Disabled** |
| **Ukrainian (`language="uk"`) prose & editing** | [`eloquence-ukrainian-euphony`](../eloquence-ukrainian-euphony/SKILL.md) | **Disabled** (EN-only standard) |
