---
type: Reference
id: cognitive-complexity
title: "Cognitive complexity (vs cyclomatic)"
domain: "Refactoring & Code Quality"
subdomain: "metrics"
tags: [complexity, cyclomatic, cognitive-complexity, sonar, mccabe, metrics]
aliases: ["readability metric"]
difficulty: "intermediate"
bloom_levels: [understand, analyze, evaluate]
status: stable
last_reviewed: "2026-04-25"
related:
  - long-method-smell
  - extract-function
  - type-hints-gradual
  - single-responsibility
standards_refs:
  other: ["McCabe (1976) - A Complexity Measure", "G. Ann Campbell, SonarSource — Cognitive Complexity (2018)"]
generated: { by: "process:tqr-consolidation", at: "2026-09-06T08:48:00Z" }
---

# Cognitive complexity (vs cyclomatic)

> [!NOTE]
> **TL;DR:** Cyclomatic complexity counts independent paths (great for testing); cognitive complexity counts how hard code is to *understand* (great for readability). Reach for cognitive when you want a "should we refactor?" gate. The biggest trap is treating either as a goal — they're indicators, not targets; chasing the number can produce code that scores well and reads worse.

## Problem / Symptom / Diagnosis
A function looks short but every reviewer asks for a walk-through. Cyclomatic complexity says it's fine — say, 7 — but it nests four `if`s deep with two early returns and a `while/break`. Bug density and PR review time both spike on this file. The metric you're using doesn't match the pain you're feeling.

## ELI10 — Plain-language explanation
Cyclomatic complexity counts how many different paths a tester has to cover. Cognitive complexity counts how hard the code is to *follow with your eyes*. Two functions can be equally testable but very differently readable: nested `if`s inside a loop are exhausting; a flat sequence of `if`s with early returns is easy. Cognitive complexity penalizes the exhausting kind.

## Metaphor / Analogy
Cyclomatic = number of forks in a road map (matters for the route planner). Cognitive = how confusing the road signs are once you're driving (matters for the driver). Both are real costs; they're not the same.

## Why / When / How — the reference triad
**Why both exist:** McCabe's cyclomatic complexity (1976) was designed for *test coverage* — every path needs a test. Campbell's cognitive complexity (SonarSource, 2018) was designed for *human readability* — nesting and discontinuities cost more than flat branches.

**When to use cyclomatic:**
- Determining minimum test cases needed for branch coverage
- Static analysis for safety-critical code (MISRA, DO-178C contexts)
- Quick "complexity ceiling" gate in CI

**When to use cognitive:**
- PR reviewer fatigue / readability gates
- Prioritizing refactoring backlog
- Communicating "this function feels too hard" with a number

**When NOT to chase either:**
- Boolean expressions (a single `if x and y and z and w` scores low cognitive but can still be unreadable — extract a `Predicate`)
- Generated or mechanically-derived code
- Tests (high branching is normal in parametrized tests)

**How cognitive scoring works (mechanics):** flat `if`/`else`/`for` adds 1; *nesting* one inside another adds an extra +1 *per level*; sequences of similar-kind boolean operators (`and`/`or` chains) add 1 once; recursion +1; `goto`-like jumps (`break`/`continue` to a label) penalized; sequential elif chains add 1 each but no nesting penalty.

## Anti-pattern vs. Pattern

### ❌ Anti-pattern (low cyclomatic, high cognitive)
```python
# filename: antipattern.py
def grade(x: int) -> str:
    # cyclomatic ~5; cognitive ~9 due to nesting
    if x is not None:                    # +1
        if x >= 0:                       # +1 (nested) +1 (nesting bonus)
            if x < 60:                   # +1 (nested) +2 (nesting bonus)
                return "F"
            else:                        # +1
                if x < 80:               # +1 (nested) +2 (nesting bonus)
                    return "B"
                else:                    # +1
                    return "A"
        else:
            return "invalid"
    return "missing"
```

### ✅ Pattern (same logic, lower cognitive)
```python
# filename: pattern.py
def grade(x: int | None) -> str:
    # cyclomatic ~5; cognitive ~5 — flat with early returns
    if x is None:                        # +1
        return "missing"
    if x < 0:                            # +1
        return "invalid"
    if x < 60:                           # +1
        return "F"
    if x < 80:                           # +1
        return "B"
    return "A"
```
**Why this is better:**
- Same paths, same testability, far less reading load
- Early returns flatten what was a 3-deep nest
- The reader's mental stack stays shallow

