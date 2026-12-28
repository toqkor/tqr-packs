---
type: Reference
title: "GitHub README — Pre-2022 Gold-Standard Exemplars & Rewrite Lab"
description: "Pre-AI open-source README exemplars and bilingual EN/UK before/after rewrite exercises."
tags: [eloquence, targets, github_readme, examples, okf]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-29T20:20:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-29T20:20:00Z" }
stale_after: "2027-05-29"
ccm_layer: domain
tqr_version: "2026.11.29"
---

# GitHub README — Pre-2022 Gold-Standard Exemplars & Rewrite Lab

## Pre-2022 Gold-Standard Exemplars

### Exemplar 1: `jq` (Stephen Dolan, pre-2022 `README.md` pattern)

> `jq` is a lightweight and flexible command-line JSON processor.
>
> ```sh
> echo '{"name": "jq", "stars": 100}' | jq '.name'
> # "jq"
> ```

**Why it works:** Nine-word definition, immediate pipeable example, and inline expected output.

### Exemplar 2: Karl Fogel — *Producing Open Source Software* (2005 / 2017)

> "The front page should tell visitors what the software does, show a brief example of it in use, state the license, and point directly to installation and download instructions."

**Why it works:** Defines the exact four-part contract of an open-source landing page without fluff.

---

## Before / After Rewrite Lab

### English (`EN`)

**Before (AI Slop):**
> 🚀 **Welcome to LogPulse!**
> LogPulse is a blazingly fast, next-generation log analyzer that empowers developers to effortlessly unlock insights from their production telemetry! Built with modern best practices, it seamlessly integrates into any workflow.
>
> ## Features
> - ✨ Lightning-fast parsing
> - 🔥 Intuitive CLI experience
> - 💡 Production-ready architecture

**After (Pre-AI Craft):**
> # LogPulse
>
> `logpulse` parses structured JSON logs and prints per-status latency percentiles from the command line.
>
> ## Requirements
> - Python 3.11+
>
> ## Install
> ```bash
> pip install logpulse
> ```
>
> ## Quickstart
> ```bash
> logpulse --input app.jsonl --group-by status
> # status=200  count=1420  p95=42ms
> # status=500  count=3     p95=310ms
> ```
>
> ## License
> MIT — see `LICENSE`.

### Ukrainian (`UK`)

**Before (AI Slop):**
> 🚀 **Laskavo prosymo do LogPulse!**
> LogPulse — tse revolyutsiynyy instrument novoho pokolinnya, yakyy bez zusyl vyvodyt analiz lohiv na yakisno novyy riven! Vin lehko intehruyetsya v bud-yaku suchasnu infrastrukturu.

**After (Pre-AI Craft):**
> # LogPulse
>
> `logpulse` chytaye strukturovani JSON-lohy ta obchyslyuye pertsentyli zatrymok za HTTP-statusamy.
>
> ## Vymohy
> - Python 3.11+
>
> ## Vstanovlennya ta zapusk
> ```bash
> pip install logpulse
> logpulse --input app.jsonl --group-by status
> ```
>
> ## Litsenziya
> MIT — dyv. `LICENSE`.
