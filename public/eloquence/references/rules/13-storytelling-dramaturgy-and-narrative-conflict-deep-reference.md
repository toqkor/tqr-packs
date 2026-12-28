---
type: Rule
title: "RB-13: Dramaturhiya istoriyi, kinostsenarna maysternist i naratyvnyy konflikt (Storytelling Dramaturgy, Scene Turns & Narrative Conflict)"
description: "12 operatsiynykh pravyl (ELQ-R145..ELQ-R156) dramaturhiyi ta storitelinhu: stsena zamist perekazu, zmina tsinnisnoho zaryadu R. Makki, 5-sekundnyy moment M. Diksa, prychynnist «tomu shcho / ale», aktyvna meta I. Chabbak, ostsylyatsiya Duarte ta nedotorkannist faktiv u non-fikshn."
tags: [eloquence, rules, storytelling, dramaturgy, screenwriting, mckee, dicks, duarte, rb-13]
status: stable
generated: { by: "agent:antigravity", at: "2026-12-15T10:55:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: rules
x-tqr-version: "2027.01.03"
---

# RB-13: Dramaturhiya istoriyi, kinostsenarna maysternist i naratyvnyy konflikt

**Spine:** Kozhna zhyva istoriya v promovi, statti chy knyzi buduyetsya na sposterezhuvaniy stseni, zmini tsinnisnoho zaryadu (`+` ↔ `-`) cherez rozryv ochikuvannya (*The Gap*), prychynno-naslidkovomu zv'yazku «tomu shcho / ale» ta 5-sekundniy myti transformatsiyi — pry 100% faktolohichniy chesnosti v non-fikshn.

**Pidporyadkovana navychka (`subordinate_skill`):** `eloquence-story-keynote` (`CAT-13`, `CAT-08`)

---

## Zvedena tablytsya pravyl (ELQ-R145..ELQ-R156)

| ID | Nazva | Aksioma | Antypatern | Perevirka |
| :--- | :--- | :--- | :--- | :--- |
| `ELQ-R145` | Konkretna stsena zamist abstraktnoho perekazu | Readers experience time, place, sensory action, and dialogue; abstract summaries leave zero memory trace. | Writing 'The migration was stressful and challenging' instead of showing the 02:17 UTC failing alert. | `scene_concreteness_check` (`high`) |
| `ELQ-R146` | Zmina tsinnisnoho zaryadu kozhnoyi stseny (R. Makki) | Every narrative scene must turn a story value from positive to negative or negative to positive; flat scenes are dead weight. | Keeping a 3-paragraph anecdote where everything starts well and ends equally well with no turn. | `value_charge_turn_check` (`high`) |
| `ELQ-R147` | Rozryv mizh ochikuvannyam i realnistyu (The Gap) | Narrative tension ignites at the exact gap between a protagonist's rational action and the world's unexpected resistance. | Describing a plan executing smoothly from step 1 to step 5 with zero friction. | `conflict_gap_check` (`high`) |
| `ELQ-R148` | 5-sekundnyy moment transformatsiyi (M. Diks) | Every memorable personal or professional story revolves around a single 5-second moment of realization, reversal, or decision. | Retelling a 6-month project timeline without isolating the exact instant perspective shifted. | `five_second_moment_check` (`critical`) |
| `ELQ-R149` | Prychynno-naslidkovyy khrebet «Tomu shcho / Ale» zamist «A potim» | Connect beats through causal consequence ('therefore') or reversal ('but'); 'and then' chains create monotonous chronicle lists. | Linking five consecutive paragraphs with 'Next we...', 'Then we...', 'After that we...'. | `causal_connector_check` (`high`) |
| `ELQ-R150` | Aktyvne nadzavdannya y opir pereshkody (I. Chabbak) | Protagonists must pursue a concrete objective against a real obstacle rather than passively suffering circumstances. | Portraying the team as passive victims waiting for external luck to solve a crisis. | `active_protagonist_check` (`medium`) |
| `ELQ-R151` | Pizniy vkhid u stsenu ta ranniy vykhid (*In Medias Res*) | Enter a scene as close to the inciting turn as comprehension allows, and exit immediately once the new value lands. | Spending two opening paragraphs on weather, travel logistics, or throat-clearing preamble. | `late_entry_early_exit` (`medium`) |
| `ELQ-R152` | Kontrastna duha «Pochatok — protylezhnist finalu» | Anchor the opening state at the opposite polarity of the ending transformation to make the arc unmistakable. | Opening a story about humility with 'I have always believed in staying humble.' | `arc_polarity_contrast` (`medium`) |
| `ELQ-R153` | Yedyna kontrolyuyucha ideya i vydyma stavka (Logline) | Lock one controlling idea (<=15 words) and concrete stakes before drafting so every beat earns its place. | Stacking three unrelated morals into one keynote conclusion. | `throughline_single_spine` (`high`) |
| `ELQ-R154` | Ostsylyatsiya Duarte *What Is* ↔ *What Could Be* | Persuasive keynotes oscillate deliberately between present friction ('What Is') and transformed possibility ('What Could Be'). | Delivering 15 minutes of uninterrupted complaints or 15 minutes of ungrounded utopia. | `duarte_sparkline_oscillation` (`high`) |
| `ELQ-R155` | Sensorna mikrodetal zamist prykmetnykovoho perebilshennya | One concrete, verifiable detail carries ten times the emotional weight of stacked intensifiers ('very tragic', 'truly amazing'). | Writing 'It was an incredibly devastating and catastrophic outage' instead of naming the exact lost transaction or broken screen. | `sensory_detail_over_hype` (`medium`) |
| `ELQ-R156` | Zaborona vyhaduvannya faktiv zarady dramatyzmu v non-fikshn | Non-fiction storytelling shapes true chronology and focus, never inventing quotes, dates, metrics, or composite incidents without disclosure. | Polishing a real engineering postmortem by inventing a dramatic dialogue that never occurred. | `citation_evidence_guard` (`critical`) |

---

## Detalni spetsyfikatsiyi pravyl

### ELQ-R145 — Konkretna stsena zamist abstraktnoho perekazu
**English Title:** Show Concrete Scenes Instead of Abstract Summaries  
**Slug:** `scene_over_abstract_summary` | **Severity:** `high` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `speech`, `social_media_post`, `article`, `book`  
**Intents:** `inspire_storytell`, `inform_explain`  
**Deterministychna perevirka:** `scene_concreteness_check`

- **Aksioma:** Readers experience time, place, sensory action, and dialogue; abstract summaries leave zero memory trace.
- **Pershodzherela:** Robert McKee *Story* (`CAT-13`); Matthew Dicks *Storyworthy* (`CAT-08`).
- **Antypatern:** Writing 'The migration was stressful and challenging' instead of showing the 02:17 UTC failing alert.
- **Praktychne zastosuvannya:** Replace summary adjectives with timestamped location, visible object, and concrete action.
- **Koly NE zastosovuvaty:** Reference tables, SRE runbooks, and encyclopedic definitions.

### ELQ-R146 — Zmina tsinnisnoho zaryadu kozhnoyi stseny (R. Makki)
**English Title:** Shift Value-Charge Polarity Across Every Scene  
**Slug:** `mckee_value_charge_polarity_shift` | **Severity:** `high` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `speech`, `social_media_post`, `book`, `article`  
**Intents:** `inspire_storytell`, `persuade_decide`  
**Deterministychna perevirka:** `value_charge_turn_check`

- **Aksioma:** Every narrative scene must turn a story value from positive to negative or negative to positive; flat scenes are dead weight.
- **Pershodzherela:** Robert McKee *Story* (`CAT-13`).
- **Antypatern:** Keeping a 3-paragraph anecdote where everything starts well and ends equally well with no turn.
- **Praktychne zastosuvannya:** Mark entry polarity (`+`/`-`) and exit polarity (`-`/`+`) on every story block before drafting; cut flat scenes.
- **Koly NE zastosovuvaty:** Procedural checklists and status-only logs.

### ELQ-R147 — Rozryv mizh ochikuvannyam i realnistyu (The Gap)
**English Title:** Drive Conflict Through the Gap Between Expectation and Outcome  
**Slug:** `expectation_vs_result_gap` | **Severity:** `high` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `speech`, `article`, `book`, `social_media_post`  
**Intents:** `inspire_storytell`, `inform_explain`  
**Deterministychna perevirka:** `conflict_gap_check`

- **Aksioma:** Narrative tension ignites at the exact gap between a protagonist's rational action and the world's unexpected resistance.
- **Pershodzherela:** Robert McKee *Story* (`CAT-13`); Aristotle *Poetics* (`CAT-02`).
- **Antypatern:** Describing a plan executing smoothly from step 1 to step 5 with zero friction.
- **Praktychne zastosuvannya:** State the expected outcome explicitly right before introducing the counter-evidence or failure.
- **Koly NE zastosovuvaty:** Step-by-step installation tutorials (`docs_runbook`).

### ELQ-R148 — 5-sekundnyy moment transformatsiyi (M. Diks)
**English Title:** Anchor Every Story on a Five-Second Moment of Transformation  
**Slug:** `dicks_five_second_moment` | **Severity:** `critical` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `speech`, `social_media_post`, `personal_note`, `book`  
**Intents:** `inspire_storytell`, `persuade_decide`  
**Deterministychna perevirka:** `five_second_moment_check`

- **Aksioma:** Every memorable personal or professional story revolves around a single 5-second moment of realization, reversal, or decision.
- **Pershodzherela:** Matthew Dicks *Storyworthy* (`CAT-08`, `CAT-13`).
- **Antypatern:** Retelling a 6-month project timeline without isolating the exact instant perspective shifted.
- **Praktychne zastosuvannya:** Identify the 5-second turning point first, then work backward to select only setup facts required for that instant to land.
- **Koly NE zastosovuvaty:** Encyclopedic biographies (`encyclopedic_article`) or legal chronologies.

### ELQ-R149 — Prychynno-naslidkovyy khrebet «Tomu shcho / Ale» zamist «A potim»
**English Title:** Bind Plot Beats with Therefore/But Causality, Never And-Then  
**Slug:** `causal_but_therefore_spine` | **Severity:** `high` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `speech`, `article`, `book`, `presentation`  
**Intents:** `inspire_storytell`, `inform_explain`, `persuade_decide`  
**Deterministychna perevirka:** `causal_connector_check`

- **Aksioma:** Connect beats through causal consequence ('therefore') or reversal ('but'); 'and then' chains create monotonous chronicle lists.
- **Pershodzherela:** Aristotle *Poetics* §10 (`CAT-02`); Pixar / Matt Stone & Trey Parker causality law (`CAT-13`).
- **Antypatern:** Linking five consecutive paragraphs with 'Next we...', 'Then we...', 'After that we...'.
- **Praktychne zastosuvannya:** Audit every section transition; replace chronological 'and then' with causal 'therefore' or contrastive 'but'.
- **Koly NE zastosovuvaty:** Chronological incident timelines and audit logs where strict timestamp order is required.

### ELQ-R150 — Aktyvne nadzavdannya y opir pereshkody (I. Chabbak)
**English Title:** Give Every Protagonist an Active Objective Against a Concrete Obstacle  
**Slug:** `active_objective_and_obstacle` | **Severity:** `medium` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `speech`, `book`, `social_media_post`  
**Intents:** `inspire_storytell`  
**Deterministychna perevirka:** `active_protagonist_check`

- **Aksioma:** Protagonists must pursue a concrete objective against a real obstacle rather than passively suffering circumstances.
- **Pershodzherela:** Ivana Chubbuck *The Power of the Actor* (`CAT-13`).
- **Antypatern:** Portraying the team as passive victims waiting for external luck to solve a crisis.
- **Praktychne zastosuvannya:** Name what the actor tried to win, what specific constraint blocked them, and what deliberate choice broke the stalemate.
- **Koly NE zastosovuvaty:** Neutral encyclopedic summaries (`encyclopedic_article`).

### ELQ-R151 — Pizniy vkhid u stsenu ta ranniy vykhid (*In Medias Res*)
**English Title:** Enter Scenes Late Near Conflict and Exit Early After the Turn  
**Slug:** `in_medias_res_late_entry` | **Severity:** `medium` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `speech`, `social_media_post`, `article`, `book`  
**Intents:** `inspire_storytell`, `inform_explain`  
**Deterministychna perevirka:** `late_entry_early_exit`

- **Aksioma:** Enter a scene as close to the inciting turn as comprehension allows, and exit immediately once the new value lands.
- **Pershodzherela:** Blake Snyder *Save the Cat* (`CAT-13`); Robert McKee *Story* (`CAT-13`).
- **Antypatern:** Spending two opening paragraphs on weather, travel logistics, or throat-clearing preamble.
- **Praktychne zastosuvannya:** Delete the draft's first paragraph as a test; if the second paragraph hooks stronger, keep the cut.
- **Koly NE zastosovuvaty:** Regulatory compliance filings requiring full statutory background.

### ELQ-R152 — Kontrastna duha «Pochatok — protylezhnist finalu»
**English Title:** Mirror Ending Transformation with an Opposite Opening State  
**Slug:** `opposite_beginning_ending_arc` | **Severity:** `medium` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `speech`, `social_media_post`, `book`  
**Intents:** `inspire_storytell`, `persuade_decide`  
**Deterministychna perevirka:** `arc_polarity_contrast`

- **Aksioma:** Anchor the opening state at the opposite polarity of the ending transformation to make the arc unmistakable.
- **Pershodzherela:** Matthew Dicks *Storyworthy* (`CAT-08`, `CAT-13`).
- **Antypatern:** Opening a story about humility with 'I have always believed in staying humble.'
- **Praktychne zastosuvannya:** Show the exact mistaken belief or overconfidence at the start so the closing insight lands by contrast.
- **Koly NE zastosovuvaty:** Executive BLUF memos (`executive_brief`) where the conclusion must appear in the first two lines.

### ELQ-R153 — Yedyna kontrolyuyucha ideya i vydyma stavka (Logline)
**English Title:** Lock One Controlling Idea and Concrete Stakes Before Outlining  
**Slug:** `single_controlling_idea_stakes` | **Severity:** `high` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `speech`, `book`, `article`, `presentation`  
**Intents:** `inspire_storytell`, `persuade_decide`, `inform_explain`  
**Deterministychna perevirka:** `throughline_single_spine`

- **Aksioma:** Lock one controlling idea (<=15 words) and concrete stakes before drafting so every beat earns its place.
- **Pershodzherela:** Robert McKee *Story* (`CAT-13`); Chris Anderson *TED Talks* (`CAT-01`).
- **Antypatern:** Stacking three unrelated morals into one keynote conclusion.
- **Praktychne zastosuvannya:** Write the controlling idea (Value + Cause) at the top of the outline and cut any beat that does not prove or test it.
- **Koly NE zastosovuvaty:** Multi-topic reference catalogs.

### ELQ-R154 — Ostsylyatsiya Duarte *What Is* ↔ *What Could Be*
**English Title:** Oscillate Between What-Is Friction and What-Could-Be Vision  
**Slug:** `duarte_sparkline_oscillation` | **Severity:** `high` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `speech`, `presentation`, `executive_brief`  
**Intents:** `persuade_decide`, `inspire_storytell`  
**Deterministychna perevirka:** `duarte_sparkline_oscillation`

- **Aksioma:** Persuasive keynotes oscillate deliberately between present friction ('What Is') and transformed possibility ('What Could Be').
- **Pershodzherela:** Nancy Duarte *Resonate* (`CAT-07`, `CAT-08`).
- **Antypatern:** Delivering 15 minutes of uninterrupted complaints or 15 minutes of ungrounded utopia.
- **Praktychne zastosuvannya:** Alternate current pain and future vision at least twice before closing on the actionable New Bliss.
- **Koly NE zastosovuvaty:** Dry technical specifications (`docs_runbook`) or neutral encyclopedia entries.

### ELQ-R155 — Sensorna mikrodetal zamist prykmetnykovoho perebilshennya
**English Title:** Anchor Emotional Weight in One Verifiable Sensory Detail  
**Slug:** `sensory_micro_detail_grounding` | **Severity:** `medium` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `speech`, `social_media_post`, `article`, `book`, `personal_note`  
**Intents:** `inspire_storytell`, `inform_explain`  
**Deterministychna perevirka:** `sensory_detail_over_hype`

- **Aksioma:** One concrete, verifiable detail carries ten times the emotional weight of stacked intensifiers ('very tragic', 'truly amazing').
- **Pershodzherela:** George Orwell *Politics and the English Language*; Robert McKee *Story* (`CAT-13`).
- **Antypatern:** Writing 'It was an incredibly devastating and catastrophic outage' instead of naming the exact lost transaction or broken screen.
- **Praktychne zastosuvannya:** Cut abstract emotional adjectives and replace them with one physical, audible, or numerical detail from the actual event.
- **Koly NE zastosovuvaty:** Formal mathematical proofs and API references.

### ELQ-R156 — Zaborona vyhaduvannya faktiv zarady dramatyzmu v non-fikshn
**English Title:** Never Fabricate Facts or Quotes to Heighten Non-Fiction Drama  
**Slug:** `non_fiction_dramaturgy_truth_bound` | **Severity:** `critical` | **Languages:** `en`, `uk`, `multilingual`  
**Target Surfaces:** `article`, `book`, `speech`, `social_media_post`, `research`  
**Intents:** `inspire_storytell`, `inform_explain`, `persuade_decide`  
**Deterministychna perevirka:** `citation_evidence_guard`

- **Aksioma:** Non-fiction storytelling shapes true chronology and focus, never inventing quotes, dates, metrics, or composite incidents without disclosure.
- **Pershodzherela:** Quintilian *Vir Bonus* (`CAT-02`); TQR Two-Track Fidelity (`ELQ-R133`).
- **Antypatern:** Polishing a real engineering postmortem by inventing a dramatic dialogue that never occurred.
- **Praktychne zastosuvannya:** Verify every date, metric, and quoted phrase against primary logs before applying dramaturgical pacing; label hypotheticals explicitly.
- **Koly NE zastosovuvaty:** Explicitly labeled fiction or parables.

---

## When NOT to Use

Ne zastosovuyte pravyla dramaturhichnoyi intryhy, saspensu chy vidkladenoyi rozv'yazky (`ELQ-R145..R155`) do ekstrenykh intsydent-zvitiv, instruktsiy `docs_runbook`, dovidkovykh statey `encyclopedic_article`, kontraktnykh klauzul chy mashynno-oriyentovanykh formativ (`.quipu`, `.qloom`, `.convergence_engine`, JSON).

## References

- [`README.md`](README.md) — Reyestr 14 knyh pravyl (`ELQ-R001..R168`).
- [`../methodologies/storytelling-and-screenwriting-craft.md`](../methodologies/storytelling-and-screenwriting-craft.md) — Metodolohiya storitelinhu y kinostsenariyu.
- [`../practices_and_examples/EX-10-storytelling-five-second-turn.md`](../practices_and_examples/EX-10-storytelling-five-second-turn.md) — Pratsyuyuchyy pryklad transformatsiyi stseny.
