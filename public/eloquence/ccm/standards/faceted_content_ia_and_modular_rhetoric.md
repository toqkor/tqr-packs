---
type: Standard
title: "Faceted Content IA, Diátaxis Quadrants & OASIS DITA 2.0 Modular Rhetoric"
description: "L3 standard enforcing Diátaxis quadrant isolation, OASIS DITA 2.0/1.3 topic typing, micro-rhetorical shortdesc contracts, and 7-facet polyhierarchical SKOS/GraphRAG/OKF v0.3 taxonomies."
tags:
  - tqr
  - eloquence
  - standard
  - diataxis
  - dita-2-0
  - skos
  - information-architecture
status: stable
generated: { by: "agent:elq-deep-research", at: "2026-12-15T10:15:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: standards
x-tqr-domain: eloquence
x-tqr-version: "3.5.0"
sources:
  - id: diataxis-compass
    resource: "https://diataxis.fr/compass/"
  - id: dita-2-0
    resource: "https://dita-lang.org/2.0/"
  - id: dita-1-3-tech
    resource: "https://docs.oasis-open.org/dita/dita/v1.3/errata02/os/complete/part2-tech-content/dita-v1.3-errata02-os-part2-tech-content-complete.html"
  - id: oasis-dita-git
    resource: "https://github.com/oasis-tcs/dita"
  - id: w3c-skos
    resource: "https://www.w3.org/TR/skos-reference/"
  - id: graphrag-2024
    resource: "https://arxiv.org/abs/2404.16130"
---

# Faceted Content IA, Diátaxis Quadrants & OASIS DITA 2.0 Modular Rhetoric

**Spine:** Every knowledge artifact MUST declare one primary Diátaxis intent, map to one modular DITA topic archetype, open with a normative `<shortdesc>`, and classify orthogonally across 7 OKF/SKOS facets.

## 1. Diátaxis × OASIS DITA 2.0/1.3 Isolation Matrix

Never blend competing reader intents in a single document.[^diataxis-compass][^dita-2-0][^dita-1-3-tech][^oasis-dita-git] Split mixed drafts along these strict boundaries:

| Diátaxis Quadrant | DITA Topic Type | Structural Contract | Prohibited Leakage |
| :--- | :--- | :--- | :--- |
| **Tutorial** | `<task>` (guided) | Safe learning path; guaranteed visible output per step | Exhaustive option tables or architectural debates |
| **How-to Guide** | `<task>` | `<prereq>` → `<context>` → numbered `<steps>` → `<result>` | Beginner pedagogy or abstract theory |
| **Troubleshooting** | `<troubleshooting>` | `<condition>` → `<diagnostics>` → `<troubleSolution>` | General reference dumps without symptom triggers |
| **Reference** | `<reference>` | Deterministic lookup (`<refbody>`: schemas, tables, flags) | Opinionated essays or step-by-step walkthroughs |
| **Explanation** | `<concept>` | Why-and-tradeoffs analysis (`<conbody>`: models, rationale) | Procedural CLI copy-paste recipes |

## 2. Micro-Rhetorical `<shortdesc>` Contract

Every topic, standard, ADR, or reference doc MUST open immediately after `# H1` with a **1–3 sentence normative summary** (`Spine:` or lead paragraph) acting as a DITA `<shortdesc>`:[^dita-1-3-tech]
- State the concrete scope, invariant, and decision value directly (never meta-filler like *"This document discusses..."*).
- Keep self-contained so it works verbatim as a link-card preview, GraphRAG community anchor, and ISO 24495-1 findability test.

## 3. Polyhierarchical 7-Facet Taxonomy for AI/GraphRAG & OKF v0.3

Rigid monohierarchical folder trees degrade both human navigation and GraphRAG retrieval.[^w3c-skos][^graphrag-2024] Classify governed assets polyhierarchically (multiple `skos:broader` parents permitted) across **7 orthogonal facets** in OKF v0.3 YAML frontmatter:
1. **`domain`:** Subject root (`eloquence`, `editorial_corpus`, `coding`, `decision_making`).
2. **`diataxis_quadrant`:** `tutorial | howto | troubleshooting | reference | explanation`.
3. **`okf_type`:** `Standard | Reference | Rule | Playbook | ADR`.
4. **`audience`:** Primary reader archetype (`executive`, `engineer`, `scientist`, `general_public`).
5. **`target_surface`:** Delivery format (`encyclopedic_editorial_corpus`, `executive_memo`, `keynote`, `api_doc`).
6. **`language_register`:** Normative profile (`UK-orthography-2026`, `EN-ISO-24495`, `EN-ASD-STE100-9`).
7. **`lifecycle_trust`:** `status`, current-only `verified` trust tier, and `stale_after` window.

## 4. Verification Gate

Validate frontmatter, broken links, and non-escaping bundle paths via `okf_ccm_lint.py`. Cross-check plain-language findability against [iso_24495_plain_language_and_accessibility.md](iso_24495_plain_language_and_accessibility.md).
