---
type: Standard
title: "SOP Execution Graph Standard (Software Factory Mirror)"
description: "Software-factory mirror of the acyclic SOP execution graph standard aligning worker roles, handoff artifacts, and Bernstein disjoint waves."
tags: [tqr, software-factory, standard, sop-graph, dag]
status: draft
generated: { by: "agent:w11-pub-corpora-a", at: "2026-12-25T12:50:00Z" }
verified: []
stale_after: "2027-06-25"
x-tqr-ccm-layer: standards
---

# SOP Execution Graph Standard (Software Factory Mirror)

## Scope

Maps multi-role factory steps (`spec-author`, `builder`, `verifier`, `release-steward`) onto Kahn topological waves verified by `coordinate_elastic_pod()`.

## Mandatory Invariants

1. Every task declares explicit `task_id`, `depends_on`, `read_set`, and `write_set`.
2. Any dependency cycle or hierarchical path overlap within a wave fails closed (`valid=False`).
3. Serialized waves preserve deterministic handoff receipts via `DurableLogbook`.
