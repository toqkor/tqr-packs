---
type: Reference
title: Rust Systems Engineering Track
description: Systems-level Rust engineering guides covering ownership, lifetimes, interior mutability, idiomatic type/trait design, async concurrency, and FFI safety.
tags: [tqr, coding, rust, systems, concurrency, ffi]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-28T21:00:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-28T21:00:00Z" }
stale_after: "2027-05-28"
ccm_layer: L2
tqr_version: "2026.11.29"
---

# Rust Systems Engineering Track

> **Why this track exists:** Knowing Rust syntax is not enough when the borrow checker rejects a self-referential struct, `tokio::select!` silently drops half a message, or an FFI panic unwinds across a C ABI boundary into undefined behavior. This track covers the systems mechanics that separate compiling code from production-grade Rust.

## Scope & Complements

This track focuses on **language semantics, type-system architecture, async runtime mechanics, and C-ABI boundaries**. It intentionally complements—without duplicating—existing corpus guides:

| Existing Guide | What It Covers | Link |
| :--- | :--- | :--- |
| **Supply Chain & Safe Rust Security** | `cargo-audit`, `cargo-deny`, `cargo-vet`, integer overflow/DoS, `secrecy`/`zeroize` | [05-rust-security.md](../runbooks/secure-engineering/05-rust-security.md) |
| **Rust ↔ Python Interop (PyO3)** | `PyO3 0.28+`, `maturin`, `abi3` wheels, free-threading `gil_used = false` | [24-rust-python-interop.md](../python/rust-interop/24-rust-python-interop.md) |

## Track Map

1. **[01-ownership-lifetimes-and-interior-mutability.md](./01-ownership-lifetimes-and-interior-mutability.md)** — Move semantics, aliasing XOR mutability, NLL, HRTB (`for<'a>`), `PhantomData` and drop check, `Pin`/`Unpin`, `Cell`/`RefCell`/`OnceLock`/`Mutex`, and `Cow<'a, T>`.
2. **[02-idiomatic-types-traits-and-errors.md](./02-idiomatic-types-traits-and-errors.md)** — Typestate pattern, Newtype with `#[repr(transparent)]`, Sealed Traits, `From`/`TryFrom`/`AsRef`/`Borrow`, `impl Trait` vs `dyn Trait` object safety, zero-cost iterators, and `thiserror` vs `anyhow`.
3. **[03-async-concurrency-and-ffi-systems.md](./03-async-concurrency-and-ffi-systems.md)** — `Future::poll` state machines, `tokio::select!` cancellation safety, `spawn_blocking`, bounded channels, `rayon` work-stealing, atomics & `Ordering`, zero-copy `&[u8]`/`Bytes`, and `#[repr(C)]` FFI with `catch_unwind`, `// SAFETY:`, and `cargo miri test`.
4. **[04-systems-patterns-performance-and-cargo-craft.md](./04-systems-patterns-performance-and-cargo-craft.md)** — Zero-copy parsing (`&[u8]`/`Cow`), bump arenas and generational indices, Cargo workspaces/additive features/MSRV, Criterion benchmarking, sound `unsafe` invariants with Strict Provenance & Miri, and "When NOT to Use" boundaries.

See [_index.md](./_index.md) for the quick-lookup index, [CHANGELOG.md](./CHANGELOG.md) for release history, and `rust-systems-craft` for the operational skill.
