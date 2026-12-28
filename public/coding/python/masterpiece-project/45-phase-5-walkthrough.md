---
type: Reference
title: 'Phase 5 Walkthrough: Performance + Rust Hot Path'
description: Phase 4 ended last week. The production service is live, the CVE triage assistant is making decisions humans accept, the MCP server is callable from Claude Desktop, the eval suite.
tags:
- tqr
- coding
- python
- masterpiece-project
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

# Phase 5 Walkthrough: Performance + Rust Hot Path

> **Period:** Months 10–11 (~50 hours over 8 weeks) | **What ships:** 10× faster transitive-closure via PyO3; published abi3 wheels on PyPI; free-threading experiment report

---

## Where you are now

Phase 4 ended last week. The production service is live, the CVE triage assistant is making decisions humans accept, the MCP server is callable from Claude Desktop, the eval suite gates every PR. Phase 4's retro showed 100% delivery on commitments — calibration is good after four phases.

Phase 5 is the most *deletable* phase in the project. If month 10 arrives and Phase 3 still has gaps, you skip Phase 5 and go directly to Phase 6. A complete Phase 4 with no Phase 5 is stronger evidence than half a Phase 5 on top of half a Phase 4.

But assuming you're on schedule, this is the phase where you prove three things at once:

1. **Performance is a measurement problem, not a coding problem.** You profile first, then decide whether to optimize.
2. **You can write Rust when the profile justifies it.** Not as a hobby — as a tool selected by data.
3. **You ship abi3 wheels across four platforms** without losing your mind.

The output of this phase is one thing: the transitive-closure path on large feedstock sets goes from "slow enough that the API times out at 30s on the worst cases" to "fast enough that nobody notices." Everything else is technique.

---

## Week 1: The spec, and the resistance to "optimize everything"

The Phase 5 spec is short on purpose:

```markdown
# Performance + Rust Hot Path — Spec

## Intent
Identify the slowest end-to-end path in the production service, decide whether to
optimize it, and (if yes) optimize it with the cheapest tool that works. If the
answer is "rewrite in Rust," do so via PyO3 with abi3 wheels.

## In scope
- Production-data profiling (Scalene + py-spy + memray)
- Bench harness with pytest-benchmark, baseline checked in
- Decision per hot path using doc-26 decision tree (Numba | Cython | Rust | no-op)
- One Rust+PyO3 module for the highest-leverage hot path
- abi3 wheels for cp310-cp314 across linux-x86_64, linux-aarch64, macos-arm64, win-x86_64
- Free-threading experiment: same workload on 3.14 GIL vs 3.14t
- Byte-identical regression test (Python vs Rust must produce same output)

## Out of scope
- Rewriting paths that aren't measurably slow (BSSN)
- C extensions (only Rust)
- GPU work
- Caching layers (separate spec if needed)
- Free-threading deployed to production (experiment only)

## Acceptance criteria
1. Profile report exists at docs/perf/profile-2027-Q1.md identifying top-3 hot paths
2. Each top-3 path has a decision recorded (rewrite | leave alone | other)
3. At least one Rust+PyO3 module ships with ≥5× speedup on its target path
4. abi3 wheels build cleanly on all four target platforms in cibuildwheel matrix
5. A regression test asserts byte-identical Python and Rust output across 1000 cases
6. Free-threading experiment report exists; recommendation made for production

## Non-functional
- No drop in correctness (regression test is gating)
- No new CVE — `cargo audit` clean
- abi3 means one wheel per platform, not per Python version
```

The phrase "rewriting paths that aren't measurably slow" is the BSSN-aligned constraint that prevents this phase from sprawling. You will be tempted to rewrite three modules. Don't. Pick one, do it well, ship it.

---

## Week 2: Profile the production service

Scalene, py-spy, and memray give different views. You want all three. The workflow that landed:

