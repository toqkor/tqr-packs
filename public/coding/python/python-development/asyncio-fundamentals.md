---
type: Reference
id: asyncio-fundamentals
title: "asyncio event loop and coroutines"
domain: "Python Development"
subdomain: "concurrency"
tags: [asyncio, async, await, coroutine, event-loop, concurrency, task-group]
aliases: ["async/await", "event loop"]
difficulty: "advanced"
bloom_levels: [apply, analyze, evaluate]
status: stable
last_reviewed: "2026-04-25"
related:
  - generators-iterators
  - context-managers
  - dependency-injection
  - input-validation
standards_refs:
  peps: ["PEP 492", "PEP 3156", "PEP 525", "PEP 530"]
  other: ["asyncio stdlib docs", "Fluent Python 2e Ch. 21"]
generated: { by: "process:tqr-consolidation", at: "2026-09-06T08:48:00Z" }
---

# asyncio event loop and coroutines

> [!NOTE]
> **TL;DR:** `asyncio` runs many I/O-bound tasks concurrently on a single thread by cooperatively switching at `await` points. Reach for it when you have thousands of network calls or long-lived connections. The biggest trap is blocking the loop with sync code — one `time.sleep()` or `requests.get()` stops *every* task in the process.

## Problem / Symptom / Diagnosis
A service that calls 1,000 URLs with `requests` takes 1,000 × RTT seconds. Threading helps but the GIL, context-switch cost, and memory per thread cap you in the low thousands. You want concurrency without kernel threads, and you want to model long-lived protocols (WebSocket, MQTT, HTTP/2) without callback spaghetti.

## ELI10 — Plain-language explanation
Imagine a single chef in a kitchen with 20 pots boiling. She doesn't wait for one pot to finish before starting the next — she starts a pot, notes what it's waiting for (water to boil), and works on another pot. When water's ready, she comes back. `async` is writing recipes that include "and now we wait" markers (`await`); the chef (the event loop) uses those markers to jump between recipes efficiently.

## Metaphor / Analogy
Threads are hiring 20 chefs in 20 separate kitchens — expensive, but each can do blocking work. `asyncio` is one chef in one kitchen rotating between 20 pots — cheap and fast, but if she ever freezes in front of one pot (blocking call), everything burns.

## Why / When / How — the reference triad
**Why it exists:** to handle high-fan-out I/O (network, disk) with flat memory and latency dominated by the slowest response, not their sum.

**When to reach for it:**
- Many concurrent network requests (scraping, API fan-out)
- Long-lived connections (chat, pub/sub, streaming)
- Web servers handling thousands of open sockets (FastAPI, Starlette)
- Piping async data sources through transformations

**When NOT to use it:**
- CPU-bound work — use `multiprocessing` or `concurrent.futures.ProcessPoolExecutor`
- Libraries with no async API and no thread-safe wrapper
- Simple scripts calling 1–5 endpoints — the ceremony isn't worth it
- Mixed sync/async codebases where discipline is hard to enforce — "async leaks"

**How it works (mechanics):** `async def` defines a coroutine function. Calling it returns a coroutine object; awaiting it resumes execution. The event loop schedules coroutines, handles I/O readiness via `selectors`, and switches at every `await`. `asyncio.TaskGroup` (3.11+) is the modern way to run concurrent tasks with structured cancellation.

## Anti-pattern vs. Pattern

### ❌ Anti-pattern
```python
# filename: antipattern.py
import asyncio
import requests                          # sync library!

async def fetch_all(urls: list[str]) -> list[str]:
    results = []
    for url in urls:
        r = requests.get(url)            # blocks the loop, defeats async
        results.append(r.text)
    return results

asyncio.run(fetch_all(["https://example.com"] * 100))
```
**Why this is bad:**
- `requests.get` blocks the single event-loop thread
- Sequential latency: no concurrency gained
- Other tasks starve while each call waits

### ✅ Pattern
```python
# filename: pattern.py
import asyncio
import httpx                             # async HTTP client

async def fetch(client: httpx.AsyncClient, url: str) -> str:
    r = await client.get(url, timeout=10.0)
    r.raise_for_status()
    return r.text

async def fetch_all(urls: list[str]) -> list[str]:
    async with httpx.AsyncClient() as client:
        async with asyncio.TaskGroup() as tg:      # 3.11+ structured concurrency
            tasks = [tg.create_task(fetch(client, u)) for u in urls]
    return [t.result() for t in tasks]

asyncio.run(fetch_all(["https://example.com"] * 100))
```
**Why this is better:**
- Async client yields at each network wait
- `TaskGroup` cancels siblings if any task fails — no orphan tasks
- Total time ≈ slowest single request, not their sum

## Trade-offs & Alternatives

