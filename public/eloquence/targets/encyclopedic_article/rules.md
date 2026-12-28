---
type: Rule
title: "Encyclopedic Article Writing Rules (editorial_corpus & Pre-2022 Reference Canon)"
description: "Pre-AI craft laws, Genus+Differentia opening contract, structural anatomy, and quantitative thresholds for encyclopedic reference articles."
tags: [eloquence, encyclopedic_article, reference, editorial_corpus, academic-editorial, pre-ai-canon, okf]
status: stable
generated: { by: "agent:antigravity", at: "2026-12-01T14:05:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-12-01T14:05:00Z" }
stale_after: "2027-06-01"
ccm_layer: rules
tqr_version: "2026.12.01"
---

# Encyclopedic Article Writing Rules (`encyclopedic_article`)

**Target Slug:** `encyclopedic_article` (with editorial_corpus house profile [`editorial_corpus/`](editorial_corpus/README.md) / `encyclopedic_editorial_corpus`)
**Diátaxis Quadrant:** Reference & Explanation (verified factual synthesis, institutional precision, and neutral NPOV)
**House Profiles:** `editorial_corpus` (DNU «Entsyklopedychne vydavnytstvo» / editorial_corpus — dyv. [`editorial_corpus/README.md`](editorial_corpus/README.md)), `reference` (Britannica / Larousse pre-2022 canon)

---

## Friction-First Purpose

Encyclopedic articles fail when they borrow narrative essay hooks, conversational chatbots (*"U suchasnomu sviti..."*, *"Let's dive in"*), promotional panegyrics (*"vydatnyy"*, *"lehendarnyy"*), or verbless telegraphic copula chains (*"Z 1982 — ... Z 1991 — ..."*). A reader opening an encyclopedia needs **immediate taxonomic placement (`Genus + Differentia`)**, **verified dates and institutional offices in chronological/thematic order**, **active finite verbs**, and **reproducible bibliographic apparatus** — all within a strict character/word budget.

---

## Structural Anatomy

1. **Headword & `Genus + Differentia` Definition Lead (`1` paragraph, zero hooks):**
   * Format: `'''Haslo''' [etymolohiya/daty/lokatsiya] — [rodove ponyattya (Genus)], [vydovi oznaky (Differentia)], [klyuchovi posady chy dosyahnennya z rokamy].`
   * Never open with a rhetorical question, dramatic anecdote, BLUF decision ask, or 1st/2nd-person pronoun (`ya`, `my`, `nash`, `vy`).
2. **Modular Chronological / Thematic Synthesis:**
   * Group facts into canonical rubrics (for personalia: `Zhyttyepys`, `Diyalnist / Tvorchist`, `Nahorody ta vidznaky`; for thematic/country entries: canonical taxonomic rubrics).
   * Maintain `Old -> New` sentence cohesion and concrete actors (`obiymav`, `ocholyuvav`, `initsiyuvav`, `sklykav`) rather than passive/nominalized chains.
3. **Verified Apparatus (`Pratsi`, `Literatura`, `Avtor`):**
   * Cite primary works and peer-reviewed studies strictly per DSTU 8302:2015; verify bibliography length `< body length`.

---

## Quantitative Metrics Table

| Metric | Short Reference Entry | Standard / Extended Encyclopedic Article |
| :--- | :--- | :--- |
| **Target Word Count** | `40–450` words | `450–2,500` words (`<= 5,500` chars body for editorial_corpus Level 4 personalia) |
| **Opening Definition Lead** | `1` sentence (`Genus + Differentia`) | `1` sentence (`Genus + Differentia`, zero hooks) |
| **Sentence Length Mean / Ceiling** | `12–22` words (hard cap `<= 50`) | `12–24` words (hard cap `<= 50`, optimum `<= 30`) |
| **Sentence Burstiness (`sigma`)** | `>= 2.0` | `>= 2.0` |
| **Paragraph Ceiling** | `<= 95` words | `<= 95` words |
| **Em-Dash Density** | `<= 2` per `150` words (convert verbless `Z YYYY — ...` chains to finite verbs) | `<= 2` per `150` words |
| **`ASD-STE100` Gate** | **Disabled** (`applicable: False`) | **Disabled** (`applicable: False`) |

---

## Pre-AI Craft Laws (`en` & `uk`)

