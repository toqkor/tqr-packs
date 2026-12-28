---
type: Reference
title: Science Domain L3 Standards Index
description: Routing index for L3 CCM scientific knowledge management, ontology, causality, evidence synthesis, and terminology standards.
tags: [science, ccm, standards, index, routing]
status: draft
generated: { by: "antigravity:sci-deep-research", at: "2026-12-15T14:00:00Z" }
verified: []
stale_after: "2027-06-15"
tqr_version: "2027.01.03"
---

# Science Domain L3 Standards

## 1. Purpose & Scope
This directory defines the L3 normative standards for `domain:science`. Every scientific synthesis, literature review, ontology mapping, or encyclopedic science draft MUST comply with these 8 operational standards and their primary-source grounding in `deep_research_2026_scientific_km_and_ontologies.md` and `firecrawl_deep_research_2026_sota_science_gaps.md`.

## 2. Standards Register

| Standard File | Scope & Enforcement Gate |
| :--- | :--- |
| `frascati_openalex_editorial_corpus_taxonomy.md` | OECD Frascati FORD (6 fields), OpenAlex 4-tier hierarchy (4/26/252/~4516), and editorial_corpus mapping. |
| `fair_digital_objects_and_provenance.md` | FAIR Principles, FDO Record/Profile/Type, W3C PROV-O, RO-Crate, and DCAT 3. |
| `causal_inference_and_falsification_gates.md` | Pearl 3-rung Causal Hierarchy (`do(X)`), Bradford Hill viewpoints, and falsification gates. |
| `systematic_review_prisma_and_evidence_tiers.md` | PRISMA 2020, Cochrane Handbook, GRADE certainty tiers, COS TOP, and Registered Reports. |
| `scientific_edition_and_freshness_precedence.md` | Superseding-edition precedence, retraction/erratum checks, and formal nomenclatures. |
| `ukrainian_scientific_terminology_dstu3966.md` | DSTU 3966:2009 term formation, NAS Ukraine alignment, and Ukrayinskyy orthography 2026. |
| `ai4science_ro_crate_and_fair4rs.md` | AI Co-Scientist falsification loops, FAIR4RS, RO-Crate 1.2, Croissant 1.0, DataCite 4.6, ORCID/ROR. |
| `consort2025_multiverse_and_llm_synthesis_guards.md` | CONSORT/SPIRIT 2025, PRISMA-trAIce & RAISE guards, DML, SBI, Multiverse, and PCI-RR. |

## 3. Compliance & Verification Invariants
1. **Strict Evidence Grounding:** Never assert causal claims from Rung-1 associational data without explicit DAG/confounder disclosure.
2. **Primary-Source Traceability:** Every scientific fact or classification must resolve to a persistent identifier (DOI, ORCID, ROR, Handle, or official standard code).
3. **Line-Count & Schema Hygiene:** All L3 standards in this folder must remain `45–80` lines, omit `okf_version`, and pass `okf_ccm_lint.py --strict`.
4. **Terminology Dual-Alignment:** International nomenclatures (IUPAC, ICZN, ICN, HGNC) take canonical precedence for Latin/symbol forms; `DSTU 3966` and `orthography 2026` govern Ukrainian rendering.

## 4. Verification Command
Run the OKF/CCM linter before promoting any standard:
```bash
python3 ~/src/tqr/harness/lint/okf_ccm_lint.py --root ${TQR_PACKS_ROOT}/science/ccm/standards --strict
```

## 5. Escalation & Maintenance
- **Unverified Drafts:** Standards marked `status: draft` with `verified: []` require human domain review before `status: stable` promotion.
- **Staleness Window:** Re-verify against updated OpenAlex snapshots, FDO Forum specs, and orthography releases before `stale_after`.
- **Cross-Domain Routing:** Coordinate Ukrainian orthography checks with `domain:linguistics` and `domain:editorial_corpus` editorial gates (`editorial_corpus-orthography`, `editorial_corpus-stair-factgate`).
- **Audit Trail:** Record every standard promotion or supersession with a clear changelog entry and persistent primary-source citations.

## 6. Quick Decision Matrix
- **Classifying a paper or dataset?** Apply `frascati_openalex_editorial_corpus_taxonomy.md` + `fair_digital_objects_and_provenance.md`.
- **Evaluating an empirical claim?** Apply `causal_inference_and_falsification_gates.md` + `systematic_review_prisma_and_evidence_tiers.md`.
- **Editing scientific prose or symbols?** Apply `scientific_edition_and_freshness_precedence.md` + `ukrainian_scientific_terminology_dstu3966.md`.
