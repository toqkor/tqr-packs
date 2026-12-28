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

---

## Deep Reference

See the unabridged specification in [13-storytelling-dramaturgy-and-narrative-conflict-deep-reference.md](../references/rules/13-storytelling-dramaturgy-and-narrative-conflict-deep-reference.md).
