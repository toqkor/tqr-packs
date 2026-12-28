---
type: Reference
title: Rust Systems Engineering Track — Changelog
description: Versioned history of guides and invariants in the Rust systems engineering track.
tags: [tqr, coding, rust, changelog]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-28T23:45:00Z" }
verified:
  - { by: "agent:antigravity", at: "2026-11-28T23:45:00Z" }
stale_after: "2027-05-29"
ccm_layer: L2
tqr_version: "2026.11.29"
---

# Rust Systems Engineering Track — Changelog

## `2026.11.29`

- **Added [04-systems-patterns-performance-and-cargo-craft.md](./04-systems-patterns-performance-and-cargo-craft.md):** Covers zero-copy parsing (`&[u8]`, `Cow`, alignment/endianness), bump arenas and generational indices (`slotmap`), Cargo workspace resolver/feature unification and MSRV checks, Criterion benchmarking (`black_box`, `Throughput::Bytes`), sound `unsafe` contracts with Strict Provenance and Miri, and explicit "When NOT to Use" boundaries.
- **Updated [README.md](./README.md) & [_index.md](./_index.md):** Registered guide `04` and bumped `tqr_version` to `2026.11.29`.

## `2026.11.28`

- **Initial Track Release:** Published `01-ownership-lifetimes-and-interior-mutability.md`, `02-idiomatic-types-traits-and-errors.md`, `03-async-concurrency-and-ffi-systems.md`, `README.md`, and `_index.md`.