1. **Aristotelian `Genus + Differentia` Definition (Aristotle, *Topics*; Chernysh, 2015):** Every entry opens by naming the exact broader class and the distinguishing traits that separate the subject from all others.
   * *UK:* Zakon rodo-vydovoyi definitsiyi (Aristotel; Chernysh, 2015): pershe rechennya maye odrazu fiksuvaty rid i vydovi oznaky hasla bez vstupnykh refleksiy.
2. **Fact-Over-Epithet Neutrality (Encyclopædia Britannica; Kyrydon / editorial_corpus, 2016–2022):** Replace subjective praise or pejoratives with verifiable offices, dates, votes, and primary sources (`ELQ-R135`).
   * *UK:* Zakon faktu nad epitetom (`ELQ-R135`): otsinni prykmetnyky zaminyuyte veryfikovanymy posadamy, datamy ta dokumentalnymy faktamy.
3. **Active Finite Verbs Over Verbless Copulas & Nominalizations (Williams, 1990; Kurylo, 1924):** Replace repetitive `Z YYYY — [imennyk]` dashes and bureaucratic `zdiysnyuvav kerivnytstvo` with crisp active verbs (`ocholyv`, `modernizuvav`, `sklykav`).
   * *UK:* Zakon diyeslivnoyi enerhiyi (Kurylo, 1924; Vilyams, 1990): unykayte nahromadzhennya tyre-zv’yazok i viddiyeslivnykh imennykiv na koryst tochnykh aktyvnykh diyesliv.
4. **Phonotactic Euphony (`u/v`, `i/y/ta`, `z/iz/zi`) (Antonenko-Davydovych, 1970; Ponomariv, 2011):** Eliminate vowel hiatus (`a u`, `instytutu u`) and awkward consonant clusters outside verbatim proper names.
   * *UK:* Zakon mylozvuchnosti (Antonenko-Davydovych, 1970; Ponomariv, 2011): usuvayte zyayannya holosnykh i zbih pryholosnykh na mezhi sliv.
5. **Two-Track Semantic Preservation (`ELQ-R133`, `URR-050`):** Stylistic polishing must preserve 100% of verified dates, numbers, negations, and protected headword italics.
   * *UK:* Zakon semantychnoyi zberezhenosti (`URR-050`): stylistychna pravka ne maye hubyty zhodnoyi daty, tsyfry, zaperechennya chy veryfikovanoho kursyvu.

---

## Anti-Patterns & Banned AI Slop

* **Zero Narrative Hooks or Rhetorical Questions:** Ban *"Have you ever wondered..."*, *"Uyavit sobi..."*, *"Chomu tse vazhlyvo?"*.
* **Zero Panegyrics & Filler Openers:** Ban *"vydatnyy"*, *"lehendarnyy"*, *"vidihraye klyuchovu rol"*, *"varto zaznachyty, shcho"*, *"u suchasnomu shvydkoplynnomu sviti"*.
* **Zero First/Second-Person Pronouns:** Ban `I`, `we`, `our`, `you`, `ya`, `my`, `nash`, `vy` outside verbatim quotations.
* **Zero Verbless Em-Dash Saturation:** Never stack 4+ `U YYYY — [noun]` elliptical clauses in adjacent sentences.

---

## When NOT to Use

Do **not** apply `encyclopedic_article` rules when:
* Writing a **narrative essay, blog post, or journalism feature** requiring a story hook -> use [`../article/rules.md`](../article/rules.md).
* Writing an **IMRaD empirical paper or thesis literature review** -> use [`../research/rules.md`](../research/rules.md).
* Writing **step-by-step English operational procedures** requiring strict `ASD-STE100` (`<= 20` words) -> use [`../docs_runbook/rules.md`](../docs_runbook/rules.md).

---

## Pre-Send Quality Checklist

- [ ] Opens with a canonical `Genus + Differentia` definition sentence (zero hooks, zero `?`).
- [ ] Zero 1st/2nd-person pronouns (`I/we/you/my/nash/vy`) outside verbatim quotes.
- [ ] Zero AI-slop, bureaucratic calques, or evaluative epithets without primary evidence.
- [ ] Active finite verbs replace repetitive verbless `—` copulas (`em_dash_per_150 <= 2.0`).
- [ ] All dates, numbers, negations, and protected headword links preserved (`verify_semantic_preservation == True`).
- [ ] Ukrainian euphony (`u/v`, `i/y/ta`) verified (`euphony_clashes == 0`).
