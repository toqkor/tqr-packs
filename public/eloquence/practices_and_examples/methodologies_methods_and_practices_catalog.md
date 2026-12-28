---
type: Reference
title: "Methodologies, Methods, Sposoby & Deliberate-Practice Catalog (CAT-01..CAT-12)"
description: "Operational catalog mapping 14 core eloquence methodologies, methods, sposoby, genres/sub-variants, and deliberate-practice drills across CAT-01..CAT-12."
tags: [eloquence, methodologies, practices, drills, cat-01, cat-12, okf]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-29T22:57:30Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-29T22:57:30Z" }
stale_after: "2027-05-29"
ccm_layer: domain
tqr_version: "2026.11.29"
---

# Methodologies, Methods, *Sposoby* & Deliberate-Practice Catalog (`CAT-01..CAT-12`)

**Spine:** Every durable piece of human speech or prose combines a macro-**methodology** (governing architecture), a meso-**method** (operational procedure), concrete micro-***sposoby*** (tactical moves), a calibrated **genre/sub-variant**, and a repeatable **deliberate-practice drill**.

---

## 1. Master 14-Methodology Matrix (`CAT-01..CAT-12`)

| # | Methodology | Primary Categories | Core Anchor / Authority | Primary Targets & Modes |
| :---: | :--- | :--- | :--- | :--- |
| `M-01` | **TED Throughline & Gift Architecture** | `CAT-01`, `CAT-08` | Chris Anderson (*TED Talks*, 2016/2017) | `speech`, `social_media_post`, `website` |
| `M-02` | **Quintilian *Status Causae* & *Partes Orationis*** | `CAT-02`, `CAT-11` | Quintilian (*Institutio Oratoria*), Cicero | `speech`, `debate_qa`, `article`, `rfc_adr_memo` |
| `M-03` | **Voss Tactical Empathy & Calibrated Inquiry** | `CAT-03`, `CAT-04` | Chris Voss (*Never Split the Difference*) | `negotiation`, `email`, `slack_messengers` |
| `M-04` | **Povarnin Thesis-Proof Debate Protocol** | `CAT-06` | S.I. Povarnin (*Yskusstvo spora*) | `debate_qa`, `rfc_adr_memo`, `research` |
| `M-05` | **Buber / Bohm / Grice Dialogic Triad** | `CAT-05` | M. Buber, D. Bohm, H.P. Grice | `facilitation`, `slack_messengers`, `ai_chat_response` |
| `M-06` | **Duarte *Resonate* Sparkline** | `CAT-07`, `CAT-01` | Nancy Duarte (*Resonate*) | `presentation`, `speech`, `website` |
| `M-07` | **Alley Assertion-Evidence Slide Method** | `CAT-07` | Michael Alley (*The Craft of Scientific Presentations*) | `presentation`, `research` |
| `M-08` | **Williams Old->New Cohesion & Topic-Stress** | `CAT-12`, `CAT-08` | Joseph M. Williams (*Style: Lessons in Clarity and Grace*) | `article`, `book`, `research`, `rfc_adr_memo` |
| `M-09` | **Provost Sentence Burstiness & Musical Cadence** | `CAT-12` | Gary Provost (*100 Ways to Improve Your Writing*) | `article`, `book`, `social_media_post`, `email` |
| `M-10` | **Schwartz 5-Stage Market Awareness** | `CAT-10`, `CAT-04` | Eugene M. Schwartz (*Breakthrough Advertising*) | `website`, `email`, `social_media_post` |
| `M-11` | **ASD-STE100 Simplified Technical English** | `CAT-12`, `CAT-09` | ASD-STE100 Specification | `docs_runbook`, `github_readme`, `ai_chat_response` |
| `M-12` | **Minto Pyramid Principle & SCQA** | `CAT-06`, `CAT-07`, `CAT-09` | Barbara Minto (*The Pyramid Principle*) | `email`, `rfc_adr_memo`, `presentation`, `research` |
| `M-13` | **Method of Loci & `AAAK` Symbolic Compression** | `CAT-01`, `CAT-02` | Simonides / Quintilian XI / `MemPalace` | `speech`, `debate_qa`, `presentation` |
| `M-14` | **Kurylo / Shevelov Ukrainian Euphony & *Latinitas*** | `CAT-12`, `CAT-09` | O. Kurylo, Y. Shevelov, O. Potebnia | All `UK` surfaces (`article`, `speech`, `book`, `email`) |

