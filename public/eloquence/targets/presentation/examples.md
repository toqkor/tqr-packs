---
type: Reference
title: "Presentation & Slide Deck Exemplars and Rewrite Lab"
description: "Pre-2022 gold-standard presentation exemplars and bilingual EN/UK before-and-after slide rewrites."
tags: [eloquence, targets, presentation, examples, rewrite]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-29T20:26:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-29T20:20:00Z" }
stale_after: "2027-05-29"
ccm_layer: domain
tqr_version: "2026.11.29"
---

# Presentation & Slide Deck Exemplars and Rewrite Lab

## Pre-2022 Gold-Standard Exemplars

### 1. Michael Alley — *Assertion-Evidence Engineering Deck* (Penn State, 2003–2013)
* **Why it works:** Replaces PowerPoint's default "Phrase Headline + 5 Bullets" with a **sentence assertion** at the top and **visual evidence** (diagram, photo, or annotated graph) below. Eye-tracking and comprehension tests showed significantly higher recall and fewer misconceptions.
* **Craft takeaway:** The slide headline is the claim; the canvas is the proof; the speaker's voice is the explanation.

### 2. Cole Nussbaumer Knaflic — *Storytelling with Data* Before/After Makeover (2015)
* **Why it works:** Takes a cluttered 12-color corporate bar chart and strips non-data ink (gridlines, borders, redundant decimals), converts it to a clean horizontal bar or slopegraph, colors only the target metric in blue, and puts the exact insight in the chart title.
* **Craft takeaway:** Never make the audience hunt for the pattern; use preattentive color and direct data labels.

### 3. Nancy Duarte — *Resonate* Contrast Arc (2010)
* **Why it works:** Alternates between *"what is"* (current bottleneck or failure) and *"what could be"* (the proposed architecture), building visual momentum toward a single decision slide rather than dumping a flat status report.
* **Craft takeaway:** Structure a deck around tension and resolution, not a table of contents.

---

## Before / After Rewrite Lab

### Example 1 (English — Architecture Review Slide)

**Before (PowerPoint Default / AI Slideument):**
* **Headline:** `Database Migration Overview`
* **Body:**
  * `Our current monolithic PostgreSQL instance is experiencing significant performance bottlenecks during peak traffic hours.`
  * `We are proposing to implement a read-replica architecture combined with Redis caching to optimize query latency.`
  * `This approach will enhance scalability, improve reliability, and unlock seamless user experiences.`
  * `Key metrics will be monitored closely post-deployment to ensure optimal system health.`

**Why it fails:** Topic-only headline (*"Overview"*); 55 words of prose in 4 bullets; zero quantitative evidence; vague buzzwords (*"unlock seamless user experiences"*).

**After (Assertion-Evidence Slide):**
* **Headline:** `Adding 1 read replica + Redis cache cuts checkout p99 from 480 ms to 90 ms`
* **Visual Canvas (2-part split):**
  * *Left:* Simple 3-box traffic diagram (`API -> Redis (hit 82%) -> Primary / Read Replica`), highlighting the offloaded read path in accent blue.
  * *Right:* Bar comparison (`Current Primary: 480 ms p99` in gray vs. `Projected w/ Replica + Redis: 90 ms p99` in accent blue).
* **Speaker Notes:** *"During Friday peak, 82% of our checkout queries are identical catalog reads hitting the primary DB. Moving those to Redis and routing analytics to a read replica drops p99 from 480 ms to 90 ms without sharding."*

**What changed:** Headline states the exact falsifiable claim (14 words); canvas has ~18 words + visual proof; prose moved to speaker notes.

---

### Example 2 (Ukrainian — Quarterly Product / Engineering Slide)

**Before (Typova perevantazhena prezentatsiya):**
* **Zaholovok:** `Klyuchovi rezultaty vprovadzhennya CI/CD`
* **Tilo slayda:**
  * `U tretomu kvartali komanda zoseredylasya na optymizatsiyi protsesiv bezperervnoyi intehratsiyi ta dostavky.`
  * `Bulo uspishno vprovadzheno paralelne vykonannya testiv ta keshuvannya zalezhnostey Docker.`
  * `Tse dozvolylo suttyevo pidvyshchyty efektyvnist rozrobky ta skorotyty chas ochikuvannya.`
  * `Takozh zmenshylasya kilkist pomylok na etapi ruchnoho testuvannya.`

**Why it fails:** Ponad 50 sliv sutsilnoho tekstu; zhodnoyi tsyfry; zaholovok nazyvaye temu, a ne vysnovok.

**After (Assertion-Evidence format):**
* **Zaholovok:** `Paralelni testy i kesh Docker skorotyly chas bildu z 24 do 6 khvylyn`
* **Vizual:** Prostyy horyzontalnyy hrafik «Bulo / Stalo» (siryy stovpets: `Q2 — 24 khv` -> aktsentnyy syniy: `Q3 — 6 khv (-75%)`) + pidpys pid vissyu: `Shchodennykh deployiv: 3 -> 11`.
* **Notatky spikera:** *«U druhomu kvartali rozrobnyky chekaly na bild po 24 khvylyny. Rozbyvshy testy na 4 paralelni potoky y uvimknuvshy kesh shariv Docker, my skorotyly tsykl do 6 khvylyn i pidnyaly chastotu deployiv z 3 do 11 na den.»*

**What changed:** Zaholovok formulyuye konkretnyy rezultat (11 sliv), slayd zchytuyetsya za 2 sekundy, tsyfry hovoryat sami za sebe.
