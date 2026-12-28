---
type: Reference
title: Systems Patterns, Performance, and Cargo Craft
description: Zero-copy parsing, arena and generational-index patterns, Cargo workspaces and feature unification, Criterion benchmarking, sound unsafe invariants with Miri, and explicit boundaries.
tags: [tqr, coding, rust, zero-copy, arena, cargo, criterion, unsafe, miri]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-28T23:45:00Z" }
verified:
  - { by: "agent:antigravity", at: "2026-11-28T23:45:00Z" }
stale_after: "2027-05-29"
ccm_layer: L2
tqr_version: "2026.11.29"
---

# Systems Patterns, Performance, and Cargo Craft

> **The real friction:** A parser allocates three `String`s per log line and spends 70% of CPU time inside `malloc` and `free`. Meanwhile, a cyclic graph drags the codebase into `Rc<RefCell<Node>>` runtime panics, a workspace feature flag silently breaks downstream `no_std` builds, and an `unsafe` pointer cast passes unit tests while harboring Strict Provenance undefined behavior.

---

## 1. Zero-Copy Parsing (`&[u8]`, `Cow`, and Aligned Views)

Every `to_owned()` or `String::from_utf8` inside a hot parser loop forces a heap allocation and a memory copy. Borrow slices directly from the input buffer whenever the parsed representation can live within the buffer's lifetime.

```rust
use std::borrow::Cow;

#[derive(Debug, PartialEq, Eq)]
pub struct FrameHeader<'a> {
    pub service_id: &'a str,
    pub trace_token: Cow<'a, str>,
    pub payload: &'a [u8],
}

/// Parses `service_id|trace_token|payload` without copying unless percent-decoding is needed.
pub fn parse_frame<'a>(raw: &'a [u8]) -> Result<FrameHeader<'a>, &'static str> {
    let mut parts = raw.splitn(3, |&byte| byte == b'|');
    let svc_bytes = parts.next().ok_or("missing service_id")?;
    let trace_bytes = parts.next().ok_or("missing trace_token")?;
    let payload = parts.next().ok_or("missing payload")?;

    let service_id = std::str::from_utf8(svc_bytes).map_err(|_| "invalid utf8 in service_id")?;
    let trace_raw = std::str::from_utf8(trace_bytes).map_err(|_| "invalid utf8 in trace_token")?;

    let trace_token = if trace_raw.contains("%20") {
        Cow::Owned(trace_raw.replace("%20", " "))
    } else {
        Cow::Borrowed(trace_raw)
    };

    Ok(FrameHeader {
        service_id,
        trace_token,
        payload,
    })
}
```

### Alignment & Endianness for Binary Protocols

Casting `&[u8]` directly to `&MyHeader` via pointer transmutation causes undefined behavior if the slice is unaligned or has padding bytes. Use explicit byte-order readers (`from_be_bytes` / `from_le_bytes`) or compile-time verified traits (`zerocopy` / `bytemuck`) with `#[repr(C)]` and zero implicit padding.

### When NOT to Use Zero-Copy

- **Long-lived retention of small extracts:** Holding a 12-byte `&'a str` slice from a 64 MiB memory-mapped buffer pins the entire 64 MiB buffer in memory. Copy small extracted identifiers into owned `String`s or compact `CompactString`s when the backing buffer must be dropped immediately.
- **Unavoidable transformation:** If every record requires Unicode normalization, decryption, or decompression, `Cow<'a, str>` adds branch overhead without saving allocations.

---

## 2. Arena Allocation & Generational Indices

Graph structures, ASTs, and game entities often need cross-references that fight Rust's single-owner tree model. Two patterns solve this cleanly without `Rc<RefCell<T>>` overhead or raw pointer bugs.

### Bump Arenas (`bumpalo` / `typed-arena`)

A bump allocator reserves contiguous chunks and advances a pointer for each allocation. Individual objects never run `free`; the entire arena resets or drops in $O(1)$ time at the end of a request or compiler pass.

```rust
// Conceptual pattern with `bumpalo::Bump`:
// let arena = Bump::new();
// let root: &mut AstNode<'_> = arena.alloc(AstNode::new("select"));
// All child nodes share `'arena`, allowing cyclic or DAG links without Rc.
```

### Generational Indices (`slotmap` / Index Vec)

Store nodes in a contiguous `Vec<Slot<T>>` and reference them by `(index: u32, generation: u32)` handles. When a slot is freed and reused, its generation increments, turning stale handles into safe `None` lookups instead of use-after-free bugs.

| Pattern | Deallocation Model | Cycle Support | Best Fit |
| :--- | :--- | :--- | :--- |
| **Bump Arena** | Bulk reset at phase end | Yes (`&'arena Cell<...>`) | Per-request parsers, compilers, frame scratchpads |
| **Generational Arena** | Per-item removal safe | Yes (via `Handle` IDs) | Entity registries, connection tables, UI trees |
| **`Rc<RefCell<T>>`** | Refcounted per node | Weak cycles only | Low-frequency prototypes; avoid in hot loops |

### When NOT to Use Arenas

- **Unbounded streaming lifetimes:** A bump arena never reclaims individual dead objects until the whole arena drops. Long-running daemons using a single global bump arena leak memory monotonically.
- **Cross-thread ownership transfer:** Standard bump arenas are `!Sync`. If sub-objects must migrate independently across worker threads, use owned values or `Arc`.

---

## 3. Cargo Workspaces, Feature Unification, and MSRV

Large Rust repositories split domain crates into a Cargo workspace to bound incremental rebuild times and enforce module boundaries. Misconfigured features and MSRV drift are the two most common workspace failures.

