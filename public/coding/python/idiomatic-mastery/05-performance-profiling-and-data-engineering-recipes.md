---
type: Reference
title: Performance Profiling and Data Engineering Recipes
description: Python complexity traps, __slots__ and memoryview, bisect/heapq/deque recipes, NumPy/Pandas vectorization over .iterrows(), and cProfile/tracemalloc workflows.
tags: [python, performance, profiling, slots, memoryview, bisect, heapq, pandas, numpy, tracemalloc]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-28T23:45:00Z" }
verified:
  - { by: "agent:antigravity", at: "2026-11-28T23:45:00Z" }
stale_after: "2027-05-29"
ccm_layer: L2
tqr_version: "2026.11.29"
---

# 05. Performance, Profiling, and Data Engineering Recipes

A log-enrichment script passes 50,000 IDs into `if record_id in seen_ids:` where `seen_ids` is a `list`, turning a 50-millisecond batch into a 12-second CPU burn. Elsewhere, a Pandas pipeline calls `df.iterrows()` to compute a conditional fee, boxing 1,000,000 rows into temporary `Series` objects. Both bottlenecks vanish once container complexity, memory layout, and profiling discipline replace guesswork.

---

## 1. Complexity Traps in Stdlib Containers

| Trap | Actual Complexity | Fast Replacement | Replacement Complexity |
| :--- | :--- | :--- | :--- |
| `x in my_list` inside a loop | $O(N)$ per lookup ($O(N^2)$ total) | `set` or `dict` | $O(1)$ average lookup |
| `my_list.pop(0)` / `insert(0, x)` | $O(N)$ element shift | `collections.deque` (`popleft`, `appendleft`) | $O(1)$ |
| `buf += chunk` string loop | Up to $O(N^2)$ reallocations | `"".join(parts)` or `io.StringIO` | $O(N)$ |
| `my_list[a:b]` on large byte/int buffers | $O(k)$ copy | `memoryview(buf)[a:b]` or `itertools.islice` | $O(1)$ view / lazy |
| `df.append(row)` in a loop | $O(N^2)$ full frame copies | Collect dicts in a `list`, call `pd.DataFrame(rows)` once | $O(N)$ |

---

## 2. Memory Layout: `__slots__` and `memoryview`

Every standard Python instance allocates a per-object `__dict__` hash table—costing roughly 104+ bytes of overhead even for two integer fields. Declaring `slots=True` on a `@dataclass` (or `__slots__` on a class) replaces `__dict__` with fixed C-level descriptor offsets.

For binary frames, `memoryview` exposes the CPython buffer protocol (`bytearray`, `bytes`, `array.array`, NumPy arrays) without copying slices.

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True, frozen=True)
class OrderTick:
    """Compact record: ~48 bytes smaller per instance than dict-backed dataclasses."""

    timestamp_ns: int
    symbol_id: int
    price_ticks: int
    volume: int


def parse_header_and_payload(frame: bytes) -> tuple[int, memoryview]:
    """Zero-copy frame split using memoryview over the buffer protocol."""
    view = memoryview(frame)
    if len(view) < 4:
        raise ValueError("frame shorter than 4-byte header")
    msg_type = int.from_bytes(view[:4], "big")
    return msg_type, view[4:]
```

* **When NOT to Use:** Do not add `__slots__` to classes that need dynamic attribute assignment (`setattr` for arbitrary keys) or weak references without explicitly including `"__weakref__"` in `__slots__`. Do not use `memoryview` for short-lived 16-byte strings where normal slicing is simpler and negligible.

---

## 3. `bisect`, `heapq`, and `deque` Recipes

### Sorted Threshold Lookup with `bisect`

Binary search on a sorted Python `list` runs in $O(\log N)$ in C (`bisect_left` / `bisect_right`), avoiding linear `if/elif` chains or building giant lookup dicts.

```python
import bisect


def latency_bucket(ms: float) -> str:
    breakpoints = (10.0, 50.0, 200.0, 1000.0)
    labels = ("fast", "normal", "slow", "degraded", "timeout")
    return labels[bisect.bisect_left(breakpoints, ms)]
```

### Bounded Top-K and K-Way Merge with `heapq`

Never sort an entire 10-million-row stream to extract the top 20 items (`O(N log N)` memory and time). `heapq.nlargest` / `nsmallest` maintains a bounded $O(K)$ heap, and `heapq.merge` lazily merges pre-sorted iterators in $O(1)$ extra memory.

```python
from collections import deque
from collections.abc import Iterable, Iterator
import heapq