## Trade-offs & Alternatives

| Metric | Measures | Strength | Weakness |
|---|---|---|---|
| Cyclomatic (McCabe) | Test paths | Simple, language-agnostic | Treats nesting same as flat |
| Cognitive (SonarSource) | Reading effort | Matches reviewer fatigue | Less standardized |
| Halstead | Vocabulary/operands | Captures expression density | Dated, hard to interpret |
| Maintainability Index | Composite | Single number for dashboards | Magic formula |
| Lines of code | Volume | Trivial | Misleading on its own |

Default: track both cyclomatic and cognitive in CI. Block on cyclomatic > ~10 (test-debt); warn on cognitive > ~15 (readability-debt).

## Common Pitfalls
- **Goal-Hart's-law** — gaming the metric by chopping into one-liners.
- **One global threshold** — generated code, parsers, and validation will exceed any sane gate; allow exemptions.
- **Counting before refactoring** — measure on `main`, then improve; a metric without a baseline is noise.
- **Ignoring cognitive entirely** — cyclomatic-only gates miss the "hard to read" class.
- **Treating high complexity as someone else's job** — it never gets fixed if no one owns it.

## Verification / Testing

```bash
# filename: ci-complexity.sh
# Cyclomatic gate: fail if any function exceeds B (>10)
radon cc src/ --min B --total-average -nc

# Cognitive complexity (via SonarPython through SonarLint/SonarQube)
# or use cognitive-complexity-py:
pip install cognitive-complexity
python -m cognitive_complexity src/ --max 15
```

## Prevention / Mitigation / Remediation
1. Add `radon cc -n B` to CI as a hard gate; fail the build over threshold.
2. Add cognitive complexity check (SonarLint locally; SonarQube in CI) — warn first, then block.
3. Refactor highest-cognitive functions first — biggest wins per minute.
4. Prefer guard clauses + early returns over nested conditionals.
5. Extract long boolean predicates into named functions: `if is_eligible(user):` reads better than 4 chained conditions.
6. Don't gate tests — they branch heavily by design.

## Tools & Automation

| Tool | Purpose | Example invocation |
|---|---|---|
| `radon` | Cyclomatic + maintainability | `radon cc -a -n B src/` |
| `cognitive-complexity` (PyPI) | Cognitive metric | `python -m cognitive_complexity src/` |
| SonarQube / SonarLint | Both metrics, IDE feedback | configure project |
| `ruff` | `PLR0911/0912/0915` related caps | `ruff check --select PLR src/` |
| `mccabe` (flake8 plugin) | `--max-complexity` flag | `flake8 --max-complexity 10 src/` |

## Standards & References
- **Papers:** McCabe, [*A Complexity Measure*](https://www.literateprogramming.com/mccabe.pdf) (IEEE TSE, 1976)
- **White paper:** G. Ann Campbell, [*Cognitive Complexity*](https://www.sonarsource.com/resources/cognitive-complexity/) (SonarSource, 2018)
- **Books:** *Clean Code* Ch. 3; *Code Complete* 2e Ch. 19

## Related Concepts
- [[long-method-smell]] — closely correlated symptom
- [[extract-function]] — primary refactoring response
- [[single-responsibility]] — high complexity often means multiple responsibilities
- [[type-hints-gradual]] — types reduce mental load reading code

## Checklist (copy into PR reviews)
- [ ] CI fails on cyclomatic complexity > team threshold (e.g., 10)
- [ ] CI warns on cognitive complexity > team threshold (e.g., 15)
- [ ] No nested `if` deeper than 2; guard clauses + early return
- [ ] Multi-clause boolean conditions extracted to named predicates
- [ ] Tests excluded from complexity gates (or have a separate, looser threshold)
- [ ] Exemptions are explicit (`# noqa`-style with reason), not silent

> [!TIP]
> **Senior move:** when a reviewer says "this is hard to follow," translate it into a number. Run `radon` and the cognitive-complexity tool on the function before and after the refactor; put the diff in the PR description. Numbers turn taste arguments into data and let the team converge on thresholds.
