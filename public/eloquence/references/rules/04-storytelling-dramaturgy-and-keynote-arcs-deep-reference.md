---
type: Rule
title: "Dramaturhiya istoriyi, kinostsenariy, TED-naskriznist i Sparkline (Storytelling Dramaturgy, Scene Turns & Keynote Arcs)"
description: "Pravyla RB-04 (ELQ-R037..ELQ-R048): yedyna naskrizna ideya (<=15 sliv), zakon darunka (Gift Over Pitch), zmina tsinnisnoho zaryadu stseny (McKee), rozryv ochikuvannya ta realnosti, 5-sekundnyy moment transformatsiyi (Dicks), pulsatsiya Sparkline (Duarte), S.T.A.R.-yakir, Braintrust-rozbir i 18-khvylynna kohnityvna stelya."
tags: [eloquence, rules, rb-04, storytelling, dramaturgy, ted, sparkline, mckee, dicks]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-30T08:55:00Z" }
verified:
  - { by: "agent:antigravity", at: "2026-11-30T08:55:00Z" }
stale_after: "2027-05-30"
ccm_layer: rules
tqr_version: "2026.11.29"
---

# Dramaturhiya istoriyi, kinostsenariy, TED-naskriznist i Sparkline (`RB-04`)

**Spine:** Zhyva istoriya ta keynote-vystup trymayutsya na odniy naskrizniy ideyi (*Throughline <= 15 sliv*), podayutsya yak darunok audytoriyi (*Gift Over Pitch*), rozhortayutsya cherez rozryv mizh ochikuvannyam i rezultatom (*The Gap*), zminyuyut tsinnisnyy zaryad u kozhniy stseni, pulsuyut mizh *«Shcho ye»* i *«Shcho mozhe buty»* (*Sparkline*) ta povazhayut 18-khvylynnu mezhu uvahy.

* **Rulebook ID:** `RB-04`
* **Categories:** `CAT-08`, `CAT-01`
* **Subordinate Skill:** `eloquence-story-keynote`

## Zvedena tablytsya pravyl (`ELQ-R037..ELQ-R048`)