```toml
[workspace]
resolver = "2"
members = ["crates/core-proto", "crates/ingest-worker", "crates/cli-tool"]

[workspace.package]
edition = "2024"
rust-version = "1.85"
license = "Apache-2.0"

[workspace.dependencies]
bytes = "1.9"
thiserror = "2.0"
```

### Additive Feature Discipline

Cargo unifies features across all dependents in a workspace. **Every feature flag must be strictly additive**: enabling a feature may add capabilities or implementations, never remove methods or flip behavior incompatibly.

- **Use `dep:` syntax for optional dependencies:** Write `tls = ["dep:rustls"]` in `[features]` so Cargo does not expose an implicit `rustls` feature name by accident.
- **Avoid `default = ["std"]` leaks in libraries:** In `no_std`-capable crates, declare `#![cfg_attr(not(feature = "std"), no_std)]` and test `--no-default-features` in CI.
- **Test the feature powerset:** Run `cargo hack check --each-feature` or `--feature-powerset` on core library crates before tagging a release.

### MSRV Enforcement

Pin `rust-version` in `[workspace.package]` and run CI checks with that exact toolchain (`dtolnay/rust-toolchain` or `rustup toolchain install 1.85.0`). A dependency bump in `Cargo.lock` that raises its own `rust-version` breaks MSRV builds unless verified in CI.

### When NOT to Use Workspace-Wide Feature Flags

- **Mutually exclusive backends:** Do not model `backend-postgres` and `backend-sqlite` as Cargo features that fail to compile when both are active. Workspace feature unification enables both simultaneously when two sibling crates request different backends; expose a runtime enum or separate adapter crates instead.

---

## 4. Benchmarking with Criterion

Microbenchmarks without statistical rigor measure CPU frequency scaling and dead-code elimination rather than algorithm speed. Criterion runs warmup iterations, computes confidence intervals, and detects regressions across commits.

```rust
use criterion::{black_box, criterion_group, criterion_main, Criterion, Throughput};

fn bench_frame_parser(c: &mut Criterion) {
    let sample = b"auth-gateway|trace%20991|{\"status\":200}";
    let mut group = c.benchmark_group("frame_parsing");
    group.throughput(Throughput::Bytes(sample.len() as u64));

    group.bench_function("zero_copy_parse", |b| {
        b.iter(|| {
            let parsed = parse_frame(black_box(sample)).expect("valid frame");
            black_box(parsed);
        });
    });

    group.finish();
}

criterion_group!(benches, bench_frame_parser);
criterion_main!(benches);
```

### Avoiding Benchmark Traps

1. **Wrap both inputs and outputs in `std::hint::black_box`:** Without `black_box` on the input, LLVM constant-folds pure functions at compile time; without it on the output, LLVM eliminates the entire loop as dead code.
2. **Exclude setup from `b.iter`:** Allocate buffers and fixtures outside `b.iter`, or use `b.iter_batched` when measuring functions that consume owned inputs.
3. **Report `Throughput::Bytes` or `Throughput::Elements`:** Raw nanoseconds obscure scaling behavior; bytes/sec reveals memory-bandwidth bottlenecks immediately.

### When NOT to Use Criterion Microbenchmarks

- **I/O, network, and lock contention:** Criterion isolates single-threaded CPU throughput. Measuring database queries or async socket pools inside Criterion tests OS scheduler jitter rather than code quality; use load generators and flamegraphs (`cargo-flamegraph`, `perf`) for system-level bottlenecks.

---

## 5. Sound `unsafe` Invariants & Miri Verification

`unsafe` does not disable the borrow checker; it grants five specific powers (dereferencing raw pointers, calling `unsafe` functions, accessing `static mut`, implementing `unsafe` traits, and reading union fields) while shifting the proof burden to you.

```rust
use std::ptr::NonNull;

/// Copies `len` bytes from `src` into `dst` when regions are known non-overlapping.
///
/// # Safety
/// - `src` must be valid for reads of `len` bytes and properly aligned for `u8`.
/// - `dst` must be valid for writes of `len` bytes and properly aligned for `u8`.
/// - The memory ranges `[src, src + len)` and `[dst, dst + len)` must not overlap.
pub unsafe fn copy_disjoint_bytes(src: NonNull<u8>, dst: NonNull<u8>, len: usize) {
    // SAFETY: Caller guarantees validity, alignment, and non-overlap for `len` bytes.
    unsafe {
        std::ptr::copy_nonoverlapping(src.as_ptr(), dst.as_ptr(), len);
    }
}
```

### Mandatory `unsafe` Hygiene Rules

1. **Minimize the unsafe surface:** Wrap raw pointers in a safe module boundary so invariants cannot be violated by external callers through public fields.
2. **Document every `// SAFETY:` block:** State *which* invariant holds and *why* the preceding code establishes it—never write `// SAFETY: this is safe`.
3. **Preserve Strict Provenance:** Never cast a pointer to `usize`, do arithmetic, and cast back (`ptr as usize + offset` as `*const u8`). Use `.wrapping_add(offset)`, `.byte_add(offset)`, `.addr()`, and `.with_addr()` so Miri tracks pointer provenance.
4. **Gate with Miri:** Run `cargo +nightly miri test` in CI on all `unsafe` modules to catch out-of-bounds reads, uninitialized `MaybeUninit` reads, data races, and Stacked/Tree Borrows aliasing violations.

### When NOT to Use `unsafe`

- **Micro-optimizing bounds checks before profiling:** Safe slice iterators (`chunks_exact`, `zip`) eliminate bounds checks via LLVM loop vectorization. Reaching for `get_unchecked` without a profiler trace proving bounds checks are the bottleneck trades soundness for zero measurable gain.
- **Self-referential structs in application code:** Prefer `Pin` projections from audited crates (`pin-project-lite`) or generational indices over hand-rolled self-referential raw pointers.
