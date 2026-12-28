---
type: Reference
id: strategy-pattern
title: "Strategy pattern (Pythonic)"
domain: "Software Engineering"
subdomain: "design-patterns"
tags: [strategy, gof, first-class-functions, protocol, polymorphism]
aliases: ["policy pattern"]
difficulty: "intermediate"
bloom_levels: [apply, analyze, evaluate]
status: stable
last_reviewed: "2026-04-25"
related:
  - dependency-injection
  - single-responsibility
  - replace-conditional-with-polymorphism
  - type-hints-gradual
standards_refs:
  other: ["GoF Design Patterns (1994)", "Fluent Python 2e Ch. 10"]
generated: { by: "process:tqr-consolidation", at: "2026-09-06T08:48:00Z" }
---

# Strategy pattern (Pythonic)

> [!NOTE]
> **TL;DR:** Swap an algorithm at runtime by passing it in as a function or a small object. Reach for it when a function branches on a type/flag and each branch has non-trivial logic. The biggest trap is porting the Java version — in Python, a function is usually enough; a class hierarchy is overkill.

## Problem / Symptom / Diagnosis
A `calculate_discount(customer, order)` function grew a chain of `if customer.type == "vip": ... elif customer.type == "student": ...`. Each branch has 20 lines. Adding "employee" means editing the function and re-reading every unrelated branch. Unit-testing one branch pulls the rest in as baggage.

## ELI10 — Plain-language explanation
Imagine a video game where you can swap weapons. The player ("context") holds one weapon ("strategy"). Pressing attack always does the same thing from the player's view, but what actually happens depends on the weapon — sword swings, bow shoots, wand fizzles. New weapon? Drop it in, no rewrite of the player.

## Metaphor / Analogy
The strategy pattern is Netflix's "sort by": same UI button, different orderings plugged in. Swapping the sort doesn't change the list; adding a new sort doesn't break the old ones.

## Why / When / How — the reference triad
**Why it exists:** to replace conditional logic that branches on type or flag with polymorphism, so each variant lives alone and new variants extend without editing.

**When to reach for it:**
- A function switches on a string/enum with ≥ 3 branches of non-trivial code
- Variants get added over time from different teams or plugins
- You need to pick behavior at runtime based on config
- Testing one branch means pulling in all the others

**When NOT to use it:**
- Two branches of one-line each — `if/else` is clearer
- Branches that share heavy state — extraction invents awkward shared types
- Hot inner loops where indirection hurts performance measurably

**How it works (mechanics):** Extract the variable behavior to a **callable** (function or object with `__call__`), pass it to the context, and call it. Use a `Protocol` for the type, a dict to register strategies, and DI to inject.

## Anti-pattern vs. Pattern

### ❌ Anti-pattern
```python
# filename: antipattern.py
from dataclasses import dataclass

@dataclass
class Order:
    customer_type: str
    total: float

def discount(order: Order) -> float:
    if order.customer_type == "vip":
        # 10% off, free shipping
        return order.total * 0.10
    elif order.customer_type == "student":
        # 15% off for orders under 100
        return order.total * 0.15 if order.total < 100 else 0
    elif order.customer_type == "employee":
        return order.total * 0.30
    return 0.0
```
**Why this is bad:**
- Adding a new type edits this function — OCP violation
- Each branch's test has to import the whole function
- Branch conditions drift over time

### ✅ Pattern
```python
# filename: pattern.py
from dataclasses import dataclass
from typing import Callable

@dataclass(frozen=True)
class Order:
    customer_type: str
    total: float

Discount = Callable[[Order], float]                     # strategy type

def vip_discount(o: Order) -> float:
    return o.total * 0.10

def student_discount(o: Order) -> float:
    return o.total * 0.15 if o.total < 100 else 0.0

def employee_discount(o: Order) -> float:
    return o.total * 0.30

def no_discount(_: Order) -> float:
    return 0.0

STRATEGIES: dict[str, Discount] = {
    "vip": vip_discount,
    "student": student_discount,
    "employee": employee_discount,
}

def discount(order: Order, strategies: dict[str, Discount] = STRATEGIES) -> float:
    return strategies.get(order.customer_type, no_discount)(order)
```
**Why this is better:**
- New type = add a function + register in the dict; no edit to `discount`
- Each strategy is independently testable with zero imports
- `strategies` is injectable — alternate tables for tests or feature flags