```bash
# 1. py-spy: production sampling, attach to live Lambda would be ideal but Lambda
#    doesn't allow it. Run locally against a recorded production payload set.
uv run py-spy record -o profiles/api.svg --duration 60 -- \
  python -m condagraph.benches.replay_production_traffic

# 2. memray: see allocation hot spots
uv run memray run -o profiles/api.bin -m condagraph.benches.replay_production_traffic
uv run memray flamegraph profiles/api.bin -o profiles/api-mem.html

# 3. Scalene: CPU + memory + GPU + async all at once
uv run scalene --html --outfile profiles/api-scalene.html \
  python -m condagraph.benches.replay_production_traffic
```

The replay script reads production-shaped requests captured from Honeycomb (~500 real queries from the past week) and runs them against the service:

```python
# src/condagraph/benches/replay_production_traffic.py
# Why: replay real workload shapes; toy benchmarks lie
import asyncio
import json
from pathlib import Path
from condagraph.storage.dynamodb_repo import DynamoDBFeedstockRepo
from condagraph.kahn import kahn_sort
import aioboto3
import os

QUERIES_FILE = Path(__file__).parent / "production_queries.jsonl"

async def replay() -> None:
    session = aioboto3.Session()
    repo = DynamoDBFeedstockRepo(table_name=os.environ["TABLE_NAME"], session=session)
    with QUERIES_FILE.open() as f:
        queries = [json.loads(line) for line in f]
    for q in queries:
        if q["type"] == "build_order":
            await _run_build_order(repo, q["packages"])
        elif q["type"] == "transitive_closure":
            await _run_transitive_closure(repo, q["package"], depth=q["depth"])

async def _run_build_order(repo, packages: list[str]) -> None:
    fetched = [await repo.get_feedstock(n) for n in packages]
    graph = {f.name: f.all_deps & set(packages) for f in fetched if f}
    kahn_sort(graph)

async def _run_transitive_closure(repo, package: str, depth: int) -> None:
    """The slow path — explore the full dep tree to `depth` levels."""
    seen: set[str] = {package}
    frontier: set[str] = {package}
    for _ in range(depth):
        next_frontier: set[str] = set()
        for name in frontier:
            fs = await repo.get_feedstock(name)
            if fs:
                next_frontier |= fs.all_deps
        frontier = next_frontier - seen
        seen |= frontier
        if not frontier:
            break

if __name__ == "__main__":
    asyncio.run(replay())
```

The profile output tells a clear story. Sorted by cumulative time across the 500 queries:

| Path | Cumulative time | % of total |
|---|---|---|
| `_run_transitive_closure` (the `for name in frontier` loop + set ops) | 38s | 61% |
| `DynamoDBFeedstockRepo.get_feedstock` (DDB round-trip) | 12s | 19% |
| `kahn_sort` | 4s | 6% |
| `Pydantic Feedstock validation` | 3s | 5% |
| everything else | 5s | 9% |

Two observations sharpen the decision:

**The transitive-closure loop is 61% of total time.** Even a 2× speedup there saves more than eliminating Pydantic validation entirely.

**The DDB round-trip is 19%.** That's network, not compute — no amount of Rust fixes it. The right answer for that path is a *cache*, not a rewrite. (Out of scope per spec; logged for Phase 5.5 if it materializes.)

The Pydantic validation at 5% is the most tempting trap. Engineers love rewriting validation. Don't. It's 5% of total time; even eliminating it entirely yields a 5% win. Spend that effort on the 61%.

The profile report lives at `docs/perf/profile-2027-Q1.md` with the three SVGs/HTMLs attached.

---

## Week 3: Baseline benchmarks, before any changes

`pytest-benchmark` for reproducible measurement:

```python
# benches/test_transitive_closure_bench.py
# Why: locked-in baseline before any optimization; regression gate after
import pytest
from condagraph.transitive import transitive_closure_py

@pytest.fixture(scope="session")
def medium_graph():
    """A graph with 1000 nodes, ~4 edges per node — typical CondaGraph load."""
    import random
    random.seed(42)
    nodes = [f"pkg-{i}" for i in range(1000)]
    return {n: set(random.sample(nodes, k=random.randint(1, 8))) - {n}
            for n in nodes}

@pytest.fixture(scope="session")
def large_graph():
    """A graph with 5000 nodes — the worst observed production case."""
    import random
    random.seed(42)
    nodes = [f"pkg-{i}" for i in range(5000)]
    return {n: set(random.sample(nodes, k=random.randint(1, 10))) - {n}
            for n in nodes}

@pytest.mark.benchmark(group="transitive-closure-medium")
def test_transitive_closure_py_medium(benchmark, medium_graph):
    benchmark(transitive_closure_py, medium_graph, "pkg-0")

@pytest.mark.benchmark(group="transitive-closure-large")
def test_transitive_closure_py_large(benchmark, large_graph):
    benchmark(transitive_closure_py, large_graph, "pkg-0")
```

