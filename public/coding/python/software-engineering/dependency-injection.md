---
type: Reference
id: dependency-injection
title: "Dependency injection in Python"
domain: "Software Engineering"
subdomain: "design"
tags: [dependency-injection, ioc, testability, protocol, composition]
aliases: ["DI", "inversion of control", "IoC"]
difficulty: "intermediate"
bloom_levels: [apply, analyze, evaluate]
status: stable
last_reviewed: "2026-04-25"
related:
  - single-responsibility
  - hexagonal-architecture
  - strategy-pattern
  - type-hints-gradual
standards_refs:
  other: ["Fowler on IoC", "Percival & Gregory, Architecture Patterns with Python"]
generated: { by: "process:tqr-consolidation", at: "2026-09-06T08:48:00Z" }
---

# Dependency injection in Python

> [!NOTE]
> **TL;DR:** Pass collaborators in (constructor or parameter) instead of constructing or importing them inside the consumer. Reach for it whenever you want to swap, fake, or test a collaborator. The biggest trap is reaching for a DI framework — in Python, function and constructor parameters are usually enough.

## Problem / Symptom / Diagnosis
A class instantiates its own `httpx.Client` or imports `db` from a module. Unit tests can't run without a real network or database. Swapping Redis for in-memory caching means editing the class. Every test is integration-flavored; CI is slow and flaky.

## ELI10 — Plain-language explanation
Imagine a coffee machine that only works with one specific brand of beans *welded inside*. Want decaf? Buy a new machine. Dependency injection is putting the beans in a removable hopper: the machine says "give me beans," and you decide which ones. Now the same machine makes espresso, decaf, or pretend-beans for testing.

## Metaphor / Analogy
Hard-coded dependency = a built-in refrigerator — moving it means renovating the kitchen. Injected dependency = a plug-in fridge — swap it in five minutes. "Hollywood principle": don't call us (the framework), we'll call you (your plain function gets handed what it needs).

## Why / When / How — the reference triad
**Why it exists:** to decouple *what* a class does from *which concrete collaborators* it uses, making code testable, swappable, and honest about its dependencies.

**When to reach for it:**
- Anything talking to I/O (DB, HTTP, file system, clock, random)
- Strategy-like behavior chosen at runtime
- Cross-cutting concerns (logging, metrics, tracing)
- Anywhere "hard to test" comes up in a PR review

**When NOT to use it:**
- Pure functions on value objects — no collaborators, no DI needed
- Tiny scripts where the wire-up overhead exceeds the test benefit
- Language primitives (`datetime.now()` is fine in a domain-agnostic script)

**How it works (mechanics):** "Constructor injection" passes dependencies to `__init__`; "method injection" passes them per call; "composition root" is the one place (usually `main.py` or a factory) where concrete classes are wired. Use `Protocol` to type the dependency without inheritance.

## Anti-pattern vs. Pattern

### ❌ Anti-pattern
```python
# filename: antipattern.py
import httpx
from datetime import datetime

class PriceFetcher:
    def fetch(self, symbol: str) -> float:
        # hard-coded client and clock make testing impossible without the network
        client = httpx.Client(timeout=5.0)
        now = datetime.utcnow()
        r = client.get(f"https://api.example.com/{symbol}?at={now.isoformat()}")
        return r.json()["price"]
```
**Why this is bad:**
- Unit tests require the internet
- Cannot freeze time for deterministic tests
- Swapping vendors means editing the class

### ✅ Pattern
```python
# filename: pattern.py
from collections.abc import Callable
from datetime import datetime
from typing import Protocol

class HttpClient(Protocol):
    def get(self, url: str) -> dict: ...

class PriceFetcher:
    def __init__(self, client: HttpClient, now: Callable[[], datetime]) -> None:
        self._client = client
        self._now = now

    def fetch(self, symbol: str) -> float:
        t = self._now().isoformat()
        return self._client.get(f"https://api.example.com/{symbol}?at={t}")["price"]

# composition root wires the real implementations
# fetcher = PriceFetcher(httpx_adapter, datetime.utcnow)
```
**Why this is better:**
- Test with a dict-returning fake `HttpClient` — no network
- Freeze time by passing a lambda returning a fixed `datetime`
- Swap vendors by writing a new adapter, no edit to `PriceFetcher`

