---
type: Reference
id: replace-conditional-with-polymorphism
title: "Replace Conditional with Polymorphism"
domain: "Refactoring & Code Quality"
subdomain: "simplifying-conditionals"
tags: [refactoring, polymorphism, conditional, fowler, strategy, ocp]
aliases: ["Replace Type Code with Subclasses"]
difficulty: "advanced"
bloom_levels: [analyze, evaluate, create]
status: stable
last_reviewed: "2026-04-25"
related:
  - strategy-pattern
  - single-responsibility
  - extract-function
  - type-hints-gradual
standards_refs:
  other: ["Fowler, Refactoring 2e Ch. 10 (p. 272)", "Refactoring.Guru — Replace Conditional with Polymorphism"]
generated: { by: "process:tqr-consolidation", at: "2026-09-06T08:48:00Z" }
---

# Replace Conditional with Polymorphism

> [!NOTE]
> **TL;DR:** When the same `if/elif` on a type discriminator appears in many places, push the variation into separate classes (or strategy functions) and let dispatch happen by type. Reach for it when adding a new variant means editing five files. The biggest trap is reaching for class hierarchies when a dict of functions or a `match` would be simpler — Python rewards the lighter tool.

## Problem / Symptom / Diagnosis
A `kind`/`type`/`role` field gates every meaningful behavior: `if shape.kind == "circle": area = ...`. The same conditional appears in `area`, `perimeter`, `draw`, and `serialize`. Adding `triangle` means hunting all of them. **Shotgun Surgery** smell with a clear pattern: a discriminator string drives variation.

## ELI10 — Plain-language explanation
Imagine asking each animal at the zoo "are you a dog? Then bark. Are you a cat? Then meow." Annoying — and you forget some animals when you ask new questions. Better: each animal already knows its sound. You just say "make your sound." The if/else moves *into the animal*, where it belongs.

## Metaphor / Analogy
Polymorphism is "ask the object" instead of "interrogate the object." Like asking a chef to make their specialty rather than a host running through a list of "are you Italian? Are you Thai?"

## Why / When / How — the reference triad
**Why it exists:** scattered conditionals on a type field violate the Open/Closed Principle — every new variant edits every site. Polymorphism makes adding a variant *additive*: new class, no edits.

**When to reach for it:**
- A discriminator (`kind`, `type`) appears in 3+ conditionals
- Each branch has substantial behavior
- Variants are added over time
- Tests for one branch require setup for the others

**When NOT to use it:**
- Two branches with one-line bodies — `if/else` is clearer
- Variants share heavy state — splitting forces awkward sharing
- Closed sets you control fully — a `match` statement (3.10+) plus a small dict is often cleaner

**How it works (mechanics):** define a base type (ABC, `Protocol`, or just a function signature). Move each branch's logic into a separate class or function. Replace conditional sites with `obj.method()` or `dispatch[obj.kind](obj)`. The discriminator either disappears (full polymorphism) or shrinks to one place (strategy table).

## Anti-pattern vs. Pattern

### ❌ Anti-pattern
```python
# filename: antipattern.py
from dataclasses import dataclass
from math import pi

@dataclass
class Shape:
    kind: str
    radius: float = 0.0
    side: float = 0.0
    width: float = 0.0
    height: float = 0.0

def area(s: Shape) -> float:
    if s.kind == "circle":
        return pi * s.radius ** 2
    elif s.kind == "square":
        return s.side ** 2
    elif s.kind == "rect":
        return s.width * s.height
    raise ValueError(s.kind)

def perimeter(s: Shape) -> float:
    if s.kind == "circle":
        return 2 * pi * s.radius
    elif s.kind == "square":
        return 4 * s.side
    elif s.kind == "rect":
        return 2 * (s.width + s.height)
    raise ValueError(s.kind)
```
**Why this is bad:**
- Same `if/elif` in every operation
- One `Shape` carries fields it doesn't use (memory + confusion)
- Adding `triangle` edits two functions, both error-prone

