---
type: Reference
title: Editorial Transformation & Anti-Cosmetics Invariant (Full L3 Specification)
description: Complete two-track editorial contract preventing destructive over-intervention and cosmetic passivity across editorial_corpus and scholarly prose.
tags: [tqr, editorial, logic, style, ratchet, eloquence]
status: stable
generated: { by: "agent:sci-sdk-maintain", at: "2026-12-15T16:25:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: rules
x-tqr-memory-class: semantic
x-tqr-version: "2027.01.03"
---

# Editorial Transformation & Anti-Cosmetics Invariant (Full Specification)

## Problem Statement: The Binary Oscillation Trap
Forbidden editing failure modes:
1. **Destructive Over-Intervention:** Stripping citations (`[X]`), bibliography items, or source facts.
2. **Cowardly Cosmetic Passivity:** Fixing only dashes/quotes/typos while leaving tangled, redundant, or illogical prose intact.

## The Two-Track Editorial Contract

### Track 1: Immutable Anchors (Neporushni invarianty)
- **Citation Apparatus:** Preserve bracket citations (`[1, 9]`, `[10]`) verbatim unless ordered otherwise.
- **Bibliography & Source Ledger:** Preserve all bibliography items, archival refs, URLs, and publishers.
- **Empirical Facts & Data:** Never erase numbers, areas, populations, dates, institutions, or figures.

### Track 2: Mandatory Deep Transformation (Hlybynna lohiko-stylistychna transformatsiya)
Cosmetic-only edits are forbidden. Enforce:
1. **Laws of Formal Logic:**
   - **Identity & Non-Contradiction:** Remove contradictions and cross-rubric repetitions.
   - **Division & Classification:** Mutually exclusive grouping (branch/admin/genre) and monotonic chronology.
   - **Sufficient Reason:** Flow: Geo Core -> Physical Geo -> Admin -> Demography -> Economy -> Culture.
2. **Encyclopedic Semantic Compression (Stepanenko / Chernysh / Kyrydon):**
   - Convert bureaucratic clauses into crisp encyclopedic prose.
   - Purge pleonasms/filler (*«slid vidznachyty»*, *«maye mistse funktsionuvannya»*, *«u plani rozvytku»*).
   - Fix unclosed parentheses, list grammar, and parallel enumerations.

### Track 3: Accelerated 2-Step Execution (Batch-over-Probing Invariant)
Probe loops (`>2` commands for encoding, char counts, RTF, test runs) are forbidden. Run 2 passes:
1. **Step 1 (Parse & Triage):** `python -m editorial_corpus.cli manuscript-parse "<path>"` or `python -m editorial_corpus.automation.manuscript_pipeline export-md` for metadata, char counts, level, homoglyphs, and typography.
2. **Step 2 (Build & Deliver):** Edit in memory, then run `python -m editorial_corpus.cli manuscript-build "<input_path>" --content "<edited_md>" --out "<output_docx>"`.

### Track 4: First-Mention Portal Italicization Invariant (Pravylo pershoyi zhadky hasla)
Dlya hasel portalu editorial_corpus (personaliyi, krayiny, mista, orhanizatsiyi, podiyi):
1. **Lyshe persha zhadka:** Kursyvom — lyshe **pershe vkhodzhennya** hasla v osnovnomu teksti.
2. **Zaborona povtornoho kursyvu:** Nastupni zhadky — pryamym shryftom.