## Trade-offs & Alternatives

| Approach | Pros | Cons | Use when |
|---|---|---|---|
| Constructor injection | Explicit, immutable collaborators | Constructors grow | Most cases |
| Method injection | Per-call flexibility | Repeats the param everywhere | Rarely-used collaborators |
| `Protocol` typing | Structural, no inheritance | Slight setup | Multiple adapters |
| DI framework (`dependency-injector`, `punq`) | Auto-wiring, scoping | Magic, startup cost | Very large services |
| Module-level singletons | Easiest | Global state, untestable | Scripts |

Default: constructor injection typed with `Protocol`. Framework only if you're wiring > 50 services.

## Common Pitfalls
- **Passing a full config object** instead of the one value you need (Interface Segregation violation).
- **Injecting the kitchen sink** — 8-parameter constructors signal the class is doing too much (SRP).
- **Service locator** — injecting a "container" and pulling deps from it hides the dependencies; prefer explicit params.
- **Re-creating deps per call** — a new HTTP client per request defeats connection pooling.
- **Leaky fakes** — test doubles that diverge from real behavior pass tests that real code fails.

## Verification / Testing

```python
# filename: test_di.py
from datetime import datetime

class FakeClient:
    def __init__(self, data: dict) -> None: self.data = data
    def get(self, url: str) -> dict: return self.data

def test_fetch_uses_injected_time_and_client() -> None:
    fixed = datetime(2026, 1, 1, 12, 0, 0)
    from pattern import PriceFetcher   # see above
    f = PriceFetcher(FakeClient({"price": 99.5}), now=lambda: fixed)
    assert f.fetch("AAPL") == 99.5
```
No network, no clock, fully deterministic — that's DI earning its keep.

## Prevention / Mitigation / Remediation
1. Identify every `import` of I/O or `datetime.now()` inside enterprise classes; convert to injected collaborators.
2. Define a `Protocol` per collaborator — keep it minimal.
3. Extract the construction graph into a `composition_root.py` or a factory function.
4. Replace test doubles with hand-written fakes (they age better than mocks).
5. Add `import-linter` rules forbidding `httpx`/`requests`/`psycopg2` imports in `domain/`.

## Tools & Automation

| Tool | Purpose | Example invocation |
|---|---|---|
| `mypy` / `pyright` | Type-check Protocols | `mypy --strict src/` |
| `import-linter` | Ban I/O imports in domain | `lint-imports --config .importlinter` |
| `pytest` | Drive fakes, no mocks framework needed | `pytest tests/` |
| `dependency-injector` / `punq` | Wire large graphs | `pip install dependency-injector` |

## Standards & References
- **Articles:** Fowler, [*Inversion of Control Containers and the Dependency Injection pattern*](https://martinfowler.com/articles/injection.html)
- **Books:** Percival & Gregory, *Architecture Patterns with Python* (Ch. 3, 13); *Clean Architecture* Ch. 11

## Related Concepts
- [[single-responsibility]] — DI makes SRP feasible
- [[hexagonal-architecture]] — DI is how adapters plug into ports
- [[strategy-pattern]] — strategies are typically injected
- [[type-hints-gradual]] — `Protocol` powers the types

## Checklist (copy into PR reviews)
- [ ] No `httpx.Client()`, `connect()`, `open()`, or `datetime.now()` inside domain classes
- [ ] Dependencies typed with `Protocol`, not concrete classes
- [ ] Constructor params ≤ ~4; if more, consider splitting the class
- [ ] Tests run with no network, no DB, no clock
- [ ] Composition root is a single module or factory
- [ ] Imports in `domain/` are stdlib and local only

> [!TIP]
> **Senior move:** make `datetime.now` and `uuid.uuid4` first-class injected collaborators. Freezing time and IDs turns flaky end-to-end tests into deterministic ones overnight, and the cost is one extra constructor param.
