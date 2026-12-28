---
type: Reference
id: dataclasses-vs-pydantic
title: "Dataclasses vs Pydantic vs attrs"
domain: "Python Development"
subdomain: "data-modeling"
tags: [dataclasses, pydantic, attrs, immutability, validation, domain-model]
aliases: ["value objects in Python", "record types"]
difficulty: "intermediate"
bloom_levels: [analyze, evaluate, create]
status: stable
last_reviewed: "2026-04-25"
related:
  - type-hints-gradual
  - single-responsibility
  - input-validation
  - repository-pattern
standards_refs:
  peps: ["PEP 557", "PEP 681"]
  other: ["dataclasses stdlib docs", "pydantic.dev v2 docs", "attrs.org"]
generated: { by: "process:tqr-consolidation", at: "2026-09-06T08:48:00Z" }
---

# Dataclasses vs Pydantic vs attrs

> [!NOTE]
> **TL;DR:** `dataclasses` for internal domain types with zero dependencies; `pydantic` for data crossing process boundaries (HTTP, config, files) because it validates at runtime; `attrs` when you need features pre-dating `dataclasses` or the slot/converter system. The trap is using Pydantic everywhere "just in case" — it adds startup cost and couples your domain to a third-party base class.

## Problem / Symptom / Diagnosis
Every Python project ends up with dozens of small record types: `User`, `Order`, `Config`, `Event`. Writing them as hand-rolled classes means boilerplate `__init__`, `__eq__`, `__repr__`. Using bare dicts loses type information and invites `KeyError`. The question is *which* record library to pick, and the answer depends on whether data is **trusted** (internal) or **untrusted** (from the outside world).

## ELI10 — Plain-language explanation
Think of record types as custom boxes for holding related pieces of information — like a box labeled "User" that has slots for name, email, age. Python gives you three box-makers. The built-in one (`dataclasses`) makes simple boxes fast. Pydantic makes boxes that inspect anything you put in and yell if it's wrong — useful when strangers are dropping stuff in. `attrs` is the original box-maker with extra customization knobs.

## Metaphor / Analogy
- **dataclasses** — IKEA flat-pack. Cheap, assembles in minutes, does the job.
- **Pydantic** — a locked mailbox with an X-ray scanner. Nothing bad gets in, but the scanner costs money and time.
- **attrs** — handmade cabinet. More options, more craftsmanship, slight learning curve.

## Why / When / How — the reference triad
**Why these exist:** to stop hand-rolling `__init__`/`__eq__`/`__repr__`, to make intent explicit, and to either validate or trust input based on where it came from.

**When to reach for each:**
- `dataclasses` — domain entities, value objects, internal DTOs, anything you fully control
- `pydantic` — HTTP request/response bodies, config files, CLI args, data from queues or databases, anything from outside your process
- `attrs` — when you need `__slots__` by default, converters, validators with custom logic, or you're stuck supporting Python 3.6 (rare now)

**When NOT to use them:**
- Tuples/namedtuples for truly tiny records (2 fields, used once) — less ceremony
- `TypedDict` when the shape already exists as a JSON dict and you don't want to convert
- Don't use Pydantic models as SQLAlchemy models — the two validation systems fight

**How it works (mechanics):**
- `@dataclass` generates methods from class-level annotations at class-creation time (PEP 557)
- `pydantic.BaseModel` validates every field against its type annotation on `__init__` and on assignment (if `validate_assignment=True`)
- `@attrs.define` does similar code generation with `__slots__=True` by default and converter/validator hooks
- PEP 681 (`@dataclass_transform`) lets static checkers understand all three uniformly

## Anti-pattern vs. Pattern

### ❌ Anti-pattern
```python
# filename: antipattern.py
from pydantic import BaseModel

# Pydantic used for a pure internal value object — pays runtime validation cost
# on every construction, couples domain to Pydantic's base class
class Money(BaseModel):
    amount_cents: int
    currency: str

# Bare dict from HTTP — no validation, silent KeyError / type errors later
def handle_request(body: dict) -> Money:
    return Money(amount_cents=body["amount"], currency=body["ccy"])
```
**Why this is bad:**
- Internal domain leaks Pydantic as a dependency
- External input gets zero validation — `body["amount"]` could be `"abc"`
- Roles are inverted: Pydantic should guard the edge, not the core

### ✅ Pattern
```python
# filename: pattern.py
from dataclasses import dataclass, field
from pydantic import BaseModel, Field, PositiveInt

# Internal domain type — zero deps, immutable, fast
@dataclass(frozen=True, slots=True)
class Money:
    amount_cents: int
    currency: str

# Edge schema — validates the outside world once, converts to domain
class MoneyRequest(BaseModel):
    amount_cents: PositiveInt
    currency: str = Field(min_length=3, max_length=3)

    def to_domain(self) -> Money:
        return Money(self.amount_cents, self.currency.upper())
```
**Why this is better:**
- Domain stays pure and testable without Pydantic installed
- Validation happens exactly once, at the trust boundary
- Conversion is explicit and reviewable

