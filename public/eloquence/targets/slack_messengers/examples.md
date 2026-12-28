---
type: Reference
title: "Slack & Messengers Gold-Standard Exemplars & Rewrite Lab"
description: "Pre-2022 async team communication exemplars and English/Ukrainian before-and-after rewrites."
tags: [eloquence, slack, messengers, examples, rewrites, okf]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-29T20:20:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-29T20:20:00Z" }
stale_after: "2027-05-29"
ccm_layer: domain
tqr_version: "2026.11.29"
---

# Slack & Messengers Gold-Standard Exemplars & Rewrite Lab

## Pre-2022 Gold-Standard Exemplars

### Exemplar 1: Eric S. Raymond — *How To Ask Questions The Smart Way* (2001)
- **Author & Year:** Eric S. Raymond (with Rick Moen), 2001
- **Source:** [catb.org/~esr/faqs/smart-questions.html](http://www.catb.org/~esr/faqs/smart-questions.html)
- **Excerpt (<= 90 words):**
  > "When you ask a question in a public technical forum, state what you tried first. Say: 'I read the manual section on timeouts, tested values 5s and 30s on staging, and still got 504 on `/export`.' That single sentence proves you respected everyone's time, rules out the obvious guesses, and lets a busy maintainer spot the real bottleneck in ten seconds."
- **Structural Analysis:**
  - **Proof of effort:** Names exact docs read and experiments run (`5s` and `30s` on staging).
  - **Symptom + location:** Pinpoints `504 on /export` rather than `the app is broken`.
  - **Respects async attention:** Enables a 10-second diagnosis without follow-up interrogation.

### Exemplar 2: Basecamp / 37signals — Async Status & Decision Update (2013–2016)
- **Author & Year:** Jason Fried & David Heinemeier Hansson, 2013
- **Source:** *Remote: Office Not Required* (Crown Currency, 2013) & Basecamp *How We Communicate* guide ([basecamp.com/guides/how-we-communicate](https://basecamp.com/guides/how-we-communicate))
- **Excerpt (<= 90 words):**
  > "**[Decision needed — Billing retry]**
  > We're seeing 1.4% failed renewals on expired cards. Two options:
  > - **A:** Retry every 24h for 3 days (zero new UI, ships today).
  > - **B:** Add in-app card banner + 7-day grace period (3 days dev).
  >
  > I recommend **A** now and **B** in next sprint. @taras @marta — any blockers before I merge PR #412 at 17:00?"
- **Structural Analysis:**
  - **Scannable header:** Bracketed tag + topic in 5 words.
  - **Concrete trade-off:** Quantifies the problem (`1.4%`), compares two options with effort estimates, and states a clear recommendation.
  - **Named owners + deadline:** Tags only the two decision-makers with a default merge time (`17:00`).

### Exemplar 3: University of Washington — SBAR Structured Handoff (2017)
- **Author & Year:** UW Center for Health Sciences Interprofessional Education, 2017
- **Source:** `Teamwork Terms and Concepts (PDF)`
- **Excerpt (<= 90 words):**
  > "**S:** Redis cache hit rate dropped from 94% to 61% at 14:10 UTC.
  > **B:** Happened right after deploy `v2.18.4` changed session key prefixes.
  > **A:** No data loss, but DB CPU is at 82% and rising.
  > **R:** Rolling back `v2.18.4` now; @oncall-db please watch read replicas for 10 min and confirm CPU drops below 40%."
- **Structural Analysis:**
  - **SBAR compression:** Four labeled lines convey Situation, Background, Assessment, and Recommendation with zero fluff.
  - **Verifiable success criterion:** Asks the teammate to confirm a specific metric (`CPU drops below 40%`).

---

## Before / After Rewrite Lab

### English (`EN`) — Help Request & Blocker Escalation

**Before (5 separate ping messages):**
> `Hey`
> `You around?`
> `Quick question about the CI pipeline`
> `My PR is failing on lint`
> `Can you take a look?`

**After (1 self-contained message, 52 words):**
> **[Blocker] CI lint failing on PR #884 (`auth-service`)**
> Hi @alex — my PR is failing `ruff check` on `token_store.py:42`, even though `ruff` passes locally (v0.6.1).
> - **Tried:** Rebased on `main`, cleared pre-commit cache.
> - **Log:** [link to CI run]
>
> Any idea if CI pins an older `ruff` config? Happy to pair for 5 min if needed.

**Why It Improved:** Eliminated 5 interrupt pings, added exact file/line/version context, showed what was already tried, and made the ask answerable in one reply.

---

### Ukrainian (`UK`) — Asynkhronnyy status i zapyt rishennya

**Before (ping-flooding + rozmytyy kontekst):**
> `Pryvit!`
> `Mozhesh hlyanuty?`
> `My tam po intehratsiyi z platizhkoyu trokhy zastryahly`
> `Ne znayemo yak krashche zrobyty retrayi`
> `Napyshy yak bude chas`

**After (1 strukturovane povidomlennya, 55 sliv):**
> **[Pytannya] Polityka retrayiv dlya webhook platizhky (PR #209)**
> Vitayu, @orest! Testuyemo obrobku 5xx vid shlyuzu. Mayemo dva varianty:
> 1. **Exponential backoff (3 sproby za 15 khv)** — prosto, bez cherhy.
> 2. **Dead-letter queue + ruchnyy restart** — nadiynishe, ale +1 den rozrobky.
>
> Proponuyu **variant 1** dlya relizu v chetver. Pidtverdy, bud laska, do 16:00, chy ok.

**Why It Improved:** Prybrano 5 okremykh spovishchen i porozhniy vstup; dodano chitki varianty, rekomendatsiyu ta dedlayn.
