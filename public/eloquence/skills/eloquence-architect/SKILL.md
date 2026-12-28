---
type: Skill
name: eloquence-architect
title: "Eloquence Architect"
description: "Fundamental final human-presentation layer of TQR & agy. Crafts, edits, proofreads, and reviews human-facing outputs across 8 usage domains, 8 audience archetypes, 8 intents, 17 target surfaces (including encyclopedic_article), 4 live interpersonal modes, 8 rhetorical canons, and"
status: draft
tags: [tqr, skill, eloquence]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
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
    - 
    - 
    - 
    - 
    - 
    - 
    - 
    -  '
    - 
    - 
    - 
    - email
    - slack
    - linkedin-story
    - article
    - book
    - research
    - encyclopedic-article
    -  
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
    - domains/eloquence/architecture/final_dual_role_review_and_domain_decisions.md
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
    - domains/eloquence/personas/maintainer/domain_style_registry.json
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

> **Machine-Only Exclusion:** Never apply prose rhythm, metaphor, or rhetorical rewriting to machine-to-machine wire formats (`.quipu`, `.qloom`, `.ContextCodec`, JSON-RPC, Protobuf, SQL, or raw CLI telemetry).

## 1. Unified 7-Axis Routing Architecture

Resolve all 7 axes before drafting or editing (`domains/eloquence/architecture/master_taxonomy_and_routing_matrix.md`):

| Axis | Coverage | Where to JIT-Read |
| :--- | :--- | :--- |
| **1. Usage Domains (8)** | `engineering_it`, `science_encyclopedia`, `executive_strategy`, `negotiation_conflict`, `legal_forensic`, `public_media`, `personal_mentorship`, `pedagogy_training` | [`architecture/master_taxonomy_and_routing_matrix.md`](../../architecture/master_taxonomy_and_routing_matrix.md) |
| **2. Audience & Relationship (8)** | `close_friend`, `peer_colleague`, `executive_board`, `client_stakeholder`, `scientific_reviewer`, `general_web_reader`, `conference_audience`, `self_notes` | [`architecture/master_taxonomy_and_routing_matrix.md`](../../architecture/master_taxonomy_and_routing_matrix.md) |
| **3. Intent & Goal (8)** | `inform_explain`, `persuade_decide`, `negotiate_align`, `defend_rebut`, `inspire_storytell`, `instruct_guide`, `review_critique`, `synthesise_research` | [`architecture/master_taxonomy_and_routing_matrix.md`](../../architecture/master_taxonomy_and_routing_matrix.md) |
| **4. Surfaces & Modes** | **17+1 targets** (`17` catalog surfaces + `book`) · **4 live modes** (`dialogue`, `negotiation`, `debate_qa`, `facilitation`) · **4 task modes** (`write`, `edit`, `proofread`, `review`) | [`targets/README.md`](../../ccm/README.md) · [`editing/README.md`](../../ccm/README.md) |
| **5. 5+3 Rhetorical Canons** | *Inventio, Dispositio, Elocutio, Memoria, Pronuntiatio/Actio* + *Kairos, Imitatio, Vir Bonus* (Quintilian 68-term `LA↔UK↔EN` + Kyiv-Mohyla Prokopovych & Dovhalevskyi) | [`rhetoric_canons/README.md`](../../monograph/03_quintilian_canons.md) · [`delivery/README.md`](../../delivery/README.md) · [`memory/README.md`](../../memory/README.md) |
| **6. Factual & Linguistic Grounding** | `worldview/` (`165,033` deduplicated FTS5 entries: primary encyclopedic XML > lexical dictionaries > 26 reference corpora), `logic/` (20 textbooks), `editing/` (31 manuals), `linguistics/` (47 Izbornyk works + euphony) | [`worldview/README.md`](../../ccm/README.md) · [`logic/README.md`](../../logic/README.md) · [`linguistics/README.md`](../../linguistics/README.md) |
| **7. Visual Formatting & Conclusions** | `Evidence -> Mechanism -> Human Takeaway / Decision`, prose vs table vs list selection, `<= 95` words/paragraph, Provost cadence `sigma >= 2.8–4.0` | [`architecture/human_presentation_and_formatting_laws.md`](../../architecture/human_presentation_and_formatting_laws.md) |

## 2. 14 Rulebooks (`168` Rules), Subordinate Skills & Corpus

- **14 Modular Rulebooks (`ELQ-R001..ELQ-R168`):** Routed JIT via [`domains/eloquence/rules/README.md`](../../rules/eloquence-governance.md) (`RB-01..RB-14`, mined from `CAT-01..CAT-16` Communication Science & local-vault corpus and `128` anti-AI-slop Markdown files).
- **Subordinate & Specialized Skills:**
  - [`eloquence-forensic-debate`](../eloquence-forensic-debate/SKILL.md) (`RB-01..03`) · [`eloquence-negotiation-dialogue`](../eloquence-negotiation-dialogue/SKILL.md) (`RB-05`)
  - [`eloquence-story-keynote`](../eloquence-story-keynote/SKILL.md) (`RB-04,08,11`) · [`eloquence-persuasive-copy`](../eloquence-persuasive-copy/SKILL.md) (`RB-06,07`)

See [Full Deep Reference](references/eloquence-architect-deep-reference.md) for the complete unabridged specification.
