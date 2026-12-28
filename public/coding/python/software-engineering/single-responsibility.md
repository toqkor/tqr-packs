---
type: Reference
id: single-responsibility
title: "Single Responsibility Principle (SRP)"
domain: "Software Engineering"
subdomain: "solid"
tags: [solid, srp, cohesion, separation-of-concerns, design]
aliases: ["SRP", "one reason to change"]
difficulty: "intermediate"
bloom_levels: [analyze, evaluate, create]
status: stable
last_reviewed: "2026-04-25"
related:
  - dependency-injection
  - hexagonal-architecture
  - long-method-smell
  - extract-function
standards_refs:
  other: ["Martin, Clean Architecture (2017) Ch. 7", "Fowler on SRP"]
generated: { by: "process:tqr-consolidation", at: "2026-09-06T08:48:00Z" }
---

# Single Responsibility Principle (SRP)

> [!NOTE]
> **TL;DR:** A module should have **one reason to change** — one actor (role, user group, enterprise area) whose needs drive its evolution. Reach for SRP when a file keeps appearing in unrelated PRs or when unrelated tests break together. The trap is reading "one reason to change" as "one function" and chopping code into confetti.

## Problem / Symptom / Diagnosis
A `UserService` class grew to 800 lines. It handles auth, persistence, email notifications, and CSV export. Every team edits it; merge conflicts are weekly. Changing the email template breaks the auth tests because both use the same `send_user_update` method. The class has many reasons to change — one per team that depends on it.

## ELI10 — Plain-language explanation
Imagine a Swiss Army knife that's also a toaster, a phone, and a blender. When the toaster breaks, the whole thing goes to the shop and you lose your knife too. SRP says: make separate tools. The knife can change without the toaster caring, and neither affects your phone. Each tool has one job and one reason to get redesigned.

## Metaphor / Analogy
A restaurant kitchen assigns each station one job: grill, sauté, pastry, dish. When the menu changes the grill station, the pastry chef keeps going. If one person did all four, a recipe change would shut down the whole kitchen.

## Why / When / How — the reference triad
**Why it exists:** to localize change. Code that serves many actors ends up coupled to their conflicting priorities, and every change risks breaking an unrelated consumer.

**When to reach for it:**
- A module keeps showing up in PRs from multiple teams
- Unrelated tests break together on unrelated changes
- Adding a feature requires threading data through layers that don't care about it
- The class name contains "Manager", "Handler", "Service" with no adjective
- Methods cluster — some use fields A, B; others use X, Y; with no overlap

**When NOT to use it:**
- Tiny apps where the overhead of splitting exceeds the coupling cost
- Performance-critical inner loops where inlining matters
- The "responsibilities" are really one thing viewed from two angles

**How it works (mechanics):** "Responsibility" is defined by the **actor** requesting the change — a role or enterprise function. If Finance and HR both drive changes to a class, that class has two responsibilities. The fix is separation: extract classes along actor lines, connect via interfaces (Protocols in Python).

## Anti-pattern vs. Pattern

### ❌ Anti-pattern
```python
# filename: antipattern.py
class Employee:
    def __init__(self, id: str, name: str, hours: list[float]) -> None:
        self.id = id
        self.name = name
        self.hours = hours

    # Finance cares about this
    def calculate_pay(self) -> float:
        return sum(self.hours) * 50.0

    # HR cares about this
    def report_hours(self) -> str:
        return f"{self.name}: {sum(self.hours)}h"

    # DBA cares about this
    def save(self) -> None:
        # ... SQL ...
        pass
```
**Why this is bad:**
- Three actors share one class; one team's change can break the others
- Persistence is tangled with enterprise logic
- Testing `calculate_pay` requires a DB

### ✅ Pattern
```python
# filename: pattern.py
from dataclasses import dataclass

@dataclass(frozen=True)
class Employee:
    id: str
    name: str
    hours: tuple[float, ...]

class PayCalculator:        # Finance's concern
    def calculate(self, e: Employee) -> float:
        return sum(e.hours) * 50.0

class HoursReporter:        # HR's concern
    def report(self, e: Employee) -> str:
        return f"{e.name}: {sum(e.hours)}h"

class EmployeeRepository:   # DBA's concern
    def save(self, e: Employee) -> None: ...
```
**Why this is better:**
- Each actor owns one class; edits don't ripple
- `Employee` is a pure value object, trivially testable
- New concerns (e.g., `TaxReporter`) add a class without touching existing ones

