---
type: Standard
title: "Edition, Freshness Precedence & Primary-Source Citation Hygiene"
description: "L3 standard defining normative edition precedence across eloquence standards (orthography 2026, ISO 24495, ASD-STE100 Issue 9, WCAG 2.2 / EN 301 549, DITA 2.0, OKF v0.3), trust-tier freshness, and clean URL citation hygiene."
tags:
  - tqr
  - eloquence
  - standard
  - precedence
  - freshness
  - okf-v0-3
  - citation-hygiene
status: stable
generated: { by: "agent:elq-deep-research", at: "2026-12-15T10:15:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: standards
x-tqr-domain: eloquence
x-tqr-version: "3.5.0"
sources:
  - id: orthography-2026-kmu
    resource: "https://zakon.rada.gov.ua/laws/show/398-2026-%D0%BF"
  - id: orthography-2019-kmu
    resource: "https://zakon.rada.gov.ua/laws/show/437-2019-%D0%BF"
  - id: iso-24495-1
    resource: "https://www.iso.org/standard/78907.html"
  - id: iso-24495-2
    resource: "https://www.iso.org/standard/85774.html"
  - id: iso-24495-3
    resource: "https://www.iso.org/standard/86938.html"
  - id: asd-ste100
    resource: "https://www.asd-ste100.org/about.html"
  - id: etsi-en-301-549
    resource: "https://www.etsi.org/deliver/etsi_en/301500_301599/301549/"
  - id: dita-2-0
    resource: "https://dita-lang.org/2.0/"
---

# Edition, Freshness Precedence & Primary-Source Citation Hygiene

**Spine:** When multiple standard editions, historical corpora, or stylistic rules overlap, newer enacted normative editions govern mechanics while pre-2022 human classics govern living style—backed strictly by clean, deep primary URLs.

## 1. Normative Edition Precedence Matrix

| Domain Axis | Authoritative Current Edition (Wins) | Superseded / Historical Layer (Context Only) |
| :--- | :--- | :--- |
| **Ukrainian Orthography** | **orthography 2026** (`§§ 1–168`, NKSM № 47 / CMU № 398, eff. 2026-03-28)[^orthography-2026-kmu] | orthography 2019 (CMU № 437, repealed);[^orthography-2019-kmu] Kurylo/Kyiv-Mohyla govern *Elocutio* syntax, never override 2026 spelling |
| **Plain Language** | **ISO 24495-1:2023**, **24495-2:2025**, **24495-3:2026**[^iso-24495-1][^iso-24495-2][^iso-24495-3] | Informal blog readability checklists or Flesch-only heuristics |
| **Controlled English** | **ASD-STE100 Issue 9** (Jan 2025, international standard)[^asd-ste100] | ASD-STE100 Issue 8 and pre-2025 specification drafts |
| **Accessibility** | **WCAG 2.2 AA** via **ETSI EN 301 549 V4.1.1** (2026)[^etsi-en-301-549] | WCAG 2.0/2.1-only compliance checklists |
| **Modular IA & OKF** | **OASIS DITA 2.0** + **OKF v0.3** (root-index-only `okf_version`)[^dita-2-0] | DITA 1.2/1.3 legacy overrides; OKF v0.1/v0.2 per-file `okf_version` |
| **Living Craft Corpus** | **Pre-2022 human exemplars** + Heart-Rank `♥♥♥ > ♥♥ > ♥` | Post-2022 unverified LLM-generated blogs or derivative summaries |

## 2. Mode Conflict Precedence Ladder

When sibling standards conflict on a single artifact, apply this deterministic tie-breaker:
1. **Safety & Legal Accuracy** (`ASD-STE100 Issue 9` / `ISO 24495-2` / `ISO 24495-3` epistemic hedges) > stylistic flair.
2. **Logical Soundness** ([computational_argumentation_and_eristic_defense.md](computational_argumentation_and_eristic_defense.md)) > dramatic punch.
3. **Diátaxis Quadrant Purity** ([faceted_content_ia_and_modular_rhetoric.md](faceted_content_ia_and_modular_rhetoric.md)) > narrative digression.
4. **Orthography & Voice** ([storytelling_dramaturgy_and_narrative_arcs.md](storytelling_dramaturgy_and_narrative_arcs.md)) within the permitted surface envelope.

## 3. OKF v0.3 Freshness & Primary-Source Citation Hygiene

- **Current-Only Trust Tier (`OKF-011` / `OKF-012`):** Every standard MUST declare `stale_after` (`<= 180` days from `generated.at`) and `verified` as a YAML list (`[]` until reviewed by a `human:<id>` actor at `at >= generated.at`). Never put `okf_version` in non-root files.
- **Zero Redirect Proxies:** NEVER emit search-grounding redirect proxy links or opaque tracking intermediaries in frontmatter `sources:` or markdown bodies.
- **Zero Bare Domain Roots:** NEVER cite root-only domain homepages lacking a resource path; cite ONLY verified, deep `https://` canonical primary URLs (standard ID, DOI, `arxiv.org/abs/...`, `aclanthology.org/...`, or legislation ID).
