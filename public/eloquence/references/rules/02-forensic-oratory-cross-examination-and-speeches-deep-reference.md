---
type: Rule
title: "Sudove krasnomovstvo, perekhresnyy dopyt i velyki istorychni promovy (Forensic Oratory, Cross-Examination & Great Historical Speeches)"
description: "Pravyla RB-02 (ELQ-R013..ELQ-R024): dystsyplina perekhresnoho dopytu (odyn fakt na zapytannya, zhodnykh nepidkriplenykh zapytan, vchasna zupynka), sudova humanizatsiya, strymana velych, vyperedzhennya zaperechen ta istorychna publitsystyka."
tags: [eloquence, rules, rb-02, forensic-oratory, cross-examination, historical-speeches]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-30T08:55:00Z" }
verified:
  - { by: "agent:antigravity", at: "2026-11-30T08:55:00Z" }
stale_after: "2027-05-30"
ccm_layer: rules
tqr_version: "2026.11.29"
---

# Sudove krasnomovstvo, perekhresnyy dopyt i velyki istorychni promovy (`RB-02`)

**Spine:** Sudova ta hromadyanska rytoryka peremahaye ne huchnistyu epitetiv, a atomarnymy zapytannyamy perekhresnoho dopytu, dokumentalnoyu oporoyu na pershodzherela, strymanoyu tochnistyu faktu, systematychnym vyperedzhennyam zaperechen i perevedennyam abstraktnykh norm u konkretnu lyudsku dolyu.

* **Rulebook ID:** `RB-02`
* **Categories:** `CAT-11`, `CAT-02`
* **Subordinate Skill:** `eloquence-forensic-debate`

## Zvedena tablytsya pravyl (`ELQ-R013..ELQ-R024`)