## Trade-offs & Alternatives

| Approach | Pros | Cons | Use when |
|---|---|---|---|
| One class per actor | Low coupling, clear ownership | More files, longer import paths | Systems with 3+ actors |
| Fat class | Simple navigation, one import | Merge hell, tangled tests | Tiny scripts |
| Feature modules (vertical slices) | Cohesion by feature | Cross-feature logic duplicates | Bounded contexts |
| Protocols + adapters | Swap implementations freely | One more layer | Library boundaries |

Default: extract along actor lines as soon as two teams edit the same class.

## Common Pitfalls
- **Misreading "one thing"** — splitting every method into its own class. SRP is about *actors*, not method count.
- **Actor confusion** — "the user" is too broad; finance-user, support-user, auditor-user are different actors.
- **Extracting too early** — premature splits invent coupling elsewhere.
- **God interfaces** — one `IEverything` Protocol all extracted classes implement defeats the point.
- **Data-and-behavior split** — pulling data into a "Model" and behavior into a "Service" for every entity creates anemic domain models (see related).

## Verification / Testing

```python
# filename: test_srp.py
from dataclasses import dataclass

@dataclass(frozen=True)
class Employee:
    name: str
    hours: tuple[float, ...]

class PayCalculator:
    def calculate(self, e: Employee) -> float:
        return sum(e.hours) * 50.0

def test_pay_calculator_does_not_need_db() -> None:
    # Test passes with zero infrastructure — that's SRP working
    e = Employee("Ada", (8.0, 8.0, 8.0))
    assert PayCalculator().calculate(e) == 1200.0
```
A healthy SRP split produces tests that need no mocks for concerns they don't own.

## Prevention / Mitigation / Remediation
1. **Name the actor** behind each method. Cluster methods by actor; split where clusters form.
2. Use `git log --follow` to see which teams historically touched the file — natural actor boundaries.
3. Extract classes in small steps: copy methods, delegate, deprecate original (strangler pattern).
4. Enforce layered boundaries with `import-linter` (contracts).
5. Add an ADR ("Architecture Decision Record") when you split — future maintainers need the "why".

## Tools & Automation

| Tool | Purpose | Example invocation |
|---|---|---|
| `radon` | Measure class/method cohesion and complexity | `radon cc -a src/` |
| `import-linter` | Enforce layer/actor boundaries | `lint-imports --config .importlinter` |
| `git log --follow` | Identify which actors drive changes | `git log --follow --stat src/user_service.py` |
| `ruff` | Caps on class/function size | `ruff check --select PLR0904 src/` |

## Standards & References
- **Books:** Martin, *Clean Architecture* (2017) Ch. 7; *Clean Code* Ch. 10 "Classes"
- **Articles:** Robert C. Martin, [The Single Responsibility Principle](https://blog.cleancoder.com/uncle-bob/2014/05/08/SingleReponsibilityPrinciple.html)
- **Related principles:** the rest of SOLID (OCP, LSP, ISP, DIP), Law of Demeter, Separation of Concerns

## Related Concepts
- [[dependency-injection]] — the way extracted classes wire together
- [[hexagonal-architecture]] — SRP at the architectural scale
- [[long-method-smell]] — SRP violated inside a single method
- [[extract-function]] — SRP's mechanical cousin for functions

## Checklist (copy into PR reviews)
- [ ] The class name names one actor or concept (not "Manager"/"Helper")
- [ ] Methods cluster on the same fields, not two disjoint sets
- [ ] Persistence, presentation, enterprise logic are in separate classes
- [ ] Changing a enterprise rule doesn't force changes to unrelated tests
- [ ] The file doesn't appear in PRs from three different teams this quarter
- [ ] A new concern adds a class, not a method to an existing one

> [!TIP]
> **Senior move:** when you can't decide whether to split, ask "if Finance wants a new payroll rule next quarter, which files must change?" If the answer includes files owned by HR or DBA, you have a responsibility leak. Draw the line where ownership should live, then move code to honor it.
