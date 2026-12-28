---
type: Reference
title: Performance Optimization (2026)
description: Why → "Make it fast" without measurement is guesswork. The 2026 stack gives you 5+ tools that each shine for specific workloads. Picking the wrong one wastes weeks.
tags:
- tqr
- coding
- python
- performance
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

# Performance Optimization (2026)

> **Scope:** Profiling workflow, NumPy 2.x, Polars, Cython 3.2, Numba 0.65, mypyc, free-threading impact.

**Why →** "Make it fast" without measurement is guesswork. The 2026 stack gives you 5+ tools that each shine for specific workloads. Picking the wrong one wastes weeks.

---

## The profiling-first rule

**Measure before optimizing.** Always.

```bash
# Step 1: where is time going?
py-spy record -o flame.svg -- python my_script.py

# Step 2: what about memory?
memray run --output prof.bin my_script.py && memray flamegraph prof.bin

# Step 3: combined CPU+memory+GPU+async
scalene my_script.py
```

| Tool | Sweet spot | Overhead |
|---|---|---|
| `cProfile` (stdlib) | Quick CPU sample | Medium |
| **py-spy** | Production sampling; out-of-process; attach to PID | <5% |
| **memray** | Memory leaks; native + Python | Low-medium |
| **Scalene 2.5** | CPU + memory + GPU + async; AI suggestions | Low |
| `tracemalloc` (stdlib) | Track top-N allocators | Low |

---

## Optimization decision tree

```
Profile shows hot path → what's the workload?

Numerical / array ops
  ├── < 1M rows? → NumPy 2.x alone
  ├── Hot Python loop over arrays? → Numba @jit
  └── Custom dtype / SIMD? → Cython 3.2 or Rust+PyO3

DataFrame / SQL-like
  ├── < 1M rows? → pandas 2.2 + PyArrow
  └── > 1M rows? → Polars 1.x (3-10× faster)

Tight Python loop, no NumPy
  ├── Static types? → mypyc compile
  ├── Numerical? → Numba @jit(nopython=True)
  └── String/parsing? → Cython 3.2 or Rust+PyO3

Parallel CPU work
  ├── Free-threaded ecosystem ready? → Python 3.14t + threading
  └── Not ready? → multiprocessing or Rust+PyO3
```

---

## Current versions (May 2026)

| Tool | Version | Note |
|---|---|---|
| NumPy | 2.4.6 | FT-supported; x86-64-v2 baseline |
| pandas | 2.2.x | PyArrow backend; CoW default |
| Polars | 1.34+ | Rust-Arrow; lazy; multithreaded |
| Cython | 3.2.3 | `cython.pymutex`, `cython.critical_section` |
| Numba | 0.65.1 | FT support; NumPy 2.4; Python 3.14 |
| mypyc | ships with mypy 2.x | `librt` fills stdlib gaps |
| Scalene | 2.5 | AI-suggested optimizations |
| py-spy | 0.4 | Async frame unwinding |

---

## NumPy 2.x — what changed

1. **ABI break** vs 1.26. All major libs (pandas, scipy, sklearn) shipped 2.x compatibility.
2. **Free-threading wheels** (`cp314t`) shipped in 2.4.
3. **x86-64-v2 baseline** — faster SIMD by default on Linux/macOS x86.
4. `np.float_` → `np.float64`, `np.bool_` → `np.bool` cleanup.

---

## Polars vs pandas (decision)

```python
# pet-project/data/loader_polars.py
# Why: Polars lazy eval - query optimizer + multithread + memory pruning
import polars as pl

# Lazy: nothing happens until collect()
deps = (
    pl.scan_parquet("feedstock_deps_*.parquet")
    .filter(pl.col("platform") == "linux-64")
    .group_by("feedstock")
    .agg(pl.col("dependency").n_unique().alias("dep_count"))
    .sort("dep_count", descending=True)
    .collect()  # executes the optimized plan
)
```

Rule: **>1M rows → Polars**. **<1M rows + ecosystem lock-in (sklearn, statsmodels) → pandas with PyArrow backend.**

---

