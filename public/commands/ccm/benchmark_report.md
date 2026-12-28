---
type: Reference
title: Commands Domain Effectiveness Benchmark
description: Quantitative evaluation of commands domain coverage, compression, retrieval, safety interception, codecs, and TQR wovenness.
tags: [commands, benchmark, effectiveness, quipu, qloom, tqr]
status: stable
generated: { by: "script:benchmark_commands_domain.py", at: "2026-12-03" }
verified:
  - { by: "agent:antigravity", at: "2026-12-03" }
stale_after: "2027-06-02"
ccm_layer: catalog
---

# Commands Domain Effectiveness Benchmark

Source script: [`benchmark_commands_domain.py`](../scripts/benchmark_commands_domain.py) · Raw metrics: [`benchmark_metrics.json`](../data/benchmark_metrics.json) · Router: [`README.md`](README.md)

**Overall Verdict:** `PASS` · **TQR Wovenness:** `10.0 / 10.0`

## 📊 Core Effectiveness Metrics

| Dimension | Metric | Value |
| :--- | :--- | :--- |
| **Coverage** | Total / Recurring Atomic Events | `43461` / `41935` |
| **Coverage** | Canonical Commands / Indexed | `3123` / `1904` |
| **Coverage** | Categories Covered | `10 / 10` (`1.0`) |
| **Coverage** | Atomic Coverage (Total / Recurring) | `0.9649` / `1.0` |
| **Compression** | Raw Stats -> Compact Summary | `2028337 B` -> `1583 B` (`1281.32x`) |
| **Compression** | QUIPU vs Pretty/Compact JSON | `lax=3211 ch` (`sealed=3367 ch`) vs `5795` / `3940 ch` (savings `44.59%` / `18.5%`) |
| **Retrieval** | Recall@5 (`25` intents, `20` iters) | `1.0` (`25/25`) |
| **Retrieval** | MRR / Avg / p95 Latency | `0.9133` / `3.8972 ms` / `5.7184 ms` |
| **Safety Guard** | Interception Rate (`13` cases) | `1.0` (`13/13`) |
| **Safety Guard** | Failure-Weighted / False Positive Rate (`10` safe) | `0.5152` / `0.0` (`0/10`) |
| **Safety Guard** | CLI Replay Caught | `17/18` |
| **Codecs** | QUIPU/QLOOM Verification | `9/9` valid (`score=1.0`, knots=9/9) |
| **MetaHarness** | Domain / Skill Drift Status | `PASS` / `PASS` |

## ⚡ Fast Lookup & Hook Speed SLA (`fast_lookup_speed`)

| Path | Measured Latency | Target SLA |
| :--- | :--- | :--- |
| **Warm LRU (`advise_prompt`)** | `0.2106 ms` (p95 `0.303 ms`) | `< 1.0 ms` |
| **Cold FTS5 (`advise_prompt`)** | `1.3761 ms` (p95 `2.4604 ms`) | `< 5.0 ms` |
| **Worst-Case `100KB` Prompt** | `4.4659 ms` | `< 5.0 ms` |
| **Trivial Gate (`advisor` / `Gate0`)** | `0.0014 ms` / `0.0483 ms` | `< 1.0 ms` |
| **`verify_seals_fast()` (9 knots)** | `0.1411 ms` (`ok=True`) | `< 5.0 ms` |
| **Subprocess CLI (`advise` / `hook`)** | `76.13 ms` / `78.65 ms` (max `78.65 ms`) | `< 200 ms` |

## 🕸️ 10-Point TQR Wovenness Breakdown

| Check | Score |
| :--- | :--- |
| `1_session_mining_corpus` | `1.0` |
| `2_canonical_10_categories` | `1.0` |
| `3_retrieval_recall_at_5` | `1.0` |
| `4_retrieval_latency_sla` | `1.0` |
| `5_safety_guard_interception` | `1.0` |
| `6_gate0_pretooluse_wired` | `1.0` |
| `7_cli_subcommand_wired` | `1.0` |
| `8_sdk_namespace_wired` | `1.0` |
| `9_mcp_and_battery_wired` | `1.0` |
| `10_quipu_qloom_seal_law` | `1.0` |
