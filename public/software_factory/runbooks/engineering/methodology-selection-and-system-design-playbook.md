---
type: Runbook
title: "RB-ENG-10: Methodology Selection and System Design Playbook"
description: "Decision matrices for development methodology, architecture patterns, storage engines, concurrency models, and Python vs Rust vs Bash vs C selection."
tags: [okf, ccm, engineering, architecture, system-design, storage, concurrency, languages, runbook]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-28T23:45:00Z" }
verified:
  - { by: "agent:antigravity", at: "2026-11-28T23:45:00Z" }
stale_after: "2027-05-29"
ccm_layer: runbooks
domain: coding
subdomain: engineering
tqr_version: "2026.11.29"
---

# RB-ENG-10: Methodology Selection and System Design Playbook

> **The real friction:** Teams adopt microservices for a three-person product, deploy PostgreSQL for an embedded single-file CLI cache, or write a 400-line Bash orchestrator where Python or Rust belongs. Every architecture and language choice is an operational bet with a measurable blast radius.

## When NOT to Use

- Do not re-architect a working subsystem solely to match a matrix preference when latency, reliability, and maintenance budgets are already met.
- Do not treat these matrices as static dogma; re-evaluate when workload cardinality, team size, or SLA targets shift by an order of magnitude.

---

## 1. Development Methodology Selection Matrix

| Methodology | Primary Signal to Adopt | Core Artifact / Gate | When NOT to Use |
| :--- | :--- | :--- | :--- |
| **Classic TDD** | Well-defined contracts, bug fixes, PR remediation | Failing regression test $\rightarrow$ minimal green $\rightarrow$ `ub-mode` refactor | Exploratory UI prototypes with unstable visual layout |
| **Property-Based Testing** | Parsers, codecs, state machines, algebraic invariants | `hypothesis` / `proptest` roundtrip & idempotence proofs | Thin CRUD glue with no non-trivial invariants |
| **Contract-First (SDD/OpenAPI)** | Multi-team APIs, cross-language FFI, breaking-change risk | Validated schema/spec + consumer contract tests before code | Single-author internal throwaway scripts |
| **Characterization-First** | Undocumented legacy codebases with zero test coverage | Golden snapshot / characterization tests freezing current behavior | Greenfield modules with clean specs |
| **Spike-and-Stabilize** | High-uncertainty feasibility probes (new SDK, hardware) | Timeboxed prototype (discarded or rewritten under TDD before merge) | Production security or billing paths |

---

## 2. Architecture Pattern Selection Matrix

| Pattern | Best Fit | Operational Cost | Primary Failure Mode | When NOT to Use |
| :--- | :--- | :--- | :--- | :--- |
| **Modular Monolith** | 1–20 engineers, cohesive domain, ACID transactions | Low (single deploy, local calls) | Module boundary erosion without lint/import gates | Independent team scaling or polyglot runtime hard requirements |
| **Queue-Backed Workers** | Async jobs, webhooks, burst smoothing, retries | Medium (broker + DLQ + idempotency) | Duplicate delivery without idempotency keys | Sub-10ms synchronous request/response paths |
| **Microservices** | Independent release cadences across $>3$ autonomous teams | High (service mesh, tracing, schema drift) | Distributed monolith with cascading RPC timeouts | Early-stage products or tightly coupled transactions |
| **CQRS / Event Sourcing** | Audit-critical ledgers, temporal replay, skewed read/write | High (projections, eventual consistency) | Projection lag confusing user-facing reads | Standard CRUD domains where current-state snapshots suffice |
| **Serverless / Edge** | Spiky traffic, lightweight webhooks, static/edge routing | Low idle cost; cold-start variance | Connection pool exhaustion against relational DBs | Long-running stateful streams or sustained high-CPU workloads |

---

## 3. Storage Engine Selection Matrix

