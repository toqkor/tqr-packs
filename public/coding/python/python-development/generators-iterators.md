---
type: Reference
id: generators-iterators
title: "Generators and iterators"
domain: "Python Development"
subdomain: "data-model"
tags: [generator, iterator, yield, yield-from, lazy-evaluation, iteration-protocol]
aliases: ["lazy iteration", "yield"]
difficulty: "intermediate"
bloom_levels: [understand, apply, analyze]
status: stable
last_reviewed: "2026-04-25"
related:
  - context-managers
  - asyncio-fundamentals
  - extract-function
  - long-method-smell
standards_refs:
  peps: ["PEP 234", "PEP 255", "PEP 342", "PEP 380"]
  other: ["Fluent Python 2e Ch. 17", "itertools stdlib"]
generated: { by: "process:tqr-consolidation", at: "2026-09-06T08:48:00Z" }
---

# Generators and iterators

> [!NOTE]
> **TL;DR:** Iterators produce values on demand; generators are the ergonomic way to build them with `yield`. Use them to stream data you don't need all at once — files, paginated APIs, infinite sequences. The biggest trap is consuming a generator twice: the second pass silently returns nothing.

## Problem / Symptom / Diagnosis
Loading a 10 GB file with `f.readlines()` OOMs the process. Building the full list of paginated results before filtering wastes network and memory. The code also couples "how we get data" to "how we process it." You need lazy, one-value-at-a-time iteration without inventing your own state machine.

## ELI10 — Plain-language explanation
A generator is a function that pauses. Instead of `return`ing one big answer and forgetting everything, it says `yield` — "here's the next thing, call me again when you want more." Python remembers where the function left off. It's like a Pez dispenser: click, get one candy, click again, get the next. You don't get the whole pack at once, and you can stop any time.

## Metaphor / Analogy
A generator is a Netflix stream; a list is a DVD. The DVD is all there, right now, taking up a whole shelf. The stream only has whatever's buffered — ask for more, it fetches more. You can't rewind a generator to the start; you'd have to create a new one (rent the DVD again).

## Why / When / How — the reference triad
**Why it exists:** to decouple producing values from consuming them, keep memory flat, and let callers stop early without the producer doing extra work.

**When to reach for it:**
- Reading files line by line
- Paginated API consumption
- Infinite sequences (primes, timestamps, retries)
- Pipelines where each stage transforms a stream
- Anywhere you'd write `for x in big_list` but `big_list` shouldn't exist

**When NOT to use it:**
- You genuinely need random access or `len()`
- You need to iterate multiple times — generators exhaust
- Tiny collections where eager is clearer
- Shared across threads without explicit synchronization

**How it works (mechanics):** The iteration protocol (PEP 234) is `__iter__` returning an iterator, and `__next__` returning the next value or raising `StopIteration`. A function with `yield` (PEP 255) becomes a generator function; calling it returns a generator object that implements the iterator protocol for free. `yield from` (PEP 380) delegates to a sub-iterator, forwarding values and exceptions.

## Anti-pattern vs. Pattern

### ❌ Anti-pattern
```python
# filename: antipattern.py
from pathlib import Path

def error_lines(log: Path) -> list[str]:
    out = []
    for line in log.read_text().splitlines():   # loads whole file
        if "ERROR" in line:
            out.append(line)
    return out                                   # returns full list
```
**Why this is bad:**
- `read_text()` loads the entire log into memory
- Builds a second list holding every error line
- Caller can't stop early without extra logic

### ✅ Pattern
```python
# filename: pattern.py
from collections.abc import Iterator
from pathlib import Path

def error_lines(log: Path) -> Iterator[str]:
    with log.open() as f:
        for line in f:                   # file object is itself an iterator
            if "ERROR" in line:
                yield line.rstrip()

# caller picks how much to consume
from itertools import islice
for line in islice(error_lines(Path("app.log")), 100):
    print(line)
```
**Why this is better:**
- Memory stays flat regardless of log size
- Caller can take 100, 1000, or all of them with the same producer
- Composes with `itertools` (`islice`, `takewhile`, `filter`)

## Trade-offs & Alternatives

