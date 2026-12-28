---
type: Reference
title: Rust Systems Engineering — Subtopic Index
description: Quick-lookup index for Rust ownership, lifetimes, type/trait design, async concurrency, and FFI safety guides.
tags: [tqr, coding, rust, index]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-28T21:00:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-28T21:00:00Z" }
stale_after: "2027-05-28"
ccm_layer: L2
tqr_version: "2026.11.29"
---

# Rust Systems Engineering — Index

| Guide | Core Topics | Primary Failure Mode Prevented |
| :--- | :--- | :--- |
| [01-ownership-lifetimes-and-interior-mutability.md](./01-ownership-lifetimes-and-interior-mutability.md) | Move semantics, aliasing XOR mutability, NLL, HRTB `for<'a>`, `PhantomData`/dropck, `Pin`/`Unpin`, `Cell`/`RefCell`/`OnceLock`/`Mutex`, `Cow<'a, T>` | Borrow-checker fights, `RefCell` runtime panics, unsound self-referential moves, dangling dropck |
| [02-idiomatic-types-traits-and-errors.md](./02-idiomatic-types-traits-and-errors.md) | Typestate, Newtype (`#[repr(transparent)]`), Sealed Traits, `From`/`TryFrom`/`AsRef`/`Borrow`, `impl Trait` vs `dyn Trait`, iterators, `thiserror` vs `anyhow` | Invalid state transitions at runtime, accidental breaking API changes, binary bloat vs vtable overhead |
| [03-async-concurrency-and-ffi-systems.md](./03-async-concurrency-and-ffi-systems.md) | `Future::poll`, `tokio::select!` cancellation safety, `spawn_blocking`, bounded channels, `rayon`, atomics/`Ordering`, `&[u8]`/`Bytes`, `#[repr(C)]` FFI + `catch_unwind` + Miri | Executor starvation, dropped half-frames in `select!`, unbounded OOM queues, FFI unwind UB |
| [04-systems-patterns-performance-and-cargo-craft.md](./04-systems-patterns-performance-and-cargo-craft.md) | Zero-copy `&[u8]`/`Cow`, bump arenas & generational indices, Cargo workspaces/features/MSRV, Criterion `black_box`, Strict Provenance `unsafe` + Miri | Per-line heap allocations, `Rc<RefCell>` graph panics, non-additive feature breakage, dead-code-eliminated benchmarks, provenance UB |

## Related Corpus Links

- **Security & Supply Chain:** [Stage 5 — Rust Security](../runbooks/secure-engineering/05-rust-security.md)
- **Python Native Extensions:** [Rust ↔ Python Interop with PyO3](../python/rust-interop/24-rust-python-interop.md)
- **Operational Skill:** `rust-systems-craft`
