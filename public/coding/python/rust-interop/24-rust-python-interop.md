---
type: Reference
title: Rust ↔ Python Interop with PyO3 (2026)
description: Why → Pydantic-core, Ruff, uv, ty, polars, deltalake — the highest-impact Python tools of 2025-2026 are all Python + Rust hybrids. Knowing how to write the Rust layer is a Staff-En.
tags:
- tqr
- coding
- python
- rust-interop
status: stable
generated:
  by: process:tqr-import-pipeline
  at: '2026-11-14T21:20:00Z'
verified:
- by: human:maintainer
  at: '2026-11-14T21:20:00Z'
stale_after: '2027-05-14'
ccm_layer: L3
tqr_version: 2026.11.13
---

# Rust ↔ Python Interop with PyO3 (2026)

> **Scope:** PyO3 0.28+, maturin, abi3 wheels, free-threading. Force multiplier for maintainer's Rust background.

**Why →** Pydantic-core, Ruff, uv, ty, polars, deltalake — the highest-impact Python tools of 2025-2026 are all Python + Rust hybrids. Knowing how to write the Rust layer is a Staff-Engineer-shaped skill that very few Python devs have.

---

## Current state (May 2026)

| Tool | Version |
|---|---|
| PyO3 | 0.28.3 |
| maturin | 1.7+ |
| pyo3-async-runtimes | (was pyo3-asyncio) |

**Key PyO3 0.28 changes:**
1. Renamed `gil_*` symbols → `Python::attach` instead of `Python::with_gil` (reflects free-threading).
2. **Default assumes free-threading-safe** (`#[pymodule(gil_used = false)]` is implicit; opt-out with `gil_used = true`).
3. `Py<T>` / `Bound<'py, T>` are the canonical smart pointers; `PyObject` aliases deprecated.

---

## When Rust pays off

| Scenario | Rust wins? |
|---|---|
| CPU-bound tight loops, no NumPy | **Yes** |
| Parallelism without GIL | **Yes** (PyO3 0.28 + free-threading) |
| Memory-safe FFI to C library | **Yes** |
| Sub-millisecond latency requirements | **Yes** |
| String/parsing intensive | **Often yes** (Ruff, uv) |
| Already-fast NumPy code | No — use Numba |
| Glue / IO-bound code | No — pure Python |
| Quick prototype | No — Rust costs upfront |

---

## Minimal PyO3 project

```toml
# Cargo.toml
[package]
name = "graph_solver"
version = "0.1.0"
edition = "2021"

[lib]
name = "graph_solver"
crate-type = ["cdylib"]

[dependencies]
pyo3 = { version = "0.28", features = ["extension-module", "abi3-py310"] }
```

```rust
// src/lib.rs
// Why: gil_used = false declares free-threading safety; PyO3 0.28 default
use pyo3::prelude::*;

#[pyfunction]
fn topological_sort(edges: Vec<(String, String)>) -> PyResult<Vec<String>> {
    // ... Kahn's algorithm in Rust ...
    Ok(vec![])
}

#[pymodule(gil_used = false)]
fn graph_solver(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(topological_sort, m)?)?;
    Ok(())
}
```

```toml
# pyproject.toml
[build-system]
requires = ["maturin>=1.7"]
build-backend = "maturin"

[project]
name = "graph-solver"
requires-python = ">=3.10"

[tool.maturin]
features = ["pyo3/extension-module"]
```

```bash
maturin develop          # build + install locally
maturin build --release  # build wheel
```

---

## abi3 wheels — one wheel per platform, not per Python version

```toml
# Cargo.toml dependencies
pyo3 = { version = "0.28", features = ["extension-module", "abi3-py310"] }
```

This produces a single wheel that works on Python 3.10, 3.11, 3.12, 3.13, 3.14. Trade-off: cannot use Python C API features added after 3.10.

**For free-threading:** PyO3 ships `abi3t` tags in 0.28+. Python 3.14 added the `cp314t` wheel tag.

---

## Async — pyo3-async-runtimes

```rust
// Why: tokio runtime bridged to Python asyncio
use pyo3::prelude::*;
use pyo3_async_runtimes::tokio::future_into_py;

#[pyfunction]
fn fetch_metadata<'py>(py: Python<'py>, url: String) -> PyResult<Bound<'py, PyAny>> {
    future_into_py(py, async move {
        let body = reqwest::get(&url).await
            .map_err(|e| PyErr::new::<pyo3::exceptions::PyRuntimeError, _>(e.to_string()))?
            .text().await
            .map_err(|e| PyErr::new::<pyo3::exceptions::PyRuntimeError, _>(e.to_string()))?;
        Ok(body)
    })
}
```

Then in Python: `await graph_solver.fetch_metadata("https://...")`.

---

## Free-threading safety checklist

For `gil_used = false`:
1. **No `static mut`** — use `OnceLock`, `Mutex`, or atomics.
2. **All `unsafe` blocks audited** for thread safety.
3. **No hidden global state** in third-party Rust crates.
4. **Test under free-threaded Python** (`python3.14t`) in CI.

```yaml
# .github/workflows/ci.yml
# Why: matrix free-threaded + GIL builds; catch regressions
strategy:
  matrix:
    python-version: ["3.13", "3.14", "3.14t"]
```

---

## Distribution via conda-forge

maintainer's specialty: re-wrap PyPI abi3 wheels into per-version conda packages.

```yaml
# conda-forge recipe.yaml fragment
# Why: rattler-build understands PyO3 metadata; selectors for FT variants
build:
  python_version_independent: true  # abi3 is stable across versions
requirements:
  build:
    - rust >=1.75
  host:
    - python
    - maturin
```

---

## Real-world examples to study

| Project | What to learn |
|---|---|
| **pydantic-core** | Validators, error reporting, smart pointer use |
| **ruff** | Parser, visitor pattern, async LSP |
| **uv** | Subcommand structure, CLI, async download |
| **polars** | Columnar engine, lazy evaluation, Arrow FFI |
| **deltalake-python** | FFI to existing Rust crate |
| **cryptography** | Mixed C + Rust hybrid (cautionary, complex) |

---

## Closing sections

**Lesson →** Rust is not "fast Python." It's a different model: ownership, no GC, zero-cost abstractions. The leverage is where Python's runtime overhead dominates (parsing, tight loops, parallelism). For your conda graph service's SAT/topological-sort core, a 50-line Rust function may replace 500 lines of Python and run 100× faster.

**For future →** Year 2 deliverable: contribute a small fix to pydantic-core, ruff, or uv. Walks the talk on the Rust + Python intersection.

**Automate it →** `conda-helpers/rust/maturin_release.sh` — builds abi3 wheels across all platforms via cibuildwheel + maturin in one command.

**Watch out for →**
1. Adding Rust before profiling. Measure first.
2. `gil_used = false` without auditing transitively. One unsafe shared-state crate breaks it.
3. abi3 wheels using newer-than-declared C API. The wheel will silently break on older Python.
4. Forgetting to ship debug symbols. Production crashes will be untraceable.

**Post-mortem →** When a Rust extension crashes Python: `RUST_BACKTRACE=1`, check `gil_used` annotation, verify the panic isn't unwinding into Python (use `catch_unwind`).

**Utility improvement →** `conda-helpers/rust/{maturin_release.sh, abi3_compat_check.py, free_threading_audit.py}`.

**Docs →** This playbook lives at `~/leadership/docs/reference/24-rust-python-interop.md`.
