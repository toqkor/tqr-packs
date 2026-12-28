---
type: Skill
name: design-md-validator
title: "Design Md Validator"
description: "Validate DESIGN.md files against the official Google specification using the `@google/design.md` CLI linter. Works with local files. Use when the user wants to lint a DESIGN.md, check spec compliance, find broken token references, verify WCAG contrast ratios, diff two versions, e"
status: draft
tags: [tqr, skill, battery-doc-publishing]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Design MD Validator

Validate, lint, diff, and export `DESIGN.md` design system files using the official Google `@google/design.md` specifications and standards.

---

## 🎯 When to Use

| Trigger | Action |
| :--- | :--- |
| **Verify DESIGN.md** | Lint structure, syntax, and schema against Google spec |
| **WCAG Contrast Check** | Audit contrast ratios for AA/AAA accessibility compliance |
| **Broken Token References** | Detect undefined color, spacing, or typography tokens |
| **Design Tokens Export** | Export validated tokens to Tailwind CSS config or DTCG JSON |
| **Design System Diff** | Compare two design system revisions and surface breaking token changes |

---

## 🛠️ CLI Operations

Run commands via `npx @google/design.md` directly (or via local Node runner in `gemini-env`):

```bash
# Lint DESIGN.md
npx @google/design.md lint path/to/DESIGN.md

# Check WCAG contrast compliance
npx @google/design.md lint path/to/DESIGN.md --check-contrast

# Export tokens to Tailwind CSS
npx @google/design.md export path/to/DESIGN.md --format tailwind -o tailwind.tokens.js

# Diff two design systems
npx @google/design.md diff DESIGN.v1.md DESIGN.v2.md
```

---

## 📐 Integration with TQR Frontend Standards

* Connects with ``battery-os-dashboard` (`modern-frontend` rule)`: guarantees that portal UI components, MediaWiki styles, and web exports adhere to WCAG 2.1 AA accessibility standards.
* Token discipline: tokens must follow deterministic semantic layers (Base Palette → Semantic Surface/Content → Component Tokens).

---

## 🛡️ TQR Package Integration
This skill operates strictly under the TQR framework and must always use the `tqr` Python package (`import tqr`, `from tqr import TQRClient`, or `tqr.batteries`) and the unified CLI (`tqr battery run design-md-validator`) for all subroutines, verification checks, and state transitions. Never bypass the `tqr` runtime or Gate 0 security invariants.