## Trade-offs & Alternatives

| Approach | Pros | Cons | Use when |
|---|---|---|---|
| Function strategies + dict | Pythonic, lightweight | No shared state between strategies | Pure calculations |
| `Protocol` + classes | Supports state, methods | More ceremony | Strategies with config |
| Enum with methods | Self-contained | Harder to extend at runtime | Closed, stable sets |
| `match` statement (3.10+) | Readable for closed sets | Still a conditional, not open | Small, fixed number of cases |
| Plugin entry points | Third parties can extend | Discovery cost | Extensible applications |

Default: functions in a dict. Promote to `Protocol` classes only when strategies need state.

## Common Pitfalls
- **Shared mutable state** — strategies sharing module-level state creates subtle coupling.
- **Strategy explosion** — 40 strategies suggests a missing parameter or a wrong decomposition.
- **Global registry** — `STRATEGIES` as a module global is fine, but pass it as a parameter in tests.
- **Type erasure** — `dict[str, Callable]` loses the signature; use `Protocol` or `Callable[..., ...]` when you need tighter typing.
- **Selection logic drift** — if picking the strategy itself becomes complex, extract a selector.

## Verification / Testing

```python
# filename: test_strategy.py
from pattern import Order, vip_discount, student_discount, discount

def test_each_strategy_independently() -> None:
    assert vip_discount(Order("vip", 100)) == 10.0
    assert student_discount(Order("student", 50)) == 7.5
    assert student_discount(Order("student", 200)) == 0.0

def test_unknown_type_gets_no_discount() -> None:
    assert discount(Order("anonymous", 100)) == 0.0

def test_strategies_are_injectable() -> None:
    fake = {"vip": lambda o: 999.0}
    assert discount(Order("vip", 1.0), strategies=fake) == 999.0
```

## Prevention / Mitigation / Remediation
1. Find `if x == "a": ... elif x == "b": ...` chains with ≥ 3 non-trivial branches.
2. Extract each branch to a function with the same signature.
3. Register in a dict keyed by the discriminator.
4. Replace the chain with a dict lookup + default.
5. Inject the dict to make testing and flagging easy.

## Tools & Automation

| Tool | Purpose | Example invocation |
|---|---|---|
| `ruff` | `PLR6301` flags methods not using `self` — promote to functions | `ruff check --select PLR6301 src/` |
| `radon` | Catch high-cyclomatic-complexity functions | `radon cc -n B src/` |
| `mypy` / `pyright` | Enforce strategy signature | `mypy --strict src/` |

## Standards & References
- **Books:** GoF, *Design Patterns* (1994) pp. 315–323; *Fluent Python* 2e Ch. 10 "Design Patterns with First-Class Functions"
- **Articles:** Luciano Ramalho, [Classic Patterns in Python](https://fluentpython.com/)

## Related Concepts
- [[dependency-injection]] — strategies are typically injected
- [[replace-conditional-with-polymorphism]] — the refactoring that leads here
- [[single-responsibility]] — each strategy owns one variant
- [[type-hints-gradual]] — `Callable`/`Protocol` types the strategy

## Checklist (copy into PR reviews)
- [ ] `if/elif` chains on a type/flag with ≥ 3 non-trivial branches are strategies
- [ ] Each strategy is a function (or small class) with an identical signature
- [ ] Registration is a dict, injectable for tests
- [ ] A default (`no-op`) strategy handles unknown keys gracefully
- [ ] No module-level mutable state shared between strategies
- [ ] Tests exercise each strategy in isolation

> [!TIP]
> **Senior move:** when the strategy selector itself becomes a branching mess ("pick VIP if customer.type is VIP AND region is US AND tier > 3"), you have a **selector strategy** hiding inside. Extract it separately. Two small strategies (selection + calculation) beat one tangled one.