def merge_sorted_logs(streams: list[Iterable[tuple[int, str]]]) -> Iterator[tuple[int, str]]:
    """Lazy k-way merge of pre-sorted (timestamp, line) iterables."""
    return heapq.merge(*streams, key=lambda item: item[0])


class SlidingWindowStats:
    """Fixed-capacity ring buffer backed by C-implemented deque."""

    def __init__(self, maxlen: int) -> None:
        if maxlen <= 0:
            raise ValueError("maxlen must be positive")
        self._buf: deque[float] = deque(maxlen=maxlen)
        self._total: float = 0.0

    def push(self, value: float) -> float:
        if len(self._buf) == self._buf.maxlen:
            self._total -= self._buf[0]
        self._buf.append(value)
        self._total += value
        return self._total / len(self._buf)
```

* **When NOT to Use:** Do not use `bisect.insort` on a huge `list` under heavy writes—insertion still shifts $O(N)$ pointers; use a sorted chunked structure or B-tree if writes exceed a few thousand elements.

---

## 4. NumPy / Pandas Vectorization vs. `.iterrows()`

Calling `df.iterrows()` executes a Python loop and constructs a new `pd.Series` object for every single row—typically 100x to 1,000x slower than vectorized array kernels. Rank your Pandas iteration options from fastest to slowest:

1. **Vectorized Pandas / NumPy (`np.where`, `np.select`, arithmetic ops):** Runs in contiguous C loops.
2. **`.to_numpy()` / NumPy array indexing:** Drops Pandas index alignment overhead when pure positional math is needed.
3. **List comprehension over `zip(df["a"], df["b"])`:** When a custom Python string or object function cannot be vectorized, `zip` avoids `Series` boxing and runs ~10x–30x faster than `.iterrows()`.
4. **`.itertuples(index=False)`:** Namedtuple overhead only, far lighter than `.iterrows()`.
5. **`.iterrows()`:** Last resort; avoid in production pipelines.

```python
import numpy as np
import pandas as pd


def apply_tiered_fee_vectorized(df: pd.DataFrame) -> pd.Series:
    """Vectorized conditional logic replacing df.iterrows()."""
    amount = df["amount"].to_numpy()
    is_vip = df["tier"].to_numpy() == "vip"
    rate = np.select(
        condlist=[is_vip, amount >= 10_000.0],
        choicelist=[0.001, 0.0025],
        default=0.005,
    )
    return pd.Series(amount * rate, index=df.index, name="fee")
```

* **When NOT to Use:** Do not convert a 50-row configuration table into NumPy/Pandas—startup and DataFrame construction overhead dwarf pure-Python `dict`/`list` comprehensions.

---

## 5. Profiling Workflow: `cProfile` and `tracemalloc`

Optimize only what a profiler proves is hot. Measure CPU time with `cProfile` (`tottime` for self-time inside a function, `cumtime` for call-tree time) and heap growth with `tracemalloc`.

```python
from __future__ import annotations

import cProfile
import io
import pstats
import tracemalloc
from collections.abc import Callable
from typing import TypeVar

R = TypeVar("R")


def profile_cpu_and_memory(fn: Callable[[], R], top_n: int = 10) -> tuple[R, str, list[str]]:
    """Capture CPU hotspots (cProfile) and peak/net allocations (tracemalloc)."""
    tracemalloc.start()
    snap_before = tracemalloc.take_snapshot()

    profiler = cProfile.Profile()
    profiler.enable()
    try:
        result = fn()
    finally:
        profiler.disable()

    snap_after = tracemalloc.take_snapshot()
    tracemalloc.stop()

    cpu_buf = io.StringIO()
    pstats.Stats(profiler, stream=cpu_buf).sort_stats("tottime").print_stats(top_n)

    mem_stats = snap_after.compare_to(snap_before, "lineno")[:top_n]
    mem_lines = [str(stat) for stat in mem_stats]
    return result, cpu_buf.getvalue(), mem_lines
```

* **When NOT to Use:** Do not leave `cProfile` or `tracemalloc` enabled continuously in latency-sensitive production workers—both add significant per-call or per-allocation overhead. Use sampling profilers (`py-spy`) in production and `cProfile`/`tracemalloc` in reproducible benchmarks.
