---
type: Reference
title: "Executive Brief — Target Surface Contract (`executive_brief`)"
description: "Extended canonical target specification for board updates, C-suite decision briefs, and 1-page strategic memos enforcing BLUF, Minto Pyramid SCQA, MECE options, and exact metric deltas."
tags: [eloquence, targets, executive_brief, bluf, pyramid-principle, scqa, okf]
status: stable
generated: { by: "agent:antigravity", at: "2026-12-15T10:30:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: L2
x-tqr-version: "2027.01.03"
---

# Executive Brief (`targets/executive_brief/`)

**Spine:** Decision first, MECE evidence second, explicit risk and owner third. An executive brief compresses complex operational reality into a 2-minute scannable decision surface where the leader never hunts for the ask.

---

## Purpose & Audience Calibration

- **Primary Audiences:** `executive_board`, C-suite leadership, investment committees, and senior `client_stakeholder` sponsors (`executive_enterprise_ops`).
- **Primary Intents:** `persuade_decide`, `inform_explain` (status/KPI brief), `negotiate_align`.
- **Diátaxis / House Profile:** `explanation` / `oreilly` + Barbara Minto Pyramid Principle (`SCQA` + `BLUF`) + ISO 24495-1:2023 findability.
- **Canonical Pairing:** Pairs with [`../../logic/README.md`](../../logic/README.md) (MECE division, sufficient reason) and [`../../architecture/human_presentation_and_formatting_laws.md`](../../architecture/human_presentation_and_formatting_laws.md) (`Evidence -> Mechanism -> Decision`).

---

## Structural Anatomy

1. **Header Strip:** Decision / Topic title, Date, Owner, Status (`Decision Needed` | `For Alignment` | `FYI`), and Deadline.
2. **BLUF — Bottom Line Up Front (`<= 75` words):** One concrete recommendation or status headline, quantified enterprise impact, and the exact decision required today.
3. **SCQA Context (3–5 lines):** *Situation* (verified baseline) -> *Complication* (what changed or blocks the goal) -> *Question* (exact decision fork).
4. **MECE Options & Trade-Off Table (2–3 options):** Include status-quo baseline, cost/timeline/risk delta, and reversibility classification (Two-Way vs. One-Way Door).
5. **Key Risks, Mitigations & Kill Criteria:** Top 2–3 failure modes with measurable stop/rollback thresholds.
6. **Next Step & Accountability:** Named single-threaded owner, first milestone date, and exact approval token requested.

---

## Quantitative Metrics Contract (`target_linter.py`)

| Metric | Target Range | Hard Bound | Rationale |
| :--- | :---: | :---: | :--- |
| **Total word count** | `200–750` words | `80–1200` words | Readable in 2–4 minutes before or at the start of a board meeting |
| **BLUF lead** | `35–65` words | `<= 75` words | Must fit above the fold on laptop or mobile |
| **Sentence rhythm (`stddev`)** | `>= 2.5` | `>= 2.2` | Punchy executive cadence; avoids sluggish bureaucratic walls |
| **Unquantified adjectives** | `0` | `0` | Replace *"significant growth"* with *"+18.4% MoM net retention"* |

---

## Pre-AI Craft Laws (`EN` & `UK`)

1. **Answer First, Chronology Never:** Executives read top-down; reverse-chronological detective stories waste scarce attention (Barbara Minto, `ELQ-R080`).
2. **One Number, One Baseline, One Timeframe:** Never write *"$240k savings"* without stating *"annualized vs. Q3 2026 run-rate"*.
3. **Separate Verified Facts from Forecasts:** Tag measured actuals (`Observed`) apart from modeled assumptions (`Projected`, `ELQ-R133`).
4. **Visible Reversibility:** Flag whether the recommendation is a reversible Two-Way Door or an irreversible One-Way Door requiring elevated sign-off.
5. **Kill Corporate Buzzwords:** Ban *"synergy"*, *"leverage"*, *"paradigm shift"*, *"robust"*, *"seamless"*, and Ukrainian bureaucratic calques (*«zdiysnyty optymizatsiyu»* -> *«skorotyty vytraty na 14%»*).

---

## Anti-Patterns & Banned AI Slop

- **Buried Ask:** Putting the budget request on page 3 after six paragraphs of historical background.
- **Single-Option Theater:** Presenting only one option disguised as analysis without a status-quo or alternative comparison.
- **Vanity Metrics Without Denominator:** Reporting *"3x faster"* without baseline latency, workload, or cost trade-off.
- **Orphan Subheadings:** Breaking MECE hierarchy with a single sub-section under a parent heading.

---

## When NOT to Use

Do **not** use `executive_brief` for deep engineering specifications (use [`../rfc_adr_memo/rules.md`](../rfc_adr_memo/rules.md)), evidentiary legal submissions (use [`../legal_forensic_brief/README.md`](../legal_forensic_brief/README.md)), academic papers (use [`../research/rules.md`](../research/rules.md)), or 1:1 personal coaching notes (use [`../personal_note/README.md`](../personal_note/README.md)).

## References

- [`../README.md`](../README.md) — Target Routing Matrix (17 surfaces).
- [`../rfc_adr_memo/rules.md`](../rfc_adr_memo/rules.md) — Technical RFC/ADR sibling rules.
- [`../../rules/07-visual-rhetoric-assertion-evidence-and-slides.md`](../../rules/07-visual-rhetoric-assertion-evidence-and-slides.md) — Minto Pyramid & SCQA rules (`ELQ-R073..R084`).
- [`../../rules/14-plain-language-iso24495-and-faceted-ia.md`](../../rules/14-plain-language-iso24495-and-faceted-ia.md) — ISO 24495 plain-language and findability rules (`ELQ-R157..R168`).
