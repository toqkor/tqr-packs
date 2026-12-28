---
type: Standard
title: "Linguistics Workflows"
description: "Operational execution playbooks and workflows for the linguistics domain."
tags: [tqr, linguistics, workflows, ast, markov, ste100, orthography, glossary]
status: stable
generated: { by: "tqr:domain-scaffolder", at: "2026-12-07T06:20:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-12-07T06:20:00Z" }
stale_after: "2027-06-07"
ccm_layer: L3
tqr_version: "2026.12.07"
---

# Linguistics Operational Workflows

Return to [`../README.md`](../README.md) or review invariants in [`../standards/overview.md`](../standards/overview.md).

## Workflow 1: `EXCEPT/UNLESS` AST Invariance Check (`LING-AST-01`)

1. **Parse Source & Target:** Lower normative clauses in source and translated texts into `EXCEPT/UNLESS` AST nodes (main predicate, exception guard, scope boundary).
2. **Structural Diff:** Verify node-for-node isomorphism between `AST(src)` and `AST(tgt)`; flag flipped polarity or dropped exception branches as blocking errors.
3. **Code Binding:** Execute AST regression fixtures under [`../../../coding/ccm/README.md`](../../../coding/ccm/README.md) CI rules.

## Workflow 2: Markov Drift & `P^2 = P` Convergence Audit (`LING-CONV-02`)

1. **Iterative Pass Trace:** Run normalizer pipeline `P` over corpus fixtures for `t = 1..k` steps while recording SHA-256 state hashes.
2. **Idempotence & `L_cyc` Check:** Assert `P(P(x)) == P(x)` (`L_cyc == 1`) for every fixture; halt and bisect rule priority whenever `L_cyc > 1` oscillation appears.
3. **Corpus Sync:** Feed verified convergence rules to [`../../../automation_line/ccm/README.md`](../../../automation_line/ccm/README.md) transduction pipelines.

## Workflow 3: CNL / ASD-STE100 & orthography 2026 Gate (`LING-NORM-03`)

1. **Controlled English Check:** Validate technical English sections against ASD-STE100 lexical and sentence-structure constraints.
2. **Ukrainian Orthography Check:** Run deterministic orthography 2026 (`§§ 1–168`) and euphony checks aligned with [`../../../editorial_corpus/ccm/README.md`](../../../editorial_corpus/ccm/README.md).
3. **Human Presentation Handoff:** Pass machine-verified text to [`../../../eloquence/ccm/README.md`](../../../eloquence/ccm/README.md) for final rhetorical calibration without altering locked glossary terms.

## Workflow 4: Bijective Glossary Reconciliation (`LING-GLOSS-04`)

1. **Bijection Audit:** Verify injective and surjective (`1-to-1`) term pairing across `L_src <-> L_tgt` tables linked to [`../../../../okf/index.md`](../../../../okf/index.md) concept IDs.
2. **Collision Resolution:** Reject ambiguous many-to-one or one-to-many entries; split distinct senses into explicit qualified keys.
3. **Release Gate:** Publish reconciled glossaries for downstream use in [`../../../enterprise/ccm/README.md`](../../../enterprise/ccm/README.md) and editorial workflows.
