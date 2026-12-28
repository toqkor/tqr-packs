---
type: Reference
title: Coding Domain Reference Labs — Changelog
description: Change history for runnable reference labs under domains/coding/examples/.
tags:
- tqr
- coding
- examples
- changelog
status: stable
generated:
  by: agent:antigravity
  at: '2026-11-28T23:44:30Z'
verified:
- by: agent:antigravity
  at: '2026-11-28T23:44:30Z'
stale_after: '2027-05-28'
ccm_layer: L2
tqr_version: '2026.11.28'
---

# Changelog — Coding Domain Reference Labs

## 2026-11-28
- Added `README.md` index and `CHANGELOG.md` under `domains/coding/examples/`.
- Added `hexagonal_outbox_engine/` (Parse-Don't-Validate value objects, `Result`, `Protocol` ports, Idempotency + Transactional Outbox + Circuit Breaker, In-Memory & SQLite adapters).
- Added `cs_storage_and_algorithms/` (`BloomFilter`, `LSMTree`, `BTree`, `AhoCorasick`, `tarjan_scc`, `dijkstra`).
- Added `sansio_pipeline_and_cli/` (Sans-I/O `FrameDecoder`, lazy `itertools` pipeline, `sysexits` `argparse` CLI).
- Added `rust_and_posix_blueprints/` (Rust typestate + `#[repr(transparent)]` + panic-safe `extern "C"` FFI, POSIX `sh`/`awk` audit script, Bash 5+ `flock` batch runner).
- Preserved `secureguard_safeconf/` untouched.
