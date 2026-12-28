---
type: Reference
id: extract-function
title: "Extract Function"
domain: "Refactoring & Code Quality"
subdomain: "composing-methods"
tags: [refactoring, extract-function, extract-method, fowler, naming]
aliases: ["Extract Method"]
difficulty: "intermediate"
bloom_levels: [apply, analyze, evaluate]
status: stable
last_reviewed: "2026-04-25"
related:
  - long-method-smell
  - single-responsibility
  - context-managers
  - generators-iterators
standards_refs:
  other: ["Fowler, Refactoring 2e Ch. 6 (p. 106)", "Refactoring.Guru — Extract Method"]
generated: { by: "process:tqr-consolidation", at: "2026-09-06T08:48:00Z" }
---

# Extract Function

> [!NOTE]
> **TL;DR:** When a fragment of code can be named, give it its own function. Reach for it whenever a comment explains "what" code does, when a block has clear inputs and outputs, or when the same lines appear twice. The biggest trap is extracting *too late* — by the time the function is "obvious," the duplicate has spread.

## Problem / Symptom / Diagnosis
A 40-line method does five things separated by blank lines or `# now we calculate tax` comments. Reading the method requires holding too much state. Two methods share 12 nearly-identical lines. Tests must drive the whole method to test one branch. The method passes a "this looks fine" review but breaks when anyone touches it.

## ELI10 — Plain-language explanation
A long recipe card with no headings is hard to follow. Splitting it into "Make sauce", "Cook pasta", "Combine" makes each step a unit you can read, replace, or reuse. Extracting a function gives a name to a chunk of code so the surrounding code reads like the recipe headings, not the soggy details.

## Metaphor / Analogy
Long code without extraction is one giant paragraph; extraction is adding sentence breaks and a heading. Same content, vastly more readable.

## Why / When / How — the reference triad
**Why it exists:** human working memory holds ~4 chunks. Code that exceeds that overwhelms readers. Naming a chunk converts it from "lines I have to read" to "step I trust."

**When to reach for it:**
- A comment explains *what* a block does — the comment is a function name
- The same fragment appears in 2+ places (DRY)
- A method's body is structured by blank lines or section comments
- A method exceeds ~20 lines or ~10 cyclomatic complexity
- You can't unit-test a step without driving the whole method

**When NOT to use it:**
- The fragment uses many local variables (extraction creates a 7-parameter function — fix the variables first)
- The extracted name would be `do_this_then_that` — that's a different smell
- The block is one obvious line; renaming a variable is enough

**How it works (mechanics):** Fowler's recipe is roughly: (1) create a new empty function with an intention-revealing name; (2) copy the fragment; (3) check for variables that go *into* the fragment — they become parameters; (4) check for variables that come *out* — return them; (5) replace the original fragment with a call; (6) compile/run tests after each tiny step.

## Anti-pattern vs. Pattern

### ❌ Anti-pattern
```python
# filename: antipattern.py
def print_invoice(order):
    # print banner
    print("***********************")
    print("****** Customer Owes **")
    print("***********************")

    # calculate outstanding
    outstanding = 0
    for line in order.lines:
        outstanding += line.amount

    # apply discount
    if order.created.year < 2026:
        outstanding *= 0.95

    # print details
    print(f"name: {order.customer}")
    print(f"amount: {outstanding}")
    print(f"due: {order.due_date}")
```
**Why this is bad:**
- The comments name the steps — the function is begging to be split
- `outstanding` snakes through three sections, hiding the data flow
- Testing the discount rule requires capturing stdout

### ✅ Pattern
```python
# filename: pattern.py
def print_invoice(order) -> None:
    _print_banner()
    outstanding = _calculate_outstanding(order)
    outstanding = _apply_legacy_discount(outstanding, order.created.year)
    _print_details(order, outstanding)

def _print_banner() -> None:
    print("***********************")
    print("****** Customer Owes **")
    print("***********************")

def _calculate_outstanding(order) -> float:
    return sum(line.amount for line in order.lines)

def _apply_legacy_discount(amount: float, year: int) -> float:
    return amount * 0.95 if year < 2026 else amount

def _print_details(order, outstanding: float) -> None:
    print(f"name: {order.customer}")
    print(f"amount: {outstanding}")
    print(f"due: {order.due_date}")
```
**Why this is better:**
- `print_invoice` reads like a table of contents
- `_apply_legacy_discount` and `_calculate_outstanding` are unit-testable in isolation
- The data flow is explicit in parameters and returns

