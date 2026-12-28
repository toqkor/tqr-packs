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

## Detalni spetsyfikatsiyi pravyl

### `ELQ-R025`: Zamorozhuvannya tezy (Zakon totozhnosti) (*Freeze the Exact Thesis Before Arguing*)
* **Slug:** `freeze_thesis_law_of_identity` | **Severity:** `critical` | **Deterministic Check:** `throughline_lock`
* **Target Surfaces:** `rfc_adr_memo`, `research`, `legal_forensic_brief`, `article`
* **Intents:** `defend_rebut`, `persuade_decide`, `synthesise_research` | **Languages:** `en`, `uk`, `ru`
* **Aksioma:** Under the Law of Identity (*A is A*), a thesis and its key terms must remain identical throughout a proof or debate.
* **Pershodzherela:** Povarnin Iskusstvo Spora 1923 (CAT-06); Aristotle Organon.
* **Antypatern:** Silently shifting from 'latency improved' to 'throughput improved' mid-argument.
* **Praktychne zastosuvannya:** Write the 1-sentence thesis at the top of the draft and audit every section against it.
* **Koly NE zastosovuvaty:** Exploratory freewriting.

### `ELQ-R026`: Zakon nesuperechnosti tverdzhen (*Eliminate Mutually Contradictory Claims*)
* **Slug:** `law_of_non_contradiction` | **Severity:** `critical` | **Deterministic Check:** `negation_consistency_check`
* **Target Surfaces:** `rfc_adr_memo`, `docs_runbook`, `research`, `executive_brief`
* **Intents:** `inform_explain`, `persuade_decide`, `review_critique` | **Languages:** `en`, `uk`, `ru`
* **Aksioma:** A claim and its negation cannot both hold in the same respect at the same time.
* **Pershodzherela:** Povarnin O Teorii i Praktike Spora (CAT-06); Konverskyi Lohika (CAT-06).
* **Antypatern:** Claiming 'zero breaking changes' in the summary while listing a removed flag in Migration.
* **Praktychne zastosuvannya:** Run a cross-section consistency check between summary claims and constraints.
* **Koly NE zastosovuvaty:** Deliberate literary paradoxes.

### `ELQ-R027`: Zakon dostatnoyi pidstavy (*Enforce Sufficient Reason for Every Claim*)
* **Slug:** `law_of_sufficient_reason` | **Severity:** `high` | **Deterministic Check:** `superlative_without_proof`
* **Target Surfaces:** `research`, `rfc_adr_memo`, `executive_brief`, `ai_chat_response`
* **Intents:** `persuade_decide`, `synthesise_research`, `review_critique` | **Languages:** `en`, `uk`, `multilingual`
* **Aksioma:** No judgment may be presented as true without sufficient, verifiable premises.
* **Pershodzherela:** Leibniz / Povarnin (CAT-06); Khomenko Lohika (CAT-06).
* **Antypatern:** Asserting 'X is faster/better' without benchmark numbers, citations, or logical derivation.
* **Praktychne zastosuvannya:** Attach either empirical measurement or deductive derivation to every normative claim.
* **Koly NE zastosovuvaty:** Subjective taste preferences.

### `ELQ-R028`: Vyznachennya ponyat cherez nayblyzhchyy rid i vydovu vidminnist (*Define Terms via Genus and Differentia*)
* **Slug:** `genus_differentia_definition` | **Severity:** `medium` | **Deterministic Check:** `definition_precision_check`
* **Target Surfaces:** `research`, `docs_runbook`, `rfc_adr_memo`, `legal_forensic_brief`
* **Intents:** `inform_explain`, `defend_rebut` | **Languages:** `en`, `uk`, `multilingual`
* **Aksioma:** Clear definitions name the nearest parent class (*genus*) and the distinguishing feature (*differentia*), avoiding circularity.
* **Pershodzherela:** Aristotle Topics; Zherebkin Lohika (CAT-06).
* **Antypatern:** Defining a service by repeating its own name or listing vague marketing adjectives.
* **Praktychne zastosuvannya:** Use crisp 1-sentence *genus+differentia* definitions in glossaries and specs.
* **Koly NE zastosovuvaty:** Conversational banter.

