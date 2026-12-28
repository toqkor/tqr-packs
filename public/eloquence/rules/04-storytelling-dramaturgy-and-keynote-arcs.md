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

---

## Deep Reference

See the unabridged specification in [04-storytelling-dramaturgy-and-keynote-arcs-deep-reference.md](../references/rules/04-storytelling-dramaturgy-and-keynote-arcs-deep-reference.md).
