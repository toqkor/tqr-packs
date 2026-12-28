---
type: Skill
name: cs-algorithms-systems
title: "Cs Algorithms Systems"
description: "First-principles CS fundamentals, algorithms, machine architecture, Linux OS concurrency, compilers/type systems, and C11-C23 ABI craft. Routes engineering problems to L2 references and queries TQR cs-se-lexicon."
status: draft
tags: [tqr, skill, coding]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# CS Algorithms, OS, Compilers & C Systems

Use this skill when designing data structures, diagnosing cache/NUMA/branching bottlenecks, debugging Linux concurrency (`epoll`, `io_uring`, `futex`, `mmap`, `fork`), building parsers/VMs/type systems, or auditing C11–C23 code and C ABIs.

---

## Mandatory TQR Integration (Rule 31)

Always ground terminology and engineering decisions through the `tqr` Python package and unified CLI rather than ad-hoc scripts:

```bash
tqr battery run cs-se-lexicon
```

```python
from tqr import TQRClient

client = TQRClient()
result = client.battery_run("cs-se-lexicon", query="strict aliasing")
```

---

## JIT Reference Routing (L2 Corpus)

Read the [CS Fundamentals Index](../../cs-fundamentals/README.md) or jump directly to the relevant guide:

| Domain | Guide | Key Topics |
| :--- | :--- | :--- |
| **Algorithms & Data Structures** | [01-algorithms-and-data-structures.md](../../cs-fundamentals/README.md) | B-Trees vs LSM-Trees, Radix tries, Heaps, DSU, Segment/Fenwick, Dijkstra/A*/Tarjan, DP vs Greedy, Bloom/HLL/Count-Min, KMP/Aho-Corasick, Timsort |
| **Machine Architecture & Memory** | [02-machine-architecture-and-memory.md](../../cs-fundamentals/README.md) | Two's complement, IEEE 754, bitwise idioms, cache lines, SoA vs AoS, false sharing, branchless, SIMD, memory ordering, TLB, ELF/PLT/GOT |
| **OS & Linux Concurrency** | [03-operating-systems-and-concurrency.md](../../cs-fundamentals/README.md) | CFS/EEVDF, syscall/vDSO, futexes, VFS/inodes/`O_NOFOLLOW`, `mmap`, `fork`/`exec`/CoW, UDS, `epoll`/`io_uring`, namespaces & cgroups v2 |
| **Compilers & Type Systems** | [04-compilers-interpreters-and-type-systems.md](../../cs-fundamentals/README.md) | Lexing, Pratt & PEG, AST/CST, SSA IR, bytecode VMs, upvalues, regalloc, Hindley-Milner, ADTs, GC, monomorphization vs vtables, sanitizers |
| **C Systems & ABI Craft** | [05-c-systems-and-abi-craft.md](../../cs-fundamentals/README.md) | Pointer decay, UB taxonomy, strict aliasing & `memcpy`, `restrict`, arenas, `goto` cleanup, `container_of`, opaque C-ABI, `_Atomic` vs `volatile`, ASan/UBSan/Valgrind |

---

## Pre-Flight Engineering Checklist

1. **Concrete Baseline First:** Reproduce the bottleneck or failure with a minimal C/Python harness before generalizing.
2. **Boundary & UB Check:** Verify signed overflow, strict aliasing, pointer provenance, and `O_NOFOLLOW`/`O_CLOEXEC` flags.
3. **Hardware Reality Check:** Check 64-byte cache-line alignment (false sharing), SoA vs AoS layout, and ARM64 vs x86 memory ordering.
4. **Sanitizer Gate:** Run C changes under `-fsanitize=address,undefined` (and `TSan` for lock-free/threaded code) before sign-off.
