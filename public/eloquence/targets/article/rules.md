---
type: Rule
title: "Article & Paper Writing Rules (General, Technical Deep-Dive, IMRaD)"
description: "Pre-AI craft laws, structural anatomy, and quantitative thresholds for general essays, technical deep-dive articles, and peer-reviewed IMRaD scientific papers."
tags: [eloquence, article, essay, technical-writing, imrad, pre-ai-canon, okf]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-29T20:25:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-29T20:20:00Z" }
stale_after: "2027-05-29"
ccm_layer: rules
tqr_version: "2026.11.29"
---

# Article & Paper Writing Rules

**Target Slug:** `article`
**Diátaxis Quadrant:** Explanation & Reference (hybrid analytical prose; never raw Tutorial step-dumping)
**House Profiles:** `editorial_corpus` (editorial/encyclopedic & essay clarity), `oreilly` / `nostarch` (deep-dive technical articles), `imrad` (peer-reviewed scientific papers)

---

## Friction-First Purpose

Readers of long-form articles do not read linearly from duty—they abandon the page at the first paragraph that feels vague, self-indulgent, or structurally opaque. Every article must earn the next paragraph by resolving a real intellectual, engineering, or empirical tension:

1. **General Article / Essay / Feature** *(Zinsser, Orwell)* — strip clutter, anchor abstract claims in concrete sensory detail, and carry a single unmistakable human voice from lead to kicker.
2. **Specific / Deep-Dive Technical & Industry Article** *(Williams, Provost)* — make complex architecture, trade-offs, and failure modes immediately legible to practitioners through subject–verb proximity, varied sentence cadence, and reproducible evidence.
3. **Scientific / Peer-Reviewed IMRaD Paper** *(Day & Gastel, Schimel, Gopen & Swan, Mensh & Kording)* — align every sentence with reader expectations (Topic Position -> Action -> Stress Position) and structure the narrative around one central contribution using the Context–Content–Conclusion (`C-C-C`) arc.

---

## Sub-Profile Structural Anatomy

### Sub-Profile 1: General Article / Essay / Feature (`editorial_corpus` / Zinsser & Orwell)
* **Lead (1–2 paragraphs):** Open with a concrete scene, tension, paradox, or sharp factual observation—never a dictionary definition or "Since the dawn of time..." throat-clearing.
* **Nut Graf (Paragraph 2–3):** State the central thesis or throughline in plain, falsifiable prose.
* **Body Sections (3–5 movements):** Each section advances one distinct facet of the argument, anchored by specific examples, dates, quotes, or lived observations.
* **Kicker (Final paragraph):** Echo the opening image or question at a higher level of insight; avoid "In conclusion, we have seen that..."

### Sub-Profile 2: Deep-Dive Technical & Industry Article (`oreilly` / `nostarch` / Williams & Provost)
* **Title:** Name the mechanism, constraint, or measured outcome (e.g., *"Why Tail Latency Spikes Under Lock Contention"*).
* **Problem & Stakes (First 200 words):** Define the system failure, cost, or design constraint before introducing the solution.
* **Architecture / Mechanism:** Progress from concrete example or trace -> mental model -> implementation trade-offs -> edge cases.
* **Evidence & Benchmarks:** Pair claims with reproducible commands, tables, latency distributions, or failure traces; never assert "blazingly fast" without numbers.
* **Operational Takeaway:** End with explicit decision criteria (when to adopt, when to avoid).

### Sub-Profile 3: Scientific / Peer-Reviewed IMRaD Paper (`imrad` / Day & Gastel, Schimel, Gopen & Swan, Mensh & Kording)
* **Title & Abstract:** State the central contribution, gap, method, and key quantitative result as a complete self-contained `C-C-C` story.
* **Introduction (`C-C-C`):** Context (what is known) -> Gap (what is missing/broken) -> Contribution (how this study fills the gap).
* **Methods:** Reproducible protocol, parameters, controls, and statistical tests; enough detail for an independent lab to replicate.
* **Results:** Sequence of declarative claims supported by figures/tables; present findings before interpretation.
* **Discussion:** Answer the Introduction's gap first, state limitations candidly, compare with prior work, and close with field impact.

---

## Quantitative Metrics Table

| Metric | Sub-Profile 1: General Essay | Sub-Profile 2: Technical Deep-Dive | Sub-Profile 3: Scientific IMRaD |
| :--- | :--- | :--- | :--- |
| **Target Word Count** | `900–2,500` words | `1,500–4,000` words | `3,000–7,500` words (journal-bound) |
| **Lead / Intro Ceiling** | `<= 150` words before thesis | `<= 250` words before problem + stakes | `350–700` words (`3–4` C-C-C paragraphs) |
| **Mean Sentence Length** | `14–20` words (varied `5–32`) | `14–22` words (varied `6–30`) | `16–24` words (strict subject–verb proximity) |
| **Subject–Verb Gap** | `<= 5` words | `<= 6` words | `<= 7` words (Gopen & Swan) |
| **Paragraph Ceiling** | `<= 120` words (`3–5` sentences) | `<= 140` words (`3–5` sentences) | `<= 180` words (`1` core idea per paragraph) |
| **Passive Voice Share** | `<= 10%` | `<= 15%` | `<= 25%` (active preferred outside Methods) |
| **Evidence / Concrete Anchors** | `>= 1` concrete detail per `250` words | `>= 1` trace/metric/diagram per section | `100%` of claims tied to data or citation |