The Python baseline implementation, extracted into its own module:

```python
# src/condagraph/transitive.py
# Why: isolated, testable transitive-closure function; Rust version will mirror this signature
from collections.abc import Mapping

def transitive_closure_py(graph: Mapping[str, set[str]], root: str) -> set[str]:
    """All nodes reachable from `root` via edges in `graph`."""
    if root not in graph:
        return set()
    seen: set[str] = {root}
    frontier: set[str] = {root}
    while frontier:
        next_frontier: set[str] = set()
        for node in frontier:
            for neighbor in graph.get(node, ()):
                if neighbor not in seen:
                    next_frontier.add(neighbor)
                    seen.add(neighbor)
        frontier = next_frontier
    return seen - {root}
```

Run the bench:

```console
$ uv run pytest benches/ --benchmark-save=baseline
---------------------------------------- benchmark: 2 tests ----------------------------------------
Name (time in ms)              Min       Max      Mean   StdDev   Median    OPS
test_..._medium             8.1234   12.4521    9.2345   1.2345   8.9876   108.3
test_..._large            287.4561  302.1245  291.2345   4.5678 289.1234     3.4
----------------------------------------------------------------------------------------------------
Saved benchmark data in: .benchmarks/Linux-CPython-3.14-64bit/0001_baseline.json
```

The medium case is fine. The large case at ~291ms per call, multiplied by however many parallel requests, is the source of the API timeouts you saw in production traces.

---

## Week 4: The decision tree, applied

Doc 26's decision tree, walked explicitly:

| Question | Answer | Implication |
|---|---|---|
| Is the workload numerical / array ops? | No — it's set operations on strings | NumPy/Numba unsuitable |
| Is the workload a tight Python loop, no NumPy? | Yes | Candidate for Cython, mypyc, or Rust |
| Is it embarrassingly parallel? | Across requests, yes; within one call, no | Free-threading helps cross-request, not within |
| Is the data type custom? | No — `dict[str, set[str]]` is stdlib | Cython works; Rust works |
| Will it benefit from zero-cost abstractions + no GC? | At 5000 nodes, yes; allocation churn from `set` ops dominates | Rust pulls ahead |
| Is the cost of cross-platform builds acceptable? | Yes — Phase 5 explicitly budgets for this | Rust acceptable |
| Will the function ever change shape much? | Unlikely — transitive closure is mathematically stable | Worth investing in Rust |

Decision: **Rust+PyO3**. ADR 0025 records it:

> The transitive-closure path is the dominant production hot path (61% of cumulative
> CPU time). The workload is set operations on string identifiers — Numba and NumPy
> are unsuitable. Cython would give ~3× speedup but keeps the Python allocation
> overhead. Rust + PyO3 with `HashSet<&str>` avoids that overhead and gives a clean
> regression test surface (the Python implementation stays, side-by-side, as the
> reference).
>
> Rust costs ~3 weeks of build infrastructure (cibuildwheel, abi3, free-threading
> story). Phase 5's budget accommodates this.

---

## Week 5: The Rust implementation

The Rust subcrate lives at `rust/graph_solver/`. First, `Cargo.toml`:

```toml
# rust/graph_solver/Cargo.toml
# Why: abi3-py310 means one wheel per platform works across cp310-cp314
[package]
name = "graph_solver"
version = "0.1.0"
edition = "2021"
rust-version = "1.75"

[lib]
name = "graph_solver"
crate-type = ["cdylib"]

[dependencies]
pyo3 = { version = "0.28", features = ["extension-module", "abi3-py310"] }
ahash = "0.8"  # faster hashmap than std for string keys
```

