---
type: Rule
title: "Eight Canons of Rhetoric — Master Architecture"
description: "Operational rulebook uniting the 5 Classical Canons (Inventio, Dispositio, Elocutio, Memoria, Pronuntiatio) and 3 Meta-Canons (Kairos, Imitatio & Facilitas, Vir Bonus) mapped to all 13 target surfaces."
tags: [eloquence, rhetoric_canons, rule, quintilian, eight_canons]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-29T22:40:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-29T22:40:00Z" }
stale_after: "2027-05-29"
ccm_layer: rules
tqr_version: "2026.11.29"
---

# Eight Canons of Rhetoric — Master Architecture

**Rule:** Treat persuasion and clear exposition as an eight-stage engineering discipline. Never draft prose or rehearse delivery until *Inventio* has isolated the exact *status causae* and *Kairos* has locked the audience, moment, and target surface.

---

## Part I — The Five Classical Canons

### 1. *Inventio* (Vynaydennya — Discovery of Arguments)

*Inventio* (Quintilian, *Inst. Orat.* III.3, V) finds what is true, probable, and load-bearing before a single sentence is styled.

1. **Lock the *Genus* (III.4, III.7–9):**
   - `genus iudiciale` (forensic): establishes past fact, legal/policy definition, and responsibility (post-mortems, incident reviews, audits).
   - `genus deliberativum` (political/strategic): weighs future utility, cost, and feasibility (RFCs, ADRs, proposals, executive emails).
   - `genus demonstrativum` / *epideicticum* (ceremonial): affirms or critiques shared values and character (keynotes, tributes, vision essays).
2. **Isolate the *Status Causae* (Hermagoras / Quintilian III.6, VII.1–4):**
   Pinpoint the exact hinge of disagreement so debate never drifts across layers:
   - `coniecturalis` (*"Did it happen?"*): verify empirical logs, commits, and primary evidence before arguing motives.
   - `finitivus` (*"How is it defined?"*): lock canonical terminology (e.g., editorial_corpus / domain glossary) so terms do not shift mid-argument.
   - `qualitatis` (*"How justified or proportional is it?"*): weigh trade-offs, mitigating context, and severity.
   - `translationis` (*"Who has jurisdiction, in what forum, and when?"*): challenge scope, authority, or timing before engaging substance.
3. **Mine *Topica* (*Loci Argumentorum*, V.10.20):**
   - *A persona* (from the actor): origin, character, habit, motive, track record, role.
   - *A re* (from the matter): cause, effect, place, time, manner, instrument, comparison, analogy.
4. **Combine Proofs & Affect (*Ethos* vs *Pathos*, V.1–14, VI.2.8):**
   - *Probationes inartificiales* (extrinsic): logs, benchmarks, contracts, documents, witnesses.
   - *Probationes artificiales* (intrinsic): signs, `enthymema` (compressed syllogism letting the listener supply the obvious premise), `epicheirema` (expanded argument with proven premises), and `exemplum` (one concrete precedent).
   - *Ethos (Mores)* projects calm competence, fairness, and goodwill; *Pathos (Adfectus)* evokes urgent human stakes through concrete detail—never melodrama.

### 2. *Dispositio* (Roztashuvannya — Arrangement)

*Dispositio* (III.3, IV–VII) sequences discovered material into a cognitive path the listener can hold without effort. Use the classical six-part architecture for full speeches, essays, and RFCs, or compress it for short asynchronous surfaces:

| Part | Latin | Function & Quintilian Rule | Practical Execution |
| ---: | :--- | :--- | :--- |
| 1 | `exordium` | Win benevolence, attention, and docility (IV.1) | Choose `principium` (direct BLUF/hook for receptive or neutral audiences) or `insinuatio` (indirect opening via shared premise or gentle irony for skeptical/hostile audiences). |
| 2 | `narratio` | Brief, lucid, plausible statement of facts (IV.2) | State only the timeline and context needed to make the coming proof inevitable. |
| 3 | `partitio` | Structural roadmap / proposition (IV.4–5) | Announce 3–5 clear pillars (`<= 7` cognitive chunks) so the audience tracks progress. |
| 4 | `confirmatio` | Constructive proof system (V.1–14) | Follow **Nestorian order**: place the strongest proof first, supportive/technical proofs in the middle, and the second-strongest or decisive proof last. |
| 5 | `refutatio` | Counter-argumentation (V.13) | Steelman the strongest opposing claim fairly (`prosopopoeia` where helpful), then dismantle its premise with evidence. |
| 6 | `peroratio` | Recapitulation and emotional close (VI.1) | Pair crisp `enumeratio` (3 takeaways, zero new claims) with resonant `affectus` or a decisive call to action. |

### 3. *Elocutio* (Slovesne vyrazhennya — Style)

*Elocutio* (III.3, VIII–IX, XII.10) governs word choice, clarity, figures, and cadence:

