---
type: Skill
name: code-review-graph
title: "Code Review Graph"
description: "Query persistent SQLite Code Context Graph for multi-hop callers, affected tests, 7-edge semantic blast radius, compiler-verified index upgrades, and minimal-diff audits."
status: stable
tags: [tqr, skill, battery-coding-tdd]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-28T10:00:00Z" }
verified: ["human:maintainer"]
stale_after: "2027-06-28"
---

# Persistent SQLite Code Context Graph

Builds an incremental AST and compiler-verified symbol/edge graph (`calls`, `imports`, `extends`, `contains`, `instantiates`, `references`, `decorates`) with SHA-256 freshness and orphan cleanup.

## Workflow
1. Index or refresh via `tqr_domain_coding.code_context_graph.CodeContextGraph.index_sources()` or `sync_diff()`, optionally upgrading edges with `ingest_compiler_index_occurrences()`.
2. Trace multi-hop callers with `query_blast_radius(symbol_or_path, max_hops=3, max_nodes=50)` and validate census manifests with `validate_codegraph_census()`.
3. Select minimal affected tests via `select_affected_tests()` and verify surgical diff hygiene via `audit_minimal_diff_and_ui_slop()`.

## TQR Package Integration
Invoke via MCP tool `coding_code_graph`, CLI `tqr coding code-graph --root . --target <symbol> --json`, or `battery_tdd_check` with `diff_text`.