## Trade-offs & Alternatives

| Approach | Pros | Cons | Use when |
|---|---|---|---|
| Extract Function | Names the intent, isolates testing | More function calls (negligible) | Default refactoring |
| Extract Variable | Localizes a name | Doesn't reduce method length | Single expression with weight |
| Extract Class | Groups extracted methods | Heavier change | Multiple related extractions |
| Inline (the opposite) | Removes excessive fragmentation | Loses the name | Over-extracted code |
| Leave a comment | Quickest | Comments rot, code doesn't | Never as the final state |

Default: extract first, judge the result, inline only if the extraction was wrong.

## Common Pitfalls
- **Bad names** — `helper`, `do_work`, `process` add no information. Rename until the call site reads aloud.
- **Too many parameters** — 5+ params usually means the original block had too many local variables; extract a value object first.
- **Extracting one-liners** — `def add_one(x): return x + 1` rarely earns its keep.
- **Extracting across mutating state** — if the fragment mutates `self`, extraction may need to return new state explicitly.
- **Hidden side effects** — moving I/O into a "calculate" function buries surprises.

## Verification / Testing

```python
# filename: test_extract.py
from pattern import _calculate_outstanding, _apply_legacy_discount
from dataclasses import dataclass

@dataclass
class Line: amount: float

@dataclass
class Order: lines: list

def test_outstanding_sums_lines() -> None:
    assert _calculate_outstanding(Order([Line(10), Line(20)])) == 30

def test_legacy_discount_applies_before_2026() -> None:
    assert _apply_legacy_discount(100.0, 2025) == 95.0

def test_no_discount_from_2026() -> None:
    assert _apply_legacy_discount(100.0, 2026) == 100.0
```
Each extracted function is testable in three lines — that's the payoff.

## Prevention / Mitigation / Remediation
1. After writing a method, count its sections (blank lines, comments). > 3? Extract them.
2. After every green test, look at the diff for emerging duplication; extract.
3. Use IDE refactoring (PyCharm, VSCode "Extract Method") — safer than manual edits.
4. Boy Scout Rule: any file you touch loses one bloated method this PR.
5. Set `radon` thresholds in CI to catch regression (`radon cc -n B`).

## Tools & Automation

| Tool | Purpose | Example invocation |
|---|---|---|
| PyCharm / VSCode | Safe Extract Method refactoring | "Refactor → Extract Method" |
| `radon` | Cyclomatic complexity per function | `radon cc -a -n B src/` |
| `ruff` | `PLR0915` too-many-statements | `ruff check --select PLR src/` |
| `rope` | Programmatic refactoring | `python -m rope.refactor.extract` |

## Standards & References
- **Books:** Fowler, *Refactoring* 2e Ch. 6 "A First Set of Refactorings" (p. 106 "Extract Function"); *Clean Code* Ch. 3 "Functions"
- **Web:** [Refactoring.Guru — Extract Method](https://refactoring.guru/extract-method)

## Related Concepts
- [[long-method-smell]] — the symptom that drives this refactoring
- [[single-responsibility]] — extraction at the function level
- [[context-managers]] — many `try/finally` extractions become `@contextmanager`
- [[generators-iterators]] — extracting a loop body often reveals a generator

## Checklist (copy into PR reviews)
- [ ] Methods have one section, not three with blank-line dividers
- [ ] Extracted names use intention-revealing verbs (no `process`/`handle`)
- [ ] Extracted functions have ≤ 4 parameters
- [ ] Each extracted function has at least one direct unit test
- [ ] No comment of the form "# now we ..." — that's a function name
- [ ] Cyclomatic complexity per function below team threshold (e.g., 8)

> [!TIP]
> **Senior move:** when you can't think of a name for the extracted function, the boundary is wrong — keep slicing or pick a different boundary. Fowler's heuristic: "If you have to spend effort looking at a fragment of code and figuring out what it's doing, then you should extract it into a function and name the function after the 'what'." If "what" doesn't fit a sentence, neither will the code.
