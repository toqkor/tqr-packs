---
type: Reference
id: characterization-tests
title: "Characterization tests for legacy code"
domain: "Refactoring & Code Quality"
subdomain: "legacy-code"
tags: [characterization-tests, legacy-code, golden-master, approval-tests, feathers, safety-net]
aliases: ["pinning tests", "golden master tests", "approval tests"]
difficulty: "advanced"
bloom_levels: [apply, analyze, evaluate, create]
status: stable
last_reviewed: "2026-04-25"
related:
  - extract-function
  - repository-pattern
  - dependency-injection
  - long-method-smell
standards_refs:
  other: ["Feathers, Working Effectively with Legacy Code (2004) Ch. 13", "Emily Bache, Approval Testing"]
generated: { by: "process:tqr-consolidation", at: "2026-09-06T08:48:00Z" }
---

# Characterization tests for legacy code

> [!NOTE]
> **TL;DR:** Before refactoring untested code, lock its *current* behavior with tests that capture whatever it does today — bugs and all. Reach for them whenever you must change code that has no tests. The biggest trap is "fixing" surprising behavior on the way in; characterize first, fix second, in separate commits.

## Problem / Symptom / Diagnosis
A 600-line module powers payroll. There are no tests. You need to extract a function, change the storage backend, or add a feature. Any edit risks silent regression — the spec lives in nobody's head, and "what it does" is the only spec there is. Standard TDD doesn't apply because you can't write a test for behavior you don't yet understand.

## ELI10 — Plain-language explanation
Imagine renovating a 100-year-old house with no blueprints. Before you knock down a wall, you trace its outline on the floor — exactly where it stands today, even if it's slightly crooked. After the work, the new wall must match that outline, then you fix the crookedness on a separate day. That tracing is a characterization test: a faithful record of what's there now, so any change shows up.

## Metaphor / Analogy
A characterization test is dental impressions. They record your teeth as they are — including the chip — so the lab can make a crown that fits today's mouth. Fixing the chip is a separate appointment.

## Why / When / How — the reference triad
**Why they exist:** TDD works when you specify behavior *first*; legacy code already exists. Characterization tests invert the order: discover behavior, freeze it, then change. They give you the safety net to refactor.

**When to reach for it:**
- Untested module you must change
- "Black box" with complex outputs you don't fully understand
- Cutover from a service to a replacement (run both, compare outputs)
- Hard-to-isolate code (DB-bound, file-bound) — capture observed I/O

**When NOT to use it:**
- Code you already understand and have unit tests for — write proper tests
- Code about to be deleted
- Trivial pure functions — write a normal unit test

**How it works (mechanics):**
1. Identify a *seam* — a place where you can intercept inputs and observe outputs (Feathers).
2. Run the code with realistic inputs; capture the output (text, JSON, screenshot).
3. Save the output as a "golden" / "approved" file checked into the repo.
4. The test re-runs the code and asserts equality with the golden file.
5. Refactor freely; failing diffs reveal behavior you changed.
6. When you *intentionally* fix a bug, update the golden — in its own commit, with a reviewer.

## Anti-pattern vs. Pattern

### ❌ Anti-pattern
```python
# filename: antipattern.py
# Refactoring without a safety net — no way to know if you broke something
def calculate_payroll(employees):
    # ... 200 lines of accumulated rules ...
    return result

# You change it...
def calculate_payroll(employees):
    # ... cleaner version ...
    return result
# ... and ship to prod. Did you preserve the leap-year overtime quirk? Nobody knows.
```

### ✅ Pattern
```python
# filename: test_payroll_characterization.py
import json
from pathlib import Path
import pytest

GOLDEN = Path(__file__).parent / "golden"

@pytest.mark.parametrize("case", sorted(GOLDEN.glob("input_*.json")))
def test_payroll_matches_golden(case: Path) -> None:
    inputs = json.loads(case.read_text())
    expected = json.loads(case.with_name(case.name.replace("input_", "expected_")).read_text())

    from legacy.payroll import calculate_payroll
    actual = calculate_payroll(inputs)

    # Sort or normalize before comparing — but only consistently
    assert actual == expected, f"behavior changed for {case.name}"

# Workflow to seed goldens:
#   1. Capture realistic inputs from prod (anonymized) into input_001.json ...
#   2. Run the legacy fn once, write expected_001.json
#   3. Commit goldens — they're now the spec
```

```python
# filename: approval_pattern.py
# Using approvaltests (or syrupy for pytest):
import syrupy

def test_invoice_text_matches_snapshot(snapshot):
    from legacy.invoice import render
    output = render(sample_order())
    assert output == snapshot                 # snapshot file is the golden
```
**Why this is better:**
- Zero understanding of payroll rules required to start
- Refactor → run tests → diff → review
- New cases (e.g., one prod ticket per regression class) extend the suite for free