- **Four Virtues of Style:**
  1. `latinitas` (*emendata oratio*, I.5, VIII.1): grammatical purity; eliminate calques, Russianisms, and syntactic drift.
  2. `perspicuitas` (VIII.2): immediate clarity; name concrete actors and actions; ban opaque jargon where plain words hold.
  3. `ornatus` (VIII.3, VIII.6, IX.2–3): purposeful tropes (*metaphora*, *metonymia*, *synecdoche*, *ironia*, *enargeia* / vividness) and figures (*antithesis*, *anaphora*, *climax*, *asyndeton*, *polysyndeton*, *sententia*)—deploy only where they sharpen meaning.
  4. `aptum` / `decorum` (XI.1): strict register fitness to speaker, audience, and medium.
- **Three Styles (*Genera Dicendi*, XII.10.58):**
  - `genus subtile` (*Atticum*): plain, exact style for *docere* (teaching, reference docs, code explanations, crisp emails).
  - `genus medium` (*Floridum*): engaging, rhythmic style for *delectare* (essays, engineering blogs, LinkedIn narratives).
  - `genus grande` (*Vehemens*): elevated, moving style for *movere* (keynotes, perorations, decisive leadership addresses).
- **Prose Rhythm (*Compositio* & *Clausula*, IX.4):**
  Vary sentence lengths deliberately (`compositio`) and land the highest-value word or insight at the sentence's closing stress position (`clausula`, IX.4.61).

### 4. *Memoria* (Pam'yat — Memory)

*Memoria* (III.3, XI.2) frees the speaker from reading slides or scripts. Prioritize `memoria rerum` (retaining ordered idea beats) over `memoria verborum` (verbatim memorization, reserved strictly for exact citations, laws, or short formulas). Encode each beat as an active, sensory image (`imagines agentes`) placed along a familiar spatial route (`loci`).

- **Canonical Module:** See [../memory/README.md](../memory/README.md) for Method of Loci, Camillo Theatre of Memory, Major System, and associative chains.

### 5. *Pronuntiatio / Actio* (Vyholoshennya i diya — Delivery)

*Pronuntiatio* (III.3, XI.3) turns structured thought into physical presence:
- `vox` (XI.3.14): calibrate volume, pitch, tempo, and deliberate silence; lower volume slightly to pull attention rather than shouting.
- `chironomia` (XI.3.65): align hand gestures with clause boundaries inside the open power zone; avoid fidgeting or symmetrical robot beats.
- `vultus` (XI.3.72): hold steady eye contact per thought unit; match facial expression to the emotional register of the claim.

- **Canonical Module:** See [../delivery/README.md](../delivery/README.md) for breathing, vocal prosody, delivery score markup, and stage/camera kinesics.

---

## Part II — The Three Meta-Canons

### 6. *Kairos / Opportunitas* (Kayros — Timely Situational Fitness)

*Kairos* (II.13, XI.1) asks *why this, for these listeners, right now?* Even a valid syllogism fails if delivered to the wrong forum (`status translationis`), at the wrong length, or before the audience has felt the problem. *Kairos* governs when to use `principium` vs `insinuatio`, when to compress a 6-part speech into a 3-sentence Slack update, and when silence (`aposiopesis`) carries more force than another paragraph.

### 7. *Imitatio & Facilitas* (Nasliduvannya i spontanna lehkist)

- *Imitatio* (X.2): study pre-2022 masters structurally—how they open, pace sentences, and place `clausula`—never copy surface clichés or verbatim phrasing.
- *Facilitas* (X.7): the trained readiness to improvise coherent, well-ordered speech under live pressure (Q&A, incident war-rooms, unscripted objections) because *topica*, `stasis`, and `memoria rerum` are already internalized.

### 8. *Vir Bonus Dicendi Peritus* (Etychnyy kanon)

Quintilian's foundational premise (`I.Pr`, `XII.1`): an orator is *a good person skilled in speaking*. Technique divorced from factual integrity and goodwill collapses into sophistry and destroys long-term *ethos*. Never fabricate evidence, distort opposing positions in `refutatio`, or weaponize *pathos* to bypass verification.

---

## Part III — Mapping Canons to the 13 Output Targets

