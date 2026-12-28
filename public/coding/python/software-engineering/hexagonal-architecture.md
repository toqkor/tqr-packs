---
type: Reference
id: hexagonal-architecture
title: "Hexagonal (Ports & Adapters) architecture"
domain: "Software Engineering"
subdomain: "architecture"
tags: [hexagonal, ports-adapters, clean-architecture, domain, adapters]
aliases: ["ports and adapters", "clean architecture", "onion architecture"]
difficulty: "advanced"
bloom_levels: [analyze, evaluate, create]
status: stable
last_reviewed: "2026-04-25"
related:
  - dependency-injection
  - repository-pattern
  - single-responsibility
  - dataclasses-vs-pydantic
standards_refs:
  other: ["Cockburn, Hexagonal Architecture (2005)", "Percival & Gregory, Architecture Patterns with Python"]
generated: { by: "process:tqr-consolidation", at: "2026-09-06T08:48:00Z" }
---

# Hexagonal (Ports & Adapters) architecture

> [!NOTE]
> **TL;DR:** Keep your domain at the center, define **ports** (interfaces) for everything it needs from the outside, and write **adapters** that implement those ports for specific tech (HTTP, DB, queue). Reach for it in systems that must outlive their current framework or DB. The biggest trap is drawing the hexagon on a whiteboard but letting Pydantic/SQLAlchemy/Flask types leak back into the domain.

## Problem / Symptom / Diagnosis
enterprise logic is entangled with Flask decorators and SQLAlchemy models. Swapping Postgres for DynamoDB means rewriting core rules. Unit tests spin up a DB. Upgrading the web framework forces touching domain code. The system is organized by *technology layer*, not by *enterprise boundary*.

## ELI10 — Plain-language explanation
Think of your code as a house. The living room (your enterprise rules) should not care whether the electricity comes from the grid, a solar panel, or a generator. You put sockets (ports) in the walls, and whatever generator you plug in is an adapter. Change power sources without remodeling the living room.

## Metaphor / Analogy
A DJ mixing board has standard jacks. Whatever instrument you plug into the "mic in" jack — a singer, a podcaster's headset, a theremin — the board handles sound the same way. The board is your domain; the jacks are ports; the microphones are adapters.

## Why / When / How — the reference triad
**Why it exists:** to protect the domain from churn in surrounding technologies. Frameworks, DBs, queues change every 3–5 years; enterprise rules live for decades.

**When to reach for it:**
- Services expected to live 5+ years
- Systems with multiple I/O shapes (HTTP + CLI + queue consumer)
- Heavy test requirements — hexagonal gives you DB-free, network-free tests
- Domain is rich (multi-step workflows, invariants, calculations)

**When NOT to use it:**
- CRUD app with no real domain logic — you're just adding ceremony
- Prototypes and scripts
- Small teams who'll never swap the DB

**How it works (mechanics):** The domain (entities, value objects, use cases) depends on nothing external. It declares **ports** — typed interfaces (`Protocol` in Python) describing what it needs. **Adapters** implement those ports in specific tech. The direction of dependency always points inward toward the domain. The composition root (main) wires adapters into the domain.

## Anti-pattern vs. Pattern

### ❌ Anti-pattern
```python
# filename: antipattern.py
from flask import Flask, request
from sqlalchemy import create_engine, text

app = Flask(__name__)
engine = create_engine("postgresql://...")

@app.post("/orders")
def place_order():
    body = request.get_json()
    # enterprise rule tangled with Flask + SQL
    if body["qty"] <= 0:
        return {"error": "qty must be positive"}, 400
    with engine.begin() as conn:
        conn.execute(text("INSERT INTO orders ..."), body)
    return {"ok": True}
```
**Why this is bad:**
- Validation rule is trapped inside an HTTP handler
- Cannot test the rule without Flask + DB
- Moving to FastAPI or DynamoDB means rewriting the rule

### ✅ Pattern
```python
# filename: pattern.py
# --- domain/orders.py ---
from dataclasses import dataclass
from typing import Protocol

@dataclass(frozen=True)
class Order:
    id: str
    qty: int

class OrderRepo(Protocol):                    # port
    def save(self, order: Order) -> None: ...

def place_order(repo: OrderRepo, id: str, qty: int) -> Order:
    if qty <= 0:
        raise ValueError("qty must be positive")
    order = Order(id=id, qty=qty)
    repo.save(order)
    return order

# --- adapters/sql_order_repo.py ---
class SqlOrderRepo:                           # adapter
    def __init__(self, engine): self._engine = engine
    def save(self, order: Order) -> None:
        with self._engine.begin() as conn:
            conn.execute(...)

# --- api/http.py ---
# @app.post("/orders") calls place_order(repo, id, qty)
```
**Why this is better:**
- Domain rule tested with 3 lines and no infrastructure
- Swapping SQL for DynamoDB = new adapter; domain untouched
- HTTP framework change = rewrite `api/`, domain untouched

