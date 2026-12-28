---
type: Reference
title: "ISO 24495 Plain Language & 7-Facet IA Reference"
description: "Summary of ISO 24495-1/2/3, Diataxis x DITA 2.0 quadrants, and the 7-facet Eloquence Library IA schema."
tags: [tqr, eloquence, iso-24495, ia, reference]
status: stable
generated: { by: "agent:elq-sdk-plugin", at: "2026-12-15T10:35:00Z" }
verified: []
stale_after: "2027-06-15"
ccm_layer: reference
tqr_version: "2027.01.03"
---

# ISO 24495 & 7-Facet Information Architecture

## ISO 24495 Principles
- **Relevant:** Answers the reader's immediate task or decision first.
- **Findable:** Semantic headings (`H1 -> H2 -> H3`), scannable tables, BLUF openings.
- **Understandable:** Named actors, active verbs, conditions placed *before* actions (*"If X, do Y"*).
- **Usable:** Concrete next steps, verified commands, zero ambiguity.

## 7-Facet Library Schema
1. `source_collection` (`wave0_curated`, `offline_intake_rhetoric`, `offline_intake_writing`, `offline_intake_linguistics`, `offline_intake_communication`)
2. `category_id` (`CAT-01..CAT-16`)
3. `primary_domain` (`eloquence`, `linguistics`, `ideation`, `decision_making`, `enterprise`, `editorial_corpus`)
4. `secondary_domains` (list of linked domains)
5. `rhetorical_canon` (`inventio`, `dispositio`, `elocutio`, `memoria`, `pronuntiatio`, `kairos`, `imitatio`, `vir_bonus`)
6. `target_surfaces` (`17+1` surfaces)
7. `freshness_status` (`active_modern`, `timeless_classic`, `historical_reference`)
