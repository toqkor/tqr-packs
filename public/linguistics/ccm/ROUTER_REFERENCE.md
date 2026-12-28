---
type: Reference
title: "CCM — Linguistics Domain Router"
description: "L1 Cascade Context Mapping router for the linguistics domain: multi-lingual invariance, Markov drift convergence, CNL/ASD-STE100, Ukrainian orthography 2026, and bijective term glossaries."
tags: [tqr, ccm, domain, linguistics, cnl, ste100, orthography, glossary]
status: stable
generated: { by: "tqr:domain-scaffolder", at: "2026-12-07T06:20:00Z" }
verified: []
stale_after: "2027-06-07"
ccm_layer: domain
tqr_version: "2027.01.07"
---

# Linguistics Domain Router (`domain:linguistics`)

**Spine:** Multi-Lingual Invariance + Markov Convergence (`EXCEPT/UNLESS` AST, `P^2=P`, `L_cyc`) + `CNL / ASD-STE100` + Ukrainian orthography 2026 + Bijective Glossaries.

## 🧭 L1 Routing Table

| Intent / Task | Target Standard or Playbook | Layer | Focus |
| :--- | :--- | :---: | :--- |
| **Core Overview & Architecture** | [`standards/overview.md`](standards/overview.md) | L3 | Multi-lingual invariance, Markov drift (`P^2=P`, `L_cyc`), `EXCEPT/UNLESS` AST, `ASD-STE100`, orthography 2026, bijective glossaries. |
| **Domain Methodology & Agent Instructions** | [`../methodologies/agent_instructions_linguistics.md`](../methodologies/agent_instructions_linguistics.md) → [`../skills/linguistics-methodology/SKILL.md`](../skills/linguistics-methodology/SKILL.md) | L2 | Canonical 8-section methodology: `ASD-STE100`, ISO 704/1087 terminology, Ukrainian orthography, and back-translation invariance. |
| **Operational Workflows** | [`workflows/README.md`](workflows/README.md) | L3 | AST exception parsing, idempotent normalization loops, STE100/orthography gates, glossary bijection checks. |
| **MTT, Textology & Forensic Linguistics** | [`standards/melchuk_meaning_text_and_forensic_linguistics.md`](standards/melchuk_meaning_text_and_forensic_linguistics.md) | L3 | Melchuk ~60 Lexical Functions (MTT), Reiser critical textology, and Baranov forensic linguistic expertise. |
| **Ukrainian Historical Lexicography & Phraseology** | [`standards/ukrainian_historical_lexicography_and_phraseology.md`](standards/ukrainian_historical_lexicography_and_phraseology.md) | L3 | Stratified dictionary hierarchy (`SUM-11`, `SUM-20`, Hrinchenko, Tymchenko, `ESUM`), calque quarantine, and Bilonozhenko phraseology. |
| **Old Ukrainian & Baroque Textology** | [`standards/old_ukrainian_and_baroque_textology.md`](standards/old_ukrainian_and_baroque_textology.md) | L3 | Church Slavonic vs. `prosta mova` diglossia, diplomatic vs. normalized editions, Velychkovskyi curious verse, Chyzhevskyi Baroque typology. |
| **Diachronic Dictionary & Etymology Runbook** | [`../runbooks/diachronic_dictionary_and_etymology_verification.md`](../runbooks/diachronic_dictionary_and_etymology_verification.md) | L3 | 5-step verification across `SUM-20` (`ULIF NASU`), `Hrinchenko`, `HRAK`, `ESUM`, `Tymchenko`, and `Bilonozhenko`. |
| **Orthography Edition Arbitration (`1808–2026`)** | [`../playbooks/orthography_edition_arbitration_1808_to_2026.md`](../playbooks/orthography_edition_arbitration_1808_to_2026.md) | L3 | Decision playbook for Maksymovychivka, Kulishivka, Drahomanivka, Zhelekhivka, Kharkiv `1928`, Soviet `1933–1993`, and `SDM-2026`. |
| **Linguistics & Semiotics Corpus** | [`../library/LINGUISTICS_TEXTOLOGY_AND_SEMIOTICS_CATALOG.md`](../library/LINGUISTICS_TEXTOLOGY_AND_SEMIOTICS_CATALOG.md) | L4 | Dual-Ledger catalog of linguistics, textology, and semiotics works (`551` docs) from the unified Eloquence corpus. |
| **Ukrainian Philology & Lexicography Corpus** | [`../library/UKRAINIAN_PHILOLOGY_AND_LEXICOGRAPHY_CATALOG.md`](../library/UKRAINIAN_PHILOLOGY_AND_LEXICOGRAPHY_CATALOG.md) | L4 | Dual-Ledger catalog (`287` docs: `Ukrayinska literatura` `152`, `Ukrayinska mova` `135`) + `HRAK`, `ULIF NASU`, `NRAT` ([`library/README.md`](../library/README.md)). |

## 🔗 Cross-Domain Routing

| Linked Domain | Target Router | Integration Boundary |
| :--- | :--- | :--- |
| **`eloquence`** | [`../../eloquence/ccm/README.md`](../../eloquence/ccm/README.md) | Rhetorical human presentation, `ASD-STE100` cadence integration, and living-speech polish. |
| **`editorial_corpus`** | [`../../editorial_corpus/ccm/README.md`](../../editorial_corpus/ccm/README.md) | editorial_corpus encyclopedic Ukrainian orthography 2026 enforcement and canonical terminology curation. |
| **`okf`** | [`../../../okf/index.md`](../../../okf/index.md) | OKF v0.3 concept typing, bilingual metadata, and schema-backed normative specifications. |
| **`automation_line`** | [`../../automation_line/ccm/README.md`](../../automation_line/ccm/README.md) | convergence_engine transduction, multi-lingual corpus pipelines, and patent/codex terminology control. |
| **`coding`** | [`../../coding/ccm/README.md`](../../coding/ccm/README.md) | Deterministic `EXCEPT/UNLESS` AST parsers, idempotent rewrite engines, and linter/test harnesses. |
| **`enterprise`** | [`../../enterprise/ccm/README.md`](../../enterprise/ccm/README.md) | Internationalized product copy, SLA/contract ambiguity elimination, and localized market assets. |

## 📐 Domain Invariants (Summary)

1. **Semantic Invariance Across Languages:** Normative constraints and logical quantifiers (`EXCEPT`/`UNLESS`) preserve identical truth conditions across source and target languages.
2. **Idempotent Convergence (`P^2 = P`):** Linguistic normalization operators MUST converge to a fixed point (`L_cyc = 1` or bounded `L_cyc` detection) with zero semantic drift across repeated passes.
3. **Bijective Lexicon Integrity:** Controlled domain glossaries maintain strict 1-to-1 mappings between canonical terms across languages, rejecting homonymic collisions.