| Rule ID | Nazva | Aksioma | Antypatern | Perevirka |
| :--- | :--- | :--- | :--- | :--- |
| `ELQ-R013` | Odyn fakt na odne zapytannya v perekhresnomu dopyti (*Ask One Fact Per Leading Question*) | In forensic inquiry, compound questions let a witness evade; single-fact questions lock the record. | Asking multi-clause questions during incident postmortems or audits. | `single_claim_atomicity` |
| `ELQ-R014` | Ne stav zapytannya, vidpovid na yake nebezpechno nevidoma (*Never Ask an Unanchored Cross-Exam Question*) | In adversarial defense, ask only questions whose answer you can prove from documents or logs. | Inviting open speculation during a formal defense or compliance review. | `citation_evidence_guard` |
| `ELQ-R015` | Zupynys u moment dovedennya tezy (*Stop the Inquiry the Moment the Point Is Won*) | Never ask the 'one question too many' that lets an opponent explain away a concession. | Over-explaining a point after the evidence already proved it. | `paragraph_word_ceiling` |
| `ELQ-R016` | Perevedennya abstraktnoho zakonu v lyudsku dolyu (*Translate Abstract Rules into Concrete Human Stakes*) | Great courtroom and civic advocates make jurors feel the lived human consequence behind technical statutes. | Defending a system or policy purely with dry statutory numbers. | `concrete_actor_check` |
| `ELQ-R017` | Strymana velych i tochnist faktu na starti zvynuvachennya (*Open High-Stakes Indictments with Measured Restraint*) | When gravity speaks for itself, calm factual precision carries greater moral authority than adjectives. | Inflating serious findings with dramatic exclamation marks and adjectives. | `significance_inflation` |
| `ELQ-R018` | Yasnist pamfletu: zdorovyy hluzd proty skholastyky (*Use Plain Common Sense to Break Institutional Inertia*) | Transform complex constitutional or architectural deadlocks into vivid, everyday first principles. | Hiding simple architectural flaws behind impenetrable academic terminology. | `jargon_budget_check` |
| `ELQ-R019` | Systematychne vyperedzhennya zaperechen (Federalist) (*Preempt Every Major Objection Systematically*) | Address institutional fears directly in sequence so skeptics see their concerns were engineered into the design. | Ignoring known objections hoping reviewers will overlook them. | `steelman_concession_check` |
| `ELQ-R020` | Moralnyy kontrast mizh deklarovanym idealom i realnistyu (*Expose the Gap Between Stated Principle and Lived Reality*) | Anchor critique in the audience's own professed ideals before contrasting them with observed reality. | Condemning an audience from outside their value system. | `contrastive_gap_check` |
| `ELQ-R021` | Anaforychna hradatsiya faktiv (J'Accuse) (*Use Anaphoric Escalation Only for Verified Indictments*) | Repeating a crisp rhythmic stem across numbered factual charges builds unstoppable cumulative force. | Using dramatic repetition on trivial bugs or routine feature requests. | `anaphora_budget_guard` |
| `ELQ-R022` | Konstytutsiyna tochnist prav, mezh i vidpovidalnosti (*Specify Mutual Rights, Boundaries, and Recourse Explicitly*) | Ukrainian state-building prose (Orlyk 1710, UNR Universals) binds lofty principle to exact institutional checks. | Writing aspirational mission statements with zero enforcement boundaries. | `when_not_to_use_present` |
| `ELQ-R023` | Dokumentalna dokazovist u publitsystytsi (Dzyuba / Chornovil) (*Ground Civic Critique in Verifiable Primary Citations*) | When challenging dominant orthodoxies, rely on the opponent's own public records and exact statistics rather than invective. | Relying on sweeping political labels without primary citations. | `citation_evidence_guard` |
| `ELQ-R024` | Spershu spilna tsinnist i misiya, potim vtrata (Perikl) (*Anchor Collective Identity Before Addressing Loss*) | In moments of crisis, articulate what the community stands for and why the work matters before mourning setbacks. | Leading a crisis address with panic or aimless blame. | `bluf_opening` |

---

## Detalni spetsyfikatsiyi pravyl

### `ELQ-R013`: Odyn fakt na odne zapytannya v perekhresnomu dopyti (*Ask One Fact Per Leading Question*)
* **Slug:** `cross_exam_one_fact_per_question` | **Severity:** `high` | **Deterministic Check:** `single_claim_atomicity`
* **Target Surfaces:** `legal_forensic_brief`, `ai_chat_response`, `rfc_adr_memo`
* **Intents:** `defend_rebut`, `review_critique` | **Languages:** `en`, `uk`, `multilingual`
* **Aksioma:** In forensic inquiry, compound questions let a witness evade; single-fact questions lock the record.
* **Pershodzherela:** Wellman Art of Cross-Examination (CAT-11); Younger Ten Commandments (CAT-11).
* **Antypatern:** Asking multi-clause questions during incident postmortems or audits.
* **Praktychne zastosuvannya:** Split multi-part audit or Q&A questions into atomic single-fact checks.
* **Koly NE zastosovuvaty:** Open-ended discovery coaching.

### `ELQ-R014`: Ne stav zapytannya, vidpovid na yake nebezpechno nevidoma (*Never Ask an Unanchored Cross-Exam Question*)
* **Slug:** `never_ask_unknown_answer_cross` | **Severity:** `high` | **Deterministic Check:** `citation_evidence_guard`
* **Target Surfaces:** `legal_forensic_brief`, `speech`, `rfc_adr_memo`
* **Intents:** `defend_rebut` | **Languages:** `en`, `uk`, `multilingual`
* **Aksioma:** In adversarial defense, ask only questions whose answer you can prove from documents or logs.
* **Pershodzherela:** Younger Ten Commandments (CAT-11); Harris Hints on Advocacy (CAT-11).
* **Antypatern:** Inviting open speculation during a formal defense or compliance review.
* **Praktychne zastosuvannya:** Anchor every adversarial challenge to a cited log line, commit, or exhibit.
* **Koly NE zastosovuvaty:** Collaborative brainstorming or Schein Humble Inquiry.

### `ELQ-R015`: Zupynys u moment dovedennya tezy (*Stop the Inquiry the Moment the Point Is Won*)
* **Slug:** `stop_when_point_won` | **Severity:** `medium` | **Deterministic Check:** `paragraph_word_ceiling`
* **Target Surfaces:** `legal_forensic_brief`, `email`, `speech`, `ai_chat_response`
* **Intents:** `defend_rebut`, `persuade_decide` | **Languages:** `en`, `uk`, `multilingual`
* **Aksioma:** Never ask the 'one question too many' that lets an opponent explain away a concession.
* **Pershodzherela:** Wellman Art of Cross-Examination (CAT-11); Younger Ten Commandments (CAT-11).
* **Antypatern:** Over-explaining a point after the evidence already proved it.
* **Praktychne zastosuvannya:** Cut redundant summary paragraphs once the decisive proof lands.
* **Koly NE zastosovuvaty:** Pedagogical tutorials needing worked repetition.

### `ELQ-R016`: Perevedennya abstraktnoho zakonu v lyudsku dolyu (*Translate Abstract Rules into Concrete Human Stakes*)
* **Slug:** `humanize_abstract_harm_darrow` | **Severity:** `medium` | **Deterministic Check:** `concrete_actor_check`
* **Target Surfaces:** `legal_forensic_brief`, `speech`, `article`
* **Intents:** `persuade_decide`, `defend_rebut`, `inspire_storytell` | **Languages:** `en`, `uk`, `ru`
* **Aksioma:** Great courtroom and civic advocates make jurors feel the lived human consequence behind technical statutes.
* **Pershodzherela:** Darrow Plea in Own Defense (CAT-11); Spasovich Sudebnye Rechi (CAT-11).
* **Antypatern:** Defending a system or policy purely with dry statutory numbers.
* **Praktychne zastosuvannya:** Ground policy arguments in one concrete human or operational scenario.
* **Koly NE zastosovuvaty:** API schema reference docs.

### `ELQ-R017`: Strymana velych i tochnist faktu na starti zvynuvachennya (*Open High-Stakes Indictments with Measured Restraint*)
* **Slug:** `sovereign_restraint_jackson` | **Severity:** `critical` | **Deterministic Check:** `significance_inflation`
* **Target Surfaces:** `legal_forensic_brief`, `executive_brief`, `research`
* **Intents:** `defend_rebut`, `inform_explain` | **Languages:** `en`, `uk`, `multilingual`
* **Aksioma:** When gravity speaks for itself, calm factual precision carries greater moral authority than adjectives.
* **Pershodzherela:** Jackson Nuremberg Opening Statement 1945 (CAT-11); Lincoln Gettysburg Address (CAT-11).
* **Antypatern:** Inflating serious findings with dramatic exclamation marks and adjectives.
* **Praktychne zastosuvannya:** Strip emotional adjectives from high-severity postmortems and legal briefs.
* **Koly NE zastosovuvaty:** Celebratory team shoutouts.

### `ELQ-R018`: Yasnist pamfletu: zdorovyy hluzd proty skholastyky (*Use Plain Common Sense to Break Institutional Inertia*)
* **Slug:** `plain_reason_pamphlet_paine` | **Severity:** `high` | **Deterministic Check:** `jargon_budget_check`
* **Target Surfaces:** `article`, `website`, `speech`, `rfc_adr_memo`
* **Intents:** `persuade_decide`, `inform_explain` | **Languages:** `en`, `uk`, `multilingual`
* **Aksioma:** Transform complex constitutional or architectural deadlocks into vivid, everyday first principles.
* **Pershodzherela:** Paine Common Sense 1776 (CAT-11); Orwell Politics and the English Language (CAT-12).
* **Antypatern:** Hiding simple architectural flaws behind impenetrable academic terminology.
* **Praktychne zastosuvannya:** State the core choice in plain terms any smart non-specialist can test.
* **Koly NE zastosovuvaty:** Formal mathematical proofs.

### `ELQ-R019`: Systematychne vyperedzhennya zaperechen (Federalist) (*Preempt Every Major Objection Systematically*)
* **Slug:** `federalist_objection_preemption` | **Severity:** `high` | **Deterministic Check:** `steelman_concession_check`
* **Target Surfaces:** `rfc_adr_memo`, `legal_forensic_brief`, `research`, `article`
* **Intents:** `persuade_decide`, `defend_rebut` | **Languages:** `en`, `uk`, `multilingual`
* **Aksioma:** Address institutional fears directly in sequence so skeptics see their concerns were engineered into the design.
* **Pershodzherela:** Hamilton Madison Jay Federalist Papers 1788 (CAT-11); Scalia Garner Making Your Case (CAT-11).
* **Antypatern:** Ignoring known objections hoping reviewers will overlook them.
* **Praktychne zastosuvannya:** Add an explicit 'Objections & Mitigations' table to major proposals.
* **Koly NE zastosovuvaty:** Short status pings.

### `ELQ-R020`: Moralnyy kontrast mizh deklarovanym idealom i realnistyu (*Expose the Gap Between Stated Principle and Lived Reality*)
* **Slug:** `prophetic_contrast_douglass` | **Severity:** `medium` | **Deterministic Check:** `contrastive_gap_check`
* **Target Surfaces:** `speech`, `article`, `legal_forensic_brief`
* **Intents:** `persuade_decide`, `defend_rebut`, `inspire_storytell` | **Languages:** `en`, `uk`, `multilingual`
* **Aksioma:** Anchor critique in the audience's own professed ideals before contrasting them with observed reality.
* **Pershodzherela:** Douglass Fourth of July 1852 / My Bondage (CAT-11); King Letter from Birmingham Jail (CAT-11).
* **Antypatern:** Condemning an audience from outside their value system.
* **Praktychne zastosuvannya:** Cite the organization's own stated SLO or principle before showing the gap.
* **Koly NE zastosovuvaty:** Routine release changelogs.

### `ELQ-R021`: Anaforychna hradatsiya faktiv (J'Accuse) (*Use Anaphoric Escalation Only for Verified Indictments*)
* **Slug:** `anaphoric_indictment_zola` | **Severity:** `low` | **Deterministic Check:** `anaphora_budget_guard`
* **Target Surfaces:** `speech`, `article`, `legal_forensic_brief`
* **Intents:** `inspire_storytell`, `defend_rebut` | **Languages:** `en`, `uk`, `fr`
* **Aksioma:** Repeating a crisp rhythmic stem across numbered factual charges builds unstoppable cumulative force.
* **Pershodzherela:** Zola J'Accuse 1898 (CAT-11); Cicero In Catilinam (CAT-11).
* **Antypatern:** Using dramatic repetition on trivial bugs or routine feature requests.
* **Praktychne zastosuvannya:** Reserve anaphora for *Peroratio* or decisive parallel evidence lists.
* **Koly NE zastosovuvaty:** Technical runbooks or JSON docs.

### `ELQ-R022`: Konstytutsiyna tochnist prav, mezh i vidpovidalnosti (*Specify Mutual Rights, Boundaries, and Recourse Explicitly*)
* **Slug:** `civic_charter_precision_orlyk` | **Severity:** `medium` | **Deterministic Check:** `when_not_to_use_present`
* **Target Surfaces:** `legal_forensic_brief`, `rfc_adr_memo`, `docs_runbook`
* **Intents:** `persuade_decide`, `instruct_guide` | **Languages:** `uk`, `en`
* **Aksioma:** Ukrainian state-building prose (Orlyk 1710, UNR Universals) binds lofty principle to exact institutional checks.
* **Pershodzherela:** Orlyk Constitution 1710 (CAT-11); UNR Four Universals 1917-1918 (CAT-11).
* **Antypatern:** Writing aspirational mission statements with zero enforcement boundaries.
* **Praktychne zastosuvannya:** Pair every principle in a charter or SLA with an explicit boundary and recourse.
* **Koly NE zastosovuvaty:** Casual social stories.

### `ELQ-R023`: Dokumentalna dokazovist u publitsystytsi (Dzyuba / Chornovil) (*Ground Civic Critique in Verifiable Primary Citations*)
* **Slug:** `documented_evidence_civic_dzyuba` | **Severity:** `high` | **Deterministic Check:** `citation_evidence_guard`
* **Target Surfaces:** `article`, `research`, `legal_forensic_brief`
* **Intents:** `defend_rebut`, `synthesise_research` | **Languages:** `uk`, `en`
* **Aksioma:** When challenging dominant orthodoxies, rely on the opponent's own public records and exact statistics rather than invective.
* **Pershodzherela:** Dzyuba Internationalism or Russification 1965 (CAT-11); Chornovil Lykho z Rozumu (CAT-11).
* **Antypatern:** Relying on sweeping political labels without primary citations.
* **Praktychne zastosuvannya:** Verify every historical or policy claim against primary records before publishing.
* **Koly NE zastosovuvaty:** Personal diary notes.

### `ELQ-R024`: Spershu spilna tsinnist i misiya, potim vtrata (Perikl) (*Anchor Collective Identity Before Addressing Loss*)
* **Slug:** `pericles_values_before_grief` | **Severity:** `medium` | **Deterministic Check:** `bluf_opening`
* **Target Surfaces:** `speech`, `email`, `executive_brief`
* **Intents:** `inspire_storytell`, `persuade_decide` | **Languages:** `en`, `uk`, `multilingual`
* **Aksioma:** In moments of crisis, articulate what the community stands for and why the work matters before mourning setbacks.
* **Pershodzherela:** Thucydides Pericles Funeral Oration (CAT-11); Erskine Speeches at the Bar (CAT-11).
* **Antypatern:** Leading a crisis address with panic or aimless blame.
* **Praktychne zastosuvannya:** Re-anchor shared purpose in paragraph 1 of crisis communications.
* **Koly NE zastosovuvaty:** Automated alert payloads.

---

## When NOT to Use

* Ne zastosovuyte zhorstkyy perekhresnyy dopyt (`ELQ-R013`, `ELQ-R014`) u vidkrytykh kouchynhovykh sesiyakh, interv'yu doslidzhennya korystuvachiv chy *Schein Humble Inquiry*.
* Ne vykorystovuyte anaforychne nahnitannya (`ELQ-R021`) u tekhnichnykh runbooks, JSON-dokumentatsiyi abo dlya dribnykh defektiv.
* Ne perevantazhuyte API-spetsyfikatsiyi ta rutynni changelog-y sudovoyu dramatyzatsiyeyu chy moralnymy kontrastamy (`ELQ-R016`, `ELQ-R020`).

## References

* Francis L. Wellman, *The Art of Cross-Examination* (`CAT-11`).
* Irving Younger, *The Ten Commandments of Cross-Examination* (`CAT-11`).
* Richard Harris, *Hints on Advocacy* (`CAT-11`).
* Clarence Darrow, *Plea in His Own Defense* (`CAT-11`).
* V. D. Spasovich, *Sudebnye Rechi* (`CAT-11`).
* Robert H. Jackson, *Opening Statement at Nuremberg* (1945) (`CAT-11`).
* Abraham Lincoln, *Gettysburg Address* (`CAT-11`).
* Thomas Paine, *Common Sense* (1776) (`CAT-11`); George Orwell, *Politics and the English Language* (`CAT-12`).
* Alexander Hamilton, James Madison, John Jay, *The Federalist Papers* (1788) (`CAT-11`); Antonin Scalia & Bryan A. Garner, *Making Your Case* (`CAT-11`).
* Frederick Douglass, *What to the Slave Is the Fourth of July?* (1852) / *My Bondage and My Freedom* (`CAT-11`); Martin Luther King Jr., *Letter from Birmingham Jail* (`CAT-11`).
* Émile Zola, *J'Accuse...!* (1898) (`CAT-11`); Cicero, *In Catilinam* (`CAT-11`).
* Pylyp Orlyk, *Constitution of 1710* (`CAT-11`); *Four Universals of the Ukrainian Central Rada* (1917–1918) (`CAT-11`).
* Ivan Dzyuba, *Internationalism or Russification?* (1965) (`CAT-11`); Viacheslav Chornovil, *Lykho z Rozumu* (`CAT-11`).
* Thucydides, *Pericles' Funeral Oration* (`CAT-11`); Thomas Erskine, *Speeches at the Bar* (`CAT-11`).
