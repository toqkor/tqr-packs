---
type: Rule
title: "QLOOM DAG Acyclicity and Bernstein Disjointness Rule"
description: "Verify acyclic task graphs and zero write-write, write-read, or read-write path overlaps within every concurrent QLOOM wave."
trigger: model_decision
globs: "**/qloom*.py, **/workflows/*.yaml, **/factory.yaml"
status: draft
tags: [rule, battery, triad, qloom, bernstein]
generated: { by: "agent:w12-agents-skills-mcp", at: "2026-12-25T13:00:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Rule: QLOOM DAG Acyclicity and Bernstein Disjointness Rule (`battery-triad-protocols`)

Verify acyclic task graphs and zero write-write, write-read, or read-write path overlaps within every concurrent QLOOM wave.

1. **Reject Cyclic Dependency Graphs:** Run topological wave validation before executing multi-stage pipelines or parallel builder waves.
2. **Prove Pairwise Bernstein Disjointness:** Verify empty intersections between write sets and cross-task read/write sets inside each concurrent wave.
3. **Isolate Shared Resources into Sequential Waves:** Move any task consuming an upstream artifact into a strictly later wave.
4. **Normalize Path Prefixes Consistently:** Canonicalize relative paths before conflict checks so directory prefixes and child files are detected as overlapping.
