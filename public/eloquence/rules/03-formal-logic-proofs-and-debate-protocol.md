---
type: Rule
title: "Formalna lohika, teoriya sporu Povarnina i protokol dovedennya (Formal Logic, Povarnin Debate Theory & Proof Protocol)"
description: "Pravyla RB-03 (ELQ-R025..ELQ-R036): chotyry zakony formalnoyi lohiky, vyznachennya cherez rid i vydovu vidminnist, podil MECE, try misheni sprostuvannya za Povarninym, zaborona pidminy tezy, kruhovoho dovedennya ta ad hominem, taktychna postupka i vykryttya khybnoyi dylemy."
tags: [eloquence, rules, rb-03, formal-logic, povarnin, debate-protocol, mece]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-30T08:55:00Z" }
verified:
  - { by: "agent:antigravity", at: "2026-11-30T08:55:00Z" }
stale_after: "2027-05-30"
ccm_layer: rules
tqr_version: "2026.11.29"
---

# Formalna lohika, teoriya sporu Povarnina i protokol dovedennya (`RB-03`)

**Spine:** Nadiyne dovedennya spyrayetsya na nezminnist tezy (*Law of Identity*), vidsutnist vnutrishnikh superechnostey (*Non-Contradiction*), dostatnyu pidstavu (*Sufficient Reason*), chystyy podil *MECE* za yedynoyu osnovoyu ta tochne rozriznennya misheney sprostuvannya (teza, arhumenty abo demonstratsiya) bez sofizmiv i *ad hominem*.

* **Rulebook ID:** `RB-03`
* **Categories:** `CAT-06`, `CAT-02`
* **Subordinate Skill:** `eloquence-forensic-debate`

## Zvedena tablytsya pravyl (`ELQ-R025..ELQ-R036`)

| Rule ID | Nazva | Aksioma | Antypatern | Perevirka |
| :--- | :--- | :--- | :--- | :--- |
| `ELQ-R025` | Zamorozhuvannya tezy (Zakon totozhnosti) (*Freeze the Exact Thesis Before Arguing*) | Under the Law of Identity (A is A), a thesis and its key terms must remain identical throughout a proof or debate. | Silently shifting from 'latency improved' to 'throughput improved' mid-argument. | `throughline_lock` |
| `ELQ-R026` | Zakon nesuperechnosti tverdzhen (*Eliminate Mutually Contradictory Claims*) | A claim and its negation cannot both hold in the same respect at the same time. | Claiming 'zero breaking changes' in the summary while listing a removed flag in Migration. | `negation_consistency_check` |
| `ELQ-R027` | Zakon dostatnoyi pidstavy (*Enforce Sufficient Reason for Every Claim*) | No judgment may be presented as true without sufficient, verifiable premises. | Asserting 'X is faster/better' without benchmark numbers, citations, or logical derivation. | `superlative_without_proof` |
| `ELQ-R028` | Vyznachennya ponyat cherez nayblyzhchyy rid i vydovu vidminnist (*Define Terms via Genus and Differentia*) | Clear definitions name the nearest parent class (genus) and the distinguishing feature (differentia), avoiding circularity. | Defining a service by repeating its own name or listing vague marketing adjectives. | `definition_precision_check` |
| `ELQ-R029` | Podil MECE za yedynoyu osnovoyu (*Enforce Single-Basis MECE Classification*) | Classify categories along one shared criterion at a time so buckets are mutually exclusive and collectively exhaustive. | Mixing deployment targets, programming languages, and enterprise units in one bullet list. | `mece_axis_check` |
| `ELQ-R030` | Try misheni sprostuvannya za Povarninym (*Target Thesis, Arguments, or Demonstration Precisely*) | Refutation succeeds by falsifying the thesis directly, refuting a supporting premise, or exposing an invalid inference link. | Disproving a minor illustration and claiming the entire thesis collapsed. | `refutation_target_check` |
| `ELQ-R031` | Zaborona pidminy tezy (ignoratio elenchi) (*Block Thesis Substitution and Goalpost Moving*) | Never refute an easier adjacent claim while pretending you answered the original proposition. | Responding to 'Is this migration safe?' by proving 'The new library is popular.' | `throughline_lock` |
| `ELQ-R032` | Zaborona kruhovoho dovedennya (petitio principii) (*Reject Circular Proofs and Begging the Question*) | A premise cannot assume the very conclusion it is meant to establish. | Arguing 'System X is reliable because it never fails in production.' | `circular_claim_check` |
| `ELQ-R033` | Zaborona perekhodu na osobystist (ad hominem) (*Attack Premises, Never Motives or Persons*) | Personal attributes or past inconsistencies of an author never falsify a logical proposition. | Dismissing a code review finding because of the reviewer's team or seniority. | `neutral_evidence_tone` |
| `ELQ-R034` | Taktychna postupka (Concessio) zadlya izolyatsiyi vyrishalnoyi tezy (*Concede Minor Points to Isolate the Decisive Hinge*) | Granting valid minor objections builds Ethos and forces debate onto the single decisive premise. | Fighting every minor nitpick until the audience tunes out. | `steelman_concession_check` |
| `ELQ-R035` | Zvedennya do absurdu cherez hranychni umovy (*Test Rules via Boundary-Case Reductio ad Absurdum*) | Demonstrate a universal rule's flaw by applying it faithfully to a concrete boundary case. | Using sarcastic hyperbole instead of a faithful boundary counterexample. | `counterexample_check` |
| `ELQ-R036` | Vykryttya khybnoyi dylemy (tertium datur) (*Expose False Dilemmas by Naming Viable Third Options*) | Never accept a forced binary choice when a hybrid, phased, or orthogonal third path exists. | Framing architecture choices as 'Rewrite everything from scratch or do nothing.' | `options_tradeoff_check` |

---

---

## Deep Reference

See the unabridged specification in [03-formal-logic-proofs-and-debate-protocol-deep-reference.md](../references/rules/03-formal-logic-proofs-and-debate-protocol-deep-reference.md).
