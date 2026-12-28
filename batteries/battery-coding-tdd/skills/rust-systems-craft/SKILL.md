---
type: Skill
name: rust-systems-craft
title: "Rust Systems Craft"
description: "Systems-level Rust engineering workflow covering ownership/lifetimes, Pin/Unpin, typestate and sealed traits, Tokio cancellation safety, Rayon, atomics, and #[repr(C)] FFI with Miri verification."
status: draft
tags: [tqr, skill, battery-coding-tdd]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

## 📐 TQR Concept Contract

```yaml
routing:
  when:
    [
      rust,
      ownership,
      lifetimes,
      pin,
      typestate,
      tokio,
      rayon,
      ffi,
      miri,
      unsafe,
    ]
  reads:
    - domains/coding/rust/README.md
    - domains/coding/rust/01-ownership-lifetimes-and-interior-mutability.md
    - domains/coding/rust/02-idiomatic-types-traits-and-errors.md
    - domains/coding/rust/03-async-concurrency-and-ffi-systems.md
  complements:
    - domains/coding/runbooks/secure-engineering/05-rust-security.md
    - domains/coding/python/rust-interop/24-rust-python-interop.md
  tools: [read_file, write_file, edit_file, run_command, call_mcp_tool]
  artifact: optional
```

# Skill: Rust Systems Engineering Craft

Enforces systems-grade Rust architecture: encoding invariants into types (Typestate, `#[repr(transparent)]` newtypes, Sealed Traits), respecting executor/parallelism boundaries (`tokio` vs `spawn_blocking` vs `rayon`), and verifying `unsafe` / `#[repr(C)]` FFI with `catch_unwind`, `// SAFETY:` invariants, and `cargo +nightly miri test`.

## ⚡ Core Checklist & `tqr` Integration

1. **Ownership & Interior Mutability:** Use disjoint field borrows and NLL before reaching for `RefCell`. Use `Cell` for `Copy` counters, `OnceLock` for lazy globals, and `Cow<'a, T>` only when the borrowed fast path dominates. Avoid `PhantomPinned` unless building an intrusive/self-referential primitive.
2. **Type & Error Architecture:** Replace boolean state flags with Typestate (`Session<Unverified>` -> `Session<Verified>`). Seal public traits (`sealed::Sealed`) to preserve semver. Use `thiserror` in libraries and `anyhow` only in binaries/CLIs.
3. **Async & Parallelism:** Never block a `tokio` worker thread; offload sync I/O to `spawn_blocking` and CPU work to `rayon`. Verify `tokio::select!` branches for cancellation safety, and use bounded channels (`mpsc::channel(N)`) for backpressure.
4. **FFI & `unsafe`:** Annotate every `unsafe` block with `// SAFETY:`, wrap `extern "C"` entry points in `std::panic::catch_unwind`, validate null/alignment, and run `cargo +nightly miri test`.

```python
from tqr import TQRClient

client = TQRClient()
lexicon = client.batteries.run("cs-se-lexicon", text="Pin Unpin Typestate tokio select cancellation safety Miri")
```

```bash
# Audit Rust systems terminology and verify crate hygiene
tqr battery run cs-se-lexicon --text domains/coding/rust/03-async-concurrency-and-ffi-systems.md --json
cargo clippy --all-targets -- -D warnings
cargo +nightly miri test
```

## Decision Matrix: Choosing the Right Tool

| Problem | Reach For | Avoid |
| :--- | :--- | :--- |
| Compile-time state invariants | Typestate (`PhantomData<State>`) | Runtime `is_ready: bool` flags |
| Heterogeneous plugin trait | `&dyn Trait` / `Box<dyn Trait>` | Monomorphizing `impl Trait` everywhere |
| Blocking `std::fs` in async | `tokio::task::spawn_blocking` | Running sync syscalls on async worker |
| CPU-bound parallel loop | `rayon::par_iter` + `oneshot` | Spawning 1,000 Tokio tasks for math |
| Shared `unsafe` pointer arithmetic | Pure-Rust unit tests + `cargo miri test` | Testing only through C integration |