---

## 2. Detailed Profiles: Methods, *Sposoby*, Genres & Deliberate-Practice Drills

### `M-01`: TED Throughline & Gift Architecture (`CAT-01`, `CAT-08`)
- **Method:** Strip the topic down to one `<= 15`-word **Throughline** (the single idea the audience carries home), frame it as a **Gift** (value to the listener) rather than a **Pitch** (self-promotion), and build a four-step arc: *Connection -> Narration/Explanation -> Persuasion -> Revelation*.
- ***Sposoby* (Tactical Moves):** Opening with a concrete sensory scene or disarming confession; dropping a "knowledge gap" before explaining; repeating the throughline in fresh words without verbatim cliché.
- **Genres & Sub-Variants:**
  - *18-Minute Keynote (`speech`)* — Full 4-tool arc with one personal story and one visual anchor.
  - *5-Minute Lightning Talk (`speech`)* — Single problem -> single mechanism -> one takeaway.
  - *LinkedIn Micro-Story (`social_media_post`)* — `600–1150` chars, 1 friction hook + 1 turn + 1 grounded lesson.
- **Deliberate-Practice Drill (`DRILL-01`):** Take a 1,200-word technical memo and compress its core idea into a `<= 12`-word throughline, then draft a 45-second spoken opener that never uses "Today I will talk about..."

### `M-02`: Quintilian *Status Causae* & *Partes Orationis* (`CAT-02`, `CAT-11`)
- **Method:** Before drafting, lock the exact *status causae*—what is actually in dispute: *Coniectura* (did it happen?), *Finitio* (what is it called?), *Qualitas* (was it justified/right?), or *Translatio* (is this the right forum/procedure?)—then sequence the six *partes orationis*: *Exordium -> Narratio -> Partitio -> Confirmatio -> Refutatio -> Peroratio*.
- ***Sposoby* (Tactical Moves):** *Insinuatio* (indirect opening for a hostile audience); *Praemunitio* (preempting the strongest counterargument inside *Refutatio*); *Indignatio / Conquestio* in *Peroratio*.
- **Genres & Sub-Variants:**
  - *Deliberative Policy/Architecture Brief (`rfc_adr_memo`)* — Emphasizes *Qualitas* (trade-offs, utility vs. risk).
  - *Forensic / Postmortem Defense (`article`, `debate_qa`)* — Emphasizes *Coniectura* (timeline facts) and *Finitio* (severity classification).
  - *Epideictic Tribute / Manifesto (`speech`)* — Amplifies shared civic or engineering values.
- **Deliberate-Practice Drill (`DRILL-02`):** Take a heated engineering disagreement (e.g., monolith vs. microservices) and write four 2-sentence *Status* diagnoses—one each for *Coniectura*, *Finitio*, *Qualitas*, and *Translatio*—to expose where people are talking past each other.

### `M-03`: Voss Tactical Empathy & Calibrated Inquiry (`CAT-03`, `CAT-04`)
- **Method:** Defer persuasion until the counterpart feels understood. Use the *Late-Night FM DJ Voice*, **Mirroring** (repeating the last 1–3 critical words), **Labeling** (*"It seems like..."*, *"It sounds as if..."*), **Accusation Audit** (listing every negative assumption upfront), and **Calibrated "How/What" Questions** (*"How am I supposed to do that?"*).
- ***Sposoby* (Tactical Moves):** Replacing *"Why"* (triggers defensiveness) with *"What/How"*; inviting *"No"* instead of forcing a counterfeit *"Yes"*; summarizing until the counterpart says *"That's right"* (never *"You're right"*).
- **Genres & Sub-Variants:**
  - *High-Stakes Escalation Email (`email`)* — Accusation audit in paragraph 1 + 1 calibrated *"How"* question at the close.
  - *Async Slack Unblock (`slack_messengers`)* — Label the blocker + propose two concrete options.
  - *Live Salary / Scope Negotiation (`negotiation`)* — Mirror + 4-second silence + Ackerman range.