## Trade-offs & Alternatives

| Approach | Pros | Cons | Use when |
|---|---|---|---|
| `@dataclass` | Stdlib, zero deps, frozen+slots supported | No runtime validation | Trusted internal types |
| `pydantic.BaseModel` | Runtime validation, JSON schema, serialization | Extra dep, startup cost, couples to v1/v2 | External I/O boundaries |
| `@attrs.define` | Slots by default, converters, validators, mature | Extra dep overlapping stdlib | Complex internal types needing converters |
| `NamedTuple` | Lightweight, tuple-compatible | Immutable only, inheritance quirks | Tiny records used once |
| `TypedDict` | No runtime cost, shape-checks dicts | No validation, no methods | Sticking with dict shapes |

Default: `@dataclass(frozen=True, slots=True)` inside the domain, `pydantic.BaseModel` at the edges.

## Common Pitfalls
- **Mutable default values** — `list`/`dict` as a field default shares across instances. Use `field(default_factory=list)`.
- **Inheriting from Pydantic in the domain** — makes every unit test depend on Pydantic. Inject or convert instead.
- **Forgetting `frozen=True`** — a value object that can mutate is secretly a mini database.
- **Ignoring `slots=True`** — doubles memory on fleets of small objects.
- **Pydantic v1 vs v2 confusion** — v2 rewrote almost everything; pin the major version and don't mix.
- **Comparing a `dataclass` to a `BaseModel`** — `__eq__` semantics differ; convert first.

## Verification / Testing

```python
# filename: test_records.py
from dataclasses import dataclass, FrozenInstanceError
import pytest

@dataclass(frozen=True, slots=True)
class Money:
    amount_cents: int
    currency: str

def test_value_equality() -> None:
    assert Money(100, "USD") == Money(100, "USD")

def test_is_immutable() -> None:
    m = Money(100, "USD")
    with pytest.raises(FrozenInstanceError):
        m.amount_cents = 200  # type: ignore[misc]

def test_slots_prevent_new_attrs() -> None:
    m = Money(100, "USD")
    with pytest.raises(AttributeError):
        m.extra = "oops"      # type: ignore[attr-defined]
```

## Prevention / Mitigation / Remediation
1. Audit where Pydantic models are used — if the data never came from outside, convert to `@dataclass`.
2. Place Pydantic models in a `schemas/` or `api/` package distinct from `domain/`.
3. Add `frozen=True, slots=True` to every value object by default.
4. For config, keep a `Settings(BaseModel)` at the edge, convert to a frozen dataclass for the app to consume.
5. On Pydantic upgrades, read the migration guide and run tests with `-W error::DeprecationWarning`.

## Tools & Automation

| Tool | Purpose | Example invocation |
|---|---|---|
| `mypy` / `pyright` | Understand all three via PEP 681 | `mypy --strict src/` |
| `ruff` | `RUF012` flags mutable class defaults | `ruff check --select RUF012 src/` |
| `pydantic.TypeAdapter` | Validate arbitrary types without a full model | `TypeAdapter(list[Money]).validate_python(data)` |
| `pytest` | Confirm immutability and equality | `pytest tests/` |

## Standards & References
- **PEPs:** 557 (Data Classes), 681 (`dataclass_transform` for checker support)
- **Docs:** [dataclasses](https://docs.python.org/3/library/dataclasses.html), [Pydantic v2](https://docs.pydantic.dev/latest/), [attrs](https://www.attrs.org/)
- **Books:** *Fluent Python* 2e Ch. 5 "Data Class Builders"

## Related Concepts
- [[type-hints-gradual]] — all three rely on annotations
- [[input-validation]] — Pydantic is the most common Python validator
- [[single-responsibility]] — a domain entity shouldn't also parse HTTP
- [[repository-pattern]] — repositories return domain types, not DTOs

## Checklist (copy into PR reviews)
- [ ] Domain records use `@dataclass(frozen=True, slots=True)`
- [ ] Pydantic models live in `api/` or `schemas/`, not `domain/`
- [ ] No mutable default values (`default_factory=list` instead)
- [ ] External input converted to domain types at the boundary
- [ ] Pydantic major version pinned in `pyproject.toml`
- [ ] Frozen dataclasses tested for immutability

> [!TIP]
> **Senior move:** draw a hexagon around your domain. Pydantic lives at the edges (controllers, config loaders, queue consumers); dataclasses fill the middle. When a reviewer spots Pydantic creeping inward, treat it like a leak — the domain should be runnable with Pydantic uninstalled.