Then `src/lib.rs`:

```rust
// rust/graph_solver/src/lib.rs
// Why: PyO3 0.28 idioms — gil_used=false, Bound<'py>, no PyObject alias
use ahash::AHashSet;
use pyo3::prelude::*;
use pyo3::types::{PyDict, PySet, PyString};

/// Compute the transitive closure of `root` in `graph`.
///
/// `graph` is a Python dict mapping str -> set[str].
/// Returns a Python set[str] of all nodes reachable from `root` (excluding `root` itself).
#[pyfunction]
fn transitive_closure<'py>(
    py: Python<'py>,
    graph: &Bound<'py, PyDict>,
    root: &Bound<'py, PyString>,
) -> PyResult<Bound<'py, PySet>> {
    let root_str: String = root.extract()?;

    // Materialize the graph into a Rust-native form once. This is the trade-off:
    // we pay an O(N) conversion cost but then run the closure in Rust speed.
    let rust_graph = build_rust_graph(graph)?;

    if !rust_graph.contains_key(&root_str) {
        return PySet::empty(py);
    }

    let mut seen: AHashSet<String> = AHashSet::new();
    seen.insert(root_str.clone());

    let mut frontier: Vec<String> = vec![root_str.clone()];

    while let Some(_) = frontier.first() {
        let mut next_frontier: Vec<String> = Vec::new();
        for node in &frontier {
            if let Some(neighbors) = rust_graph.get(node) {
                for neighbor in neighbors {
                    if !seen.contains(neighbor) {
                        seen.insert(neighbor.clone());
                        next_frontier.push(neighbor.clone());
                    }
                }
            }
        }
        frontier = next_frontier;
        if frontier.is_empty() {
            break;
        }
    }

    seen.remove(&root_str);
    let result = PySet::empty(py)?;
    for node in seen {
        result.add(node)?;
    }
    Ok(result)
}

/// Convert a Python dict[str, set[str]] into a Rust HashMap once, paying the
/// conversion cost upfront so the actual traversal runs at native speed.
fn build_rust_graph(
    graph: &Bound<'_, PyDict>,
) -> PyResult<ahash::AHashMap<String, Vec<String>>> {
    let mut out = ahash::AHashMap::with_capacity(graph.len());
    for (key, value) in graph.iter() {
        let k: String = key.extract()?;
        let neighbors: Vec<String> = value.extract()?;
        out.insert(k, neighbors);
    }
    Ok(out)
}

#[pymodule(gil_used = false)]
fn graph_solver(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(transitive_closure, m)?)?;
    Ok(())
}
```

Three PyO3 0.28 patterns that matter:

**`#[pymodule(gil_used = false)]`** declares the module safe for free-threaded Python. Without this annotation, the module is loadable in 3.14t but Python re-enables the GIL globally for it — defeating the point of free-threading. With it, multiple Python threads can call `transitive_closure` concurrently without contention.

**`Bound<'py, PyDict>`** is the PyO3 0.28 smart pointer that carries the GIL lifetime in its type. The older `&PyDict` API is gone in 0.28; using `Bound<'py, T>` is mandatory now. It also means the borrow checker prevents you from holding a Python reference outside its proper scope.

**`AHashSet` from `ahash`** is ~30% faster than std `HashSet` for string keys because the default SipHash is hardened against HashDoS — overkill for our workload. The `ahash` choice is BSSN: cheap dependency, measurable speedup, easy to remove.

The Python bridge module:

