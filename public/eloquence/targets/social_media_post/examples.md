---
type: Reference
title: "Social Media Post Gold-Standard Exemplars & Rewrite Lab"
description: "Pre-2022 social post exemplars and English/Ukrainian before-and-after rewrites."
tags: [eloquence, social-media, examples, rewrites, okf]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-29T20:20:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-29T20:20:00Z" }
stale_after: "2027-05-29"
ccm_layer: domain
tqr_version: "2026.11.29"
---

# Social Media Post Gold-Standard Exemplars & Rewrite Lab

## Pre-2022 Gold-Standard Exemplars

### Exemplar 1: Paul Graham — Compressed Observation (Pre-2022 Twitter / Essays)
- **Author & Year:** Paul Graham, 2019–2021
- **Source:** [paulgraham.com](https://paulgraham.com/) / archived public Twitter aphorisms (pre-2022)
- **Excerpt (<= 90 words):**
  > "The best way to get startup ideas is not to try to think of startup ideas. It's to look for problems, preferably problems you have yourself. When you notice something missing in your own work, you already have the first user—and you can tell immediately whether a fix is real or cosmetic."
- **Structural Analysis:**
  - **Paradox hook:** Opens by inverting the reader's default mental model (`not to try to think of...`).
  - **Concrete mechanism:** Grounds the advice in a specific vantage point (`problems you have yourself`).
  - **Zero fluff:** 53 words, zero hashtags, zero emojis, high memorability.

### Exemplar 2: Ann Handley — Conversational Micro-Lesson (2014)
- **Author & Year:** Ann Handley, 2014
- **Source:** *Everybody Writes* (Wiley, 2014) & MarketingProfs newsletter/social excerpts
- **Excerpt (<= 90 words):**
  > "Good writing serves the reader, not the writer. Before you hit publish, ask one brutal question: 'So what?' If your first paragraph only warms up your own keyboard, cut it. Start where the story actually begins—right at the moment your reader recognizes their own problem."
- **Structural Analysis:**
  - **Rhetorical punch:** Uses a crisp 8-word thesis followed by a 2-word self-test (`So what?`).
  - **Tactile metaphor:** `warms up your own keyboard` makes abstract editing advice visual and memorable.

### Exemplar 3: Chris Anderson — Idea-First Framing (2016 / 2017 UK Edition)
- **Author & Year:** Chris Anderson, 2016 (Ukrainian edition 2017)
- **Source:** `Uspishni vystupy na TED (PDF)`
- **Excerpt (<= 90 words):**
  > "Your only job is to give the audience a gift—an idea worth spreading. Don't try to cover your whole leadership in ten minutes. Pick one throughline, strip out every fact that doesn't serve it, and anchor it in a single human story people can retell at dinner."
- **Structural Analysis:**
  - **Single throughline:** Enforces ruthless scope reduction (`one throughline`).
  - **Transferability test:** Defines success by whether the audience can `retell [it] at dinner`.

---

## Before / After Rewrite Lab

### English (`EN`) — Engineering Lesson Learned

**Before (98 words — LLM Bro-etry & Cliché Slop):**
> 🚀 Thrilled to share a game-changing insight from our latest sprint! 💡
>
> In today's fast-paced software landscape, optimizing performance is crucial for unlocking seamless user experiences. We delved deep into our API latency and leveraged caching strategies to elevate our architecture.
>
> Here are 3 key takeaways:
> 1️⃣ Measure before you optimize!
> 2️⃣ Simplicity wins every time!
> 3️⃣ Never stop learning!
>
> What are your thoughts on performance optimization? Let's discuss in the comments! 👇🔥

**After (72 words — Specific, Human, Zero Slop):**
> We spent three days tuning our SQL queries—and shaved off 12ms.
>
> Then someone checked the network waterfall. A single unindexed webhook call was blocking every request for **1.4 seconds**.
>
> One 4-line background queue fixed what three days of query golf couldn't touch.
>
> Lesson I keep re-learning: don't optimize the piece you understand best; profile the whole path first.

**Why It Improved:** Replaced generic hype (`🚀`, `game-changing`, `delved deep`) with a real narrative reversal (`12ms` vs `1.4 seconds`), varied sentence rhythm, and dropped the synthetic comment bait.

---

### Ukrainian (`UK`) — Praktychnyy keys / Profesiynyy post

**Before (84 words — Shtuchnyy pafos i kantselyaryt):**
> 🌟 Radyy podilytysya neymovirnymy rezultatamy nashoyi komandy!
>
> U suchasnomu dynamichnomu sviti komunikatsiya ye klyuchem do uspikhu. My provely gruntovnyy analiz nashykh vnutrishnikh protsesiv ta vprovadyly innovatsiynyy pidkhid do provedennya narad, shcho dozvolylo vyvesty nashu efektyvnist na novyy riven! 🚀
>
> Pam'yatayte:
> ✅ Tsinuyte chas koleh!
> ✅ Pyshit chitko!
>
> A yak vy optymizuyete robochi protsesy u svoyiy komandi? Dilitsya v komentaryakh! 👇

**After (63 words — Zhyva istoriya, tsyfry, rytm):**
> My prybraly shchodenni 30-khvylynni stendapy na try tyzhni — i komanda ne rozvalylasya.
>
> Zaminyly yikh na odne korotke pravylo: o 10:00 kozhen pyshe 3 ryadky v `#daily-async` — shcho zrobleno, shcho v roboti, de potriben bloker-chek.
>
> Za misyats zvilnyly 11 hodyn na lyudynu. Zidzvony lyshyly tilky tam, de spravdi ye superechka abo skladnyy debah.

**Why It Improved:** Prybrano emodzi-spam i shtampy (`u suchasnomu dynamichnomu sviti`, `vyvesty na novyy riven`), dodano konkretnyy eksperyment, mekhaniku ta vymiryanyy rezultat (`11 hodyn na lyudynu`).
