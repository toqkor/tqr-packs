---
type: Reference
title: "editorial_corpus Word Order, Genitive Chains & Discourse Craft"
description: "Empirical syntactic norms from 475,156 Gold editorial_corpus sentences: sentence length, date-fronted frames, genitive chain ceiling (<=3), and Markov discourse transitions."
tags: [eloquence, encyclopedic_editorial_corpus, editorial_corpus, syntax, word-order, markov]
status: stable
generated: { by: "agent:rust-core-builder", at: "2026-12-09T22:05:00Z" }
ccm_layer: target-subsection
tqr_version: "2026.12.09"
---

# editorial_corpus Word Order & Sentence Craft

## 1. Empirical Syntactic Benchmarks (`COHORT_GOLD` vs `COHORT_STANDARD`)

| Syntactic Feature | Empirical Gold Measurement | Editorial Rule |
| :--- | ---: | :--- |
| **Mean Sentence Length (Gold)** | `11.65` words | Target `11–18` words mean (`<= 30` optimum, `<= 50` hard cap) |
| **Mean Sentence Length (Standard)** | `12.08` words | Avoid bloated multi-clause padding |
| **Genitive Chains `<= 3` Nouns** | `70,933` | Standard maximum chain depth |
| **Genitive Chains `>= 4` Nouns** | `13` (`0.0027%`) | **Hard anti-pattern** — break with finite active verbs (`URR-043`) |
| **Date-Fronted Adverbial Frames** | `9,997` | Canonical chronological anchor (`U 2019–2024 ...` with finite verb) |
| **Elliptical Biographical Chains** | `2,589` | Keep `<= 2` per section; prefer active finite verbs |
| **Pre-Positional Taxonomic Adj** | `5,353` | Standard Ukrainian academic word order |
| **Abbreviation Compressions** | `42,089` | Follow editorial_corpus online vs print abbreviation rules |

## 2. Markov Discourse Role Transitions (Gold Corpus)

| Current Role | Top Next Role Transitions (`P(next | current)`) |
| :--- | :--- |
| `lead_def` | `lead_def` (0.8641), `general_body` (0.0821), `biography_timeline` (0.0507) |
| `general_body` | `general_body` (0.9803), `scientific_contribution` (0.0077), `works` (0.0064) |
| `scientific_contribution` | `scientific_contribution` (0.9438), `general_body` (0.0466), `works` (0.0062) |
| `ukraine_context` | `ukraine_context` (0.9545), `general_body` (0.0325), `scientific_contribution` (0.0113) |
| `biography_timeline` | `biography_timeline` (0.9465), `scientific_contribution` (0.0326), `general_body` (0.0163) |
| `works` | `works` (0.9868), `general_body` (0.0120), `ukraine_context` (0.0007) |
| `etymology` | `etymology` (0.8614), `general_body` (0.0733), `ukraine_context` (0.0389) |
