---
type: Rule
title: "Website & Web Writing Target Rules"
description: "Pre-AI craft laws, scannability metrics, and anti-slop guardrails across 3 web sub-profiles: Engineering Blog Post, Thought-Leadership Web Essay, and Landing Page & Portfolio Microcopy."
tags: [eloquence, targets, website, web-writing, microcopy, engineering-blog, rules]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-29T20:27:00Z" }
verified: []
stale_after: "2027-05-29"
ccm_layer: rules
tqr_version: "2026.11.29"
---

# Website & Web Writing Target Rules

## Friction-First Purpose

Web readers do not read linearly from top to bottom—they **scan in an F-pattern** (Jakob Nielsen, NN/g) while hunting for relevance, proof, and next actions. Every extra second of throat-clearing, vague marketing fluff, or buried lead causes an immediate tab close. Web writing exists to **earn the next scroll or click** through front-loaded answers, concrete evidence, and zero-friction microcopy.

## Diátaxis Quadrant & House Profile

* **Diátaxis Quadrant:** Hybrid by sub-profile—Explanation/How-to (Engineering Blog), Explanation/Argument (Thought-Leadership Essay), Action/Decision Surface (Landing Page & Portfolio Microcopy).
* **House Profile:** `oreilly` (empirical, code/artifact-backed clarity) for Engineering Blogs & Thought-Leadership; `kr` (human, crisp, anti-jargon) for Landing Page & Portfolio Microcopy.

## Sub-Profile Coverage (Mandatory 3-Way Routing)

### 1. Engineering Blog Post
* **Canon:** Joel Spolsky (*Joel on Software*), Julia Evans (*jvns.ca*), Dan Luu (*danluu.com*), Stripe Engineering Blog.
* **Anatomy:**
  1. **Concrete Problem / Incident Hook:** Start with the exact bug, latency cliff, or surprising measurement—never *"In modern distributed systems..."*.
  2. **Hypothesis & Constraints:** What you tried, what the environment forced, and what broke first.
  3. **Mechanism & Artifacts:** Annotated code snippets, flamegraphs, benchmarks, or terminal output showing *how* it works.
  4. **Trade-Offs & Limitations:** Where the solution does *not* apply; honest failure modes.
  5. **Takeaway Summary:** 2–3 crisp bullets of transferable engineering lessons.

### 2. Thought-Leadership Web Essay / Article
* **Canon:** Paul Graham (*paulgraham.com*), Martin Fowler (*martinfowler.com*).
* **Anatomy:**
  1. **Counter-Intuitive Thesis or Observation:** Open with a sharp claim or puzzle in paragraph 1 (Paul Graham's conversational clarity; Martin Fowler's precise pattern naming).
  2. **Named Pattern / Mental Model:** Give the reader a reusable handle (*"Blub Paradox"*, *"Strangler Fig Application"*).
  3. **Empirical / Historical Proof:** Ground abstract claims in real teams, real codebases, or concrete historical cases.
  4. **Nuance & Boundary Conditions:** Acknowledge counter-examples so the essay reads like earned judgment, not dogma.
  5. **Resonant Closing:** End on a crisp synthesis without repeating the intro verbatim.

