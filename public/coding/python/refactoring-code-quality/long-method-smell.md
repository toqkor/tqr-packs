---
type: Reference
id: long-method-smell
title: "Long Method (smell)"
domain: "Refactoring & Code Quality"
subdomain: "smells-bloaters"
tags: [code-smell, long-method, bloaters, fowler, complexity]
aliases: ["long function"]
difficulty: "intermediate"
bloom_levels: [analyze, evaluate]
status: stable
last_reviewed: "2026-04-25"
related:
  - extract-function
  - cognitive-complexity
  - single-responsibility
  - generators-iterators
standards_refs:
  other: ["Fowler, Refactoring 2e Ch. 3", "Refactoring.Guru — Long Method (Bloaters)"]
generated: { by: "process:tqr-consolidation", at: "2026-09-06T08:48:00Z" }
---

# Long Method (smell)

> [!NOTE]
> **TL;DR:** A method that doesn't fit on a screen is doing too many things, hides its intent, and resists testing. Reach for this smell whenever you scroll. The biggest trap is treating "lines of code" as the metric — cognitive complexity matters more; a 30-line straight-line script is fine, but a 12-line pile of nested conditionals is not.

## Problem / Symptom / Diagnosis
A function exceeds ~20–40 lines. You have to scroll to see all of it. Reading it requires holding too much state. Comments mark sections. Tests for one branch require setting up data for unrelated branches. New requirements always land here.

## ELI10 — Plain-language explanation
A book chapter without paragraph breaks is exhausting. Same with code: when one function does many things in a row, your eyes blur. Splitting it into named steps lets each step stand on its own — easier to read, easier to test, easier to fix.

## Metaphor / Analogy
Long Method is the IKEA instruction booklet printed on one page in size-6 font. The same instructions across 10 pages with diagrams take less brain effort, even though there's "more" of them.

## Why / When / How — the reference triad
**Why this is a smell:** length is correlated with multiple responsibilities, hidden duplication, high complexity, and tests that must mock the world.

**When the smell applies:**
- Function exceeds ~20 lines, or > 1 screen
- Cognitive complexity ≥ 15
- Multiple "sections" separated by blank lines or comments
- Same fragment appears verbatim in another long method
- A single branch of `if/elif` is itself long

**When length is fine:**
- Linear, low-branching scripts (data pipelines, migrations)
- Configuration / declarative code (lots of dict literals)
- Generated code

**Refactorings that help:**
- [[extract-function]] — the workhorse
- Decompose Conditional — extract the predicate, then-branch, else-branch
- [[replace-conditional-with-polymorphism]] — when conditionals are the bloat
- Replace Temp with Query — kill local-variable accumulation
- [[generators-iterators]] — when the method is a loop building a list

## Anti-pattern vs. Pattern

### ❌ Anti-pattern
```python
# filename: antipattern.py
def process_signup(payload: dict) -> dict:
    # validate
    if not payload.get("email") or "@" not in payload["email"]:
        return {"error": "bad email"}
    if len(payload.get("password", "")) < 8:
        return {"error": "weak password"}
    # check existing
    user = db.query("SELECT * FROM users WHERE email=?", payload["email"])
    if user:
        return {"error": "exists"}
    # hash password
    import hashlib, os
    salt = os.urandom(16)
    h = hashlib.scrypt(payload["password"].encode(), salt=salt, n=2**14, r=8, p=1)
    # insert
    db.execute("INSERT INTO users(email, salt, hash) VALUES (?,?,?)",
               (payload["email"], salt, h))
    # send welcome email
    smtp.send(payload["email"], "Welcome", "Hi there!")
    # log
    log.info(f"signup ok {payload['email']}")
    return {"ok": True}
```
**Why this is bad:**
- Six distinct concerns in one function (validation, lookup, hashing, persistence, email, log)
- Each comment is a missing function name
- Cannot test password hashing without an SMTP server

