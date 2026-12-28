---
type: Reference
title: "Website & Web Writing Exemplars and Rewrite Lab"
description: "Pre-2022 gold-standard exemplars and bilingual EN/UK before-and-after rewrites across Engineering Blog, Thought-Leadership Essay, and Landing Page Microcopy."
tags: [eloquence, targets, website, examples, rewrite, microcopy, engineering-blog]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-29T20:27:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-29T20:20:00Z" }
stale_after: "2027-05-29"
ccm_layer: domain
tqr_version: "2026.11.29"
---

# Website & Web Writing Exemplars and Rewrite Lab

## Pre-2022 Gold-Standard Exemplars (All 3 Sub-Profiles)

### 1. Engineering Blog Post — Julia Evans (*jvns.ca*) & Dan Luu (*danluu.com*)
* **Why it works:** Opens immediately with a real debugging puzzle (*"Why did `strace` slow down my program by 10x?"*), walks through actual measurements and small reproducible experiments, and states exact caveats. No corporate PR voice.
* **Craft takeaway:** Curiosity + empirical measurement beats polished abstraction every time.

### 2. Thought-Leadership Web Essay — Paul Graham (*Do Things that Don't Scale*, 2013) & Martin Fowler (*Strangler Fig Application*, 2004)
* **Why it works:** Both open with a counter-intuitive observation in plain prose, coin a durable mental model, and back it with concrete operational examples rather than abstract theory.
* **Craft takeaway:** Short sentences, plain words, and a named pattern create lasting shareable essays.

### 3. Landing Page & Portfolio Microcopy — Stripe Pre-2022 Developer Docs & Steve Krug Usability Patterns
* **Why it works:** Hero states the exact capability in < 10 words, pairs it with a real code snippet or interactive artifact above the fold, and uses specific button labels (*"Create test key"* rather than *"Get Started"*).
* **Craft takeaway:** Clarity converts better than cleverness; show the product working immediately.

---

## Before / After Rewrite Lab

### Sub-Profile 1: Engineering Blog Post (EN)

**Before (AI Slop):**
> "In today's modern microservices ecosystem, ensuring optimal database performance is paramount for delivering seamless user experiences. Connection pooling is a powerful technique that can unlock significant scalability improvements. Let's dive into how our team leveraged PgBouncer to revolutionize our backend architecture."

**After (Spolsky / Evans / Stripe Craft):**
> "Last Tuesday, a routine marketing email spiked our API traffic 4x and exhausted all 500 PostgreSQL connections in 18 seconds.
> The database CPU was sitting at 12%. The bottleneck wasn't query speed—it was TLS handshake overhead on thousands of short-lived serverless connections.
> Here is how putting PgBouncer in transaction-pooling mode dropped active DB connections from 500 to 28, and the two prepared-statement gotchas that bit us in staging."

---

### Sub-Profile 2: Thought-Leadership Web Essay (EN)

**Before (AI Slop):**
> "Technical debt is an inevitable challenge in software engineering that requires strategic leadership and proactive refactoring. Organizations must cultivate a culture of continuous improvement to balance feature velocity with long-term maintainability."

**After (Fowler / Graham Craft):**
> "Most teams treat technical debt like a messy kitchen: they promise to clean it on Friday, and Friday never comes.
> The mistake is assuming debt lives in old code. In practice, the costliest debt lives in *boundaries*—two services sharing one database table so neither team can deploy alone.
> You do not pay down boundary debt with a 'refactoring sprint.' You pay it down by drawing one clean interface and refusing to let new features cross it."

---

### Sub-Profile 3: Landing Page & Portfolio Microcopy (EN & UK)

**Before (EN — Happy Talk & Generic CTA):**
> **Headline:** *Welcome to DevPulse — Empowering Next-Gen Engineering Excellence*
> **Body:** *We are passionate about helping teams unlock their full potential with innovative observability solutions tailored for the modern cloud.*
> **CTA:** `[ Learn More ]`

**After (EN — Krug / Redish / Podmajersky Craft):**
> **Headline:** *Find slow SQL queries in pull requests before they hit production*
> **Body:** *DevPulse runs `EXPLAIN ANALYZE` against your staging snapshot on every PR and flags missing indexes in under 30 seconds.*
> **CTA:** `[ Connect GitHub Repo (Free for 3 Repos) ]`

**Before (UK — Kantselyaryt na portfolio/lendynhu):**
> **Zaholovok:** *Vitayemo! Ya dosvidchenyy inzhener, shcho stvoryuye innovatsiyni veb-rishennya dlya vashoho biznesu.*
> **Knopka:** `[ Diznatysya bilshe ]`

**After (UK — Chitkyy fokus na rezultati):**
> **Zaholovok:** *Pryshvydshuyu povilni Django ta PostgreSQL servisy bez perepysuvannya arkhitektury*
> **Pidzaholovok:** *Za ostanni 3 roky skorotyv chas vidpovidi API u 4 proyektakh z 1,2 s do < 180 ms. Povnyy audyt indeksiv ta zapytiv za 5 robochykh dniv.*
> **Knopka:** `[ Zamovyty audyt produktyvnosti ]`