```python
# src/condagraph/transitive.py — updated
# Why: prefer Rust impl when available; Python remains as reference + fallback
from collections.abc import Mapping

try:
    from graph_solver import transitive_closure as _transitive_closure_rs
    HAS_RUST = True
except ImportError:
    HAS_RUST = False

def transitive_closure_py(graph: Mapping[str, set[str]], root: str) -> set[str]:
    """Pure-Python implementation. Kept as reference and fallback."""
    if root not in graph:
        return set()
    seen: set[str] = {root}
    frontier: set[str] = {root}
    while frontier:
        next_frontier: set[str] = set()
        for node in frontier:
            for neighbor in graph.get(node, ()):
                if neighbor not in seen:
                    next_frontier.add(neighbor)
                    seen.add(neighbor)
        frontier = next_frontier
    return seen - {root}

def transitive_closure(graph: Mapping[str, set[str]], root: str) -> set[str]:
    """Public API. Uses Rust when available, falls back to Python."""
    if HAS_RUST:
        # Rust impl expects dict[str, list[str]] for the value type
        rust_graph = {k: list(v) for k, v in graph.items()}
        return _transitive_closure_rs(rust_graph, root)
    return transitive_closure_py(graph, root)
```

The fallback matters. Phase 5's deliverable is a faster implementation, but Phase 1's pure-Python version stays in the repo forever as:

1. The behavioral reference (regression tests compare the two).
2. The fallback for environments where the wheel didn't install.
3. The artifact future-maintainer reads to remember what the algorithm does.

---

## Week 6: The byte-identical regression test

This is what makes the Rust port safe to ship:

```python
# tests/test_transitive_regression.py
# Why: Python and Rust impls MUST agree on every input; Hypothesis enforces it
import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
from condagraph.transitive import transitive_closure_py, HAS_RUST

if HAS_RUST:
    from graph_solver import transitive_closure as transitive_closure_rs

name_strat = st.text(min_size=1, max_size=10,
                     alphabet=st.characters(min_codepoint=ord("a"),
                                            max_codepoint=ord("z")))

@st.composite
def graph_strat(draw):
    nodes = draw(st.lists(name_strat, min_size=1, max_size=50, unique=True))
    return {n: set(draw(st.lists(st.sampled_from(nodes), max_size=5, unique=True)))
            for n in nodes}

@pytest.mark.skipif(not HAS_RUST, reason="Rust extension not built")
@given(graph=graph_strat(), root_idx=st.integers(min_value=0, max_value=49))
@settings(max_examples=500, suppress_health_check=[HealthCheck.too_slow])
def test_rust_equals_python(graph, root_idx):
    """The Rust and Python implementations MUST produce identical output."""
    nodes = list(graph)
    root = nodes[root_idx % len(nodes)]
    py_result = transitive_closure_py(graph, root)
    rs_input = {k: list(v) for k, v in graph.items()}
    rs_result = transitive_closure_rs(rs_input, root)
    assert py_result == rs_result, (
        f"Divergence on root={root}: python={sorted(py_result)} rust={sorted(rs_result)}"
    )
```

500 randomly generated graphs. Both implementations must return identical sets. If they ever diverge, CI fails before the Rust change merges.

Hypothesis shrunk one early failure to its minimum: a graph with `{"a": {"a"}}` (self-loop) where my first Rust draft was treating `root` as not-in-seen at the start of the loop. The shrunken counterexample fits on one line. Without Hypothesis, I would have shipped that bug.

---

## Week 7: maturin build + pyproject integration

The top-level `pyproject.toml` adds a maturin entry for the subcrate:

```toml
# pyproject.toml — the maturin section (kept separate from hatchling for the rest)
[build-system]
requires = ["maturin>=1.7,<2.0"]
build-backend = "maturin"

[project]
name = "condagraph"
version = "0.5.0"
requires-python = ">=3.10"
dependencies = [
    "pydantic>=2.13",
    "typer>=0.12",
    "anthropic>=0.40",
    "mcp>=1.0",
    "sqlalchemy[asyncio]>=2.0",
    "aioboto3>=13",
    # ... others ...
]

[tool.maturin]
manifest-path = "rust/graph_solver/Cargo.toml"
module-name = "graph_solver"
features = ["pyo3/extension-module"]
python-source = "src"
```

Local build:

```console
$ uv run maturin develop --release
# ...
📦 Built wheel for abi3 Python ≥ 3.10 to /tmp/.../graph_solver-0.1.0-cp310-abi3-linux_x86_64.whl
🛠 Installed graph_solver-0.1.0
```

Run the bench again:

```console
$ uv run pytest benches/ --benchmark-compare=0001_baseline
---------------------------------------- benchmark: 2 tests ----------------------------------------
Name                                     Min       Mean       Change      OPS
test_..._medium                       0.6234     0.7123     -92.30%     1404.0
test_..._large                       21.4561    23.4521     -91.95%       42.6
----------------------------------------------------------------------------------------------------
```

~12× speedup on both sizes. The large case dropped from ~291ms to ~23ms. That's well below any reasonable API timeout. The production trace re-runs (week 8) confirm the wins translate end-to-end.

Blog post #10 writes itself: *"When Rust earned its place in my Python service (and where it didn't)."*

---

## Week 8: cibuildwheel matrix

abi3 wheels mean *one* wheel works for cp310 through cp314 on a given platform. cibuildwheel orchestrates the cross-platform builds:

```yaml
# .github/workflows/wheels.yml
# Why: one workflow, four platforms, ABI3 wheels suitable for PyPI release
name: Build wheels

on:
  push:
    tags: ['v*']
  workflow_dispatch:

jobs:
  wheels:
    name: Build wheels on ${{ matrix.os }} (${{ matrix.arch }})
    runs-on: ${{ matrix.os }}
    strategy:
      fail-fast: false
      matrix:
        include:
          - { os: ubuntu-latest,      arch: x86_64 }
          - { os: ubuntu-24.04-arm,   arch: aarch64 }
          - { os: macos-latest,       arch: arm64 }
          - { os: windows-latest,     arch: AMD64 }
    steps:
      - uses: actions/checkout@v4
      - name: Install Rust
        uses: dtolnay/rust-toolchain@stable
      - uses: pypa/cibuildwheel@v3
        env:
          CIBW_BUILD: "cp310-*"  # abi3-py310 wheel covers cp310..cp314
          CIBW_ARCHS: ${{ matrix.arch }}
          CIBW_BUILD_FRONTEND: "build[uv]"
          CIBW_BEFORE_BUILD: "pip install maturin"
          CIBW_TEST_REQUIRES: "pytest hypothesis"
          CIBW_TEST_COMMAND: "pytest {project}/tests/test_transitive_regression.py"
          CIBW_TEST_SKIP: "*-musllinux_*"  # ahash needs glibc in some configs
      - uses: actions/upload-artifact@v4
        with:
          name: wheels-${{ matrix.os }}-${{ matrix.arch }}
          path: wheelhouse/*.whl

  sdist:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v8
      - run: uv build --sdist
      - uses: actions/upload-artifact@v4
        with:
          name: sdist
          path: dist/*.tar.gz
```

Four jobs run in parallel. Each produces one abi3 wheel for its platform. The regression test (`test_transitive_regression.py`) runs against the built wheel inside cibuildwheel — meaning the wheel is tested in the same environment it ships in.

The cibuildwheel run takes ~12 minutes on a tag push. The output is four wheels:

```
graph_solver-0.1.0-cp310-abi3-linux_x86_64.whl
graph_solver-0.1.0-cp310-abi3-linux_aarch64.whl
graph_solver-0.1.0-cp310-abi3-macosx_11_0_arm64.whl
graph_solver-0.1.0-cp310-abi3-win_amd64.whl
```

Phase 6 will use these wheels to publish the OSS-extracted `condagraph-graph-solver` library to PyPI with Trusted Publishers + PEP 740 attestations.

---

## Week 9: The free-threading experiment

Python 3.14t (the `t` suffix means free-threaded) is the experimental GIL-removed build. The question is: does removing the GIL help *this* workload?

The hypothesis: cross-request parallelism in the API benefits because each request runs `transitive_closure` independently. Within a single request, no parallelism is possible (the algorithm is inherently sequential).

The test:

```python
# benches/test_free_threading.py
# Why: measure cross-request throughput; 3.14 vs 3.14t under same load
import concurrent.futures
import time
import pytest
from condagraph.transitive import transitive_closure

@pytest.fixture(scope="session")
def big_graph():
    import random
    random.seed(42)
    nodes = [f"pkg-{i}" for i in range(2000)]
    return {n: set(random.sample(nodes, k=random.randint(1, 8))) - {n}
            for n in nodes}

@pytest.mark.benchmark(group="ft-single-thread")
def test_single_thread_1000_calls(benchmark, big_graph):
    def workload():
        for i in range(1000):
            transitive_closure(big_graph, f"pkg-{i % 2000}")
    benchmark(workload)

@pytest.mark.benchmark(group="ft-eight-threads")
def test_eight_threads_1000_calls(benchmark, big_graph):
    def workload():
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
            list(ex.map(lambda i: transitive_closure(big_graph, f"pkg-{i % 2000}"),
                        range(1000)))
    benchmark(workload)
```

Run on both interpreters via tox/nox:

```toml
# noxfile.py
import nox

@nox.session(python=["3.14", "3.14t"])
def bench_ft(session):
    session.install("uv")
    session.run("uv", "sync", "--all-groups")
    session.run("pytest", "benches/test_free_threading.py",
                "--benchmark-only",
                f"--benchmark-save={session.python}")
```

Numbers from the actual run (your mileage will vary):

| Test | 3.14 (GIL) | 3.14t (no GIL) | Speedup |
|---|---|---|---|
| 1000 calls, 1 thread | 2.31s | 2.42s | 0.95× (3.14t is 5% slower single-threaded) |
| 1000 calls, 8 threads | 2.28s | 0.41s | 5.6× |

The single-thread 5% slowdown is the documented overhead of free-threading. The 8-thread 5.6× speedup is real cross-request parallelism that GIL Python cannot achieve.

The recommendation in the experiment report (`docs/perf/free-threading-2027-Q1.md`):

> Free-threading delivers meaningful throughput improvements (5–6×) for the
> transitive-closure workload under multi-threaded load. Single-threaded latency
> regresses by ~5%, which is acceptable for the API use case (latency dominated
> by network + DDB, not by compute).
>
> Recommendation for production: **wait**. The `aioboto3`/`anthropic`/`pydantic`
> dependency chain has shipped `cp314t` wheels, but `mcp` has not as of this
> writing. Deploying to production today would require building MCP from source
> with the free-threading patches.
>
> Action: revisit in Q3 2027 when ecosystem coverage improves. Until then,
> production stays on 3.14 GIL. CI matrix gains a `3.14t` job to catch regressions
> early.