| Approach | Pros | Cons | Use when |
|---|---|---|---|
| `asyncio` | Thousands of concurrent I/O ops, flat memory | Whole stack must be async | High-fan-out I/O |
| `threading` | Works with sync libs, simple mental model | GIL limits CPU parallelism | Blocking libs, small concurrency |
| `multiprocessing` | True parallelism, process isolation | Heavy, serialization cost | CPU-bound work |
| `concurrent.futures` | Unified executor API | Not async-native | Drop-in parallel `map` |
| `trio` / `anyio` | Better structured concurrency | Smaller ecosystem | Libraries wanting portability |

Default to `asyncio` for I/O-heavy services, `ProcessPoolExecutor` for CPU work, threads for "must call this blocking lib."

## Common Pitfalls
- **Blocking the loop** — any sync `time.sleep`, `requests.get`, heavy CPU, or `open()` on slow disk stalls all tasks. Use `asyncio.to_thread(...)` to offload.
- **Forgetting to await** — `asyncio.sleep(1)` (no await) returns a coroutine and warns at shutdown; nothing happens.
- **Unbounded concurrency** — 10,000 tasks hitting a server gets you rate-limited or DoS-blocked. Use `asyncio.Semaphore` or a task pool.
- **Mixing loops** — creating a new loop per call leaks resources; use `asyncio.run` once at the edge.
- **Task that's never awaited** — `asyncio.create_task(...)` without holding the reference can be GC'd mid-flight. Always keep the `Task` or use `TaskGroup`.
- **Cancellation ignored** — `except Exception` swallows `CancelledError` on 3.7; on 3.8+ it doesn't, but be explicit: `except asyncio.CancelledError: raise`.

## Verification / Testing

```python
# filename: test_async.py
import asyncio
import pytest

async def echo(x: int) -> int:
    await asyncio.sleep(0.01)
    return x * 2

@pytest.mark.asyncio
async def test_taskgroup_runs_concurrently() -> None:
    async with asyncio.TaskGroup() as tg:
        tasks = [tg.create_task(echo(i)) for i in range(5)]
    assert [t.result() for t in tasks] == [0, 2, 4, 6, 8]
```
Install `pytest-asyncio`; measure wall-clock vs sum of sleeps to prove concurrency.

## Prevention / Mitigation / Remediation
1. Audit dependencies: replace every sync client with its async sibling (`requests` → `httpx`, `psycopg2` → `asyncpg`, `redis-py` → `redis.asyncio`).
2. Wrap unavoidable sync calls with `asyncio.to_thread(func, *args)`.
3. Bound concurrency with `asyncio.Semaphore` at every fan-out.
4. Use `asyncio.TaskGroup` (3.11+) instead of `asyncio.gather` — cancellation propagates correctly.
5. Add timeouts on every external call (`asyncio.timeout(5.0)`).
6. Enable `PYTHONASYNCIODEBUG=1` in dev to detect slow callbacks.

## Tools & Automation

| Tool | Purpose | Example invocation |
|---|---|---|
| `ruff` | Async lints (ASYNC category) | `ruff check --select ASYNC src/` |
| `pytest-asyncio` | Await test functions | `pytest tests/` |
| `httpx` | Async-native HTTP client | `pip install httpx` |
| `aiomonitor` | Live introspection of running loop | `python -m aiomonitor` |
| `asyncio debug mode` | Warn on slow callbacks | `PYTHONASYNCIODEBUG=1 python app.py` |

## Standards & References
- **PEPs:** 492 (`async`/`await`), 3156 (asyncio), 525 (async generators), 530 (async comprehensions), 654 (exception groups — powers `TaskGroup`)
- **Docs:** [`asyncio`](https://docs.python.org/3/library/asyncio.html), [developing with asyncio](https://docs.python.org/3/library/asyncio-dev.html)
- **Books:** *Fluent Python* 2e Ch. 21 "Asynchronous Programming"

> [!WARNING]
> `asyncio.TaskGroup` (3.11+) raises `ExceptionGroup` when multiple tasks fail. Your error-handling code must use `except*` syntax (PEP 654) or unwrap the group manually.

## Related Concepts
- [[generators-iterators]] — coroutines inherit mechanics from generators
- [[context-managers]] — `async with` is the async sibling
- [[dependency-injection]] — inject an `httpx.AsyncClient`, not a module-level one
- [[input-validation]] — async services still need the same validation at edges

## Checklist (copy into PR reviews)
- [ ] No sync I/O call inside an `async def` function
- [ ] Every external call has a timeout
- [ ] Fan-out is bounded by a `Semaphore` or task pool
- [ ] `asyncio.create_task` results are held (or use `TaskGroup`)
- [ ] `CancelledError` is re-raised, not swallowed
- [ ] One `asyncio.run(main())` at the entrypoint, no nested loops
- [ ] `ruff` ASYNC rules enabled

> [!TIP]
> **Senior move:** when integrating a sync library you can't avoid, don't sprinkle `to_thread` calls everywhere. Wrap it in a thin async adapter class at the boundary and let the rest of the code assume everything is async. You get one place to swap out later, and your call sites stay clean.
