---
type: Rule
title: "Presentation & Slide Deck Target Rules"
description: "Pre-AI craft laws, Assertion-Evidence slide architecture, cognitive load metrics, and anti-slop guardrails for technical and executive presentations."
tags: [eloquence, targets, presentation, slides, assertion-evidence, rules]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-29T20:26:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-29T20:20:00Z" }
stale_after: "2027-05-29"
ccm_layer: rules
tqr_version: "2026.11.29"
---

# Presentation & Slide Deck Target Rules

## Friction-First Purpose

Slide decks fail when used as a **dual-purpose teleprompter and handout** ("slideument" syndrome). An audience cannot simultaneously read dense bulleted prose on a screen and listen to a speaker (split-attention / redundancy effect in cognitive load theory). A presentation deck exists solely to **anchor visual evidence** while the speaker carries the narrative.

## Diátaxis Quadrant & House Profile

* **Diátaxis Quadrant:** Visual Explanation + Argumentative Evidence (supporting live or async-reviewed decisions).
* **House Profile:** `oreilly` (empirical, chart-first, zero decorative clutter) paired with `kr` narrative arc (Nancy Duarte's *what is* vs. *what could be* contrast).
* **Primary Framework:** Michael Alley's **Assertion-Evidence** model—every content slide has a concise **sentence-assertion headline** paired with **visual evidence**, never a topic-phrase + 5-bullet list.

## Structural Anatomy

1. **Title Slide:** Specific claim or scope + presenter/date/context. No generic stock-photo collages.
2. **Situation & Tension (Slides 2–3):** Define the current baseline (*what is*) and the cost of inaction or the open engineering question.
3. **Assertion-Evidence Body Slides:** Each slide proves **one claim**:
   * **Top:** Complete sentence headline (1–2 lines, <= 14 words) stating the takeaway, not a topic label.
   * **Body:** High-signal visual evidence (annotated chart, architecture diagram, before/after table, or short code diff) with explicit callouts.
   * **Speaker Notes:** Spoken script or talking points live in speaker notes, never pasted onto the slide canvas.
4. **Trade-Offs / Risks Slide:** Explicit comparison table of alternatives considered and why the chosen path wins.
5. **Decision / Next-Steps Slide:** Concrete owners, dates, and measurable acceptance criteria—never a blank *"Questions?"* slide (leave your final summary assertion visible during Q&A).

## Quantitative Metrics Table

| Metric | Target Range | Rationale |
| :--- | :--- | :--- |
| **Words per Slide (Canvas)** | <= 25 words (strict cap 40) | Prevents reading-vs-listening cognitive collision (Penn State eye-tracking research). |
| **Headline Length** | 1–2 lines (8–14 words, full sentence) | Forces a falsifiable assertion instead of a vague topic label (*"Results"* -> *"Caching cut p99 latency by 62%"*). |
| **Bullet Points per Slide** | 0–3 max (avoid nested bullets entirely) | Nested PowerPoint defaults increase misconception rates (Garner & Alley, 2013). |
| **Minimum Body Font Size** | >= 18–24 pt (live room) | Guarantees legibility from the back row and forces ruthless editing. |
| **Ideas per Slide** | Exactly 1 | One assertion + one visual proof; split multi-point slides into two. |
| **Pacing** | 1–2 minutes per slide | Keeps momentum steady without rushing dense visuals. |

## Pre-AI Craft Laws (`en` & `uk`)

1. **Sentence Headlines, Not Topic Labels (Zaholovok-tverdzhennya, a ne tema):**
   * *EN:* Replace *"Q3 Latency"* with *"Redis read-through cut p99 checkout latency from 420 ms to 95 ms."* If the audience only reads your headlines, they should understand the entire argument.
   * *UK:* Zaminyuyte *«Rezultaty Q3»* na *«Keshuvannya v Redis znyzylo p99 zatrymku oplaty z 420 ms do 95 ms»*. Yakshcho hlyadach prochytaye lyshe zaholovky slaydiv, vin maye zrozumity ves arhument.
2. **Visual Evidence Over Bullet Lists (Vizualnyy dokaz zamist spyskiv):**
   * *EN:* Replace 5-bullet paragraphs with a diagram, annotated chart, screenshot, or 2-column comparison. Eye-tracking studies show audiences retain significantly more when visuals carry the proof.
   * *UK:* Zaminyuyte markovani spysky na diahramy, anotovani hrafiky, skrinshoty chy tablytsi porivnyannya. Doslidzhennya rukhu ochey dovodyat, shcho vizualni dokazy zmenshuyut kohnityvne navantazhennya.
3. **One Slide, One Claim (Odyn slayd — odna teza):**
   * *EN:* Never cram two unrelated charts onto one slide. Slides are free; cognitive attention is scarce.
   * *UK:* Ne vtyskayte dva rizni hrafiky na odyn slayd. Dodatkovyy slayd nichoho ne koshtuye, a uvaha audytoriyi — obmezhena.
4. **De-Clutter Charts to the Signal (Prybyrayte vizualnyy shum na hrafikakh):**
   * *EN:* Remove 3D effects, heavy gridlines, redundant legends, and rainbow palettes (Tufte's data-ink ratio + Knaflic's preattentive attributes). Highlight the single series that matters in accent color and mute the rest in gray.
   * *UK:* Vydalyayte 3D-efekty, husti sitky, zayvi lehendy y strokati palitry. Vydilyayte holovnu liniyu chy stovpets aktsentnym kolorom, a kontekst — neytralnym sirym.
5. **Respect the Glance Test (Test pobizhnoho pohlyadu za 3 sekundy):**
   * *EN:* A viewer should grasp what the slide is claiming within 3 seconds of it appearing, then return attention to the speaker.
   * *UK:* Slukhach povynen zrozumity holovnu dumku slayda za 3 sekundy pislya peremykannya i povernuty uvahu do spikera.
6. **Separate Deck from Handout (Rozdilyayte slaydy i rozdatkovyy dokument):**
   * *EN:* Never project a 150-word "leave-behind" slide. Put deep prose and appendix tables in Speaker Notes or a companion written memo.
   * *UK:* Nikoly ne proyektuyte na ekran slayd na 150 sliv «dlya chytannya pislya zustrichi». Detalnyy tekst perenoste v notatky spikera abo okremyy dokument.
7. **End on Your Summary Assertion, Not "Thank You" (Final na holovniy tezi, a ne na «Dyakuyu»):**
   * *EN:* Keep the final takeaway or decision matrix on screen during Q&A so the room debates the actual options.
   * *UK:* Zalyshayte finalnyy vysnovok abo matrytsyu rishen na ekrani pid chas zapytan, shchob dyskusiya trymalasya suti.

## Anti-Patterns & Banned AI Slop

* **Topic-Only Headers:** *"Overview"*, *"Agenda"*, *"Architecture"*, *"Key Takeaways"*, *"Next Steps"*, *"Ohlyad"*, *"Klyuchovi vysnovky"* without an assertion.
* **Wall-of-Bullets Slideument:** 6+ bullets of 15–20 words each, read verbatim off the projector.
* **Decorative Stock Clipart:** Glowing brains, handshakes, rocket ships, or abstract neon nodes that add zero information.
* **Chartjunk:** Pie charts with > 4 slices, 3D bar charts, dual Y-axes without compelling justification, or unannotated screenshots with 9 pt text.
* **Filler AI Copy on Slides:** *"Empowering seamless scalability"*, *"Leveraging next-gen synergy"*, *"Synerhiya innovatsiynykh rishen"*.

## When NOT to Use

* **Spoken-Only Keynotes Without Visuals:** If you have no projector or visual artifacts, follow [speech/rules.md](../speech/rules.md).
* **Asynchronous Deep-Dive Specs (Amazon 6-Pager / RFC):** When stakeholders must read independently without a presenter, write a structured memo or RFC rather than forcing prose into 16:9 slides.
* **Public Marketing Landing Pages:** Use [website/rules.md](../website/rules.md) for scannable web microcopy and conversion architecture.

## Pre-Send Quality Checklist

* [ ] Every content slide headline is a complete assertion sentence (<= 14 words).
* [ ] Every slide body contains visual evidence (chart, diagram, table, or code/UI crop), not a wall of bullets.
* [ ] Canvas word count is <= 25 words on 80%+ of slides; body font >= 18 pt.
* [ ] Charts use muted gray for context and one accent color for the key takeaway.
* [ ] Final slide displays the summary assertion or decision table during Q&A (not a blank *"Questions?"* slide).