| Approach | Pros | Cons | Use when |
|---|---|---|---|
| Generator function (`yield`) | Readable, lazy, stateful | One-shot, no `len` | Streaming producers |
| Generator expression | Concise, inline | Hard to reuse | Simple filter/map pipelines |
| Iterator class (`__iter__`/`__next__`) | Explicit state, restartable if designed so | Boilerplate | Library-grade iterators |
| List comprehension | Random access, `len` | Eager, memory-heavy | Small, reused collections |
| `async def` + `yield` (async generator) | Async streaming | Needs event loop | Network or DB paged fetches |

Default to a generator function; reach for a class only when you need custom `__len__`, `__getitem__`, or restart semantics.

## Common Pitfalls
- **Exhausting twice** — `g = gen(); list(g); list(g)` returns `[]` the second time.
- **Holding references across `yield`** — keeps memory alive that the caller assumed was released.
- **Returning inside a generator** — `return x` becomes `StopIteration(x)`; `yield from` surfaces it as the expression value (PEP 380).
- **Forgetting `with` for file generators** — if the caller stops early, the file may not close until GC; use `contextlib.closing` or structure as `with` inside the generator.
- **Catching `StopIteration`** — since PEP 479, it's a `RuntimeError` inside a generator; use explicit `break`/`return`.

## Verification / Testing

```python
# filename: test_generators.py
from collections.abc import Iterator

def count_to(n: int) -> Iterator[int]:
    for i in range(n):
        yield i

def test_is_lazy() -> None:
    g = count_to(10)
    # No work done yet
    assert next(g) == 0
    assert next(g) == 1

def test_exhausts_once() -> None:
    g = count_to(3)
    assert list(g) == [0, 1, 2]
    assert list(g) == []        # second pass is empty
```

## Prevention / Mitigation / Remediation
1. Convert functions that return `list` by appending in a loop → generator with `yield`.
2. Replace `[x for x in src if p(x)]` with `(x for x in src if p(x))` when the caller only iterates.
3. Use `itertools` for common patterns (`chain`, `islice`, `groupby`, `tee` — carefully).
4. When you truly need the list, call `list(gen())` at the outermost point.
5. For pipelines, chain generators: `parse -> filter -> transform -> sink`.

## Tools & Automation

| Tool                     | Purpose                                        | Example invocation            |
| ------------------------ | ---------------------------------------------- | ----------------------------- |
| `ruff`                   | Catches unnecessary list comprehensions (`C4`) | `ruff check --select C4 src/` |
| `pytest-benchmark`       | Prove the memory/time win                      | `pytest --benchmark-only`     |
| `memray` / `tracemalloc` | Confirm flat memory during iteration           | `memray run script.py`        |

## Standards & References
- **PEPs:** 234 (Iterators), 255 (Simple Generators), 342 (Coroutines via generators), 380 (`yield from`), 479 (StopIteration in generators)
- **Docs:** [`itertools`](https://docs.python.org/3/library/itertools.html), [data model — generators](https://docs.python.org/3/reference/datamodel.html#generator-iterator-methods)
- **Books:** *Fluent Python* 2e Ch. 17

## Related Concepts
- [[context-managers]] — `@contextmanager` is a generator
- [[asyncio-fundamentals]] — coroutines grew out of generator machinery
- [[extract-function]] — extracting a loop body often reveals a generator
- [[long-method-smell]] — generator pipelines break long methods naturally

## Checklist (copy into PR reviews)
- [ ] Functions that build a list by appending are generators unless `len`/indexing is needed
- [ ] No generator is iterated twice without `itertools.tee` or explicit rebuild
- [ ] File-consuming generators use `with` internally
- [ ] `yield from` used instead of manual `for x in sub: yield x`
- [ ] No bare `except StopIteration` inside a generator
- [ ] Async data sources use `async def` + `yield`, not sync generators

> [!TIP]
> **Senior move:** treat generator pipelines like Unix pipes. Each stage does one thing: parse, filter, enrich, batch, write. When a stage needs config, make it a generator *factory* (a function returning a generator). You get testable, composable building blocks and memory that doesn't scale with input size.