## Trade-offs & Alternatives

| Approach | Pros | Cons | Use when |
|---|---|---|---|
| Hexagonal | Long-lived domain, easy tests, tech-agnostic | More packages, initial ceremony | Long-lived services |
| Layered (N-tier) | Familiar, less ceremony | Deps often point wrong way | Small teams, CRUD |
| Transaction Script | Simplest | No domain model | Very simple apps |
| Event-driven / DDD | Rich domain, loose coupling | Learning curve | Complex enterprise domains |

Default: hexagonal for services that matter; transaction scripts for everything else.

## Common Pitfalls
- **Anemic ports** — a port that's `save`, `get`, `delete`, `update` is really just an ORM with extra steps.
- **Leaky types** — returning a SQLAlchemy row or Pydantic model from the repo brings the framework into the domain.
- **Over-hexagonalization** — every script gets three layers; don't.
- **Adapters depending on adapters** — adapters should depend on the domain, not each other.
- **Tests coupling to adapters** — unit-test the domain in isolation; adapter tests are integration tests.
- **Use-case bloat** — use-cases calling use-cases calling use-cases becomes a new layer of spaghetti.

## Verification / Testing

```python
# filename: test_place_order.py
from dataclasses import dataclass
import pytest

@dataclass
class InMemoryRepo:
    saved: list = None
    def __post_init__(self): self.saved = []
    def save(self, order): self.saved.append(order)

def test_place_order_rejects_non_positive_qty() -> None:
    from pattern import place_order
    with pytest.raises(ValueError):
        place_order(InMemoryRepo(), id="o1", qty=0)

def test_place_order_saves() -> None:
    from pattern import place_order
    repo = InMemoryRepo()
    order = place_order(repo, id="o1", qty=3)
    assert repo.saved == [order]
```
No DB, no framework, no mocks — a clean hexagon makes this the norm.

## Prevention / Mitigation / Remediation
1. Freeze a dependency direction rule: `domain/` imports nothing from `adapters/` or `api/`.
2. Enforce it mechanically with `import-linter` "layers" contract.
3. Define one `Protocol` per port; keep methods minimal and domain-phrased (not SQL-phrased).
4. Return domain types from adapters; never leak ORM rows or Pydantic models.
5. Wire everything in a single composition root (`main.py` or `bootstrap.py`).
6. Add one acceptance test per use-case that exercises the real domain path with fakes.

## Tools & Automation

| Tool | Purpose | Example invocation |
|---|---|---|
| `import-linter` | Enforce layer boundaries | `lint-imports --config .importlinter` |
| `pytest` | Drive domain tests with fakes | `pytest tests/domain/` |
| `testcontainers` | Spin real infra for adapter tests | `pytest tests/adapters/` |
| `mypy` / `pyright` | Verify Protocol conformance | `mypy --strict src/` |

## Standards & References
- **Original paper:** Alistair Cockburn, [*Hexagonal Architecture*](https://alistair.cockburn.us/hexagonal-architecture/) (2005)
- **Books:** Percival & Gregory, *Architecture Patterns with Python*; Martin, *Clean Architecture*; Vernon, *Implementing Domain-Driven Design*
- **Related:** Onion Architecture (Palermo), Clean Architecture (Martin) — same shape, different vocabulary

## Related Concepts
- [[dependency-injection]] — the mechanism that plugs adapters into ports
- [[repository-pattern]] — the most common port
- [[single-responsibility]] — hexagonal is SRP at architectural scale
- [[dataclasses-vs-pydantic]] — domain uses dataclasses, adapters handle Pydantic

## Checklist (copy into PR reviews)
- [ ] `domain/` imports nothing from `adapters/`, `api/`, or third-party I/O libs
- [ ] Ports are `Protocol` classes phrased in domain vocabulary
- [ ] Adapters live in their own package and implement a single port each
- [ ] Use-cases are pure functions or light classes receiving ports via DI
- [ ] `import-linter` contracts are in CI
- [ ] Domain tests need no DB, no network, no framework

> [!TIP]
> **Senior move:** write the first version of a new use-case with an `InMemoryRepo` and no HTTP layer at all. Only add the SQL adapter and the HTTP route after the domain test passes. You'll discover missing ports, ambiguous vocabulary, and accidental invariants — cheaply, before the framework constrains your thinking.
