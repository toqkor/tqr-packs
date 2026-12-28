---
type: Standard
title: "Linguistics Overview & Architecture"
description: "Core architectural standards and design invariants for the linguistics domain."
tags: [tqr, linguistics, standards, markov-convergence, cnl, ste100, orthography]
status: stable
generated: { by: "tqr:domain-scaffolder", at: "2026-12-07T06:20:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-12-07T06:20:00Z" }
stale_after: "2027-06-07"
ccm_layer: L3
tqr_version: "2026.12.07"
---

# Linguistics Architecture & Standards

Return to [`../README.md`](../README.md) or proceed to [`../workflows/README.md`](../workflows/README.md).

## 1. Multi-Lingual Invariance & `EXCEPT/UNLESS` AST

- **Logical Scope Preservation:** Cross-lingual transformations MUST compile conditional and exception clauses (`EXCEPT`, `UNLESS`, `ONLY IF`) into an explicit Abstract Syntax Tree (`EXCEPT/UNLESS` AST) before rendering target prose, preventing scope inversion or double-negation drift.
- **Cross-Lingual Equivalence:** Given source clause `S` and translation `T`, back-projection into the canonical AST MUST yield isomorphic predicate structure (`AST(S) == AST(T)`).

## 2. Markov Drift Convergence (`P^2 = P`, `L_cyc`)

- **Idempotent Projection (`P^2 = P`):** Style, orthography, and terminology normalizers act as projection operators `P` over text states. Applying `P` a second time MUST leave compliant output unchanged (`P(P(x)) == P(x)`).
- **Cycle-Length Guard (`L_cyc`):** Iterative multi-rule rewrite pipelines track transition hashes to detect oscillation cycles (`L_cyc > 1`). Non-convergent rule pairs are quarantined until deterministic precedence resolves the conflict.

## 3. CNL / ASD-STE100 & Ukrainian orthography 2026

- **CNL & ASD-STE100:** Technical specifications, safety warnings, and agentic instructions enforce Controlled Natural Language (CNL) and ASD-STE100 rules: one-word-one-meaning, active voice, approved vocabulary, and bounded sentence length.
- **Ukrainian orthography 2026 (`§§ 1–168`):** All Ukrainian prose conforms deterministically to the 2026 Ukrainian Orthography (`orthography`), euphony (`u/v`, `i/y`, `z/iz/zi`), and anti-calque rules shared with [`../../../editorial_corpus/ccm/README.md`](../../../editorial_corpus/ccm/README.md) and [`../../../eloquence/ccm/README.md`](../../../eloquence/ccm/README.md).

## 4. Bijective Term Glossaries

- **1-to-1 Bijection Invariant:** Every domain glossary defines an invertible mapping `G: L_src <-> L_tgt` over canonical concept IDs ([`../../../../okf/index.md`](../../../../okf/index.md)). Neither synonym sprawl (`2->1`) nor polysemous overload (`1->2`) is permitted inside controlled technical scopes.
- **Cross-Domain Alignment:** Parser implementations follow [`../../../coding/ccm/README.md`](../../../coding/ccm/README.md), corpus transduction uses [`../../../automation_line/ccm/README.md`](../../../automation_line/ccm/README.md), and commercial copy maps to [`../../../enterprise/ccm/README.md`](../../../enterprise/ccm/README.md).
