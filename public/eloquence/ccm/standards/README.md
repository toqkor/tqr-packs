---
type: Reference
title: "Eloquence Domain L3 CCM Standards Index"
description: "L3 index of the five normative Cascade Context Mapping standards for TQR domain:eloquence v3.5.0 covering ISO 24495 plain language, faceted modular IA, storytelling dramaturgy, computational argumentation, and edition precedence."
tags:
  - tqr
  - eloquence
  - ccm
  - standards
  - index
status: stable
generated: { by: "agent:elq-deep-research", at: "2026-12-15T10:15:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: standards
x-tqr-domain: eloquence
x-tqr-version: "3.5.0"
---

# Eloquence Domain L3 CCM Standards (`ccm/standards/`)

**Spine:** Five compact (`<= 84` lines) OKF v0.3 L3 standards operationalizing 2023–2026 primary standards and empirical research for TQR `domain:eloquence` v3.5.0.

All standards below are grounded in the four-lens primary-source synthesis at `domains/eloquence/references/deep_research_2026_rhetoric_ia_practices.md`.

## Normative Standards Registry

| Standard | Scope & Core Invariants | Key Primary Anchors |
| :--- | :--- | :--- |
| [iso_24495_plain_language_and_accessibility.md](iso_24495_plain_language_and_accessibility.md) | ISO 24495-1/2/3 four principles, WCAG 2.2 AA & EN 301 549 V4.1.1 cognitive gates, strict ASD-STE100 Issue 9 boundary. | ISO 24495-1:2023, ISO 24495-2:2025, ISO 24495-3:2026, WCAG 2.2, ASD-STE100 Issue 9 |
| [faceted_content_ia_and_modular_rhetoric.md](faceted_content_ia_and_modular_rhetoric.md) | Diátaxis 4-quadrant isolation, OASIS DITA 2.0/1.3 topic typing & normative `<shortdesc>`, 7-facet SKOS/GraphRAG/OKF taxonomy. | Diátaxis Compass, OASIS DITA 2.0, W3C SKOS, GraphRAG |
| [storytelling_dramaturgy_and_narrative_arcs.md](storytelling_dramaturgy_and_narrative_arcs.md) | McKee value-charge turns, Duarte Sparkline contrast, Dicks 5-second moment, anti-slop burstiness (`sigma >= 2.5`), Ukrainian lineage to orthography 2026. | McKee, Duarte, Dicks, Kobak *Sci. Adv.* 2025, Kurylo, orthography 2026 |
| [computational_argumentation_and_eristic_defense.md](computational_argumentation_and_eristic_defense.md) | ArgBench 5-skill discipline, KPA quantitative summarization, Walton schemes + CQs, Dung acceptability semantics, goal-aware fallacy guardrails. | ArgBench (ACL 2026), Bar-Haim KPA, Walton/CQ-of-Thought, Dung 1995, NAACL 2025 |
| [edition_and_freshness_precedence.md](edition_and_freshness_precedence.md) | Normative precedence ladder across standard editions (orthography 2026 > 2019, ISO 24495, STE Issue 9), OKF trust-tier freshness, clean primary-URL hygiene. | CMU № 398 (2026), OKF v0.3, Primary-Source Citation Hygiene |

## Loading & Enforcement Protocol

1. **JIT Selection:** Load only the L3 standard(s) matching the active surface and task; never bulk-load all five into a single short turn unless performing a domain-wide audit.
2. **Conflict Resolution:** When two standards impose competing constraints (e.g., ASD-STE100 strictness vs. narrative burstiness), resolve precedence via [edition_and_freshness_precedence.md](edition_and_freshness_precedence.md).
3. **Conformance Gate:** Validate this directory with `/usr/bin/python3 ~/src/tqr/harness/lint/okf_ccm_lint.py --root ${TQR_PACKS_ROOT}/eloquence/ccm/standards` before releasing changes.
