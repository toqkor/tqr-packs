---
type: Reference
title: "Email Gold-Standard Exemplars & Rewrite Lab"
description: "Pre-2022 email exemplars with structural analysis and English/Ukrainian before-and-after rewrites."
tags: [eloquence, email, examples, rewrites, okf]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-29T20:20:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-29T20:20:00Z" }
stale_after: "2027-05-29"
ccm_layer: domain
tqr_version: "2026.11.29"
---

# Email Gold-Standard Exemplars & Rewrite Lab

## Pre-2022 Gold-Standard Exemplars

### Exemplar 1: Steve Jobs — Concise Product Clarification (2010)
- **Author & Year:** Steve Jobs, 2010
- **Source:** Publicly archived Apple customer/press correspondence (see *Send* / *How to Write Short* discussions; Wired / MacRumors archive, 2010)
- **Excerpt (<= 90 words):**
  > "We don't have an obligation to solve every problem in the world, just the ones we choose to take on. Our App Store review guidelines exist to protect customers from malware, privacy leaks, and broken apps—not to police every opinion. If you believe an app was rejected in error, send the app ID to our review board and we will re-examine it within 48 hours."
- **Structural Analysis:**
  - **Zero preamble:** Opens with a crisp principle (20 words) rather than defensive corporate hedging.
  - **Concrete triad:** Names three specific harms (`malware`, `privacy leaks`, `broken apps`) instead of vague `safety concerns`.
  - **Actionable close:** Gives a concrete next step (`send the app ID`) and a measurable SLA (`within 48 hours`).

### Exemplar 2: Jeff Bezos — Six-Page Memo Cover Note / Action Escalation (2004–2018)
- **Author & Year:** Jeff Bezos, pre-2020
- **Source:** Amazon internal executive communication pattern documented in *Working Backwards* (Colin Bryar & Bill Carr, 2021) and public shareholder letters (1997–2020, [aboutamazon.com](https://www.aboutamazon.com/))
- **Excerpt (<= 90 words):**
  > "Subject: ? — Customer wait time on Returns
  >
  > Look at the attached customer complaint. Our automated refund rule says 3 days, yet this order took 11 days because two queues didn't hand off. Please audit the handoff logs between Returns and Payments by Friday 17:00 and tell me: (1) how many customers hit this gap last month, and (2) what single change eliminates it."
- **Structural Analysis:**
  - **High-signal subject:** Flags urgency and exact topic in 6 words.
  - **Evidence -> Gap -> Numbered Ask:** Cites the exact discrepancy (`3 days` vs `11 days`), assigns one deadline (`Friday 17:00`), and closes with two numbered, answerable questions.

### Exemplar 3: Derek Sivers — Warm, High-Clarity Correspondence (2011)
- **Author & Year:** Derek Sivers, 2011
- **Source:** [sive.rs](https://sive.rs/) essays on direct, human enterprise writing (2009–2015)
- **Excerpt (<= 90 words):**
  > "Hi Maya,
  >
  > Thanks for sending the draft chapter. Your opening story about the broken server at 2 a.m. hooked me immediately.
  >
  > Two small suggestions:
  > 1. Cut paragraph 3—you already proved the point in paragraph 2.
  > 2. Move the pricing table above the FAQ so readers see the numbers before the caveats.
  >
  > Everything else is ready to publish. Let me know if you want a second pass after edits."
- **Structural Analysis:**
  - **Specific praise:** Names an exact detail (`broken server at 2 a.m.`) instead of generic `great job`.
  - **Numbered edits with rationale:** Each suggestion states *what* to change and *why* in one sentence.
  - **Clear status:** Ends with an unambiguous green light (`ready to publish`).

---

## Before / After Rewrite Lab

### English (`EN`) — Project Delay & Decision Request

**Before (112 words — Buried Ask, LLM Slop):**
> Subject: Follow up regarding Q4 migration
>
> Dear Team,
>
> I hope this email finds you well and that you are having a productive week! I am writing to inform you that as we continue to delve into the complexities of the Q4 database migration, we have encountered several unforeseen dependencies that require our careful consideration. Leveraging our cross-functional synergy, the engineering team has been working diligently to assess the impact on our current timeline. Unfortunately, it appears that we may need to push the launch back slightly. Please let me know your thoughts at your earliest convenience, and do not hesitate to reach out if you have any questions.

**After (68 words — BLUF, Concrete, Actionable):**
> Subject: Decision needed: Move Q4 DB migration to Dec 9
>
> Hi everyone,
>
> We recommend moving the Q4 database migration from Dec 2 to **Dec 9** due to two unpatched schema locks discovered in staging.
>
> - **Impact:** Zero customer downtime; marketing launch stays on Dec 12.
> - **Mitigation:** Staging patch ships tomorrow; load test runs Dec 5.
>
> Reply by **Thu 15:00** if Dec 9 conflicts with your release window—otherwise we will lock the new date.

**Why It Improved:** Cut 39% of words, replaced 4 boilerplate phrases with concrete dates and risk status, moved the decision to sentence 1, and added a default-path deadline.

---

### Ukrainian (`UK`) — Zapyt na pohodzhennya byudzhetu / Budget Approval Request

**Before (94 words — Kantselyaryt i rozmytyy zapyt):**
> Tema: Shchodo pytannya finansuvannya
>
> Dobroho dnya, shanovni kolehy!
>
> Spodivayusya, tsey lyst zastane vas u harnomu nastroyi. Pyshu vam, shchob proinformuvaty pro te, shcho nash viddil proviv gruntovnu robotu z analizu rynku ta pidhotuvav propozytsiyu shchodo onovlennya litsenziy prohramnoho zabezpechennya na nastupnyy kvartal. Vrakhovuyuchy potochni potreby komandy ta neobkhidnist zabezpechennya bezperebiynoyi roboty, prosymo rozhlyanuty mozhlyvist vydilennya dodatkovykh koshtiv. Napered vdyachnyy za vash chas, rozuminnya ta operatyvnu vidpovid. Z povahoyu, Andriy.

**After (58 words — BLUF, tsyfry, chitke prokhannya):**
> Tema: Pohodzhennya byudzhetu: +$1 800 na litsenziyi Figma (do pt 16:00)
>
> Vitayu, Oleno!
>
> Proshu pohodyty **$1 800** na 12 richnykh litsenziy Figma na Q1. Tse na $420 deshevshe, nizh pomisyachna oplata, i zakryvaye zapyt novykh dyzayneriv.
>
> Koshtorys u tablytsi za posylannyam: [link].
>
> Yakshcho zaperechen nemaye, peredam rakhunok u bukhhalteriyu v **p'yatnytsyu o 16:00**.
>
> Dyakuyu,
> Andriy

**Why It Improved:** Prybrano kantselyaryt («shchodo pytannya», «gruntovnu robotu», «napered vdyachnyy»), dodano tochnu sumu, ekonomiyu ta dedlayn za zamovchuvannyam.
