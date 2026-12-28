---
type: Reference
title: "Article & Paper Exemplars & Rewrite Lab"
description: "Pre-2022 gold-standard exemplars and EN/UK before/after rewrite labs across general essays, technical deep-dives, and scientific IMRaD papers."
tags: [eloquence, article, examples, rewrite-lab, imrad, pre-ai-canon, okf]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-29T20:25:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-29T20:20:00Z" }
stale_after: "2027-05-29"
ccm_layer: domain
tqr_version: "2026.11.29"
---

# Article & Paper Exemplars & Rewrite Lab

Covers all three `article` sub-profiles: **General Essay/Feature**, **Technical Deep-Dive**, and **Scientific IMRaD Paper**.

---

## Gold-Standard Pre-2022 Exemplars

### 1. General Article / Essay — George Orwell, *"Politics and the English Language"* (1946)
> "Modern English, especially written English, is full of bad habits which spread by imitation and which can be avoided if one is willing to take the necessary trouble. If one gets rid of these habits one can think more clearly, and to think clearly is a necessary first step toward political regeneration: so that the fight against bad English is not frivolous and is not the exclusive concern of professional writers."

* **Why it works:** Opens immediately with a sharp diagnosis, links prose hygiene to clear thinking, uses plain Anglo-Saxon verbs (*spread*, *avoided*, *think*), and builds momentum into a causal colon payoff.

### 2. Technical Deep-Dive Article — Martin Kleppmann / Systems Engineering Prose Pattern (Williams & Provost Craft, pre-2022)
> "A single-leader database looks simple until the leader pauses for 30 seconds on a stop-the-world garbage collection. During that pause, clients time out, the failover coordinator promotes a replica, and two nodes now believe they hold the write lease. Without a fencing token, the old leader wakes up and overwrites committed state."

* **Why it works:** Concrete failure mechanism in sentence 1 (`30 seconds`, `stop-the-world GC`), causal chain in sentence 2, and exact architectural remedy (`fencing token`) in the Stress Position of sentence 3.

### 3. Scientific IMRaD Paper — Gopen & Swan (1990) & Mensh & Kording (2017) Pattern
> "Although short-term memory capacity was long modeled as a fixed slot count, recent psychophysical experiments show that recall precision degrades continuously as set size increases. Whether this degradation reflects shared resource allocation or discrete item-limit noise remains unresolved. Here, we test both hypotheses across 480 trials and show that a continuous-resource model predicts error distributions with 34% lower AIC."

* **Why it works:** Strict `C-C-C` introduction in three sentences: Context (Sentence 1) -> Gap (Sentence 2) -> Contribution + quantitative Stress Position (Sentence 3).

---

## Before / After Rewrite Lab (EN & UK)

### Lab 1 — General Essay / Feature (EN)

**Before (AI-slop & clutter):**
> In today's rapidly evolving urban landscape, the importance of walkable neighborhoods cannot be overstated. Walking is not just a form of transportation; it is a transformative catalyst that unlocks community well-being, fosters meaningful human connections, and serves as a testament to sustainable city planning.

**After (Zinsser & Orwell craft):**
> Every morning at 7:40, forty neighbors cross the same baker's doorway on foot before a single car enters the street. You learn who walks with a limp, who carries a violin case, and which shopkeeper sweeps the frost off the step. A street without sidewalks trades those small recognitions for forty sealed steel boxes waiting at a red light.

* **What changed:** Cut 45 words of abstract praise (`transformative catalyst`, `unlocks`, `testament`); replaced with time-stamped human observation and concrete contrast.

### Lab 2 — Deep-Dive Technical Article (EN)

**Before (nominalizations & vague claims):**
> An investigation was conducted into the degradation of query performance in our PostgreSQL cluster. It was observed that the utilization of unindexed JSONB lookups was a key factor in causing significant latency increases under high concurrency scenarios.

**After (Williams & Provost craft):**
> Median query latency jumped from 12 ms to 480 ms at 200 concurrent connections. `EXPLAIN ANALYZE` traced 91% of that time to sequential scans on an unindexed `payload->>'tenant_id'` predicate. Adding a `GIN` expression index cut p99 latency back to 14 ms.

* **What changed:** Eliminated passive nominalizations (*investigation was conducted*, *utilization of*); put actors (`EXPLAIN ANALYZE`, `GIN index`) in subject position and exact numbers (`12 ms -> 480 ms -> 14 ms`) in Stress Positions.

### Lab 3 — Scientific IMRaD Abstract / Intro (UK)

**Before (kantselyaryt i rozmytyy vysnovok):**
> U suchasniy nautsi pytannya pidvyshchennya tochnosti rozpiznavannya ukrayinskykh entsyklopedychnykh tekstiv nabuvaye dedali bilshoyi aktualnosti. Namy bulo zdiysneno analiz nyzky modeley mashynnoho navchannya ta vyyavleno pevni zakonomirnosti, shcho svidchat pro dotsilnist podalshykh doslidzhen u tsomu napryami.

**After (Gopen & Swan + Mensh & Kording `C-C-C`):**
> Standartni multymovni transformery pomylyayutsya u 18,4% imenovanykh sutnostey na istorychnykh stattyakh editorial_corpus cherez zastarilu orfohrafiyu ta dialektyzmy. Dosi brakuvalo rozmichenoho korpusu, yakyy vymiryuye vplyv pre-normalizatsiyi na tochnist rozpiznavannya. My zibraly 12 000 anotovanykh abzatsiv i pokazaly, shcho morfolohichna normalizatsiya znyzhuye chastku pomylok do 6,1% (F1 +12,3 punktu).

* **What changed:** Zaminyly shtamp pro «aktualnist» na konkretnu problemu (`18,4%` pomylok), nazvaly prohalynu v literaturi y vynesly vymiryanyy vnesok (`6,1%`, `F1 +12,3`) u finalnu naholoshenu pozytsiyu.

### Lab 4 — Technical Essay (UK)

**Before (dovhyy lantsyuh imennykiv):**
> Provedennya rehulyarnoho monitorynhu stanu keshuvannya ye nevid'yemnoyu skladovoyu zabezpechennya stabilnosti funktsionuvannya vysokonavantazhenykh vebservisiv.

**After (zhyva tekhnichna mova):**
> Yakshcho ne stezhyty za hit-rate keshu, baza danykh pershoyu pryyme udar pid chas pikovoho trafiku y zupynyt uves servis.

* **What changed:** Odne diyeve «yakshcho–to» rechennya zamist p'yaty viddiyeslivnykh imennykiv.
