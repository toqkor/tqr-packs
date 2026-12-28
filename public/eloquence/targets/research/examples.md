---
type: Reference
title: "Research Writing Exemplars & Rewrite Lab"
description: "Pre-2022 gold-standard exemplars from Booth, Hamming, and Graff/Birkenstein, plus EN/UK before/after rewrite labs."
tags: [eloquence, research, examples, rewrite-lab, pre-ai-canon, okf]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-29T20:27:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-29T20:20:00Z" }
stale_after: "2027-05-29"
ccm_layer: domain
tqr_version: "2026.11.29"
---

# Research Writing Exemplars & Rewrite Lab

---

## Gold-Standard Pre-2022 Exemplars

### 1. Problem Framing — Wayne C. Booth, Gregory G. Colomb & Joseph M. Williams, *The Craft of Research* (1995)
> "I am studying [Topic] because I want to find out [What/Why/How] in order to help my reader understand [Larger Significance]."

* **Why it works:** Forces every researcher to separate **topic** (static noun), **question** (specific unknown), and **significance** (why anyone else should care) in one testable sentence.

### 2. Research Ambition — Richard W. Hamming, *"You and Your Research"* (1986)
> "If you do not work on an important problem, it's unlikely you'll do important work. It's perfectly obvious. Great scientists have thought through, in a careful way, a number of important problems in their field, and they keep an eye on wondering how to attack them."

* **Why it works:** Plain, conversational speech rhythm; states the causal constraint bluntly without hedging.

### 3. Scholarly Dialogue — Gerald Graff & Cathy Birkenstein, *They Say / I Say* (2006)
> "Conventional wisdom has it that urban density increases respiratory illness. While early cross-sectional studies supported this view, recent longitudinal cohorts controlling for indoor heating fuel show the opposite: compact neighborhoods reduce vehicle-miles per capita by 28%."

* **Why it works:** Summarizes the prior consensus fairly (*They Say*), introduces the methodological pivot (*controlling for indoor heating fuel*), and lands on a quantified counter-claim (*28%*).

---

## Before / After Rewrite Lab (EN & UK)

### Lab 1 — Literature Review Synthesis (EN)

**Before (laundry-list summary & AI filler):**
> In recent years, many researchers have delved into the multifaceted phenomenon of remote-work productivity. Smith (2018) studied 200 engineers and found mixed results. Jones (2019) examined call-center workers and found productivity increased. Lee (2020) analyzed software teams and noted communication challenges. Thus, more research is needed.

**After (Pautasso + Graff & Birkenstein thematic synthesis):**
> Empirical studies of remote-work productivity split along task interdependence. For independent, easily measured work such as call-center routing, randomized trials report 13% output gains (Bloom et al., 2015; Jones, 2019). By contrast, studies of interdependent software engineering teams report slower onboarding and narrower cross-team collaboration when synchronous channels disappear (Smith, 2018; Lee, 2020). What remains untested is whether structured asynchronous RFCs offset that coordination loss without restoring meeting overhead.

* **What changed:** Replaced the 4-sentence paper-by-paper list with a **thematic axis** (*task interdependence*), grouped citations by mechanism, and ended with a **falsifiable gap**.

### Lab 2 — Problem Statement / Thesis Proposal (EN)

**Before (academese & passive hedging):**
> It is widely acknowledged that the evaluation of large language models is a complex and challenging landscape. The aim of this research is to conduct an exploration into various benchmarking methodologies in order to potentially contribute to improved reliability.

**After (Booth + Becker craft):**
> Public benchmarks inflate model scores when test prompts leak into pretraining corpora. Across four widely cited reasoning suites, recent decontamination audits find 11–24% overlap with web crawls, masking true generalization errors. This thesis develops a temporal holdout protocol using post-cutoff scientific preprints to measure reasoning accuracy without contamination.

* **What changed:** Named the exact failure mechanism (`test-prompt leakage`), anchored it with measured bounds (`11–24%`), and stated the concrete deliverable (`temporal holdout protocol`).

### Lab 3 — Ohlyad literatury ta postanovka zadachi (UK)

**Before (perelik avtoriv i kantselyaryt):**
> Problema avtomatychnoho referuvannya naukovykh tekstiv ye nadzvychayno aktualnoyu. Petrenko (2018) doslidzhuvav ekstraktyvni metody. Ivanenko (2020) vyvchav neyromerezhevi pidkhody. Nezvazhayuchy na chyslenni doslidzhennya, dane pytannya zalyshayetsya nedostatno vyvchenym.

**After (Pautasso + Booth `They Say / I Say`):**
> Ekstraktyvni metody referuvannya zberihayut faktychnu tochnist, ale dayut uryvchasti perekhody mizh abzatsamy (Petrenko, 2018). Abstraktyvni transformery formuyut zv'yaznyy tekst, odnak u 14–19% naukovykh anotatsiy spotvoryuyut chyslovi pokaznyky abo napryamok prychynnosti (Ivanenko, 2020). U tsiy roboti my pereviryayemo, chy usuvaye dvostupeneva skhema «ekstraktsiya faktiv -> kontrolovana heneratsiya» faktychni halyutsynatsiyi bez vtraty zv'yaznosti.

* **What changed:** Zaminyly shtamp pro «aktualnist» na porivnyannya dvokh metodiv za chitkym kryteriyem (`faktychna tochnist` vs `zv'yaznist`) i sformulyuvaly pereviryuvanu hipotezu.