| # | Target Slug | Dominant *Genus* & *Stasis* | *Dispositio* Profile | *Elocutio* Style | *Memoria* / *Actio* & Target Rules |
| ---: | :--- | :--- | :--- | :--- | :--- |
| 1 | `email` | *Deliberativum* / *Qualitatis* | `principium` (BLUF) + `confirmatio` + 1-line `peroratio` | `genus subtile` + `aptum` | Textual; [email rules](../targets/email/rules.md) |
| 2 | `slack_messengers` | *Deliberativum* / *Coniecturalis* | Compressed `exordium` + ask + `clausula` | `genus subtile` + `perspicuitas` | Textual; [slack_messengers rules](../targets/slack_messengers/rules.md) |
| 3 | `social_media_post` | *Demonstrativum* / *Qualitatis* | Hook (`exordium`) + `exemplum` + `sententia` | `genus medium` + `enargeia` | Textual; [social_media_post rules](../targets/social_media_post/rules.md) |
| 4 | `article` | *Deliberativum* or *Demonstrativum* | Full 6-part or IMRaD `narratio` + Nestorian `confirmatio` | `genus medium` / `subtile` + `compositio` | Textual; [article rules](../targets/article/rules.md) |
| 5 | `book` | *Deliberativum* + *Demonstrativum* | Macro 6-part chapters + recursive `partitio` | `genus medium` + `ornatus` + `clausula` | Textual + `loci`; [book rules](../targets/book/rules.md) |
| 6 | `research` | *Iudiciale* / *Coniecturalis* & *Finitivus* | `narratio` (methods) + `probationes inartificiales` + `refutatio` | `genus subtile` + `latinitas` + `perspicuitas` | Textual; [research rules](../targets/research/rules.md) |
| 7 | `ai_chat_response` | *Deliberativum* / *Finitivus* & *Coniecturalis* | Direct `principium` + `partitio` + `enumeratio` | `genus subtile` + `perspicuitas` | Textual; [ai_chat_response rules](../targets/ai_chat_response/rules.md) |
| 8 | `speech` | *Demonstrativum* or *Deliberativum* | Full 6-part speech + Nestorian `confirmatio` + `peroratio` | `genus grande` / `medium` + `anaphora` | Full `memoria rerum` + `vox` / `chironomia`; [speech rules](../targets/speech/rules.md) |
| 9 | `presentation` | *Deliberativum* / *Qualitatis* | Visual `partitio` + Assertion-Evidence `confirmatio` | `genus subtile` + `sententia` headlines | `memoria rerum` + `vultus`; [presentation rules](../targets/presentation/rules.md) |
| 10 | `website` | *Deliberativum* / *Qualitatis* | F-pattern `principium` + scannable `partitio` | `genus medium` / `subtile` + `antithesis` | Textual; [website rules](../targets/website/rules.md) |
| 11 | `github_readme` | *Deliberativum* / *Finitivus* | `principium` + `partitio` (Quickstart) + `exemplum` | `genus subtile` + `perspicuitas` | Textual; [github_readme rules](../targets/github_readme/rules.md) |
| 12 | `rfc_adr_memo` | *Deliberativum* / *Qualitatis* & *Translationis* | `exordium` + `narratio` + `confirmatio` + `refutatio` (trade-offs) | `genus subtile` + `epicheirema` | Textual; [rfc_adr_memo rules](../targets/rfc_adr_memo/rules.md) |
| 13 | `docs_runbook` | *Iudiciale* (incident) / *Coniecturalis* | `principium` + step-by-step `partitio` + `When NOT to Use` | `genus subtile` + `latinitas` + `perspicuitas` | Textual; [docs_runbook rules](../targets/docs_runbook/rules.md) |

---

## When NOT to Use

- **Do NOT apply full 6-part *Dispositio* or *genus grande* to emergency triage, SRE runbooks, or 2-line Slack pings:** when an incident is active, *Kairos* demands `genus subtile`, `principium`, and executable steps—never an *exordium* or *ornatus*.
- **Do NOT use *ornatus* (metaphor, hyperbole, anaphora) to mask missing *probationes inartificiales*:** when empirical logs, benchmarks, or primary sources are absent, *Vir Bonus* requires stating the gap plainly rather than decorating uncertainty.
- **Do NOT deploy *insinuatio* or *pathos* in austere reference docs (`docs_runbook`, `github_readme`):** technical reference users need `perspicuitas` and `status finitivus`, not emotional persuasion.

---

## Pre-Send Quality Checklist

- [ ] **Inventio:** *Genus* and *status causae* are explicit; claims rest on verifiable *probationes* or sound *enthymema*.
- [ ] **Dispositio:** Opening matches audience receptivity (`principium` vs `insinuatio`); strongest proofs occupy first and last positions (Nestorian order).
- [ ] **Elocutio:** Zero calques (`latinitas`), concrete actors (`perspicuitas`), intentional sentence endings (`clausula`), and register aligned with target (`aptum`).
- [ ] **Meta-Canons:** Timing and length fit the moment (*Kairos*), phrasing avoids clichés (*Imitatio*), and every claim honors *Vir Bonus* integrity.

## References

- [README.md](README.md)
- [quintilian_institutio_oratoria_canon_and_glossary.md](quintilian_institutio_oratoria_canon_and_glossary.md)
- `kyiv_mohyla_baroque_rhetoric_and_poetics.md`
- [../memory/README.md](../memory/README.md)
- [../delivery/README.md](../delivery/README.md)
- [../targets/README.md](../targets/README.md)
