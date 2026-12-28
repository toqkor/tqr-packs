---
type: Reference
id: repository-pattern
title: "Repository pattern"
domain: "Software Engineering"
subdomain: "patterns"
tags: [repository, persistence, ddd, abstraction, unit-of-work]
aliases: ["repo pattern"]
difficulty: "advanced"
bloom_levels: [apply, analyze, evaluate]
status: stable
last_reviewed: "2026-04-25"
related:
  - hexagonal-architecture
  - dependency-injection
  - dataclasses-vs-pydantic
  - single-responsibility
standards_refs:
  other: ["Fowler, PoEAA (2002)", "Evans, Domain-Driven Design (2003)", "Percival & Gregory Ch. 2"]
generated: { by: "process:tqr-consolidation", at: "2026-09-06T08:48:00Z" }
---

# Repository pattern

> [!NOTE]
> **TL;DR:** A repository is a collection-like interface for fetching and storing domain entities, hiding the underlying storage. Reach for it when you want the domain to say "get me order 42" without knowing if 42 lives in Postgres, Redis, or a file. The biggest trap is making the repo a thin wrapper over an ORM — then you gain abstraction cost with no abstraction.

## Problem / Symptom / Diagnosis
Service methods reach into SQLAlchemy sessions directly. Adding a cache means editing every caller. Moving from Postgres to a document DB breaks dozens of files. Tests need a live DB to exercise enterprise rules. The domain knows too much about persistence.

## ELI10 — Plain-language explanation
Imagine a library. You don't care whether books are on shelves, in a basement, or at another branch — you tell the librarian "I want book 42" and they figure it out. A repository is your librarian. The domain just asks; the repo handles shelves, caches, indexes, and network trips.

## Metaphor / Analogy
A valet parking service. You hand over a ticket, get your car. You don't know which lot, which level, or if they moved it. Swap the garage — the valet interface stays. That's a repository.

## Why / When / How — the reference triad
**Why it exists:** to let the domain express "what" it needs in collection terms (`find`, `add`, `remove`) while persistence handles the "how".

**When to reach for it:**
- Domain with real invariants (not a CRUD table editor)
- Multiple storage backends (primary DB + cache + search index)
- Need to test enterprise logic without a database
- Swapping persistence is a realistic possibility

**When NOT to use it:**
- Simple CRUD app — ORM is already the abstraction
- Reporting queries with complex joins (bypass the repo, use a read model)
- You won't have more than one implementation

**How it works (mechanics):** Define a `Protocol` or ABC with collection-like methods (`add`, `get`, `list_by_*`). Implement it once per backend (`SqlOrderRepo`, `InMemoryOrderRepo`). Methods return **domain objects**, not ORM rows. Pair with a Unit-of-Work to manage transactions across repos.

## Anti-pattern vs. Pattern

### ❌ Anti-pattern
```python
# filename: antipattern.py
# Thin wrapper that leaks the ORM — pointless abstraction
class OrderRepo:
    def __init__(self, session): self.session = session
    def get(self, id: str):
        return self.session.query(OrderORM).filter_by(id=id).first()  # leaks ORM type
    def list_all(self):
        return self.session.query(OrderORM).all()
    def raw_sql(self, sql):                                            # escape hatch kills it
        return self.session.execute(sql)
```
**Why this is bad:**
- Returns ORM objects; domain code still depends on SQLAlchemy
- `raw_sql` escape hatch means "abstraction" isn't enforced
- Methods are generic CRUD, not domain vocabulary

### ✅ Pattern
```python
# filename: pattern.py
from dataclasses import dataclass
from typing import Protocol

@dataclass(frozen=True)
class Order:
    id: str
    customer_id: str
    total_cents: int

class OrderRepo(Protocol):
    def add(self, order: Order) -> None: ...
    def get(self, id: str) -> Order | None: ...
    def find_unpaid_for(self, customer_id: str) -> list[Order]: ...   # domain-phrased

class SqlOrderRepo:
    def __init__(self, session): self._session = session
    def add(self, order: Order) -> None:
        self._session.add(_to_orm(order))
    def get(self, id: str) -> Order | None:
        row = self._session.get(OrderORM, id)
        return _to_domain(row) if row else None
    def find_unpaid_for(self, customer_id: str) -> list[Order]:
        rows = self._session.query(OrderORM).filter_by(
            customer_id=customer_id, paid=False).all()
        return [_to_domain(r) for r in rows]

class InMemoryOrderRepo:              # for tests
    def __init__(self) -> None: self._data: dict[str, Order] = {}
    def add(self, order: Order) -> None: self._data[order.id] = order
    def get(self, id: str) -> Order | None: return self._data.get(id)
    def find_unpaid_for(self, customer_id: str) -> list[Order]:
        return [o for o in self._data.values() if o.customer_id == customer_id]
```
**Why this is better:**
- Domain-phrased methods (`find_unpaid_for`) encode intent
- Always returns domain `Order`, never an ORM row
- `InMemoryOrderRepo` makes domain tests fast and DB-free

