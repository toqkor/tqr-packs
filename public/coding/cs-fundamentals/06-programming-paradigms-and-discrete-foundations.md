---
type: Reference
title: Programming Paradigms and Discrete Foundations
description: SICP abstraction barriers and streams, Rosen discrete math (posets, lattices, recurrences), potential method amortized analysis, and imperative vs functional vs relational vs data-oriented paradigms.
tags: [cs, sicp, streams, discrete-math, posets, amortized-analysis, paradigms, data-oriented-design]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-28T23:45:00Z" }
verified:
  - { by: "agent:antigravity", at: "2026-11-28T23:45:00Z" }
stale_after: "2027-05-29"
ccm_layer: L2
tqr_version: "2026.11.29"
---

# 06. Programming Paradigms and Discrete Foundations

A data pipeline loads a 12 GB event log into a list of objects before filtering ten matching records, while a build scheduler loops forever on a cyclic dependency because nobody modeled the task graph as a partial order. Both failures stem from missing foundational abstractions: lazy evaluation barriers and discrete structures.

---

## 1. SICP Abstraction Barriers & Streams (Abelson & Sussman)

An **abstraction barrier** isolates *how* a compound data structure is represented from *how* higher layers use it. Higher layers call only constructors and selectors—never reaching across the barrier to index raw tuples or mutate internal fields. Changing a representation (say, from a Cartesian pair `(x, y)` to polar `(r, theta)`, or from an eager list to a lazy generator) then touches only the barrier implementation.

**Streams** apply this barrier to time and sequences: instead of computing every element upfront, a stream represents a sequence as a head value plus a **delayed promise** (thunk) for the tail. Control flow and memory allocation decouple from sequence length.

```python
from __future__ import annotations

from collections.abc import Callable, Iterator
from dataclasses import dataclass
from typing import Generic, TypeVar

T = TypeVar("T")


@dataclass
class MemoStream(Generic[T]):
    """SICP-style lazy stream with memoized tail (delay + force)."""

    head: T
    _tail_thunk: Callable[[], MemoStream[T] | None]
    _forced: bool = False
    _tail_cache: MemoStream[T] | None = None

    @property
    def tail(self) -> MemoStream[T] | None:
        if not self._forced:
            self._tail_cache = self._tail_thunk()
            self._forced = True
        return self._tail_cache


def integers_from(n: int) -> MemoStream[int]:
    return MemoStream(head=n, _tail_thunk=lambda: integers_from(n + 1))


def take(stream: MemoStream[T] | None, count: int) -> list[T]:
    out: list[T] = []
    cur = stream
    while cur is not None and len(out) < count:
        out.append(cur.head)
        cur = cur.tail
    return out


def stream_filter(
    pred: Callable[[T], bool],
    stream: MemoStream[T] | None,
) -> MemoStream[T] | None:
    cur = stream
    while cur is not None and not pred(cur.head):
        cur = cur.tail
    if cur is None:
        return None
    head = cur.head
    next_stream = cur.tail
    return MemoStream(head=head, _tail_thunk=lambda: stream_filter(pred, next_stream))
```

In Python, built-in generators (`yield`) provide single-pass streams with $O(1)$ space, whereas `MemoStream` (or `itertools.tee`) caches visited prefixes at the cost of retaining memory if a reference to the stream head stays alive.

* **When NOT to Use:** Do not use memoized streams when processing a multi-gigabyte stream once—holding the head reference leaks the entire prefix in RAM; use single-pass Python generators instead. Do not add abstraction-barrier wrappers around hot numeric arrays where method-call overhead destroys vectorization.

---

## 2. Discrete Math Foundations (Kenneth Rosen)

### Relations, Posets, and Semilattices

A binary relation $R$ on set $S$ is a **partial order** if it is:
1. **Reflexive:** $(a, a) \in R$
2. **Antisymmetric:** $(a, b) \in R \land (b, a) \in R \implies a = b$
3. **Transitive:** $(a, b) \in R \land (b, c) \in R \implies (a, c) \in R$

$(S, \preceq)$ forms a **poset** (partially ordered set). Unlike a total order, two elements can be incomparable. Any finite poset admits a **topological sort** (linear extension) if and only if its directed graph has no cycles (a DAG).

Extending a poset so every pair $(a, b)$ has a unique **least upper bound** (join $a \sqcup b$) yields a **join-semilattice**. Because $\sqcup$ is associative, commutative, and idempotent, state-based CRDTs converge to the exact same state regardless of message reordering or duplicate delivery.

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class GCounter:
    """State-based CRDT join-semilattice: merge is component-wise max."""

    counts: dict[str, int]

    def increment(self, node_id: str, delta: int = 1) -> GCounter:
        if delta < 0:
            raise ValueError("GCounter only supports non-negative increments")
        updated = dict(self.counts)
        updated[node_id] = updated.get(node_id, 0) + delta
        return GCounter(updated)

    def merge(self, other: GCounter) -> GCounter:
        keys = self.counts.keys() | other.counts.keys()
        return GCounter({k: max(self.counts.get(k, 0), other.counts.get(k, 0)) for k in keys})

    @property
    def value(self) -> int:
        return sum(self.counts.values())