| Engine | Workload Shape | Concurrency & Scale Ceiling | When NOT to Use |
| :--- | :--- | :--- | :--- |
| **SQLite (WAL mode)** | Embedded apps, CLI state, read-heavy single-node services | 1 writer at a time; tens of thousands of reads/sec | Multi-host concurrent writers or network-mounted filesystems |
| **PostgreSQL** | Transactional OLTP, relational integrity, JSONB + FTS | High multi-writer MVCC; vertical + read-replica scaling | Petabyte columnar scans or sub-millisecond ephemeral counters |
| **DuckDB / Parquet** | Local/in-process OLAP, columnar aggregations, ETL | Single-process vectorized execution over GB–TB Parquet | High-concurrency point-lookup OLTP updates |
| **Redis / Valkey** | Ephemeral caches, rate-limit buckets, pub/sub, leases | Sub-millisecond in-memory ops | Source-of-truth financial/durable state without AOF guarantees |
| **Object Store + Manifest** | Immutable blobs, backups, ML artifacts, static assets | Virtually unlimited capacity; high throughput | Fine-grained random byte mutations or low-latency row queries |

---

## 4. Concurrency Model Selection Matrix

| Model | Workload Fit | Backpressure Mechanism | When NOT to Use |
| :--- | :--- | :--- | :--- |
| **Async I/O (`tokio` / `asyncio`)** | $10^3$–$10^5$ concurrent sockets, timers, RPC fan-out | Bounded `mpsc` channels, semaphores | CPU-bound loops $>100\,\mu\text{s}$ without `spawn_blocking` |
| **OS Threads + Work-Stealing (`rayon`)** | CPU-bound data parallelism (hashing, parsing, matrices) | Fixed pool sized to physical cores | High-count idle I/O connections (thread stack RAM waste) |
| **Actor / Message-Passing** | Isolated stateful entities (device sessions, game rooms) | Bounded mailboxes with explicit drop/shed policy | Simple request-scoped data transforms (unnecessary indirection) |
| **Lock-Free Atomics** | Single-word counters, flags, SPSC ring buffers | Wait-free / CAS retry loops | Multi-field invariants requiring transactional consistency |
| **Multi-Process (`multiprocessing` / Workers)** | Fault isolation, bypassing Python GIL for CPU tasks | OS pipes, queues, worker pool limits | Shared mutable graphs requiring zero-copy low-latency access |

---

## 5. Language Selection: Python vs Rust vs Bash vs C

| Criterion | **Bash / POSIX `sh`** | **Python 3.12+** | **Rust** | **C (C11/C17)** |
| :--- | :--- | :--- | :--- | :--- |
| **Sweet Spot** | $<100$ LOC Unix glue, process orchestration, cron wrappers | APIs, data/ML pipelines, CLI orchestration, rapid automation | High-throughput services, parsers, FFI extensions, CLIs | Kernel modules, tiny embedded firmware, legacy ABI shims |
| **Latency / Throughput** | Slow per-process fork overhead; fast only inside `awk`/`jq`/`sort` | Milliseconds; fast when delegating to C/Rust (`polars`, `numpy`) | Sub-millisecond, zero-GC predictable tail latency | Sub-millisecond, zero runtime overhead |
| **Memory & Safety** | Safe from memory corruption; vulnerable to quoting/word-splitting | GC + refcounting; type-safe at runtime with `mypy --strict` | Compile-time memory & thread safety; `unsafe` isolated & Miri-checked | Manual `malloc`/`free`; high UAF/overflow risk without sanitizers |
| **Hard Escalation Rule** | **Escalate to Python/Rust** past 100 LOC, nested JSON, or retry loops | **Escalate hot paths to Rust (`PyO3`)** when GIL/CPU/RAM bottlenecks | **Stay in Rust** unless a bare-metal target lacks an LLVM backend | **Prefer Rust** for all greenfield systems code unless C ABI/toolchain mandates C |

### Worked Decision Example

- **Scenario:** A nightly pipeline validates 50,000 NDJSON records, computes p99 latency per tenant, and updates a local state index.
- **Bad Choice:** A 250-line Bash `while read` loop spawning `jq` 50,000 times (fork storm, minutes of runtime).
- **Right Choice:** `jq -c` or Python/DuckDB if runtime budget is $<10\text{s}$ and schemas evolve weekly; Rust (`serde_json` + zero-copy `&str`) if the stream scales to millions of events per minute under a strict RAM ceiling.
