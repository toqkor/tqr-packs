---
type: Reference
title: Idiomatic Python Mastery Index
description: L2 JIT index for Python 3.11+ data model, functional stdlib, structured concurrency, Sans-I/O, and scientific data pipelines.
tags: [python, idiomatic-python, index, ccm]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-28T21:00:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-28T21:00:00Z" }
stale_after: "2027-05-28"
ccm_layer: L2
tqr_version: "2026.11.29"
---

# Idiomatic Python Mastery — L2 JIT Index

Python 3.11+ idioms distilled from *Fluent Python*, PEP 634–654, Sans-I/O architecture, and high-throughput data engineering practices.

| Guide | Core Focus | Key Patterns & Traps Covered |
| :--- | :--- | :--- |
| `01-data-model-descriptors-and-protocols.md` | Data Model & Memory | Descriptors with `__set_name__`, `__init_subclass__` over metaclasses, `collections.abc`, `memoryview` / buffer protocol, `weakref` caches, `__slots__` + frozen dataclasses |
| `02-functional-stdlib-and-pattern-matching.md` | Functional Stdlib & PEP 634 | `match`/`case` structural vs anti-patterns, `itertools.batched`/`groupby` pre-sort trap, `functools.singledispatch`/`partial`, `ExitStack`/`AsyncExitStack`, `StrEnum`/`Flag`, closure & mutable-default traps |
| `03-structured-concurrency-and-sans-io.md` | Concurrency & Sans-I/O | PEP 654 `ExceptionGroup`/`except*`, `asyncio.TaskGroup`, `contextvars`, Sans-I/O protocol state machines, PEP 562 lazy package exports |
| `04-scientific-data-and-pipeline-idioms.md` | Data & Pipelines | Vectorized NumPy/Pandas/Polars idioms, avoiding `.iterrows()`, chunked streaming, Parquet/Arrow, SQLite WAL analytics, reproducibility |
| `05-performance-profiling-and-data-engineering-recipes.md` | Profiling & Recipes | Stdlib complexity traps, `__slots__`/`memoryview`, `bisect`/`heapq`/`deque`, `np.select` vs `.iterrows()`, `cProfile`/`tracemalloc` workflow |