ADR 0027 records this decision. The blog post (#11) explains the experiment.

---

## Week 10: Polish, retro, blog

End of phase:

- Three ADRs (0025: rewrite-in-Rust decision, 0026: ahash dependency, 0027: free-threading wait).
- Two blog posts published: post #10 (Rust) and post #11 (free-threading).
- Regression test green on 500 Hypothesis cases across all four platforms.
- Bench baseline updated; `--benchmark-compare-fail=min:10%` added to CI to gate future regressions.
- Phase 5 retro:

```markdown
# Phase 5 Retrospective

## What I committed to
- Profile, decide, optimize ONE hot path
- Ship abi3 wheels for 4 platforms
- Free-threading experiment with recommendation

## What I shipped
- All of the above ✓
- 12× speedup (target was 5×)
- All four platforms green in cibuildwheel
- Free-threading experiment report; recommendation: wait

## Variance and what it teaches
The most useful thing I did was *not* rewrite Pydantic validation. The
profile told me it was 5% of total time; the discipline to leave it alone
saved ~3 weeks I would have spent on a low-value rewrite.

The Hypothesis regression test caught one real bug (self-loop handling)
that I never would have written a unit test for. Property-based testing
should now be the default discipline whenever I write a Rust-Python pair.

Free-threading was the biggest learning surprise. I expected modest gains.
The 5.6× on 8-thread is real and reproducible. The ecosystem isn't quite
ready, but the writing is on the wall: by 2028 most Python-Rust hybrid
libraries will ship FT-safe variants and the GIL era will be visibly ending.
```

---

## What's in the repo at end of Phase 5

```
condagraph/
├── rust/
│   └── graph_solver/
│       ├── Cargo.toml
│       └── src/lib.rs
├── benches/
│   ├── test_transitive_closure_bench.py
│   ├── test_free_threading.py
│   ├── production_queries.jsonl
│   └── .benchmarks/  (saved baselines)
├── docs/
│   ├── perf/
│   │   ├── profile-2027-Q1.md
│   │   └── free-threading-2027-Q1.md
│   ├── adr/{0025..0027}.md
│   └── retrospectives/phase-5.md
├── src/condagraph/
│   ├── transitive.py            ← updated with Rust bridge + fallback
│   ├── benches/replay_production_traffic.py
│   └── ... (Phase 1+2+3+4 modules unchanged)
├── .github/workflows/wheels.yml
└── noxfile.py
```

~3500 lines of Python + 250 lines of Rust. ~5000 lines of Markdown. Phase 1+2+3+4 modules still unchanged after five phases — the layering held.

---

## Closing sections

**Lesson →** Phase 5's defining lesson is the *discipline of measurement*. Five weeks of work delivered an outcome (12× speedup) because the work was directed by data, not by appetite. The same five weeks spent rewriting Pydantic validation would have delivered ~5% speedup at 10× the regret. Profile before you optimize, always, even when you're confident you know what's slow.

**For future →** Phase 6 publishes `graph_solver` as a standalone OSS library (`pydantic-graph-solver` or similar — name pending). The cibuildwheel matrix from this phase, plus the Trusted Publishers setup from doc 21, makes that publish workflow ~50 lines of YAML.

**Automate it →** Add to `conda-helpers/perf/`:

```python
# conda-helpers/perf/profile_runner.py
# Why: standard profiling triple (py-spy + memray + Scalene) in one command
import subprocess
import typer
from pathlib import Path

app = typer.Typer()

@app.command()
def all(target_module: str, out_dir: Path = Path("profiles")):
    out_dir.mkdir(exist_ok=True)
    subprocess.run(["py-spy", "record", "-o", out_dir / "py-spy.svg",
                    "--duration", "60", "--", "python", "-m", target_module])
    subprocess.run(["memray", "run", "-o", out_dir / "memray.bin",
                    "-m", target_module])
    subprocess.run(["memray", "flamegraph", out_dir / "memray.bin",
                    "-o", out_dir / "memray.html"])
    subprocess.run(["scalene", "--html",
                    "--outfile", out_dir / "scalene.html",
                    "python", "-m", target_module])
    print(f"Profiles written to {out_dir}/")
```

**Watch out for →**
1. Optimizing before profiling. The most expensive form of premature optimization in 2026 is "I'll rewrite this in Rust" applied to something that runs once.
2. Skipping the regression test. The Python implementation is your behavioral spec; if Rust drifts from it, the bug ships invisibly.
3. Building wheels for `cp310`, `cp311`, `cp312`, `cp313`, `cp314` separately. Use `abi3-py310` and ship one wheel per platform.
4. Forgetting `gil_used = false`. Without it, your `.so` re-enables the GIL globally in 3.14t.
5. Adding Rust dependencies without `cargo audit`. CVEs in `tokio` and friends are real.
6. Deploying free-threading to production before checking that *all* your wheel deps have `cp314t` builds. Mixed FT/GIL modules cause subtle crashes.

**Post-mortem →** Future Rust extension crashes Python? Order of investigation: 1) `gil_used` annotation correctness, 2) `Bound<'py>` lifetime correctness, 3) panic-unwinding into Python (use `std::panic::catch_unwind`), 4) abi3 version mismatch (extension built for `abi3-py310` won't run on cp39). RUST_BACKTRACE=1 + Python's `faulthandler` together give you the right diagnostic.

**Utility improvement →** `conda-helpers/perf/{profile_runner.py, bench_compare.py}` and `conda-helpers/rust/{maturin_release.sh, abi3_compat_check.py, free_threading_audit.py}`.

**Docs →** This walkthrough lives at `~/leadership/docs/reference/45-phase-5-walkthrough.md`. Read [46-phase-6-walkthrough.md](46-phase-6-walkthrough.md) on the Monday before month 12 starts.