## Trade-offs & Alternatives

| Approach | Pros | Cons | Use when |
|---|---|---|---|
| Golden-file tests (manual) | Simple, transparent | Big files in repo | Stable, structured outputs |
| Approval tests (`syrupy`, `approvaltests`) | Tooling for diffs/updates | Library dep | Many snapshots |
| Property-based with model | Generalized | Hard to specify | Algorithmic code |
| Live shadow / dual-write | Real prod traffic | Operational cost | Service migrations |
| "Just refactor and pray" | Fast | Reliable regressions | Never |

Default: golden-file or approval tests on the unchanged code, then refactor with tests green.

## Common Pitfalls
- **"Fixing" on the way in** — surprising behavior gets "improved" silently and breaks downstream. Characterize first, fix later.
- **Non-deterministic outputs** — timestamps, random IDs, ordering. Inject clocks, sort, or strip non-determinism before comparing.
- **Goldens too large** — 50 MB JSON files make diffs unreviewable. Sample, summarize, or split.
- **Updating goldens silently** — a green CI hides regressions if the golden was regenerated without thought. Require human review on golden diffs.
- **Bypassing seams** — testing through the UI is slow; find a seam closer to the logic (function call, API).
- **Coverage theater** — a 95% characterization-test "coverage" with one giant golden tells you nothing about specific rules.

## Verification / Testing

```python
# filename: test_seam.py
# Demonstrating a seam — extracting just enough to test
from datetime import datetime
from typing import Callable

# Original: tangled with datetime.utcnow inside
# Refactored to inject the clock — that's the seam
def overtime_pay(hours: float, now: Callable[[], datetime]) -> float:
    is_holiday = now().month == 12 and now().day == 25
    rate = 75.0 if is_holiday else 50.0
    return max(0, hours - 40) * rate

def test_holiday_pay() -> None:
    fixed_xmas = lambda: datetime(2026, 12, 25)
    assert overtime_pay(50, now=fixed_xmas) == 10 * 75.0

def test_normal_pay() -> None:
    fixed = lambda: datetime(2026, 7, 15)
    assert overtime_pay(50, now=fixed) == 10 * 50.0
```
Inject seams (clock, repo, HTTP client) so characterization tests don't need real I/O.

## Prevention / Mitigation / Remediation
1. Identify the smallest seam you can — function boundary, class boundary, process boundary.
2. Capture 5–20 realistic inputs from prod traces (anonymize PII).
3. Run the unchanged code, save outputs as goldens, commit them.
4. Add a CI job that runs the suite — green is your starting point.
5. Refactor in tiny steps; every step keeps the suite green.
6. Required reviewers on any commit that *changes* a golden.
7. As you refactor, replace characterization tests with proper unit tests that document *intended* behavior; retire goldens once new tests cover them.

## Tools & Automation

| Tool | Purpose | Example invocation |
|---|---|---|
| `syrupy` | Pytest snapshot/approval testing | `pytest --snapshot-update` |
| `approvaltests` | Multi-language approval testing | `pytest tests/` |
| `vcrpy` / `pytest-recording` | Record HTTP interactions as fixtures | `@pytest.mark.vcr` |
| `freezegun` / inject clocks | Determinism for time-sensitive code | `@freeze_time("2026-04-25")` |
| `mutmut` / `cosmic-ray` | Mutation testing — verify the goldens *catch* changes | `mutmut run` |

## Standards & References
- **Books:** Feathers, *Working Effectively with Legacy Code* (2004) — Ch. 13 "I Need to Make a Change, but I Don't Know What Tests to Write"; Emily Bache, *The Coding Dojo Handbook*
- **Articles:** [Characterization tests](https://en.wikipedia.org/wiki/Characterization_test); [Approval Testing](https://approvaltests.com/)

## Related Concepts
- [[extract-function]] — characterization tests are what makes Extract Function safe in legacy code
- [[repository-pattern]] — adding a seam often introduces a repo
- [[dependency-injection]] — inject clocks/clients to remove non-determinism
- [[long-method-smell]] — the typical target

## Checklist (copy into PR reviews)
- [ ] No refactor of untested code without a characterization or approval test in the same PR
- [ ] Golden files are deterministic (no timestamps, sorted collections)
- [ ] Inputs anonymized — no PII or secrets in committed fixtures
- [ ] Golden updates require human reviewer sign-off
- [ ] Mutation testing or randomized inputs verify the golden actually catches changes
- [ ] As behavior is understood, characterization tests are gradually replaced with intent-revealing unit tests

> [!TIP]
> **Senior move:** when management pushes back on "two PRs to fix one bug" (the characterize-then-fix workflow), measure. Track time-to-detect-regression before and after. The first prevented regression typically pays for the entire characterization suite — and you'll have data the next time someone asks why you "wasted" a sprint adding tests to working code.