### 3. Landing Page & Portfolio Microcopy
* **Canon:** Steve Krug (*Don't Make Me Think*), Jakob Nielsen (NN/g), Janice Redish (*Letting Go of the Words*), Torrey Podmajersky (*Strategic Writing for UX*).
* **Anatomy:**
  1. **Hero Value Proposition:** `[What it is] + [For whom] + [Concrete outcome]` in <= 12 words, plus a single primary CTA verb (*"Start free audit"*, not *"Submit"* or *"Learn More"*).
  2. **Scannable Proof Strip:** Specific metrics, named client/project artifacts, or verifiable outcomes.
  3. **Feature / Case-Study Blocks:** Front-loaded subheadings (bold lead-ins) + 2–3 line paragraphs + concrete screenshot/artifact.
  4. **Friction-Removing Microcopy:** Inline validation, clear pricing/scope boundaries, and zero dark patterns.

### 4. Interactive Web App & Operational OS Workspace
* **Stream Viewport & Progressive Disclosure:** Allocate `>= 65%` of viewport height to the primary interactive stream via an `Esc`-reversible Full-Page Focus mode and collapsible sidebars. Provide a persisted Compact Mode folding secondary metadata (`<= 3` inline badges per row), formatting toolbars (`Aa`), and long payloads behind click-to-expand toggles, with zero duplicate status chrome.
* **Dual-Theme WCAG 2.1/2.2 AA Contrast:** Verify `>= 4.5:1` computed luminance contrast for normal text and `>= 3.0:1` for large/bold text and state pills across both `[data-theme="dark"]` and `[data-theme="light"]` surfaces using semantic CSS tokens and `color-mix()`.

## Quantitative Metrics Table

| Metric | Engineering Blog | Thought-Leadership Essay | Landing Page / Microcopy |
| :--- | :--- | :--- | :--- |
| **Target Length** | 1,000–2,500 words | 1,200–3,000 words | 150–600 words |
| **Paragraph Cap** | 3–4 lines (~40–65 words) | 3–5 lines (~50–80 words) | 1–2 lines (~15–35 words) |
| **H2/H3 Scan Cadence** | Every 200–350 words | Every 300–450 words | Every 60–120 words |
| **Hero / Headline Cap** | <= 12 words (specific mechanism) | <= 10 words (sharp thesis) | <= 8–12 words (clear outcome) |
| **Link Text Rule** | Descriptive noun phrase | Descriptive noun phrase | Action-oriented verb + object |
| **Flesch-Kincaid Grade** | 8–11 | 9–12 | 6–8 |

## Pre-AI Craft Laws (`en` & `uk`)

1. **Inverted Pyramid & Front-Loaded Value (Perevernuta piramida: holovne v pershykh ryadkakh):**
   * *EN:* Put the answer, result, or value proposition in the first 2 lines. Web readers decide within 10–20 seconds whether to stay (Nielsen).
   * *UK:* Vynoste holovnu vidpovid, rezultat abo tsinnist u pershi dva ryadky. Chytach u vebi vyrishuye za 10–20 sekund, chy zalyshatysya na storintsi.
2. **One Idea per Paragraph, 3–4 Lines Max (Odna dumka — odyn korotkyy abzats do 4 ryadkiv):**
   * *EN:* Dense 12-line walls of text trigger immediate bounce on desktop and mobile. Break prose at natural transitions.
   * *UK:* Sutsilni abzatsy na 12 ryadkiv myttyevo vidlyakuyut chytacha z ekrana. Rozbyvayte tekst na korotki bloky po 2–4 ryadky.
3. **Meaningful Link Text, Never "Click Here" (Zmistovnyy tekst posylan zamist «Tut»):**
   * *EN:* A link is a promise. Write *"read the `[PostgreSQL vacuum tuning guide](https://example.org/pg-vacuum)`"*, never *"click `[here](https://example.org)`"* or *"learn more"*.
   * *UK:* Posylannya — tse obitsyanka. Pyshit *«prochytayte `[hayd iz nalashtuvannya PostgreSQL](https://example.org/pg-vacuum)`»*, a ne *«natysnit `[tut](https://example.org)`»* chy *«diznatysya bilshe»*.
4. **Show the Artifact, Not the Adjective (Pokazuyte artefakt zamist prykmetnykiv):**
   * *EN:* In engineering blogs and portfolios, replace *"blazingly fast, robust solution"* with the actual benchmark, diff, or user outcome (*"cut cold-start from 1.8 s to 190 ms"*).
   * *UK:* U tekhnichnykh blohakh i portfolio zaminyuyte *«nadshvydke ta nadiyne rishennya»* na realnyy benchmark, kod chy rezultat (*«skorotyly kholodnyy start z 1,8 s do 190 ms»*).
5. **Kill Happy Talk & Welcome Bloat (Vyrizayte «radisnu vodu» ta pryvitannya):**
   * *EN:* Delete *"Welcome to our website! We are passionate about..."* (Steve Krug's *"omit needless words"*). Start directly with what the visitor can do here.
   * *UK:* Vydalyayte *«Laskavo prosymo na nash sayt! My komanda prystrasnykh profesionaliv...»*. Pochynayte odrazu z toho, shcho vidviduvach otrymaye.
6. **Plain Active Verbs in Microcopy (Pryami aktyvni diyeslova v interfeysnykh tekstakh):**
   * *EN:* Buttons and CTAs name the exact consequence (*"Download PDF (1.6 MB)"*, *"Run dry-run check"*), never vague labels (*"Submit"*, *"Proceed"*).
   * *UK:* Knopky ta CTA nazyvayut tochnu diyu (*«Zavantazhyty PDF (1,6 MB)»*, *«Zapustyty perevirku»*), a ne rozmyti *«Vidpravyty»* chy *«Dali»*.
7. **Earn Every Technical Term (Poyasnyuyte termin pry pershiy zhadtsi abo dayte kontekst):**
   * *EN:* Write like Julia Evans or Martin Fowler—respect the reader's intelligence while making zero assumptions about niche jargon.
   * *UK:* Pyshit iz povahoyu do intelektu chytacha, ale bez snobizmu: poyasnyuyte vuzkyy termin v odnomu korotkomu rechenni pry pershiy zhadtsi.

## Anti-Patterns & Banned AI Slop

* **Banned Hero / Blog Openers:** *"In today's fast-paced digital era..."*, *"Unlock the power of..."*, *"Elevate your workflow..."*, *"Welcome to our cutting-edge platform..."*, *"U suchasnomu tsyfrovomu sviti..."*, *"Rozkryyte potentsial..."*.
* **Generic CTA Labels:** *"Learn More"*, *"Click Here"*, *"Submit"*, *"Get Started Today"* without context, *"Diznatysya bilshe"*, *"Natysnit tut"*.
* **Fake Thought-Leadership Padding:** Repeating the same obvious truism three ways (*"Speed matters. In fact, performance is critical. When systems are fast, users are happier."*).
* **SEO Keyword Stuffing:** Unnatural repetition of exact-match phrases that breaks human cadence.

## When NOT to Use

* **Live Spoken Talks:** Web scannability rules (subheadings, links, tables) do not translate to spoken rhythm; use [speech/rules.md](../speech/rules.md).
* **16:9 Presentation Slides:** Do not paste web paragraphs onto slide canvases; use [presentation/rules.md](../presentation/rules.md).
* **Internal API Reference / CLI Manpages:** Pure lookup reference docs follow strict `technical-documentation` templates rather than narrative blog or landing-page arcs.

## Pre-Send Quality Checklist

* [ ] Sub-profile explicitly identified (Engineering Blog / Thought-Leadership Essay / Landing Page & Microcopy).
* [ ] First 2 lines state the concrete problem, thesis, or value proposition—zero welcome bloat.
* [ ] Paragraphs are <= 4 lines; H2/H3 headings allow full-page scanning.
* [ ] Every link uses descriptive noun/verb text (zero *"click here"* / *"read more"*).
* [ ] Zero banned AI buzzwords; all claims backed by numbers, code, or named artifacts.
* [ ] Interactive OS/web workspaces provide Full-Page Focus + Compact Mode without duplicate status chrome.
* [ ] Computed WCAG 2.1/2.2 AA luminance contrast passes (`>= 4.5:1` normal / `>= 3.0:1` large) in both light and dark themes.