| Rule ID | Nazva | Aksioma | Antypatern | Perevirka |
| :--- | :--- | :--- | :--- | :--- |
| `ELQ-R037` | Yedyna naskrizna ideya (Throughline <= 15 sliv) (*Lock One Throughline Under 15 Words*) | Every talk, essay, or post must serve one memorable throughline; cut anything that does not advance it. | Trying to cram three unrelated product updates into one keynote or post. | `throughline_lock` |
| `ELQ-R038` | Zakon darunka zamist samoreklamy (Gift Over Pitch) (*Frame Communication as a Gift, Never a Pitch*) | Audiences disengage from bragging or begging; they lean into insights, relief, or usable mental models. | Opening a talk or post with 'We are thrilled to announce our revolutionary product.' | `ai_slop_detected` |
| `ELQ-R039` | Kozhna stsena maye zminyuvaty tsinnisnyy zaryad (McKee) (*Turn Every Story Scene on a Value Shift*) | A scene without a shift in value charge (+ to - or - to +) through conflict is dead exposition. | Reciting 'and then we did X, and then we did Y' with zero tension or turn. | `narrative_turn_check` |
| `ELQ-R040` | Rozryv mizh ochikuvannyam i rezultatom (The Gap) (*Open the Narrative Gap Where Expectation Collides with Reality*) | Story momentum ignites at the exact moment a rational action produces an unexpected outcome. | Skipping straight to the happy ending without showing what failed. | `narrative_turn_check` |
| `ELQ-R041` | Pravylo 5-sekundnoho momentu transformatsiyi (Dicks) (*Anchor Every Story in a Single 5-Second Moment of Change*) | Every memorable story is about one 5-second realization; everything else is setup for that instant. | Writing a 2-year leadership biography when one specific conversation carries the truth. | `concrete_scene_check` |
| `ELQ-R042` | Test vecheri ta pryntsyp protylezhnosti pochatku (*Start Opposite to the Ending and Pass the Dinner Test*) | Begin at the emotional or epistemic opposite of your ending, using natural spoken language. | Starting a story already preaching the lesson you learned at the end. | `bluf_vs_story_check` |
| `ELQ-R043` | Pulsatsiya Sparkline: 'Shcho ye' proty 'Shcho mozhe buty' (Duarte) (*Alternate Between 'What Is' Friction and 'What Could Be' Relief*) | Persuasive keynotes oscillate between current pain and possible future, ending in a concrete Call to Action. | Delivering 20 minutes of pure gloom or 20 minutes of ungrounded utopia. | `sparkline_contrast_check` |
| `ELQ-R044` | Audytoriya — heroy, spiker — mentor (*Cast the Audience as Hero and Yourself as Mentor*) | Position listeners as the agents of change and offer them tools, not self-congratulation. | Making the company or speaker the sole savior in every slide. | `reader_centric_framing` |
| `ELQ-R045` | Moment S.T.A.R. (Something They'll Always Remember) (*Design One Unforgettable S.T.A.R. Moment Per Talk*) | One concrete visual, live demo, or startling comparison locks the talk's throughline in long-term memory. | Ending a 18-minute talk with zero memorable sensory anchor. | `concrete_scene_check` |
| `ELQ-R046` | Chesnyy Braintrust-rozbir bez iyerarkhichnoho tysku (PIXAR) (*Critique the Artifact Candidly Without Attacking the Creator*) | High-trust creative feedback separates structural story notes from ego and rank. | Giving vague praise to avoid discomfort or issuing top-down rewrites. | `neutral_evidence_tone` |
| `ELQ-R047` | Zahadka abo zhyva stsena pered tekhnichnym vyznachennyam (*Open with Curiosity Tension Before Formal Definitions*) | Raise a concrete question or anomaly before introducing architecture diagrams or formulas. | Starting a public essay with a dictionary definition or abstract taxonomy. | `hook_length_check` |
| `ELQ-R048` | Pravylo 18 khvylyn i kohnityvnoyi ekonomiyi uvahy (*Respect Cognitive Attention Ceilings (18-Min / 2,400-Word Cap)*) | Focused intensity beats exhaustive sprawl; long talks lose retention after ~18 minutes without a reset. | Padding a 10-minute insight into a 45-minute ramble. | `surface_word_budget` |

---

## Detalni spetsyfikatsiyi pravyl

### `ELQ-R037`: Yedyna naskrizna ideya (Throughline <= 15 sliv) (*Lock One Throughline Under 15 Words*)
* **Slug:** `single_throughline_15_words` | **Severity:** `critical` | **Deterministic Check:** `throughline_lock`
* **Target Surfaces:** `speech`, `social_media_post`, `article`, `presentation`
* **Intents:** `inspire_storytell`, `persuade_decide` | **Languages:** `en`, `uk`, `multilingual`
* **Aksioma:** Every talk, essay, or post must serve one memorable throughline; cut anything that does not advance it.
* **Pershodzherela:** Anderson TED Talks 2016 (CAT-01); Gallo Talk Like TED (CAT-01).
* **Antypatern:** Trying to cram three unrelated product updates into one keynote or post.
* **Praktychne zastosuvannya:** Write the <=15-word throughline at the top of the outline before drafting.
* **Koly NE zastosovuvaty:** Comprehensive API reference manuals.

### `ELQ-R038`: Zakon darunka zamist samoreklamy (Gift Over Pitch) (*Frame Communication as a Gift, Never a Pitch*)
* **Slug:** `gift_over_pitch_law` | **Severity:** `critical` | **Deterministic Check:** `ai_slop_detected`
* **Target Surfaces:** `speech`, `social_media_post`, `website`, `email`
* **Intents:** `inspire_storytell`, `persuade_decide` | **Languages:** `en`, `uk`, `multilingual`
* **Aksioma:** Audiences disengage from bragging or begging; they lean into insights, relief, or usable mental models.
* **Pershodzherela:** Anderson TED Talks 2016 (CAT-01); Sinek Start with Why (CAT-01).
* **Antypatern:** Opening a talk or post with 'We are thrilled to announce our revolutionary product.'
* **Praktychne zastosuvannya:** Lead with the transferable lesson the reader keeps even if they never buy.
* **Koly NE zastosovuvaty:** Formal procurement RFP bids.

### `ELQ-R039`: Kozhna stsena maye zminyuvaty tsinnisnyy zaryad (McKee) (*Turn Every Story Scene on a Value Shift*)
* **Slug:** `value_charge_scene_turn_mckee` | **Severity:** `high` | **Deterministic Check:** `narrative_turn_check`
* **Target Surfaces:** `speech`, `book`, `social_media_post`, `article`
* **Intents:** `inspire_storytell` | **Languages:** `en`, `uk`, `ru`
* **Aksioma:** A scene without a shift in value charge (*+ to -* or *- to +*) through conflict is dead exposition.
* **Pershodzherela:** McKee Story 1997 (CAT-08); Campbell Hero with a Thousand Faces (CAT-08).
* **Antypatern:** Reciting 'and then we did X, and then we did Y' with zero tension or turn.
* **Praktychne zastosuvannya:** Identify the exact obstacle and reversal turn in every engineering or personal story.
* **Koly NE zastosovuvaty:** Chronological SRE audit logs.

### `ELQ-R040`: Rozryv mizh ochikuvannyam i rezultatom (The Gap) (*Open the Narrative Gap Where Expectation Collides with Reality*)
* **Slug:** `gap_expectation_vs_result` | **Severity:** `high` | **Deterministic Check:** `narrative_turn_check`
* **Target Surfaces:** `speech`, `social_media_post`, `article`, `book`
* **Intents:** `inspire_storytell`, `inform_explain` | **Languages:** `en`, `uk`, `multilingual`
* **Aksioma:** Story momentum ignites at the exact moment a rational action produces an unexpected outcome.
* **Pershodzherela:** McKee Story 1997 (CAT-08); Storr Science of Storytelling (CAT-08).
* **Antypatern:** Skipping straight to the happy ending without showing what failed.
* **Praktychne zastosuvannya:** Describe what you expected to happen and the exact surprise that broke it.
* **Koly NE zastosovuvaty:** Short factual lookups.

### `ELQ-R041`: Pravylo 5-sekundnoho momentu transformatsiyi (Dicks) (*Anchor Every Story in a Single 5-Second Moment of Change*)
* **Slug:** `five_second_transformation_dicks` | **Severity:** `medium` | **Deterministic Check:** `concrete_scene_check`
* **Target Surfaces:** `speech`, `social_media_post`, `personal_note`, `book`
* **Intents:** `inspire_storytell` | **Languages:** `en`, `uk`, `multilingual`
* **Aksioma:** Every memorable story is about one 5-second realization; everything else is setup for that instant.
* **Pershodzherela:** Dicks Storyworthy 2018 (CAT-08).
* **Antypatern:** Writing a 2-year leadership biography when one specific conversation carries the truth.
* **Praktychne zastosuvannya:** Zoom into the exact room, timestamp, and realization sentence.
* **Koly NE zastosovuvaty:** Technical architecture specs.

### `ELQ-R042`: Test vecheri ta pryntsyp protylezhnosti pochatku (*Start Opposite to the Ending and Pass the Dinner Test*)
* **Slug:** `dinner_test_and_stakes_dicks` | **Severity:** `medium` | **Deterministic Check:** `bluf_vs_story_check`
* **Target Surfaces:** `speech`, `social_media_post`, `article`, `personal_note`
* **Intents:** `inspire_storytell` | **Languages:** `en`, `uk`, `multilingual`
* **Aksioma:** Begin at the emotional or epistemic opposite of your ending, using natural spoken language.
* **Pershodzherela:** Dicks Storyworthy 2018 (CAT-08); Graham Write Like You Talk (CAT-12).
* **Antypatern:** Starting a story already preaching the lesson you learned at the end.
* **Praktychne zastosuvannya:** Show your initial blind spot first, then let the event earn the lesson.
* **Koly NE zastosovuvaty:** BLUF executive decision memos.

### `ELQ-R043`: Pulsatsiya Sparkline: 'Shcho ye' proty 'Shcho mozhe buty' (Duarte) (*Alternate Between 'What Is' Friction and 'What Could Be' Relief*)
* **Slug:** `sparkline_what_is_vs_could_be` | **Severity:** `medium` | **Deterministic Check:** `sparkline_contrast_check`
* **Target Surfaces:** `speech`, `presentation`, `website`
* **Intents:** `persuade_decide`, `inspire_storytell` | **Languages:** `en`, `uk`, `multilingual`
* **Aksioma:** Persuasive keynotes oscillate between current pain and possible future, ending in a concrete Call to Action.
* **Pershodzherela:** Duarte Resonate (CAT-07); Duarte Slide:ology (CAT-07).
* **Antypatern:** Delivering 20 minutes of pure gloom or 20 minutes of ungrounded utopia.
* **Praktychne zastosuvannya:** Map alternating 'What Is' and 'What Could Be' beats across keynotes and landing pages.
* **Koly NE zastosovuvaty:** Reference documentation.

### `ELQ-R044`: Audytoriya — heroy, spiker — mentor (*Cast the Audience as Hero and Yourself as Mentor*)
* **Slug:** `audience_as_hero_speaker_mentor` | **Severity:** `high` | **Deterministic Check:** `reader_centric_framing`
* **Target Surfaces:** `presentation`, `speech`, `website`, `social_media_post`
* **Intents:** `persuade_decide`, `inspire_storytell` | **Languages:** `en`, `uk`, `multilingual`
* **Aksioma:** Position listeners as the agents of change and offer them tools, not self-congratulation.
* **Pershodzherela:** Duarte Resonate (CAT-07); Miller Building a StoryBrand (CAT-10).
* **Antypatern:** Making the company or speaker the sole savior in every slide.
* **Praktychne zastosuvannya:** Replace 'We built X' headlines with 'Your team can eliminate Y using X.'
* **Koly NE zastosovuvaty:** Personal postmortem accountability statements.

### `ELQ-R045`: Moment S.T.A.R. (Something They'll Always Remember) (*Design One Unforgettable S.T.A.R. Moment Per Talk*)
* **Slug:** `star_moment_anchor` | **Severity:** `medium` | **Deterministic Check:** `concrete_scene_check`
* **Target Surfaces:** `speech`, `presentation`
* **Intents:** `inspire_storytell`, `persuade_decide` | **Languages:** `en`, `uk`, `multilingual`
* **Aksioma:** One concrete visual, live demo, or startling comparison locks the talk's throughline in long-term memory.
* **Pershodzherela:** Gallo Talk Like TED (CAT-01); Duarte Resonate (CAT-07).
* **Antypatern:** Ending a 18-minute talk with zero memorable sensory anchor.
* **Praktychne zastosuvannya:** Include one concrete physical analogy or stark metric comparison.
* **Koly NE zastosovuvaty:** Routine status emails.

### `ELQ-R046`: Chesnyy Braintrust-rozbir bez iyerarkhichnoho tysku (PIXAR) (*Critique the Artifact Candidly Without Attacking the Creator*)
* **Slug:** `braintrust_candor_levy` | **Severity:** `medium` | **Deterministic Check:** `neutral_evidence_tone`
* **Target Surfaces:** `ai_chat_response`, `rfc_adr_memo`, `personal_note`
* **Intents:** `review_critique` | **Languages:** `en`, `uk`, `ru`
* **Aksioma:** High-trust creative feedback separates structural story notes from ego and rank.
* **Pershodzherela:** Levy PIXAR Perezagruzka (CAT-08); Catmull ideation Inc.
* **Antypatern:** Giving vague praise to avoid discomfort or issuing top-down rewrites.
* **Praktychne zastosuvannya:** Name specific story/logic friction points and leave ownership of the fix with the author.
* **Koly NE zastosovuvaty:** Automated lint output.

### `ELQ-R047`: Zahadka abo zhyva stsena pered tekhnichnym vyznachennyam (*Open with Curiosity Tension Before Formal Definitions*)
* **Slug:** `curiosity_gap_before_definition` | **Severity:** `high` | **Deterministic Check:** `hook_length_check`
* **Target Surfaces:** `article`, `speech`, `social_media_post`, `website`
* **Intents:** `inspire_storytell`, `inform_explain` | **Languages:** `en`, `uk`, `multilingual`
* **Aksioma:** Raise a concrete question or anomaly before introducing architecture diagrams or formulas.
* **Pershodzherela:** Anderson TED Talks (CAT-01); Heath Made to Stick (CAT-08).
* **Antypatern:** Starting a public essay with a dictionary definition or abstract taxonomy.
* **Praktychne zastosuvannya:** Open essays and talks with a 2-sentence paradox or concrete failure.
* **Koly NE zastosovuvaty:** Incident runbooks and executive BLUF memos.

### `ELQ-R048`: Pravylo 18 khvylyn i kohnityvnoyi ekonomiyi uvahy (*Respect Cognitive Attention Ceilings (18-Min / 2,400-Word Cap)*)
* **Slug:** `18_minute_cognitive_ceiling` | **Severity:** `medium` | **Deterministic Check:** `surface_word_budget`
* **Target Surfaces:** `speech`, `presentation`, `social_media_post`
* **Intents:** `inspire_storytell`, `inform_explain` | **Languages:** `en`, `uk`, `multilingual`
* **Aksioma:** Focused intensity beats exhaustive sprawl; long talks lose retention after ~18 minutes without a reset.
* **Pershodzherela:** Gallo Talk Like TED (CAT-01); Anderson TED Talks (CAT-01).
* **Antypatern:** Padding a 10-minute insight into a 45-minute ramble.
* **Praktychne zastosuvannya:** Cap keynotes at ~2,200-2,400 words and insert state resets every 4-5 minutes.
* **Koly NE zastosovuvaty:** Comprehensive reference books.

---

## When NOT to Use

* Ne zastosovuyte vidkladenu rozv'yazku, zahadku abo pryntsyp protylezhnosti pochatku (`ELQ-R042`, `ELQ-R047`) u kerivnykh BLUF-memorandumakh, intsydentnykh runbooks chy korotkykh faktychnykh dovidkakh.
* Ne nav'yazuyte 18-khvylynnu stelyu (`ELQ-R048`) chy stsenarni povoroty (`ELQ-R039`) kompleksnym dovidnykam, API-spetsyfikatsiyam abo khronolohichnym SRE-zhurnalam.
* Ne peretvoryuyte ofitsiyni tenderni zayavky (RFP) chy zvity pro personalnu vidpovidalnist pislya intsydentu na stsenichni istoriyi (*ELQ-R038*, *ELQ-R044*).

## References

* Chris Anderson, *TED Talks: The Official TED Guide to Public Speaking* (2016) (`CAT-01`).
* Carmine Gallo, *Talk Like TED* (`CAT-01`).
* Simon Sinek, *Start with Why* (`CAT-01`).
* Robert McKee, *Story* (1997) (`CAT-08`).
* Joseph Campbell, *The Hero with a Thousand Faces* (`CAT-08`).
* Will Storr, *The Science of Storytelling* (`CAT-08`).
* Matthew Dicks, *Storyworthy* (2018) (`CAT-08`).
* Paul Graham, *Write Like You Talk* (`CAT-12`).
* Nancy Duarte, *Resonate* (`CAT-07`) & *Slide:ology* (`CAT-07`).
* Donald Miller, *Building a StoryBrand* (`CAT-10`).
* Lawrence Levy, *To Pixar and Beyond* (*PIXAR Perezagruzka*) (`CAT-08`); Ed Catmull, *ideation, Inc.*
* Chip Heath & Dan Heath, *Made to Stick* (`CAT-08`).
