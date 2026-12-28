---
type: Skill
name: eloquence-plain-language-ia
title: "Eloquence Plain Language Ia"
description: "Apply ISO 24495 Plain Language (Parts 1-3), W3C WCAG 2.2 accessibility, Diataxis x DITA 2.0 modular topic typing, and polyhierarchical 7-facet Information Architecture."
status: draft
tags: [tqr, skill, eloquence]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Skill: Eloquence Plain Language & Information Architecture (`v1.0.0`)

## TQR Concept Contract

```yaml
routing:
  when:
    - plain-language
    - iso-24495
    - information-architecture
    - faceted-taxonomy
    - diataxis
    - dita
    - wcag
    - findability
    - usability
  reads:
    - domains/eloquence/rules/14-plain-language-iso24495-and-faceted-ia.md
    - domains/eloquence/skills/eloquence-plain-language-ia/references/iso24495-and-7facet-ia.md
  tools: [read_file, write_file, edit_file, tqr_eloquence, tqr_eloquence_library_search, tqr_eloquence_check_freshness]
  artifact: optional
```

## 1. Core Plain Language & IA Invariants (`RB-14`, `ELQ-R157..R168`)

1. **ISO 24495-1:2023 (4 Governing Principles):** Every public, operational, or executive document MUST be **Relevant** (reader-centered), **Findable** (clear headings, front-loaded BLUF), **Understandable** (active actors, conditions before actions, concrete terms), and **Usable** (actionable next steps).
2. **ISO 24495-2:2025 (Plain Legal Communication):** Separate rights, obligations, and sanctions; name actors explicitly; eliminate opaque cross-reference chains without weakening legal precision (`legal_forensic_brief`).
3. **ISO/DIS 24495-3 (Plain Science Writing):** Simplify syntax while preserving epistemic hedges, sample sizes, uncertainty bounds, and scope limits (`research`, `encyclopedic_article`).
4. **Diátaxis × DITA 2.0 Modular Typing:** Never mix **Tutorial** (learning), **How-To** (task), **Reference** (facts/tables), and **Explanation** (concepts) in one undifferentiated block.
5. **Polyhierarchical 7-Facet IA:** Classify knowledge artifacts across all 7 facets (`source_collection`, `category_id`, `primary_domain`, `secondary_domains`, `rhetorical_canon`, `target_surfaces`, `freshness_status`).
6. **WCAG 2.2 AA & Context-Gated `ASD-STE100`:** Enforce semantic headings, descriptive links, and scannable tables; activate `ASD-STE100` only for English technical procedures/specs.

## 2. Execution Workflow

1. **Classify Surface & Topic Type:** Identify `target_surface` (`17+1`) and Diátaxis quadrant (`tutorial`, `how_to`, `reference`, `explanation`).
2. **Run Plain-Language Audit:** Check sentence length, passive-voice ratio, condition-before-action order, and heading hierarchy via `tqr eloquence audit` / `eloquence-engine`.
3. **Verify 7-Facet Metadata & Freshness:** Validate OKF v0.3 frontmatter and run `tqr_eloquence_check_freshness` on any cited standard.
