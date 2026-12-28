---
type: Standard
title: "Data Reconciliation and Register Synchronization Protocol"
description: "Protocol for ingesting external data (tables, CSVs, granki, Airtable) with zero loss, dual representation, and immutable source protection."
tags: [coding, standards, reconciliation, registers, immutability, tqr]
status: stable
generated: { by: "antigravity", at: "2026-10-09T22:38:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-10-09T22:38:00Z" }
stale_after: "2027-04-09"
tqr_version: "2026.10.20"
---

# Data Reconciliation and Register Synchronization Protocol

## 1. Context & Purpose
In production workflows (such as editorial granki tracking or investment portfolio ledgers), the user frequently provides raw tabular exports, text snippets, or references to master documents. Historical pattern analysis shows that manual line-by-line interpretation or fragmented replacements risk:
- Dropping existing rows during sync (regressive loss).
- Hallucinating delta numbers or dates.
- Mutating pristine original documents (e.g. master Word/DOCX or primary CSV files).
- Omitting complete alphabetical registers needed for visual cross-checking.

## 2. Core Invariants

### Invariant 1: Immutable Source Lock (Read-Only Protection)
Whenever the user specifies:
> `(ne mozhna zminyuvaty, a lyshe chytaty!)`, `lyshe dlya chytannya`, `tilky dlya chytannya`, `oryhinalnyy fayl`, `ya sam vruchnu vnesu`

The AI agent and all subagents are **strictly prohibited** from opening the file for write access, modifying its AST, calling `write_to_file`, or running mutating scripts against it. The file must be treated as hardware-write-protected.

### Invariant 2: Deterministic Delta Verification (Zero Loss)
Before modifying any central tracker:
1. **Source of Truth Check:** Extract existing unique IDs (e.g. Transaction ID, Article Slogan, ISIN).
2. **Delta Extraction:** Identify exactly:
   - **Unchanged:** Identical records.
   - **Updated:** Existing records with modified status/attributes.
   - **Appended:** Genuinely new records.
   - **Excluded/Deleted:** Flagged for removal (must be explicitly confirmed).
3. **Receipt Emission:** State the exact counts (`N existing`, `+M added`, `K modified`) before and after applying changes.

### Invariant 3: Dual Representation Invariant (Grouped + Canonical Alphabetical)
Whenever updating an inventory, granka, or entity ledger:
1. **Analytical Grouped View:** Breakdown by category, direction, or responsible stakeholder with concise statuses (`na redahuvanni`, `na zatverdzhenni`, `stattya vidsutnya`, `lyshe portal`).
2. **Canonical Alphabetical Register:** A complete, un-truncated alphabetical register at the end of the report/document, enabling the user to scroll through and visually audit every single entity without clicking through multiple pages.

### Invariant 4: One-Pass Batch Execution
Never execute fragmented multi-step commands (>3 commands) to test, slice, or count rows. Write a single deterministic Python script in `gemini-env` (`BypassSandbox: true`) that parses, verifies schemas, computes the reconciliation, and updates dependent ledgers in one single execution pass.
