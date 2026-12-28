---
type: Standard
title: "ISO 24495 Plain Language, Cognitive Accessibility & ASD-STE100 Boundary"
description: "L3 standard governing ISO 24495-1/2/3 plain language, WCAG 2.2 / EN 301 549 V4.1.1 cognitive accessibility, and the strict boundary with ASD-STE100 Issue 9."
tags:
  - tqr
  - eloquence
  - standard
  - iso-24495
  - wcag-2-2
  - asd-ste100
status: stable
generated: { by: "agent:elq-deep-research", at: "2026-12-15T10:15:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: standards
x-tqr-domain: eloquence
x-tqr-version: "3.5.0"
sources:
  - id: iso-24495-1
    resource: "https://www.iso.org/standard/78907.html"
  - id: iso-24495-2
    resource: "https://www.iso.org/standard/85774.html"
  - id: iso-24495-3
    resource: "https://www.iso.org/standard/86938.html"
  - id: wcag-2-2
    resource: "https://www.w3.org/TR/WCAG22/"
  - id: w3c-coga
    resource: "https://www.w3.org/TR/coga-usable/"
  - id: etsi-en-301-549
    resource: "https://www.etsi.org/deliver/etsi_en/301500_301599/301549/"
  - id: asd-ste100
    resource: "https://www.asd-ste100.org/about.html"
  - id: digital-gov-plain
    resource: "https://digital.gov/guides/plain-language"
---

# ISO 24495 Plain Language, Cognitive Accessibility & ASD-STE100 Boundary

**Spine:** Readers MUST find what they need, understand it on first reading, and act on it safely—without conflating controlled technical English with human plain language or literary prose.

## 1. ISO 24495 Series Invariants (Parts 1–3)

1. **Part 1 — Four Governing Principles (ISO 24495-1:2023):** Every informational, operational, or executive deliverable MUST satisfy all four gates:[^iso-24495-1][^digital-gov-plain]
   - **Relevant:** Lead with what the target reader needs now; cut background that blocks action.
   - **Findable:** Use informative headings, scannable tables, and front-loaded summaries.
   - **Understandable:** Match vocabulary to reader expertise; define unavoidable jargon on first use; prefer active actors and concrete verbs over nominalizations.
   - **Usable:** Close with explicit next actions, thresholds, or verification steps.
2. **Part 2 — Legal Communication (ISO 24495-2:2025):** Policies, terms, and compliance memos MUST identify the obligated actor, condition, and consequence explicitly without archaic legalese or hidden cross-references.[^iso-24495-2]
3. **Part 3 — Science Writing (ISO 24495-3:2026 / ex-DIS 24495-3):** Non-specialist scientific and analytical briefs MUST preserve effect sizes, sample boundaries, and epistemic hedges; simplification MUST NOT turn correlation into causation.[^iso-24495-3]

## 2. Cognitive Accessibility Gates (WCAG 2.2 AA & EN 301 549 V4.1.1)

Web, document, and UI prose targeting EU/public surfaces MUST comply with WCAG 2.2 AA as mandated by ETSI EN 301 549 V4.1.1 and W3C COGA patterns:[^wcag-2-2][^etsi-en-301-549][^w3c-coga]
- **SC 3.2.6 Consistent Help:** Keep help, escalation, and glossary links in a predictable location.
- **SC 3.3.7 Redundant Entry:** Never force readers or operators to re-supply context already given earlier in the same workflow.
- **SC 3.3.8 Accessible Authentication & COGA Clarity:** Eliminate cognitive puzzles, unexplained idioms in procedural steps, and walls of unbroken prose (`> 4` lines without visual chunking).
- **Dual-Theme Contrast Parity (`WCAG 2.2 SC 1.4.3 / 1.4.11`):** Enforce `>= 4.5:1` (normal text) and `>= 3.0:1` (large/bold text & UI pills) across both `[data-theme="dark"]` and `[data-theme="light"]` surfaces (including unread/active nav states and `#eef2f7`/`#f0f2f7` elevated cards) via semantic CSS tokens and `color-mix()` tints—never single-theme hex literals.
- **Workspace Density & Progressive Disclosure (`ISO 24495-1` Find/Understand):** High-volume operational UI views SHALL expose `Esc`-reversible Full-Page focus (`>= 65%` stream viewport) and a persisted Compact density mode folding secondary badges (`<= 3` inline tokens), toolbars, and long payloads behind disclosure toggles.

## 3. Hard Boundary: ASD-STE100 Issue 9 vs. Plain Language vs. Living Prose

ASD-STE100 Issue 9 (Jan 2025, international standard aligned with ISO 1087-1) is a **Controlled Natural Language (CNL)**, NOT a universal writing style.[^asd-ste100]

| Mode | Mandatory Surfaces | Forbidden Surfaces | Core Rule |
| :--- | :--- | :--- | :--- |
| **ASD-STE100 Issue 9** | SDD specs, API/tool contracts, runbooks, safety steps, inter-agent protocols | Keynotes, essays, brand storytelling, Ukrainian literary prose | `1 word = 1 meaning`, `<= 20` words/procedure, `<= 25` words/description |
| **ISO 24495-1/2/3** | Executive memos, legal policies, science briefs, user docs, public reports | Raw machine JSON/wire protocols | Relevant, findable, understandable, usable on first read |
| **Living Rhetoric** | Speeches, columns, books, social storytelling (see [storytelling_dramaturgy_and_narrative_arcs.md](storytelling_dramaturgy_and_narrative_arcs.md)) | Safety-critical procedures, API error strings | Controlled cadence (`sigma >= 2.5`), voice DNA, Ukrainian *Latinitas* |

## 4. Verification Gate

Before final delivery, verify surface-to-mode routing via `eloquence_audit` and `asd-ste100` (when CNL applies), confirming zero mode leakage between specification wire text and human prose. See [edition_and_freshness_precedence.md](edition_and_freshness_precedence.md) for edition priority. For interactive web/OS views, verify 0 computed-luminance violations (`< 4.5:1` normal / `< 3.0:1` large) across light and dark themes via headless DOM `TreeWalker` audit.
