---
type: Reference
title: Machine Architecture, Memory Hierarchy & Binary Linking
description: Two's complement, IEEE 754, bitwise idioms, cache lines, SoA vs AoS, false sharing, branchless code, SIMD, memory ordering, TLB, and ELF/PLT/GOT.
tags: [cs, architecture, memory, cache, simd, memory-ordering, elf, tlb]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-28T21:00:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-28T21:00:00Z" }
stale_after: "2027-05-28"
ccm_layer: L2
tqr_version: "2026.11.28"
---

# 02. Machine Architecture, Memory Hierarchy & Binary Linking

An L1 cache hit costs ~1 ns; a main memory (DRAM) miss costs ~80–100 ns; a branch misprediction flushes 15–20 pipeline stages (~5–15 ns). Algorithmic Big-O ignores these constants until a linear scan beats an $O(\log N)$ pointer-chasing tree by 20x.

---

## 1. Two's Complement & Integer Pitfalls

In $w$-bit two's complement, the range is $[-2^{w-1}, 2^{w-1}-1]$. Negation is `~x + 1`.
* **Asymmetry Trap:** `-INT32_MIN` overflows (`-(-2147483648)` cannot be represented in `int32_t`) and is **Undefined Behavior** in C/C++.
* **Unsigned Wrap:** Unsigned arithmetic is defined modulo $2^w$; signed overflow is UB. Never compute midpoints as `(lo + hi) / 2`—use `lo + ((hi - lo) >> 1)`.

---

## 2. IEEE 754 Floating Point

A `double` (binary64) has 1 sign bit, 11 exponent bits (bias 1023), and 52 explicit mantissa bits (~15–17 decimal digits of precision).
* **Pitfall:** `0.1 + 0.2 != 0.3` because $1/10$ is a repeating fraction in base 2.
* **Catastrophic Cancellation:** Subtracting two nearly equal floats destroys significant digits.
* **When NOT to Use:** Financial/currency arithmetic (use integer cents/minor units or fixed-point `Decimal`).

---

## 3. Bitwise Idioms

```c
#include <stdint.h>
#include <stdbool.h>

static inline bool is_pow2(uint64_t n) { return n != 0 && (n & (n - 1)) == 0; }
static inline uint64_t align_up(uint64_t n, uint64_t align) {
    return (n + align - 1) & ~(align - 1);  // align must be power of 2
}
static inline uint64_t clear_lowest_set(uint64_t mask) { return mask & (mask - 1); }
```

* **When NOT to Use:** Micro-optimizing division/modulo by constants (modern compilers already strength-reduce `/ 10` or `% 16` into shifts and magic-multiplier instructions).

---

## 4. Cache Lines & SoA vs AoS

CPUs fetch memory in **64-byte cache lines** (128 bytes on Apple Silicon). If you iterate over one field of a 64-byte `struct` in an Array of Structs (AoS), you waste 87.5% of memory bandwidth. **Struct of Arrays (SoA)** packs hot fields contiguously.

```c
// AoS: 64 bytes per packet, scanning only `ts_ns` pulls 56 unused bytes/item
typedef struct { uint64_t ts_ns; uint32_t src_ip; uint32_t dst_ip; uint8_t payload[48]; } pkt_aos_t;

// SoA: 8 bytes per item in hot loop -> 8 timestamps per 64B cache line
typedef struct { uint64_t *ts_ns; uint32_t *src_ip; uint32_t *dst_ip; } pkt_soa_t;
```

* **When NOT to Use SoA:** When access patterns touch all fields of a single record at once (e.g., random hash-table lookups by ID), where AoS keeps all fields in one cache-line fetch.

---

## 5. False Sharing

When two threads on different cores modify independent variables that sit on the **same 64-byte cache line**, the MESI/MOESI coherence protocol bounces cache-line ownership between cores, crushing multi-core scaling.

```c
#include <stdatomic.h>
#include <stdalign.h>

typedef struct {
    alignas(64) _Atomic uint64_t rx_count;
    alignas(64) _Atomic uint64_t tx_count;
} worker_stats_t;
```

---

## 6. Branch Prediction & Branchless Code

Predictable branches (>95% taken or not taken) cost ~0–1 cycle. Unpredictable 50/50 branches (e.g., filtering random data) trigger pipeline flushes.

```c
// Branchy: stalls on random threshold crossings
// Branchless: compiles to `cmp` + `cmov` (conditional move)
uint64_t clamp_u64(uint64_t val, uint64_t max_val) {
    return val > max_val ? max_val : val;
}
```

* **When NOT to Use Branchless:** When the condition is highly predictable (e.g., `unlikely(err != 0)`) or when one branch does expensive work that `cmov` would force to execute unconditionally.

---

## 7. SIMD (Vectorization)

SIMD (SSE/AVX2/AVX-512 on x86_64, NEON/SVE on ARM64) executes one instruction across 128–512 bits of data simultaneously (e.g., 8 `int32_t`s in one `ymm` register).
* **Compiler Auto-Vectorization Requirements:** Contiguous arrays, no loop-carried dependencies, known trip count or simple loop bounds, and `restrict` pointers so the compiler can prove no aliasing.
* **When NOT to Use Intrinsics:** Before profiling; manual intrinsics hurt portability and readability when `-O3` auto-vectorization or a library (`simdjson`, `memcpy`) already hits memory bandwidth limits.

---

## 8. Hardware Memory Ordering

| Architecture | Memory Model | Reordering Allowed |
| :--- | :--- | :--- |
| **x86_64 (TSO)** | Strong | Store-Load only (buffered writes can pass later reads) |
| **ARM64 / RISC-V** | Weak | Load-Load, Load-Store, Store-Store, Store-Load |

Never rely on x86 TSO to hide missing barriers—code that passes on x86 will corrupt lock-free ring buffers on ARM64. Use C11 `_Atomic` acquire/release semantics (`memory_order_acquire` / `memory_order_release`).

---

## 9. Page Tables & TLB

Virtual-to-physical translation walks a 4-level (or 5-level) page table on x86_64. The **TLB** (Translation Lookaside Buffer) caches recent translations (~64–1536 entries).
* **TLB Thrashing:** A 4 KiB page size covers only ~2–6 MiB in L1/L2 TLB. Random access over a 4 GiB hash table causes constant page walks.
* **Mitigation:** Huge pages (`2 MiB` / `1 GiB` via `MAP_HUGETLB` or Transparent Huge Pages) expand TLB reach by 512x.

---

## 10. ELF, PLT & GOT

Dynamically linked ELF binaries resolve external symbols (e.g., `printf`, `malloc`) lazily or eagerly via:
* **GOT (Global Offset Table):** Writable table holding resolved runtime addresses of external symbols/data.
* **PLT (Procedure Linkage Table):** Small executable stubs that jump through the GOT (`jmp *got_entry`). On first call (lazy binding), the PLT invokes the dynamic linker (`_dl_runtime_resolve`) to patch the GOT.
* **Security Hardening:** Full RELRO (`-Wl,-z,relro,-z,now`) resolves all symbols at startup and marks `.got` read-only, preventing GOT overwrite exploits.
