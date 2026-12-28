---
type: Skill
name: software-architecture-craft
title: "Software Architecture Craft"
description: "Design deep modules, algebraic domain models, resilient distributed systems, RFC-compliant APIs, and idiomatic Python 3.11+ architectures using TQR CS/SE standards."
status: draft
tags: [tqr, skill, battery-coding-tdd]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Software Architecture Craft

Use this skill when designing modules, refactoring coupled codebases, modeling domain state, building resilient distributed services, or reviewing Python 3.11+ code for architectural and idiomatic quality.

## 1. Mandatory TQR Integration (Rule 31)

Always invoke the `tqr` package and CLI for CS/SE lexicon lookups, architecture verification, and harness checks rather than ad-hoc scripts:

```python
from tqr import TQRClient

client = TQRClient()
```

Run the CS/SE lexicon battery before major architectural proposals:

```bash
tqr battery run cs-se-lexicon
```

## 2. JIT Corpus Routing

Read only the targeted L2 guide needed for the task:

| Task | JIT Reference |
| :--- | :--- |
| Module depth, complexity, Tidy First, Feathers seams | `01-software-design-philosophy.md` |
| SOLID, Connascence ladder, Parse Don't Validate, ADTs | `02-solid-connascence-and-domain-modeling.md` |
| PACELC, Raft/fencing, Outbox+CDC, Saga, Circuit Breaker, GCRA | `03-distributed-systems-and-resilience.md` |
| RFC 9457, keyset pagination, ETag `If-Match`, Idempotency, C4/ADR | `04-api-and-system-architecture-patterns.md` |
| Descriptors, `__init_subclass__`, `memoryview`, `weakref`, `__slots__` | `01-data-model-descriptors-and-protocols.md` |
| `match`/`case`, `itertools.batched`/`groupby`, `singledispatch`, `ExitStack` | `02-functional-stdlib-and-pattern-matching.md` |
| `TaskGroup`, `ExceptionGroup`/`except*`, `contextvars`, Sans-I/O, PEP 562 | `03-structured-concurrency-and-sans-io.md` |
| Vectorized NumPy/Polars, chunked Parquet/Arrow, SQLite WAL | `04-scientific-data-and-pipeline-idioms.md` |

## 3. Architectural Verification Checklist

1. **Module Depth:** Are callers insulated from storage, retry, and encoding mechanics behind narrow interfaces?
2. **State Representation:** Are untrusted inputs parsed once at the boundary into ADTs where illegal states cannot exist?
3. **Resilience & Contracts:** Do remote calls have timeouts, full-jitter backoff, circuit breakers, and idempotency/ETag semantics?
4. **Python Idioms:** No mutable defaults, no late-binding closure bugs, no `.iterrows()`, and `TaskGroup` over orphaned `create_task()`.
5. **5-Layer Rationale:** Non-trivial proposals explain CS fundamentals, threat/failure modes, trade-offs, stdlib/runtime mechanics, and edge cases.