### ✅ Pattern
```python
# filename: pattern.py
def process_signup(payload: dict) -> dict:
    err = _validate(payload)
    if err:
        return {"error": err}
    if _user_exists(payload["email"]):
        return {"error": "exists"}
    _create_user(payload["email"], payload["password"])
    _send_welcome(payload["email"])
    log.info("signup ok %s", payload["email"])
    return {"ok": True}

def _validate(payload: dict) -> str | None:
    if not payload.get("email") or "@" not in payload["email"]:
        return "bad email"
    if len(payload.get("password", "")) < 8:
        return "weak password"
    return None

def _user_exists(email: str) -> bool: ...
def _create_user(email: str, password: str) -> None: ...
def _send_welcome(email: str) -> None: ...
```
**Why this is better:**
- `process_signup` reads as a summary; each step has a name
- Each helper testable in isolation
- Adding a step (e.g., audit log) means inserting one line, not editing a sprawl

## Trade-offs & Alternatives

| Approach | Pros | Cons | Use when |
|---|---|---|---|
| Extract Function | Most direct fix | Introduces helpers | Default response |
| Replace Conditional with Polymorphism | Eliminates branching | Heavier | Long branches dominate |
| Pipeline / generators | Streams data | Less familiar | Method is a loop building a list |
| Leave it | No churn | Future cost | Linear, low-complexity, stable |

Default: Extract Function until each piece reads like a sentence.

## Common Pitfalls
- **Counting LOC instead of complexity** — a 60-line linear script is fine; an 18-line nest of conditionals is not.
- **Extracting too aggressively** — 6 one-line helpers can be worse than the original.
- **Extracting without renaming variables** — locals carry old context (`tmp`, `data`, `result`).
- **Hiding side effects** — moving I/O into a "calculate" helper buries surprises.

## Verification / Testing

```python
# filename: test_signup.py
from pattern import _validate

def test_validation_table() -> None:
    cases = [
        ({"email": "a@b", "password": "x" * 8}, None),
        ({"email": "a@b", "password": "short"}, "weak password"),
        ({"email": "no-at", "password": "x" * 8}, "bad email"),
        ({}, "bad email"),
    ]
    for payload, expected in cases:
        assert _validate(payload) == expected
```

## Prevention / Mitigation / Remediation
1. Set a CI threshold on cognitive complexity (e.g., 15) — block regressions.
2. Boy Scout Rule: any long method you touch must lose ≥ 1 section.
3. When adding a feature, add a *function*, not lines to an existing one.
4. Pair-review long methods specifically; nominate a "scroll detector" reviewer.

## Tools & Automation

| Tool | Purpose | Example invocation |
|---|---|---|
| `radon` | Cyclomatic + maintainability index | `radon cc -n B src/` |
| `ruff` | `PLR0915` too-many-statements | `ruff check --select PLR0915 src/` |
| SonarQube / Sonar Cloud | Cognitive complexity gate | configure quality gate |
| PyCharm / VSCode | Built-in Extract Method | refactor menu |

## Standards & References
- **Books:** Fowler, *Refactoring* 2e Ch. 3 "Bad Smells in Code"; *Clean Code* Ch. 3 "Functions" — "Functions should be small. The first rule of functions is that they should be small. The second rule of functions is that they should be smaller than that."
- **Web:** [Refactoring.Guru — Long Method](https://refactoring.guru/smells/long-method)

## Related Concepts
- [[extract-function]] — primary refactoring response
- [[cognitive-complexity]] — better metric than line count
- [[single-responsibility]] — same idea, class-scale
- [[generators-iterators]] — for long loop-and-accumulate methods

## Checklist (copy into PR reviews)
- [ ] No method exceeds the team threshold (e.g., 25 lines / cognitive complexity 15)
- [ ] No section comments describe "what" — those are function names
- [ ] Each branch can be tested without setting up unrelated branches
- [ ] No verbatim duplication across methods
- [ ] Naming reads like a sentence at the call site

> [!TIP]
> **Senior move:** treat the *call site* as the readability test. If `process_signup` reads like an outline a junior could understand, you've succeeded — even if helpers are a bit awkward. Optimize the top-level legibility, then iterate downward.