```

### Recurrence Relations & Master Theorem

Divide-and-conquer costs satisfy $T(n) = a T(n/b) + f(n)$ where $a \ge 1, b > 1$. Comparing $f(n)$ against the watershed $n^{\log_b a}$ gives three regimes:

| Case | Condition | Asymptotic Bound | Canonical Example |
| :--- | :--- | :--- | :--- |
| **1 (Leaf-heavy)** | $f(n) = O(n^{\log_b a - \epsilon})$ | $\Theta(n^{\log_b a})$ | Binary tree traversal, Strassen |
| **2 (Balanced)** | $f(n) = \Theta(n^{\log_b a} \log^k n)$ | $\Theta(n^{\log_b a} \log^{k+1} n)$ | Merge sort ($a=2, b=2, f(n)=n$) |
| **3 (Root-heavy)** | $f(n) = \Omega(n^{\log_b a + \epsilon})$ + regularity | $\Theta(f(n))$ | Binary search ($a=1, b=2, f(n)=1$) |

* **When NOT to Use:** The Master Theorem does not apply when subproblem sizes are unequal (e.g., Quicksort worst-case $T(n) = T(n-1) + n$) or when $a$ is not constant; use recursion trees or Akra-Bazzi instead.

---

## 3. Amortized Analysis: The Potential Method

Worst-case analysis of a single operation can overstate the cost of a sequence. The **potential method** defines a non-negative potential function $\Phi(D_i) \ge \Phi(D_0) = 0$ over data structure state $D_i$. The amortized cost of operation $i$ is:

$$\hat{c}_i = c_i + \Phi(D_i) - \Phi(D_{i-1})$$

Summing across $m$ operations telescopes the potential terms:

$$\sum_{i=1}^m c_i = \left(\sum_{i=1}^m \hat{c}_i\right) - \Phi(D_m) + \Phi(D_0) \le \sum_{i=1}^m \hat{c}_i$$

### Worked Example: Dynamic Array Doubling & Two-Stack Queue

* **Dynamic Array (`list.append`):** Let $n$ be element count and $cap$ be capacity. Define $\Phi = 2n - cap$ (valid once $n \ge cap/2$).
  * *Normal append:* $c_i = 1$, $\Delta\Phi = 2 \implies \hat{c}_i = 3 = O(1)$.
  * *Resize at $n = cap$:* copying $n$ items costs $c_i = n + 1$. New capacity is $2n$, so $\Phi_{\text{before}} = n$ and $\Phi_{\text{after}} = 2(n+1) - 2n = 2$. Thus $\hat{c}_i = (n + 1) + (2 - n) = 3 = O(1)$.
* **Two-Stack Queue:** Enqueue pushes onto `in_stack`; dequeue pops from `out_stack`, transferring all elements from `in_stack` when `out_stack` is empty. Define $\Phi = |\text{in\_stack}|$. Every enqueue pays $1 + 1 = 2$; a transfer of $k$ items costs $c_i = k + 1$ with $\Delta\Phi = -k$, yielding $\hat{c}_i = 1$.

* **When NOT to Use:** Amortized $O(1)$ guarantees high **throughput**, not bounded **tail latency**. In real-time audio, trading engines, or strict p99 services, a single $O(n)$ resize or rehash stall is unacceptable—use incremental resizing or pre-allocated ring buffers.

---

## 4. Paradigm Comparison: Choosing the Execution Model

| Paradigm | Primary Unit | State & Control Flow | Hardware / Scaling Fit | Failure Mode |
| :--- | :--- | :--- | :--- | :--- |
| **Imperative / Procedural** | Statements & mutable structs | Explicit step-by-step control | Predictable memory & latency | Shared mutable state races |
| **Functional** | Pure functions & persistent values | Composition, recursion, streams | Safe concurrency, testable transforms | Allocation churn, GC pressure |
| **Relational / Logic** | Relations (tables) & predicates | Declarative set-based query planner | Joins, filters, integrity constraints | Poor fit for stateful I/O loops |
| **Data-Oriented (DOD)** | Contiguous homogeneous arrays (SoA) | Batch transforms over flat slices | Maximizes L1/L2 cache & SIMD | Harder to model heterogeneous trees |

```python
# Data-Oriented Design (SoA) vs pointer-heavy Object-Oriented (AoS)
from array import array
from dataclasses import dataclass


@dataclass
class ParticleBatch:
    """Structure of Arrays: contiguous floats, zero per-particle object headers."""

    px: array
    py: array
    vx: array
    vy: array

    def step(self, dt: float) -> None:
        px, py, vx, vy = self.px, self.py, self.vx, self.vy
        for i in range(len(px)):
            px[i] += vx[i] * dt
            py[i] += vy[i] * dt
```

* **When NOT to Use:**
  * **Functional:** Avoid pure persistent-copy transforms inside tight numeric or pixel loops where allocation dominates runtime.
  * **Relational:** Avoid encoding procedural state machines or graph traversals in complex recursive SQL when an in-memory graph algorithm is clearer and faster.
  * **Data-Oriented Design:** Avoid SoA layouts for low-volume enterprise entities (users, invoices) where clarity, invariants, and schema evolution matter far more than L1 cache lines.
