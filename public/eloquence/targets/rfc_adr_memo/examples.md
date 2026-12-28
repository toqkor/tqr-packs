---
type: Reference
title: "RFC, ADR & Decision Memo — Pre-2022 Gold-Standard Exemplars & Rewrite Lab"
description: "Pre-AI architectural decision and RFC exemplars plus bilingual EN/UK before/after rewrite exercises."
tags: [eloquence, targets, rfc_adr_memo, examples, okf]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-29T20:20:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-29T20:20:00Z" }
stale_after: "2027-05-29"
ccm_layer: domain
tqr_version: "2026.11.29"
---

# RFC, ADR & Decision Memo — Pre-2022 Gold-Standard Exemplars & Rewrite Lab

## Pre-2022 Gold-Standard Exemplars

### Exemplar 1: Michael Nygard — *Documenting Architecture Decisions* (2011)

> **Context:** Describe the forces at play (technological, political, social, project local).
> **Decision:** State our response to these forces in full sentences, with active voice: "We will ..."
> **Consequences:** Describe the resulting context after applying the decision — all consequences, positive and negative.

**Why it works:** Three-part causal structure that fits on one page and refuses to hide negative consequences.

### Exemplar 2: S. Bradner — *RFC 2119: Key words for use in RFCs* (1997)

> "MUST: This word, or the terms 'REQUIRED' or 'SHALL', mean that the definition is an absolute requirement of the specification."

**Why it works:** Eliminates ambiguity between mandatory invariants and optional recommendations in technical specifications.

---

## Before / After Rewrite Lab

### English (`EN`)

**Before (AI Slop — Mystery-Novel Memo):**
> Over the past few months, our team has noticed growing latency in the reporting service. There are many exciting ways we could modernize our architecture to ensure scalability and resilience for the future. After carefully considering various industry best practices, we believe caching would be a great next step to explore.

**After (Pre-AI Craft — BLUF ADR):**
> **Status:** Proposed | **Owner:** Platform Team
>
> **Decision:** We will add a read-through Redis cache (`TTL = 300s`) in front of `/v1/reports/summary` to cut `p95` latency from `840 ms` to `< 80 ms`.
>
> **Alternatives Rejected:**
> 1. *Status quo:* Violates the `250 ms` SLA during peak hours.
> 2. *Materialized Postgres views:* Adds `15 min` staleness and migration overhead for 3 downstream schemas.
>
> **Accepted Risk:** Up to 5-minute stale reads on summary totals; mitigated by explicit cache invalidation on report write.

### Ukrainian (`UK`)

**Before (AI Slop):**
> Ostannim chasom nasha komanda sposterihaye pevne zrostannya navantazhennya na servis zvitnosti. U suchasnomu sviti isnuye bahato innovatsiynykh pidkhodiv do masshtabuvannya, i pislya retelnoho analizu my vvazhayemo, shcho varto rozhlyanuty vprovadzhennya keshuvannya dlya pidvyshchennya produktyvnosti.

**After (Pre-AI Craft):**
> **Status:** Zaproponovano | **Vidpovidalnyy:** Platform Team
>
> **Rishennya:** Dodayemo read-through kesh Redis (`TTL = 300 s`) pered `/v1/reports/summary`, shchob znyzyty `p95` zatrymku z `840 ms` do `< 80 ms`.
>
> **Vidkhyleni alternatyvy:**
> 1. *Bez zmin:* Porushuye SLA `250 ms` u pikovi hodyny.
> 2. *Materializovani predstavlennya Postgres:* Dayut zatrymku onovlennya `15 khv` i uskladnyuyut mihratsiyi trokh skhem.
>
> **Pryynyatyy ryzyk:** Dani zvedennya mozhut vidstavaty do 5 khvylyn; kompensuyemo prymusovoyu invalidatsiyeyu pry zapysi zvitu.
