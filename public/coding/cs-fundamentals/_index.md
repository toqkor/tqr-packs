---
type: Reference
title: CS Fundamentals & Systems — Symptom & Topic Index
description: Fast JIT lookup index mapping performance, concurrency, compiler, and C systems symptoms to the exact CS fundamentals guide.
tags: [cs, index, routing, algorithms, os, compilers, c-systems]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-28T21:00:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-28T21:00:00Z" }
stale_after: "2027-05-28"
ccm_layer: L2
tqr_version: "2026.11.29"
---

# CS Fundamentals & Systems — Index

Use this index to jump directly to the relevant section when diagnosing a bottleneck, selecting a data structure, or auditing C/OS behavior.

---

## Symptom-to-Guide Routing

| Symptom / Engineering Question | Target Guide | Section |
| :--- | :--- | :--- |
| Write amplification vs point-read latency in storage engines | `01-algorithms-and-data-structures.md` | B-Trees vs LSM-Trees |
| Prefix routing, IP tables, or dynamic range sums | `01-algorithms-and-data-structures.md` | Tries/Radix, Segment/Fenwick |
| Bounded memory cardinality, membership, or frequency estimation | `01-algorithms-and-data-structures.md` | Bloom, HLL, Count-Min |
| Multi-pattern scanning without regex backtracking | `01-algorithms-and-data-structures.md` | KMP, Rabin-Karp, Aho-Corasick |
| Multi-core throughput drops as threads increase | `02-machine-architecture-and-memory.md` | Cache Lines & False Sharing |
| Loop is memory-bound despite O(N) complexity | `02-machine-architecture-and-memory.md` | SoA vs AoS, SIMD, TLB |
| Lock-free queue reorders writes on ARM64 | `02-machine-architecture-and-memory.md` | Hardware Memory Ordering |
| High syscall overhead or `epoll` wakeup storms | `03-operating-systems-and-concurrency.md` | vDSO, Futexes, `epoll`/`io_uring` |
| Symlink race (TOCTOU) or `fork()` OOM in large process | `03-operating-systems-and-concurrency.md` | VFS/`O_NOFOLLOW`, `fork`/`exec`/CoW |
| Designing a DSL parser, bytecode VM, or type checker | `04-compilers-interpreters-and-type-systems.md` | Pratt/PEG, SSA, Bytecode VM, HM |
| Monomorphization bloat vs vtable indirect call cost | `04-compilers-interpreters-and-type-systems.md` | Monomorphization vs Vtables |
| Strict aliasing UB, pointer provenance, or C ABI stability | `05-c-systems-and-abi-craft.md` | Strict Aliasing, `restrict`, Opaque ABI |
| Memory leaks on error paths or `_Atomic` vs `volatile` misuse | `05-c-systems-and-abi-craft.md` | `goto` Cleanup, Arenas, Atomics |
| Lazy sequence memory blowup, DAG/CRDT ordering, or amortized p99 spikes | `06-programming-paradigms-and-discrete-foundations.md` | SICP Streams, Posets, Potential Method, DOD |

---

## Topic Checklist

* **01:** B-Trees vs LSM-Trees · Tries & Radix Trees · Binary Heaps · Union-Find (DSU) · Segment & Fenwick Trees · Dijkstra, A*, Topological Sort, Tarjan SCC · DP vs Greedy Exchange · Bloom Filter, HyperLogLog, Count-Min Sketch · KMP, Rabin-Karp, Aho-Corasick · Timsort
* **02:** Two's Complement · IEEE 754 Floating Point · Bitwise Idioms · Cache Lines & SoA vs AoS · False Sharing · Branch Prediction & Branchless · SIMD · Hardware Memory Ordering · Page Tables & TLB · ELF, PLT & GOT
* **03:** CFS & EEVDF Scheduler · Syscall Traps & vDSO · Futexes · VFS, Inodes & `O_NOFOLLOW` · `mmap` · `fork`, `exec` & Copy-on-Write · IPC & Unix Domain Sockets · `epoll` & `io_uring` · Linux Namespaces & cgroups v2
* **04:** Lexing · Pratt & PEG Parsers · AST vs CST · SSA IR · Bytecode VMs · Lexical Closures & Upvalues · Register Allocation · Hindley-Milner & Variance · ADTs · GC Strategies · Monomorphization vs Vtables · Sanitizers
* **05:** Pointer Decay · UB Taxonomy · Strict Aliasing & `memcpy` Type-Punning · `restrict` · Arena Allocators · `goto` Cleanup · `container_of` · Opaque C-ABI Headers · `_Atomic` vs `volatile` · ASan, UBSan & Valgrind
* **06:** SICP Abstraction Barriers & Streams · Posets & Join-Semilattices · Master Theorem Recurrences · Potential Method Amortized Analysis · Imperative vs Functional vs Relational vs Data-Oriented Design