### `ELQ-R029`: Podil MECE za yedynoyu osnovoyu (*Enforce Single-Basis MECE Classification*)
* **Slug:** `mece_single_basis_division` | **Severity:** `high` | **Deterministic Check:** `mece_axis_check`
* **Target Surfaces:** `rfc_adr_memo`, `presentation`, `research`, `executive_brief`
* **Intents:** `inform_explain`, `synthesise_research` | **Languages:** `en`, `uk`, `multilingual`
* **Aksioma:** Classify categories along one shared criterion at a time so buckets are mutually exclusive and collectively exhaustive.
* **Pershodzherela:** Minto Pyramid Principle (CAT-06); Povarnin (CAT-06).
* **Antypatern:** Mixing deployment targets, programming languages, and enterprise units in one bullet list.
* **Praktychne zastosuvannya:** Verify every table or list shares one classification axis.
* **Koly NE zastosovuvaty:** Narrative anecdotes.

### `ELQ-R030`: Try misheni sprostuvannya za Povarninym (*Target Thesis, Arguments, or Demonstration Precisely*)
* **Slug:** `distinguish_proof_vs_refutation_targets` | **Severity:** `high` | **Deterministic Check:** `refutation_target_check`
* **Target Surfaces:** `legal_forensic_brief`, `rfc_adr_memo`, `ai_chat_response`, `article`
* **Intents:** `defend_rebut`, `review_critique` | **Languages:** `en`, `uk`, `ru`
* **Aksioma:** Refutation succeeds by falsifying the thesis directly, refuting a supporting premise, or exposing an invalid inference link.
* **Pershodzherela:** Povarnin Iskusstvo Spora 1923 (CAT-06).
* **Antypatern:** Disproving a minor illustration and claiming the entire thesis collapsed.
* **Praktychne zastosuvannya:** State explicitly whether your critique targets the thesis, a premise, or the inference.
* **Koly NE zastosovuvaty:** Friendly encouragement notes.

### `ELQ-R031`: Zaborona pidminy tezy (ignoratio elenchi) (*Block Thesis Substitution and Goalpost Moving*)
* **Slug:** `detect_ignoratio_elenchi` | **Severity:** `high` | **Deterministic Check:** `throughline_lock`
* **Target Surfaces:** `legal_forensic_brief`, `ai_chat_response`, `email`, `rfc_adr_memo`
* **Intents:** `defend_rebut`, `review_critique` | **Languages:** `en`, `uk`, `multilingual`
* **Aksioma:** Never refute an easier adjacent claim while pretending you answered the original proposition.
* **Pershodzherela:** Povarnin (CAT-06); Schopenhauer Art of Controversy (CAT-06).
* **Antypatern:** Responding to 'Is this migration safe?' by proving 'The new library is popular.'
* **Praktychne zastosuvannya:** Quote the exact original question before presenting your answer.
* **Koly NE zastosovuvaty:** Creative association exercises.

### `ELQ-R032`: Zaborona kruhovoho dovedennya (petitio principii) (*Reject Circular Proofs and Begging the Question*)
* **Slug:** `detect_petitio_principii` | **Severity:** `high` | **Deterministic Check:** `circular_claim_check`
* **Target Surfaces:** `research`, `rfc_adr_memo`, `legal_forensic_brief`
* **Intents:** `defend_rebut`, `synthesise_research` | **Languages:** `en`, `uk`, `multilingual`
* **Aksioma:** A premise cannot assume the very conclusion it is meant to establish.
* **Pershodzherela:** Povarnin (CAT-06); Copi Introduction to Logic (CAT-06).
* **Antypatern:** Arguing 'System X is reliable because it never fails in production.'
* **Praktychne zastosuvannya:** Require independent external evidence for every load-bearing premise.
* **Koly NE zastosovuvaty:** Axiomatic definitions clearly labeled as axioms.

### `ELQ-R033`: Zaborona perekhodu na osobystist (ad hominem) (*Attack Premises, Never Motives or Persons*)
* **Slug:** `ban_ad_hominem_and_tu_quoque` | **Severity:** `critical` | **Deterministic Check:** `neutral_evidence_tone`
* **Target Surfaces:** `ai_chat_response`, `slack_messengers`, `rfc_adr_memo`, `legal_forensic_brief`
* **Intents:** `review_critique`, `defend_rebut` | **Languages:** `en`, `uk`, `multilingual`
* **Aksioma:** Personal attributes or past inconsistencies of an author never falsify a logical proposition.
* **Pershodzherela:** Povarnin (CAT-06); Schopenhauer (CAT-06).
* **Antypatern:** Dismissing a code review finding because of the reviewer's team or seniority.
* **Praktychne zastosuvannya:** Rewrite every critique to reference code behavior, data, or spec clauses only.
* **Koly NE zastosovuvaty:** Biographical profiles.

