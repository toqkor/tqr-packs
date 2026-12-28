---
type: Reference
title: Rust & POSIX/Bash Blueprints — Typestate, FFI Safety, POSIX awk, Atomic Bash
description: Self-contained reference lab combining a Rust typestate + repr(transparent) + panic-safe extern "C" FFI crate with strict POSIX sh and Bash 5+ operational scripts.
tags:
- tqr
- coding
- rust
- ffi
- posix
- bash
- examples
status: stable
generated:
  by: agent:antigravity
  at: '2026-11-28T23:44:00Z'
verified:
- by: agent:antigravity
  at: '2026-11-28T23:44:00Z'
stale_after: '2027-05-28'
ccm_layer: L3
tqr_version: '2026.11.28'
---

# Rust & POSIX/Bash Blueprints

Systems-layer reference blueprints covering Rust compile-time state machines, C-ABI FFI boundaries, and portable Unix shell scripting:

- **Rust Blueprint (`Cargo.toml`, `src/lib.rs`)**:
  - `#[repr(transparent)]` `NonZeroPort` newtype enforcing valid non-zero port numbers at construction.
  - Zero-sized typestate state machine (`Channel<Disconnected>` -> `Channel<Connected>` -> `Channel<Drained>`) using `PhantomData` so invalid state transitions fail to compile.
  - Panic-safe `extern "C"` FFI entrypoint (`tqr_check_port_u16`) wrapped in `std::panic::catch_unwind` returning explicit integer status codes (`0` valid, `-1` invalid, `-2` panic caught).
- **Strict POSIX `sh` (`scripts/log_stream_audit.sh`)**:
  - Portable `#!/bin/sh` with `set -eu` and `LC_ALL=C`, zero bashisms, streaming `awk` aggregation over structured log lines.
- **Bash 5+ Batch Runner (`scripts/atomic_batch_runner.bash`)**:
  - `#!/usr/bin/env bash` with `set -euo pipefail`, `mktemp -d`, `trap` cleanup, and `flock` exclusive locking for atomic manifest generation.

## Running Tests

```bash
pytest tests/
cargo test
```
