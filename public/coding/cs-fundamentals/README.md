---
type: Reference
title: CS Fundamentals, OS, Compilers & C Systems Corpus
description: First-principles engineering reference covering algorithms, machine architecture, Linux OS concurrency, compilers/type systems, and C11-C23 systems craft.
tags: [cs, algorithms, architecture, os, compilers, c-systems, reference]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-28T21:00:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-28T21:00:00Z" }
stale_after: "2027-05-28"
ccm_layer: L2
tqr_version: "2026.11.29"
---

# CS Fundamentals, OS, Compilers & C Systems Corpus

Abstractions leak at the worst possible moment: a tail-latency spike from false sharing on a 64-byte cache line, a silent integer wraparound in a ring buffer index, or a quadratic parser stall on untrusted input. This corpus grounds high-level engineering decisions in the hardware, kernel, and compiler realities that govern them.

---

## Corpus Map

| Module | File | Core Territory |
| :--- | :--- | :--- |
| **Index & Routing** | `_index.md` | Symptom-to-guide lookup matrix and cross-references |
| **01. Algorithms & Data Structures** | `01-algorithms-and-data-structures.md` | B-Trees vs LSM-Trees, Tries/Radix, Heaps, Union-Find, Segment/Fenwick, Graphs, DP vs Greedy, Probabilistic sketches, String matching, Timsort |
| **02. Machine Architecture & Memory** | `02-machine-architecture-and-memory.md` | Two's complement, IEEE 754, bitwise idioms, cache lines, SoA vs AoS, false sharing, branchless, SIMD, memory ordering, TLB, ELF/PLT/GOT |
| **03. Operating Systems & Concurrency** | `03-operating-systems-and-concurrency.md` | CFS/EEVDF, syscall/vDSO, futexes, VFS/inodes/`O_NOFOLLOW`, `mmap`, `fork`/`exec`/CoW, UDS, `epoll`/`io_uring`, namespaces & cgroups v2 |
| **04. Compilers, Interpreters & Type Systems** | `04-compilers-interpreters-and-type-systems.md` | Lexing, Pratt & PEG, AST/CST, SSA IR, bytecode VMs, closures/upvalues, regalloc, Hindley-Milner, ADTs, GC, monomorphization vs vtables, sanitizers |
| **05. C Systems & ABI Craft** | `05-c-systems-and-abi-craft.md` | K&R + C11-C23 + SEI CERT C: pointer decay, UB taxonomy, strict aliasing & `memcpy`, `restrict`, arenas, `goto` cleanup, `container_of`, opaque C-ABI, `_Atomic` vs `volatile`, ASan/UBSan/Valgrind |
| **06. Paradigms & Discrete Foundations** | `06-programming-paradigms-and-discrete-foundations.md` | SICP abstraction barriers & lazy streams, Rosen posets/semilattices & Master Theorem, potential method amortized analysis, Imperative vs Functional vs Relational vs Data-Oriented Design |

---

## Companion Skill

* **JIT Skill:** `cs-algorithms-systems/SKILL.md` — routes coding, systems debugging, and architecture tasks to these L2 references and queries `tqr battery run cs-se-lexicon`.

---

## Design Principles

1. **Concrete Before Abstract:** Every concept opens with a failing or slow baseline in runnable C or Python before generalizing to theory.
2. **Domain-Grounded Naming:** Examples use realistic systems identifiers (`ring_buf`, `sock_fd`, `page_id`, `wal_entry`) rather than synthetic placeholders.
3. **Explicit Boundaries:** Every data structure, kernel mechanism, and C idiom documents **When NOT to Use** alongside complexity and memory trade-offs.