- **Deliberate-Practice Drill (`DRILL-03`):** Rewrite 5 defensive *"Why didn't you..."* Slack messages into neutral Labels + Calibrated *"What/How"* questions without adding any apologetic filler.

### `M-04`: Povarnin Thesis-Proof Debate Protocol (`CAT-06`)
- **Method:** Freeze the exact **Thesis** before arguing (*Law of Identity*: no silent term-shifting). Classify every opponent move as valid **Proof**, **Refutation** (against thesis, arguments, or demonstration), or **Sophism** (e.g., *petitio principii*, *ignoratio elenchi*, *ad hominem*, equivocation).
- ***Sposoby* (Tactical Moves):** *Concessio* (granting a minor point to isolate the decisive premise); *Reductio ad absurdum*; forcing term definitions before weighing evidence.
- **Genres & Sub-Variants:**
  - *Hostile Q&A Defense (`debate_qa`)* — Name the hidden premise, answer the steelman, return to thesis.
  - *RFC / ADR Trade-Off Section (`rfc_adr_memo`)* — Explicit thesis + falsifiable criteria + rejected alternatives.
  - *Empirical Research Argument (`research`)* — Hypothesis + null-rejection evidence + scope limits.
- **Deliberate-Practice Drill (`DRILL-04`):** Audit a 400-word opinion thread, extract the unspoken thesis in one sentence, and tag at least 2 logical fallacies or term-shifts using Povarnin's taxonomy.

