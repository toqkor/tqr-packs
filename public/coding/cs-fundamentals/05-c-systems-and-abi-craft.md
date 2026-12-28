---
type: Reference
title: C11–C23 Systems Craft, UB Taxonomy & C ABI Design
description: K&R + C11-C23 + SEI CERT C practices: pointer decay, UB taxonomy, strict aliasing & memcpy type-punning, restrict, arena allocators, goto cleanup, container_of, opaque C-ABI headers, _Atomic vs volatile, and ASan/UBSan/Valgrind.
tags: [cs, c, abi, ub, allocators, atomics, sanitizers, sei-cert]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-28T21:00:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-28T21:00:00Z" }
stale_after: "2027-05-28"
ccm_layer: L2
tqr_version: "2026.11.28"
---

# 05. C11–C23 Systems Craft, UB Taxonomy & C ABI Design

In C, code that "works at `-O0`" often silently breaks at `-O2` because the optimizer assumes Undefined Behavior (UB) never happens—deleting null checks after a dereference, hoisting loops past signed overflows, or eliding type-punned reads.

---

## 1. Pointer Decay & Array Bounds

An array `uint8_t buf[64]` decays to `uint8_t *` in almost every expression *except* `sizeof(buf)`, `_Alignof(buf)`, and `&buf`.
* **Pitfall:** `void parse_pkt(uint8_t pkt[64])` silently declares `uint8_t *pkt`; `sizeof(pkt)` returns `8` (pointer size), not `64`. Always pass `(const uint8_t *buf, size_t len)` explicitly.

---

## 2. Undefined Behavior (UB) Taxonomy (SEI CERT C)

| UB Category | Example | Optimizer Consequence |
| :--- | :--- | :--- |
| **Signed Overflow** | `n + 1 > n` on `int` | Compiler folds to `true` (INT32-C) |
| **Null / Dangling Deref** | `int x = *ptr; if (!ptr) ...` | Null check deleted as dead code (EXP34-C) |
| **Out-of-Bounds Pointer** | Forming `&arr[N + 1]` | Even without deref, invalidates provenance (ARR30-C) |
| **Shift >= Width / Negative** | `1 << 32` on 32-bit `int` | Arbitrary value / hardware mask mismatch (INT34-C) |
| **Strict Aliasing Violation** | `*(uint32_t *)&float_val` | Load/store reordered or eliminated (EXP39-C) |

---

## 3. Strict Aliasing & Safe Type-Punning

Under C11 §6.5/7, an object may only be accessed through its effective type, a compatible type, or a character type (`unsigned char` / `uint8_t`). Casting `uint8_t *` to `uint32_t *` violates strict aliasing (and risks unaligned load UB).
* **The Safe Way:** Use `memcpy`—GCC/Clang optimize fixed-size `memcpy` into a single `mov` instruction with zero call overhead.

```c
#include <stdint.h>
#include <string.h>

static inline uint32_t read_u32_le(const uint8_t *pkt_buf) {
    uint32_t val;
    memcpy(&val, pkt_buf, sizeof(val));  // safe: no strict-aliasing or alignment UB
    return val;
}
```

---

## 4. `restrict` Keyword

`restrict` promises the compiler that for the lifetime of the pointer, no other pointer aliases the memory it references, enabling vectorization and register caching.
* **When NOT to Use `restrict`:** If callers can ever pass overlapping slices (like `memmove`), `restrict` causes silent miscompilation under `-O2`.

---

## 5. Arena (Bump) Allocators

Instead of 10,000 `malloc`/`free` calls for per-request AST nodes or HTTP headers, allocate one contiguous slab and bump an offset pointer; free the entire request in $O(1)$.

```c
#include <stdint.h>
#include <stddef.h>
#include <stdlib.h>

typedef struct {
    uint8_t *base;
    size_t cap;
    size_t offset;
} arena_t;

void *arena_alloc(arena_t *arena, size_t size, size_t align) {
    size_t aligned = (arena->offset + align - 1) & ~(align - 1);
    if (aligned > arena->cap || size > arena->cap - aligned) return NULL;  // overflow-safe
    void *ptr = arena->base + aligned;
    arena->offset = aligned + size;
    return ptr;
}
```

* **When NOT to Use Arenas:** Long-lived objects with independent, unpredictable lifetimes where dead objects cannot be reclaimed until the whole arena resets.

---

## 6. `goto` Cleanup Pattern

Single-exit `goto cleanup` in reverse acquisition order prevents resource leaks and duplicated error-handling paths (Linux kernel & SEI CERT C standard pattern).

```c
#include <fcntl.h>
#include <stdlib.h>
#include <unistd.h>

int load_segment(const char *path, size_t len) {
    int rc = -1;
    int seg_fd = -1;
    uint8_t *ring_buf = NULL;

    seg_fd = open(path, O_RDONLY | O_NOFOLLOW | O_CLOEXEC);
    if (seg_fd < 0) goto cleanup;

    ring_buf = malloc(len);
    if (!ring_buf) goto cleanup;

    if (read(seg_fd, ring_buf, len) < 0) goto cleanup;
    rc = 0;

cleanup:
    free(ring_buf);
    if (seg_fd >= 0) close(seg_fd);
    return rc;
}
```

---

## 7. `container_of` (Intrusive Data Structures)

Embed `list_node_t` inside your domain struct rather than allocating wrapper nodes:

```c
#include <stddef.h>

#define container_of(ptr, type, member) \
    ((type *)((char *)(ptr) - offsetof(type, member)))
```

---

## 8. Opaque C-ABI Headers

Never expose `struct` fields in public `.h` headers if you care about ABI stability across shared library upgrades. Expose an opaque handle + versioned constructor/destructor:

```c
// ring_buf.h (public ABI)
#ifndef RING_BUF_H
#define RING_BUF_H
#include <stddef.h>
#include <stdint.h>

typedef struct ring_buf ring_buf_t;  // opaque: callers cannot sizeof() or depend on layout

ring_buf_t *ring_buf_create(size_t capacity);
int         ring_buf_push(ring_buf_t *rb, const uint8_t *data, size_t len);
void        ring_buf_destroy(ring_buf_t *rb);
#endif
```

---

## 9. `_Atomic` vs `volatile`

* **`volatile`:** Prevents the compiler from caching or eliding loads/stores to **MMIO hardware registers** or `sig_atomic_t` signal handlers. Provides **zero** thread-safety, atomicity, or CPU memory-ordering guarantees.
* **`_Atomic` (C11 `<stdatomic.h>`):** Guarantees indivisible read-modify-write and hardware memory barriers across threads.

---

## 10. ASan, UBSan & Valgrind

| Tool | Catches | Overhead | Notes |
| :--- | :--- | :--- | :--- |
| **ASan + UBSan** | Heap/stack OOB, UAF, leaks, signed overflow, misaligned loads | ~2x CPU | Compile-time (`-fsanitize=address,undefined -g`); cannot run simultaneously with Valgrind |
| **Valgrind (Memcheck)** | Uninitialized reads (bit-level), OOB, UAF on uninstrumented binaries | ~10–30x CPU | No recompile needed; use for closed-source libs or uninitialized-bit tracking |
