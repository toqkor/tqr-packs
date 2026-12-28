---
type: Reference
title: "Legal & Forensic Brief — Target Surface Contract (`legal_forensic_brief`)"
description: "Extended canonical target specification for forensic briefs, compliance analyses, regulatory filings, and evidentiary rebuttals combining classical Status Causae with ISO 24495-2:2025 Legal Plain Language."
tags: [eloquence, targets, legal_forensic_brief, status-causae, iso-24495-2, forensic-rhetoric, okf]
status: stable
generated: { by: "agent:antigravity", at: "2026-12-15T10:30:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: L2
x-tqr-version: "2027.01.03"
---

# Legal & Forensic Brief (`targets/legal_forensic_brief/`)

**Spine:** Isolate the exact *Status Causae* before arguing a single point, bind every factual assertion to an immutable exhibit or statutory citation, and communicate rights, duties, and consequences with **ISO 24495-2:2025** plain legal clarity without diluting legal precision.

---

## Purpose & Audience Calibration

- **Primary Audiences:** Judges, arbitrators, regulatory examiners, legal counsel, compliance boards, and affected citizens/counterparties (`legal_forensic`).
- **Primary Intents:** `defend_rebut`, `persuade_decide`, `inform_explain` (statutory obligations/rights), `review_critique` (forensic linguistic or evidentiary audit).
- **Diátaxis / House Profile:** `reference` / `editorial_corpus` (strict factual fidelity, Two-Track observed vs. inferred discipline) + classical Forensic *Dispositio* + **ISO 24495-2:2025 (Plain language — Part 2: Legal communication)**.
- **Canonical Pairing:** Pairs with [`../../logic/README.md`](../../logic/README.md), [`../../logic/povarnin-art-of-dispute-and-eristics.md`](../../logic/povarnin-art-of-dispute-and-eristics.md), [`../../rhetoric_canons/attic-forensic-hispanic-and-kyivan-traditions.md`](../../rhetoric_canons/attic-forensic-hispanic-and-kyivan-traditions.md), and [`../../editing/textology-paleography-and-forensic-attribution.md`](../../editing/textology-paleography-and-forensic-attribution.md).

---

## Classical *Status Causae* Gate (Mandatory Step 1)

Before drafting *Narratio* or *Confirmatio*, lock which of the four classical forensic stases governs the dispute (Hermagoras, Cicero *De Inventione*, Quintilian *Inst. Orat.* III.6, A. Koni):

| Stasis (*Status*) | Latin / Ukrainian | Core Legal Question | Required Proof Mode |
| :---: | :--- | :--- | :--- |
| **1** | *Coniectura* (Vstanovlennya faktu) | Did the act or event occur, and who committed it? | Primary exhibits, timestamps, chain of custody, corroborating witnesses |
| **2** | *Finitio* (Kvalifikatsiya / vyznachennya) | Under which exact legal definition or statutory element does the act fall? | Statutory text, element-by-element mapping, binding precedent |
| **3** | *Qualitas* (Otsinka pravomirnosti / pom'yakshennya) | Was the act justified, excused, proportionate, or mitigated? | Statutory exceptions, proportionality test, mitigating record |
| **4** | *Translatio* (Pidsudnist / protsedura) | Does this forum, procedure, or limitation period properly govern the claim? | Jurisdictional rules, standing, limitation statutes, procedural defects |

---

## ISO 24495-2:2025 Legal Plain Language Integration

Every legal communication aimed at decision-makers, clients, or citizens applies the four ISO 24495-1:2023 / ISO 24495-2:2025 principles while preserving exact statutory meaning:

1. **Relevant (Relevantnist):** Put the legal issue, governing obligation, deadline, and consequence upfront—never bury a forfeiture deadline inside Clause 14(c)(ii).
2. **Findable (Znakhidnist):** Use informative, task- or issue-oriented headings (*«1. Issue: Whether Clause 8.2 Caps Consequential Damages»*, not *«Section I. General Provisions»*), numbered paragraphs, and scannable tables for deadlines/remedies.
3. **Understandable (Zrozumilist):** Retain mandatory legal terms of art verbatim, define them on first use in plain words, replace archaic doublets (*null and void* -> *void*; *cease and desist* -> *stop*; UK *«maye mistse fakt porushennya»* -> *«porusheno»*), and keep conditional clauses (`if / unless / except`) visually separated as bulleted lists.
4. **Usable (Prydatnist do diyi):** State explicitly who must act, what action satisfies or breaches the rule, by what date, and where to file or appeal.

---

## Structural Anatomy (Classical Forensic *Dispositio* × ISO 24495-2)

1. **Caption & Question Presented (*Status Causae*):** Exact forum, parties, governing stasis, and 1–2 sentence issue statement.
2. **Short Answer / Relief Requested (BLUF):** Direct answer and exact order/remedy sought.
3. **Statement of Verified Facts (*Narratio*):** Strictly chronological, neutral, non-argumentative facts with inline exhibit/record citations (`[Ex. A, p. 4]`). Zero unverified adjectives.
4. **Argument (*Confirmatio*):** Syllogistic legal proof (*Major premise*: statute/precedent -> *Minor premise*: verified record fact -> *Conclusion*), organized by independent grounds.
5. **Preemptive Rebuttal (*Refutatio*):** Steelman the strongest counter-argument, concede non-material points to build *ethos*, and dismantle the decisive premise with primary evidence.
6. **Conclusion & Prayer for Relief (*Peroratio*):** Concise synthesis of legal grounds and exact actionable disposition.

---

## Quantitative Metrics Contract (`target_linter.py`)

| Metric | Target Range | Hard Bound | Rationale |
| :--- | :---: | :---: | :--- |
| **Word count** | `300–3500` words | `150–6000` words | Complete evidentiary proof without padding |
| **Sentence rhythm (`stddev`)** | `>= 2.5` | `>= 2.2` | Balances analytical precision with readable clause cadence |
| **Uncited factual assertions** | `0` | `0` | Every factual claim maps to a record exhibit or verifiable source |
| **Archaic legalisms / AI-slop** | `0` | `0` | ISO 24495-2 bans dead legalese (*heretofore, aforementioned*) and synthetic hype |

---

## Anti-Patterns & Banned AI Slop

- **Stasis Confusion:** Arguing moral fairness (*Qualitas*) when the opposing brief challenges jurisdiction (*Translatio*) or timeline proof (*Coniectura*).
- **Citation Hallucination (`ELQ-R134`):** Attaching a statute, case number, or exhibit that does not support the exact proposition stated.
- **Legalese Fog:** Stacking 70-word passive sentences with nested negatives (*"notwithstanding any provision to the contrary, it shall not be deemed inapplicable..."*).
- **Ad Hominem Pathos:** Substituting invective for record facts—destroys judicial *ethos* (Anatoliy Koni, Francis Wellman).

---

## When NOT to Use

Do **not** apply `legal_forensic_brief` simplification to verbatim statutory quotations, signed contract clauses under litigation, or notarized evidentiary exhibits where altering a single character corrupts the legal record. Quote verbatim first; place ISO 24495-2 plain-language explanation alongside or beneath the quotation.

## References

- [`../README.md`](../README.md) — Target Routing Matrix (17 surfaces).
- [`../../rules/02-forensic-oratory-cross-examination-and-speeches.md`](../../rules/02-forensic-oratory-cross-examination-and-speeches.md) — Forensic rules (`ELQ-R013..R024`).
- [`../../rules/14-plain-language-iso24495-and-faceted-ia.md`](../../rules/14-plain-language-iso24495-and-faceted-ia.md) — ISO 24495-1/2 rules (`ELQ-R157..R168`).
- [`../../practices_and_examples/EX-09-forensic-defense-koni-status-causae.md`](../../practices_and_examples/EX-09-forensic-defense-koni-status-causae.md) — Worked *Status Causae* forensic exemplar.
- [`../../practices_and_examples/EX-11-iso24495-plain-legal-rewrite.md`](../../practices_and_examples/EX-11-iso24495-plain-legal-rewrite.md) — Worked ISO 24495-2 legal plain-language rewrite.
- ISO 24495-2:2025 (*Plain language — Part 2: Legal communication*): https://www.iso.org/standard/85478.html