### `ELQ-R034`: Taktychna postupka (Concessio) zadlya izolyatsiyi vyrishalnoyi tezy (*Concede Minor Points to Isolate the Decisive Hinge*)
* **Slug:** `concessio_tactical_yield` | **Severity:** `medium` | **Deterministic Check:** `steelman_concession_check`
* **Target Surfaces:** `legal_forensic_brief`, `email`, `rfc_adr_memo`, `speech`
* **Intents:** `defend_rebut`, `negotiate_align` | **Languages:** `en`, `uk`, `multilingual`
* **Aksioma:** Granting valid minor objections builds *Ethos* and forces debate onto the single decisive premise.
* **Pershodzherela:** Quintilian V.13; Povarnin (CAT-06).
* **Antypatern:** Fighting every minor nitpick until the audience tunes out.
* **Praktychne zastosuvannya:** Open refutations with 'Granted X holds; the decisive question remains Y.'
* **Koly NE zastosovuvaty:** Strict compliance pass/fail logs.

### `ELQ-R035`: Zvedennya do absurdu cherez hranychni umovy (*Test Rules via Boundary-Case Reductio ad Absurdum*)
* **Slug:** `reductio_ad_absurdum_bounds` | **Severity:** `medium` | **Deterministic Check:** `counterexample_check`
* **Target Surfaces:** `rfc_adr_memo`, `ai_chat_response`, `legal_forensic_brief`
* **Intents:** `defend_rebut`, `review_critique` | **Languages:** `en`, `uk`, `multilingual`
* **Aksioma:** Demonstrate a universal rule's flaw by applying it faithfully to a concrete boundary case.
* **Pershodzherela:** Povarnin (CAT-06); Aristotle Prior Analytics.
* **Antypatern:** Using sarcastic hyperbole instead of a faithful boundary counterexample.
* **Praktychne zastosuvannya:** Supply one minimal reproducible counterexample in bug reports and logic audits.
* **Koly NE zastosovuvaty:** Warm interpersonal empathy.

### `ELQ-R036`: Vykryttya khybnoyi dylemy (tertium datur) (*Expose False Dilemmas by Naming Viable Third Options*)
* **Slug:** `expose_false_dilemma` | **Severity:** `high` | **Deterministic Check:** `options_tradeoff_check`
* **Target Surfaces:** `rfc_adr_memo`, `executive_brief`, `email`
* **Intents:** `persuade_decide`, `negotiate_align` | **Languages:** `en`, `uk`, `multilingual`
* **Aksioma:** Never accept a forced binary choice when a hybrid, phased, or orthogonal third path exists.
* **Pershodzherela:** Povarnin (CAT-06); ideation_core Structured Contradiction Resolution.
* **Antypatern:** Framing architecture choices as 'Rewrite everything from scratch or do nothing.'
* **Praktychne zastosuvannya:** Include at least three options (or explain why only two are feasible) in ADRs.
* **Koly NE zastosovuvaty:** Genuine boolean circuit states.

---

## When NOT to Use

* Ne zastosovuyte formalno-lohichnyy protokol (`ELQ-R025`, `ELQ-R031`, `ELQ-R035`) do vilnoho mozkovoho shturmu (*exploratory freewriting*), khudozhnikh paradoksiv chy teplykh mizhosobystisnykh rozmov.
* Ne vymahayte *genus+differentia* (`ELQ-R028`) u nevymushenomu dialozi ta ne nav'yazuyte try varianty (`ELQ-R036`) dlya spravzhnikh bulevykh staniv aparatnoyi chy prohramnoyi lohiky.
* Ne vymahayte empirychnykh dokaziv (`ELQ-R027`) dlya suto sub'yektyvnykh estetychnykh upodoban.

## References

* S. I. Povarnin, *Iskusstvo Spora: O Teorii i Praktike Spora* (1923) (`CAT-06`).
* Aristotle, *Organon* (*Topics*, *Prior Analytics*).
* A. Ye. Konverskyi, *Lohika* (`CAT-06`).
* I. V. Khomenko, *Lohika* (`CAT-06`).
* V. Yu. Zherebkin, *Lohika* (`CAT-06`).
* Barbara Minto, *The Pyramid Principle* (`CAT-06`).
* Arthur Schopenhauer, *The Art of Controversy* (`CAT-06`).
* Irving M. Copi, *Introduction to Logic* (`CAT-06`).
* Quintilian, *Institutio Oratoria* (Book V.13).
* ideation_core Structured Contradiction Resolution Framework.
