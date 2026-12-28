---
type: Reference
title: "Science Governance Full Reference"
description: "Complete L3 scientific governance standard covering Popperian falsification, FAIR4RS attested provenance, scientific nomenclature, active edition guards, and 4-state abstention."
tags: [tqr, science, governance, fair4rs, provenance, nomenclature, abstention]
status: draft
generated: { by: "agent:w11-pub-corpora-b", at: "2026-12-25T12:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Science Governance Full Reference

## 1. Epistemic State Machine (`4-State Abstention`)

Every empirical claim evaluated by the `science` pack maps deterministically to one of four mutually exclusive states:

| State | Trigger Condition | Required Disposition |
| :--- | :--- | :--- |
| **`VERIFIED`** | Falsifiable, active edition valid, primary sources present, zero contradictions, statistically supported or TOST-equivalent | Eligible for downstream synthesis |
| **`UNVERIFIED`** | Missing falsifier, missing observable, or zero primary supporting sources | Halt promotion until primary evidence arrives |
| **`INCONCLUSIVE`** | Active edition valid, but underpowered (`p > alpha` without TOST equivalence) or balanced source disagreement | Report uncertainty transparently; prohibit binary conclusion |
| **`QUARANTINED`** | Tautological phrasing, superseded edition (`ICD-10`, `DSM-IV`, `PRISMA 2009`, `CONSORT 2010`), or majority contradicting evidence | Exclude from active evidence base and log quarantine reason |

## 2. Scientific Nomenclature and Historical Lexicography Guard

- Preserve authoritative international taxonomies verbatim: `IUPAC` (chemistry), `ICZN` (zoology), `ICN` (botany), `HGNC` (human gene symbols), `WHO ICD-11`, and `APA DSM-5-TR`.
- Maintain strict separation between contemporary normative terminology and historical source spelling during archival or philological transcription.
- Never silently modernize primary archival spellings without recording both diplomatic transcription and normalized lemma.

## 3. FAIR4RS Digital Objects and Attested Provenance

- Package datasets, notebooks, and deterministic scripts following `FAIR4RS` and `RO-Crate 1.2` principles (Findable, Accessible, Interoperable, Reusable).
- Seal reproducible computation outputs with cryptographic SHA-256 digests (`QUIPU/2.0`) and preserve independent verification (`author != verifier`).
- Track knowledge retention decay using spaced-repetition scheduling (`FSRS v5`) when maintaining long-lived scientific reference collections.