---

## Pre-AI Craft Laws (`en` & `uk`)

1. **Clutter-Cutting Law (Zinsser, 1976):** Strip every word that performs no work—padded prepositions, redundant qualifiers, and throat-clearing.
   * *UK:* Zakon bezzhalnoho skorochennya: vykreslyuyte kozhne slovo, yake ne nese faktu chy diyi.
2. **Orwell's Six Rules Against Stale Prose (Orwell, 1946):** Never use a dying metaphor, never use a long word where a short one will do, cut any word you can cut, prefer active over passive, avoid jargon when an everyday word exists, and break any rule before writing something barbarous.
   * *UK:* Zakon zhyvoyi movy Orvella: zhodnykh stertykh metafor, kantselyarytu chy zayvykh inshomovnykh zapozychen.
3. **Subject–Verb Proximity & Stress Position (Gopen & Swan, 1990):** Keep the grammatical subject and verb together; place old/contextual information in the Topic Position (start) and new/emphatic information in the Stress Position (end).
   * *UK:* Zakon strukturnoho naholosu: pidmet i prysudok poruch, vidome — na pochatku rechennya, holovnyy vysnovok — u finalniy pozytsiyi naholosu.
4. **Cohesion & Coherence Arc (Williams, 1981):** Link sentences tail-to-head (cohesion) while keeping paragraph subjects aligned with a consistent topic string (coherence).
   * *UK:* Zakon zv'yaznosti Vilyamsa: kozhne rechennya lohichno pidkhoplyuye khvist poperednoho y trymaye spilnyy pidmet abzatsu.
5. **Sentence-Length Music (Provost, 1985):** Alternate short, medium, and long sentences deliberately so prose breathes like speech rather than a metronome.
   * *UK:* Zakon rytmu Provosta: cherhuyte korotki rubani frazy z rozlohymy periodamy, shchob tekst zvuchav yak zhyva rozmova.
6. **Context–Content–Conclusion (`C-C-C`) Scheme (Mensh & Kording, 2017; Schimel, 2011):** Every paper, section, and paragraph must establish Context before Content and land on a clear Conclusion.
   * *UK:* Skhema `C-C-C`: spochatku kontekst i prohalyna, dali zmist/dokazy, naprykintsi — chitkyy vysnovok.
7. **Signal Over Ornament (Day & Gastel, 1979):** In scientific and technical writing, clarity and reproducibility outrank rhetorical flourish; never obscure a negative result or limitation.
   * *UK:* Zakon naukovoyi chesnosti: tochnist, vidtvoryuvanist i chesne vyznannya obmezhen vazhlyvishi za stylistychni prykrasy.

---

## Anti-Patterns & Banned AI Slop

* **Zero Throat-Clearing Openers:** Ban *"In today's fast-paced digital landscape..."*, *"Throughout human history..."*, *"U suchasnomu sviti, shcho strimko zminyuyetsya..."*.
* **Zero Inflated Verbs & Nouns:** Ban *"delve into"*, *"harness"*, *"unlock"*, *"testament to"*, *"landscape"*, *"tapestry"*, *"game-changer"*, *"zanurytys u svit"*, *"klyuchovyy katalizator"*, *"nevid'yemna skladova"*.
* **Zero Nominalization Soup:** Never write *"An investigation was conducted into the optimization of..."* when you mean *"We optimized..."*.
* **Zero Monotonous 3-Item Cadence:** Avoid repeating *"X, Y, and Z"* triads in every paragraph.
* **Zero Unanchored Claims:** Never write *"Studies show..."* or *"Experts agree..."* without naming the exact study, dataset, or measurement.
* **Zero Summary-Only Closers:** Never end an article with *"In conclusion, X is important for Y and Z."*

---

## When NOT to Use

Do **not** apply `article` rules when:
* Writing a **multi-chapter book or monograph** requiring cross-chapter narrative arcs and indexable pedagogy -> use [`../book/rules.md`](../book/rules.md).
* Drafting an **internal research proposal, literature-review matrix, or thesis plan** -> use [`../research/rules.md`](../research/rules.md).
* Writing **operational documentation, API references, or incident runbooks** -> use [`../docs_runbook/rules.md`](../docs_runbook/rules.md).
* Sending **short async messages, emails, or RFC/ADR decision memos** -> use [`../email/rules.md`](../email/rules.md) or [`../rfc_adr_memo/rules.md`](../rfc_adr_memo/rules.md).

---

## Pre-Send Quality Checklist

- [ ] Sub-profile explicitly chosen (`General Essay`, `Technical Deep-Dive`, or `Scientific IMRaD`).
- [ ] Opening 150–250 words establish concrete tension, problem, or gap without throat-clearing.
- [ ] Every paragraph contains one clear topic and respects the word-count ceiling.
- [ ] Subject–verb separation checked; high-value claims sit in sentence Stress Positions.
- [ ] All AI-slop idioms, nominalizations, and unverified numbers removed.
- [ ] Closing paragraph delivers insight, decision criteria, or field impact—not a mechanical summary.