## Trade-offs & Alternatives

| Approach | Pros | Cons | Use when |
|---|---|---|---|
| Repository + UoW | Clean domain, swappable, testable | Upfront cost, ORM mapping | Rich domains, long-lived services |
| Active Record (ORM directly) | Less code, fast start | Domain coupled to ORM | Simple CRUD |
| Data Mapper (ORM-managed) | Good separation | Complex config | Heavy ORM users |
| CQRS with read models | Optimized reads | Two models to maintain | Reporting-heavy workloads |
| Raw SQL in a function | Transparent, no magic | Scattered queries | Single-purpose scripts |

Default: repository for write-side domain logic; direct queries or read models for complex reports.

## Common Pitfalls
- **Leaky abstractions** — returning ORM rows, SQLAlchemy `Query`, or pandas DataFrames.
- **Generic CRUD methods** — `find_by(**kwargs)` defeats the domain vocabulary.
- **N+1 queries** — lazy loading on returned entities bites once they leave the session.
- **Transactions in the repo** — repos should participate, not own; use a Unit-of-Work.
- **Huge aggregates** — a repo returning a 500-field object hides real performance problems.
- **Test doubles diverging** — your in-memory repo implements `find_unpaid_for` differently from SQL.

## Verification / Testing

```python
# filename: test_repo.py
from pattern import Order, InMemoryOrderRepo

def test_find_unpaid_matches_by_customer() -> None:
    repo = InMemoryOrderRepo()
    repo.add(Order("o1", "c1", 1000))
    repo.add(Order("o2", "c2", 500))
    assert [o.id for o in repo.find_unpaid_for("c1")] == ["o1"]

# A separate integration test exercises SqlOrderRepo against a real DB
# and asserts the SAME behavior — contract tests keep fakes honest.
```

## Prevention / Mitigation / Remediation
1. Map every port to a repository sized to one aggregate (DDD sense).
2. Use conversion helpers (`_to_domain`, `_to_orm`) kept in the adapter, not in the domain.
3. Pair with a Unit-of-Work that owns session/transaction lifecycle.
4. Add contract tests: same test suite run against both fake and real repo.
5. Ban direct ORM imports from `domain/` via `import-linter`.

## Tools & Automation

| Tool | Purpose | Example invocation |
|---|---|---|
| `import-linter` | Ban ORM imports in domain | `lint-imports --config .importlinter` |
| `pytest` | Drive domain tests with in-memory repo | `pytest tests/domain/` |
| `testcontainers` | Real DB for contract tests | `pytest tests/integration/` |
| `sqlalchemy` / `psycopg3` | Backend implementation | — |

## Standards & References
- **Books:** Fowler, *Patterns of Enterprise Application Architecture* (2002) Ch. 10; Evans, *Domain-Driven Design* (2003); Percival & Gregory Ch. 2 and Ch. 6 (Unit of Work)
- **Articles:** Fowler, [*Repository*](https://martinfowler.com/eaaCatalog/repository.html)

## Related Concepts
- [[hexagonal-architecture]] — repository is the canonical port
- [[dependency-injection]] — how repos reach the use-case
- [[dataclasses-vs-pydantic]] — repos return dataclasses, not Pydantic
- [[single-responsibility]] — one repo per aggregate

## Checklist (copy into PR reviews)
- [ ] Repo methods return domain objects, never ORM rows
- [ ] Method names use domain vocabulary (`find_unpaid_for`, not `find_by`)
- [ ] One repo per aggregate; no "GenericRepo"
- [ ] `InMemory*Repo` exists for every port and mirrors real behavior
- [ ] Contract tests run the same cases against fake and real
- [ ] Transactions managed by a Unit-of-Work, not in repo methods

> [!TIP]
> **Senior move:** when a new query gets requested, resist adding a method like `find_by_status_and_date_range_and_customer`. If the shape of the call keeps growing, it's a sign the read side wants its own model — split reads from writes (CQRS-light) and let reports query the DB directly through a dedicated read adapter.