### ✅ Pattern
```python
# filename: pattern.py
from dataclasses import dataclass
from math import pi
from typing import Protocol

class Shape(Protocol):
    def area(self) -> float: ...
    def perimeter(self) -> float: ...

@dataclass(frozen=True)
class Circle:
    radius: float
    def area(self) -> float: return pi * self.radius ** 2
    def perimeter(self) -> float: return 2 * pi * self.radius

@dataclass(frozen=True)
class Square:
    side: float
    def area(self) -> float: return self.side ** 2
    def perimeter(self) -> float: return 4 * self.side

@dataclass(frozen=True)
class Rect:
    width: float
    height: float
    def area(self) -> float: return self.width * self.height
    def perimeter(self) -> float: return 2 * (self.width + self.height)

def total_area(shapes: list[Shape]) -> float:
    return sum(s.area() for s in shapes)
```
**Why this is better:**
- New shape = one class, no edits to existing code (OCP)
- No "wrong-fields-for-this-kind" possibility
- Calling code is type-erasing: `s.area()` works for all

## Trade-offs & Alternatives

| Approach | Pros | Cons | Use when |
|---|---|---|---|
| Polymorphism (classes) | OCP, structural | More files, types | Variants with own state |
| Strategy table (`dict[str, Callable]`) | Lightweight, Pythonic | No state, type-erased | Pure functions per variant |
| `match` statement (3.10+) | Readable, exhaustive (with sealed sets) | Still a centralized switch | Closed, infrequent additions |
| `functools.singledispatch` | Open dispatch on type | One arg dispatch only | Adding ops to existing types |
| Original `if/elif` | Simple | OCP violation | Two trivial branches |

Default in Python: classes when each variant has state; `singledispatch` or strategy dict for functional variation; `match` for tight closed sets.

## Common Pitfalls
- **Inheritance for code reuse** — if `Square` and `Circle` share nothing, don't invent a base class with stubs.
- **Half-extracted dispatch** — moving `area` to classes but leaving `perimeter` as a switch keeps the smell.
- **Type code stays around** — leaving `kind: str` on the new classes invites callers to switch on it again.
- **Visitor without need** — heavyweight when `singledispatch` would suffice.
- **Polymorphism across processes** — serialization (JSON) flattens types; reconstruct via factory.

## Verification / Testing

```python
# filename: test_polymorphism.py
from pattern import Circle, Square, Rect, total_area

def test_each_shape_computes_independently() -> None:
    assert Circle(1).area() > 3.14
    assert Square(2).area() == 4
    assert Rect(2, 3).area() == 6

def test_total_area_is_polymorphic() -> None:
    assert total_area([Circle(1), Square(2), Rect(2, 3)]) > 13
```

## Prevention / Mitigation / Remediation
1. Grep for `if x.kind ==` / `match x.type:` / `isinstance` cascades.
2. List the operations that branch on the discriminator.
3. Create a class/strategy per variant; move the per-variant body in.
4. Replace each conditional site with method/strategy invocation.
5. Add `singledispatch` if open extension across modules is needed.
6. Delete the discriminator field once all sites are migrated.

## Tools & Automation

| Tool | Purpose | Example invocation |
|---|---|---|
| `mypy` / `pyright` | Catches missing methods on `Protocol` | `mypy --strict src/` |
| `radon` | Complexity drops after refactoring | `radon cc -a -n B src/` |
| `ruff` | `SIM102/103` simplify-if; `PLR2004` magic-strings | `ruff check src/` |
| `functools.singledispatch` | Open dispatch | stdlib |

## Standards & References
- **Books:** Fowler, *Refactoring* 2e Ch. 10 (p. 272 "Replace Conditional with Polymorphism"); GoF *Design Patterns*
- **Web:** [Refactoring.Guru — Replace Conditional with Polymorphism](https://refactoring.guru/replace-conditional-with-polymorphism)
- **PEP:** PEP 634/636 (`match` statement)

## Related Concepts
- [[strategy-pattern]] — the design pattern this refactoring implements
- [[single-responsibility]] — each class now owns one variant
- [[extract-function]] — first step inside each branch
- [[type-hints-gradual]] — `Protocol` types the polymorphism

## Checklist (copy into PR reviews)
- [ ] No discriminator field (`kind`, `type`) drives multiple `if/elif` chains
- [ ] Each variant lives in its own class or strategy
- [ ] No "shotgun" — adding a variant means adding files, not editing many
- [ ] `Protocol` or ABC types the contract
- [ ] No `kind`-style field survives on the new classes
- [ ] `match` used where the set is closed and centralized

> [!TIP]
> **Senior move:** in Python, prefer `Protocol` over abstract base classes for the contract. You get structural typing — third-party classes satisfy the contract without inheriting from your code. That's the whole point of polymorphism: the caller doesn't care *which* class, only *that it answers*.