## Cython 3.2 — fast loops in `.pyx`

```python
# graph_solver.pyx
# Why: typed memoryview + nogil block = no Python overhead in the loop
import cython

@cython.boundscheck(False)
@cython.wraparound(False)
def transitive_closure(int[:, :] adj, int n) -> int[:, :]:
    cdef int i, j, k
    cdef int[:, :] result = adj.copy()
    with nogil:
        for k in range(n):
            for i in range(n):
                for j in range(n):
                    result[i, j] = result[i, j] or (result[i, k] and result[k, j])
    return result
```

Build via Cython, ship as `.so`. For abi3 wheels: see [24-rust-python-interop.md](../rust-interop/24-rust-python-interop.md) (similar pattern via maturin).

---

## Numba — JIT for NumPy code

```python
# Why: @njit specializes to types; first call compiles, subsequent are C-fast
from numba import njit
import numpy as np

@njit(cache=True, parallel=True)
def adjacency_matrix(edges, n):
    adj = np.zeros((n, n), dtype=np.int8)
    for src, dst in edges:
        adj[src, dst] = 1
    return adj
```

**When Numba beats Cython:** writing in pure Python idioms, NumPy-heavy.
**When Cython beats Numba:** custom data structures, non-numerical hot loops, FFI to C libs.

---

## mypyc — compile typed Python to C

```bash
# pyproject.toml: requires-python = ">=3.13"
# Why: zero code change if already strict-typed; ~4× speedup on average
pip install mypy
mypyc src/graph/core.py
```

Best for: type-strict pure Python that's CPU-bound. **No Python C-API knowledge required.** Used in production by Black, mypy itself, and several PyPI projects.

---

## Free-threading (Python 3.14t) — when it helps

| Workload | Free-threading benefit |
|---|---|
| CPU-bound, embarrassingly parallel | **Large** (vs GIL ~1 thread of work) |
| I/O-bound | Minimal (asyncio already wins) |
| GIL-light NumPy code | Small (NumPy releases GIL) |
| Heavy Python loop, no NumPy | **Large** |

Caveats:
- ~15-20% memory overhead.
- ~1-8% single-threaded slowdown.
- Many libs ship `cp314t` wheels but not all.
- **AWS Lambda doesn't enable it.**

---

## Hot path workflow (the recipe)

1. **Profile** with py-spy → identify top function.
2. **Benchmark** with pytest-benchmark — baseline numbers.
3. **Rank options** by upfront cost: Numba (lowest) → mypyc → Cython → PyO3 (highest).
4. **Try lowest-cost first**; measure.
5. **Stop** when measurement satisfies SLO. Don't optimize past the budget.

---

## Closing sections

**Lesson →** Performance work is a budget problem, not a coding problem. The 10% of code that takes 90% of time deserves Rust or Cython; the other 90% should stay pure Python for maintainability.

**For future →** When the conda graph service hits scale (>10k packages), the SAT/topological-sort core is the predicted hot path. Rewrite that in Rust+PyO3 — the rest stays Python.

**Automate it →** `conda-helpers/perf/bench_compare.py` — wraps pytest-benchmark; compares to last baseline; fails CI if regression >10%.

**Watch out for →**
1. Numba `@njit` with Python objects (str, dict). Falls back to object mode silently — no speedup.
2. Cython without `boundscheck=False` + `wraparound=False`. Hot loops half-speed.
3. Polars + dict-of-Series patterns. Use the lazy API; don't fight the optimizer.
4. Free-threading in production with deps that don't have `cp314t` wheels. Mixed-build = subtle bugs.
5. `cProfile` for async code. Use Scalene or py-spy.

**Post-mortem →** Slow endpoint? Order: 1) DB query plan (EXPLAIN ANALYZE), 2) N+1 queries, 3) Pydantic serialization, 4) actual Python code. Almost never the Python interpreter itself.

**Utility improvement →** `conda-helpers/perf/{bench_compare.py, profile_runner.py, hot_path_ranker.py}`.

**Docs →** This playbook lives at `~/leadership/docs/reference/26-performance-optimization.md`.