### `M-05`: Buber / Bohm / Grice Dialogic Triad (`CAT-05`)
- **Method:** Combine Martin Buber's **`I–Thou`** presence (treating the interlocutor as a subject, not an obstacle), David Bohm's **Suspension of Assumptions** (holding one's own certainty up for joint inspection without defending turf), and H.P. Grice's **4 Cooperative Maxims** (*Quantity, Quality, Relation, Manner*).
- ***Sposoby* (Tactical Moves):** *Humble Inquiry* (Edgar Schein: asking what you genuinely do not know); *Paraphrase-Back* (Carl Rogers: restating the other's view to their satisfaction before replying); restoring *Psychological Safety* when silence or violence appears.
- **Genres & Sub-Variants:**
  - *1-on-1 Coaching / Mentoring (`facilitation`)* — Open questions + 70/30 listening ratio.
  - *Cross-Team Conflict Resolution (`slack_messengers`, `facilitation`)* — Shared pool of meaning before decision.
  - *AI Technical Explanation (`ai_chat_response`)* — Gricean precision: no more and no less than needed, zero obscurity.
- **Deliberate-Practice Drill (`DRILL-05`):** In a mock 6-turn disagreement, write 3 consecutive responses that contain zero counter-claims—only Rogerian paraphrase + Schein Humble Inquiry—before stating your own constraint.

### `M-06`: Duarte *Resonate* Sparkline (`CAT-07`, `CAT-01`)
- **Method:** Structure persuasive talks and decks as an alternating wave between **"What Is"** (painful, stagnant reality) and **"What Could Be"** (vivid, desirable future), culminating in a **"New Bliss"** resolution and concrete **Call to Action**.
- ***Sposoby* (Tactical Moves):** *S.T.A.R. Moment* (Something They'll Always Remember—a single visual, prop, or startling statistic); casting the *Audience as Hero* and the *Speaker as Mentor*.
- **Genres & Sub-Variants:**
  - *Product / Strategy Keynote (`presentation`, `speech`)* — Full Sparkline wave across 3 acts.
  - *Investor / Executive Pitch (`presentation`)* — Compressed 10-slide Sparkline (*10/20/30* rule).
  - *Product Landing Narrative (`website`)* — Hero problem ("What Is") -> transformation ("What Could Be") -> proof.
- **Deliberate-Practice Drill (`DRILL-06`):** Sketch a 7-beat Sparkline for a technical migration proposal, alternating 4 "What Is" friction beats with 3 "What Could Be" relief beats.

### `M-07`: Alley Assertion-Evidence Slide Method (`CAT-07`)
- **Method:** Replace vague topic-phrase slide titles (*"Results"*, *"Architecture Overview"*) with a **full-sentence Assertion** (`<= 12–15` words) at the top of the slide, and replace bulleted walls of text in the body with **Visual Evidence** (diagram, chart, photo, or code diff).
- ***Sposoby* (Tactical Moves):** Designing each slide so a viewer scanning only the headlines reads a complete, coherent executive summary; limiting body text to callout labels.
- **Genres & Sub-Variants:**
  - *Engineering Architecture Review (`presentation`)* — Sequence/state diagram + latency chart under each assertion.
  - *Scientific Conference Talk (`presentation`, `research`)* — Claim headline + single experimental figure.
- **Deliberate-Practice Drill (`DRILL-07`):** Convert 5 classic bullet-list slides ("Agenda", "Background", "Methodology", "Results", "Conclusion") into 5 Assertion-Evidence headlines plus a 1-line description of the visual evidence each requires.

### `M-08`: Williams Old->New Cohesion & Topic-Stress (`CAT-12`, `CAT-08`)
- **Method:** Place **familiar, context-linking information ("Old")** at the start of each sentence (in the Topic position) and **new, high-value information ("New")** at the end (in the Stress position). Express real actions as **verbs**, and real actors as **subjects** (eliminate zombie nominalizations).
- ***Sposoby* (Tactical Moves):** Diagnosing passive-voice chains; turning abstract nouns (*"the implementation of the migration"*) back into active verbs (*"when engineers migrated..."*); chaining sentence ends to the next sentence's opening.
- **Genres & Sub-Variants:**
  - *Long-Form Technical Essay (`article`, `book`)* — Paragraph-level cohesion without signpost clutter.
  - *RFC / Design Doc (`rfc_adr_memo`)* — Clear causal chains between constraints and design choices.
  - *Academic / Empirical Prose (`research`)* — Dense concepts made effortless to parse on first read.
- **Deliberate-Practice Drill (`DRILL-08`):** Take a 120-word bureaucratic paragraph heavy in nominalizations (*"utilization"*, *"facilitation"*, *"prioritization"*) and rewrite it in 75 words using active human/system subjects and strict Old->New chaining.

### `M-09`: Provost Sentence Burstiness & Musical Cadence (`CAT-12`)
- **Method:** Avoid hypnotic monotony (all medium-length 15–18 word sentences, a hallmark of LLM prose) by deliberately varying sentence length: short 3–6 word punches, medium 12–18 word workhorses, and occasional 28–40 word periodic builds. Target `stddev >= 2.8–5.5` words per sentence.
- ***Sposoby* (Tactical Moves):** Reading prose aloud to catch breathlessness; placing a 4-word verdict immediately after a 30-word build; cutting rhythmic padding (*"in order to"*, *"due to the fact that"*).
- **Genres & Sub-Variants:**
  - *Narrative Non-Fiction (`book`, `article`)* — High burstiness (`stddev >= 5.0`) for emotional pacing.
  - *Executive Email / Memo (`email`, `rfc_adr_memo`)* — Crisp alternation of 1-line verdicts and 2-line evidence.
  - *Social Micro-Story (`social_media_post`)* — Punchy rhythm for mobile scroll-stopping.
- **Deliberate-Practice Drill (`DRILL-09`):** Write a 100-word paragraph on a single technical failure where sentence word counts follow `[5, 14, 29, 4, 17, 6]` and read it aloud in one pass.

### `M-10`: Schwartz 5-Stage Market Awareness (`CAT-10`, `CAT-04`)
- **Method:** Match your opening headline and lead to the reader's exact state of awareness: (1) **Most Aware** (knows product, needs deal/proof), (2) **Product Aware** (knows options, needs differentiation), (3) **Solution Aware** (wants outcome, doesn't know your tool), (4) **Problem Aware** (feels pain, no solution yet), (5) **Unaware** (needs story/identity hook).
- ***Sposoby* (Tactical Moves):** Naming a falsifiable **USP** (Rosser Reeves); backing claims with **Reason-Why** specifics (Claude Hopkins); maintaining a **Slippery Slide** (Joseph Sugarman) where every sentence compels reading the next.
- **Genres & Sub-Variants:**
  - *Landing Page Hero & Subhead (`website`)* — Calibrated to Solution-Aware or Problem-Aware traffic.
  - *Outbound / Inbound Cold Email (`email`)* — Problem-Aware lead + 1 concrete proof metric.
  - *Launch Thread (`social_media_post`)* — Unaware -> Problem -> Solution reveal.
- **Deliberate-Practice Drill (`DRILL-10`):** Write 5 distinct opening hooks for the same developer CLI tool—one for each of Schwartz's 5 awareness stages.

### `M-11`: ASD-STE100 Simplified Technical English (`CAT-12`, `CAT-09`)
- **Method:** Enforce unambiguous, low-cognitive-load procedural writing: **one instruction per sentence**, **active voice**, **approved simple verbs** (one word = one meaning), **max 20 words** for procedural steps (`<= 25` for descriptive), and **no stacked noun clusters** (`> 3` nouns).
- ***Sposoby* (Tactical Moves):** Converting gerunds and passive conditionals into imperative steps (*"Run X. If Y fails, do Z."*).
- **Genres & Sub-Variants:**
  - *SRE Incident Runbook (`docs_runbook`)* — Zero ambiguity under 3 a.m. pager stress.
  - *OSS CLI Quickstart (`github_readme`)* — Copy-pasteable commands + exact expected output.
  - *Troubleshooting Reply (`ai_chat_response`)* — Numbered steps without conversational fluff.
- **Deliberate-Practice Drill (`DRILL-11`):** Rewrite a 50-word passive warning paragraph into 3 numbered imperative STE-compliant steps (`<= 15` words each).

### `M-12`: Minto Pyramid Principle & SCQA (`CAT-06`, `CAT-07`, `CAT-09`)
- **Method:** Lead with the **Answer / Governing Thought** first, then group supporting arguments into **MECE** (Mutually Exclusive, Collectively Exhaustive) pillars backed by data. Frame the opening using **SCQA**: *Situation -> Complication -> Question -> Answer*.
- ***Sposoby* (Tactical Moves):** *BLUF* (Bottom Line Up Front) in subject lines and first paragraphs; ensuring every parent claim logically summarizes its child bullets without overlap.
- **Genres & Sub-Variants:**
  - *Executive 1-Page Memo (`email`, `rfc_adr_memo`)* — SCQA in 4 lines + 3 MECE recommendation pillars.
  - *Quarterly Strategy Deck (`presentation`)* — Pyramid outline mapped 1:1 to Assertion-Evidence slides.
  - *Literature / Market Synthesis (`research`)* — Answer-first executive summary before methodology.
- **Deliberate-Practice Drill (`DRILL-12`):** Take a chronological "we did X, then Y, then Z" status update and invert it into a strict SCQA + 3-pillar MECE Pyramid.

### `M-13`: Method of Loci & `AAAK` Symbolic Compression (`CAT-01`, `CAT-02`)
- **Method:** Anchor a speech or Q&A defense to a familiar spatial route (**Memory Palace / Loci**), placing vivid, kinetic ***Imagines Agentes*** at each station, and compress each station's payload into deterministic **`AAAK`** symbolic tokens (via `mnemonic_palace_engine.py` / `MemPalace`) so delivery stays spontaneous without teleprompter dependency.
- ***Sposoby* (Tactical Moves):** Encoding abstract metrics as physical objects in motion; reserving one dedicated "Hostile Q&A Wing" in the palace for counter-evidence.
- **Genres & Sub-Variants:**
  - *Unscripted Keynote (`speech`)* — 6–8 loci mapped to the TED/Sparkline beats.
  - *Board / Courtroom Defense (`debate_qa`, `presentation`)* — 4-room Q&A palace for instant data recall.
- **Deliberate-Practice Drill (`DRILL-13`):** Map a 5-point talk onto 5 rooms of your own apartment, invent one absurd kinetic image per point, and deliver the 3-minute outline aloud without notes.

### `M-14`: Kurylo / Shevelov Ukrainian Euphony & *Latinitas* (`CAT-12`, `CAT-09`)
- **Method:** Honor native Ukrainian phonetic euphony (**`u/v`**, **`i/y/ta`**, **`z/iz/zi`** alternation), **Potebnia's inner form of the word** (vivid native roots over dead Latin/Russian calques), and **verbal syntax** (replacing `-uchyy/-yuchyy` active participles and genitive noun chains with finite verbs).
- ***Sposoby* (Tactical Moves):** Eliminating *kantselyaryt* (*"yavlyaye soboyu"*, *"pryymaty uchast"*, *"na protyazi roku"*, *"po vidnoshennyu do"*); replacing straight ASCII quotes `"..."` with typographic chevrons `«...»` in Ukrainian prose.
- **Genres & Sub-Variants:**
  - *Ukrainian Editorial / Essay (`article`, `book`)* — Rich idiomatic verbs and natural cadence.
  - *Ukrainian Keynote / LinkedIn (`speech`, `social_media_post`)* — Breathable consonant clusters for effortless vocal delivery.
  - *Ukrainian Technical Brief (`email`, `rfc_adr_memo`)* — Crisp native terminology without bureaucratic bloat.
- **Deliberate-Practice Drill (`DRILL-14`):** Hunt and repair 10 calques/pleonasms and 5 `u/v`/`i/y` collisions in a 250-word Ukrainian corporate press release, cutting word count by `>= 25%`.

---

## 3. Category Coverage Check (`CAT-01..CAT-12`)

| Category | Mapped Methodologies |
| :--- | :--- |
| `CAT-01` Public Speaking & Stage Oratory | `M-01`, `M-06`, `M-13` |
| `CAT-02` Classical & Forensic Rhetoric | `M-02`, `M-13` |
| `CAT-03` Negotiation & Conflict Resolution | `M-03` |
| `CAT-04` Persuasion, Influence & Charisma | `M-03`, `M-10` |
| `CAT-05` Communication Science & Dialogue | `M-05` |
| `CAT-06` Argumentation, Logic & Debate | `M-04`, `M-12` |
| `CAT-07` Presentations, Pitching & Facilitation | `M-06`, `M-07`, `M-12` |
| `CAT-08` Storytelling, Screenwriting & Book Craft | `M-01`, `M-08` |
| `CAT-09` Social Comms, Journalism & Media Literacy | `M-11`, `M-12`, `M-14` |
| `CAT-10` World Copywriting & Direct Response | `M-10` |
| `CAT-11` World Forensic Oratory & Manifestos | `M-02` |
| `CAT-12` Living Human Prose & Anti-AI-Slop | `M-08`, `M-09`, `M-11`, `M-14` |

---

## When NOT to Use

Do **not** force rhetorical storytelling (`M-01`, `M-06`) or high-variance burstiness (`M-09`) onto:
- **Machine-only wire formats** (JSON, YAML, Protobuf, SQL, Prometheus metrics, raw logs).
- **Safety-critical runbooks** (`docs_runbook`) where `M-11` (ASD-STE100) strictly forbids stylistic variation or metaphor.
- **Verbatim legal contracts or statutory quotes** where exact defined terms cannot be paraphrased for euphony.

---

## References

- [../references/communication_science_corpus_registry.md](../references/communication_science_corpus_registry.md)
- [../rhetoric_canons/eight_canons_of_rhetoric_master_architecture.md](../rhetoric_canons/eight_canons_of_rhetoric_master_architecture.md)
- `../linguistics/ukrainian_linguistic_richness_and_euphony_rules.md`
- [../memory/ars_memoriae_and_mnemonic_systems.md](../memory/ars_memoriae_and_mnemonic_systems.md)
- [live_pre2022_exemplars_compendium.md](live_pre2022_exemplars_compendium.md)
- [pedagogical_training_labs_and_transformations.md](pedagogical_training_labs_and_transformations.md)
