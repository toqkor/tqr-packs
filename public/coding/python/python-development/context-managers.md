---
type: Reference
id: context-managers
title: "Context managers and the `with` statement"
domain: "Python Development"
subdomain: "resource-management"
tags: [context-manager, with-statement, contextlib, resource-safety, exception-safety]
aliases: ["with statement", "context manager protocol"]
difficulty: "intermediate"
bloom_levels: [understand, apply, analyze, evaluate]
status: stable
last_reviewed: "2026-04-25"
related:
  - generators-iterators
  - dataclasses-vs-pydantic
  - extract-function
  - secrets-management
standards_refs:
  peps: ["PEP 343", "PEP 492"]
  other: ["Fluent Python 2e Ch. 18", "contextlib stdlib docs"]
generated: { by: "process:tqr-consolidation", at: "2026-09-06T08:48:00Z" }
---

# Context managers and the `with` statement

> [!NOTE]
> **TL;DR:** A context manager guarantees setup and teardown around a block, even if an exception fires. Reach for it whenever a resource must be released — files, locks, DB transactions, temp dirs, patched state. The single biggest trap is returning the context manager object instead of binding it with `with`, which silently skips cleanup.

## Problem / Symptom / Diagnosis
Resources acquired by a function — file handles, sockets, DB cursors, locks, subprocess pipes — must be released deterministically even when the code between acquire and release raises. Manual `try/finally` works but scatters cleanup logic, invites copy-paste errors, and nests poorly when more than one resource is involved.

## ELI10 — Plain-language explanation
Imagine you borrow a library book. When you take it out you have to check it in, no matter what — even if you drop it in a puddle. Instead of remembering to return it yourself every time, you hand the book to a helper who promises: "I'll take it back the second you're done, even if something goes wrong." In Python, `with open("book.txt") as f:` is that helper. When the block ends, for any reason, the file closes automatically.

## Metaphor / Analogy
A context manager is the valet at a restaurant: they hand you a resource (the keys), remember the state (which slot your car is in), and guarantee cleanup when you leave — even if you leave through the fire exit. You never touch the parking logic yourself.

## Why / When / How — the reference triad
**Why it exists:** to separate the *resource lifecycle* from the *work you do with the resource* and make cleanup exception-safe by construction (PEP 343).

**When to reach for it:**
- Any file, socket, or network connection
- Locks, semaphores, DB transactions
- Temporary state: monkey-patching, changed working directory, altered environment variables
- Timing / profiling blocks
- Acquiring multiple related resources (use `ExitStack`)

**When NOT to use it:**
- The "resource" has no meaningful release step (cheap, stateless objects)
- Acquisition and release naturally span function boundaries — a context manager forces the block shape
- Async resources — use `async with` and an `AsyncContextManager` instead

**How it works (mechanics):** The `with` statement calls `__enter__()` on entry and `__exit__(exc_type, exc, tb)` on exit, passing exception details if the block raised. Returning truthy from `__exit__` swallows the exception. `contextlib.contextmanager` turns a single-yield generator into a context manager; `contextlib.ExitStack` composes an arbitrary number of them dynamically.

## Anti-pattern vs. Pattern

### ❌ Anti-pattern
```python
# filename: antipattern.py
def write_report(path: str, rows: list[dict]) -> None:
    f = open(path, "w")            # leaks on any exception below
    for r in rows:
        f.write(f"{r['id']},{r['value']}\n")  # KeyError -> file never closed
    f.close()
```
**Why this is bad:**
- Any exception between `open` and `close` leaks the file descriptor
- Relies on CPython reference-counting for "eventual" close — not portable to PyPy
- Scales badly: two resources → two nested `try/finally` blocks

### ✅ Pattern
```python
# filename: pattern.py
from contextlib import ExitStack
from pathlib import Path

def write_report(path: Path, rows: list[dict]) -> None:
    with path.open("w") as f:
        for r in rows:
            f.write(f"{r['id']},{r['value']}\n")

def copy_report(src: Path, dst: Path) -> None:
    # ExitStack composes an arbitrary number of context managers
    with ExitStack() as stack:
        fin = stack.enter_context(src.open("r"))
        fout = stack.enter_context(dst.open("w"))
        fout.write(fin.read())
```
**Why this is better:**
- Cleanup runs on exception, normal exit, *and* early `return`
- Reads linearly top-to-bottom; no nested `try/finally`
- `ExitStack` keeps N-resource setups flat

## Trade-offs & Alternatives

| Approach | Pros | Cons | Use when |
|---|---|---|---|
| `with` + class with `__enter__`/`__exit__` | Explicit, reusable, works with type checkers | Boilerplate for simple cases | Reusable library-grade resources |
| `@contextlib.contextmanager` on generator | One function, linear setup/teardown | Harder to reuse, one-shot per call | Ad-hoc cleanup in app code |
| `try/finally` | No abstraction, works everywhere | Verbose, error-prone at scale | Tight loops where a CM's overhead matters |
| `ExitStack` | Compose N resources dynamically | Slightly more indirection | Variable number of resources |

Default to `@contextmanager` for one-off patterns in app code, a full class for library APIs.

## Common Pitfalls
- **Forgetting to bind** — `open(path)` without `with` returns a file and then the name goes out of scope; on CPython it "usually" closes, but not on PyPy or during exceptions.
- **Swallowing exceptions** — returning truthy from `__exit__` silently eats errors; almost never what you want.
- **Re-using a generator-based CM** — `@contextmanager` functions are single-use. Wrap in a factory, not a module-level variable.
- **Async confusion** — `with` does not work with async resources. Use `async with` + `__aenter__`/`__aexit__`.
- **Lock misuse** — `with lock:` releases on every path, but re-entering the same non-reentrant lock from within deadlocks.

## Verification / Testing

```python
# filename: test_context_managers.py
import pytest
from pathlib import Path

def test_file_closes_on_exception(tmp_path: Path) -> None:
    target = tmp_path / "out.txt"
    with pytest.raises(ZeroDivisionError):
        with target.open("w") as f:
            f.write("partial")
            _ = 1 / 0
    # The file handle is closed even though the block raised
    assert target.read_text() == "partial"
```
Assert: the resource is released on the exception path, the exception still propagates, and partial state is observable.

## Prevention / Mitigation / Remediation
1. Grep the codebase for raw `open(` without an adjacent `with` — each hit is a leak candidate.
2. Enable `ruff` rule `SIM115` (open-file-with-context-handler) in CI.
3. Convert `try/finally` cleanup blocks to `@contextmanager` generators one at a time.
4. For async code, add `ruff` rule `ASYNC` category and enforce `async with` on async resources.
5. Wrap multi-resource setups in `ExitStack` rather than deep nesting.

## Tools & Automation

| Tool | Purpose | Example invocation |
|---|---|---|
| `ruff` | Flag un-managed file handles (SIM115) | `ruff check --select SIM115 src/` |
| `mypy` / `pyright` | Type-check `AbstractContextManager[T]` | `mypy --strict src/` |
| `pytest` | Exercise exception paths | `pytest -q tests/test_context_managers.py` |

## Standards & References
- **PEPs:** PEP 343 "The 'with' Statement"; PEP 492 "Coroutines with async/await syntax" (introduces `async with`)
- **Books:** *Fluent Python* 2e, Ch. 18 "with, match, and else Blocks"; *Effective Python* 3e, Items on `contextlib`
- **Python docs:** [`contextlib`](https://docs.python.org/3/library/contextlib.html), [data model — context managers](https://docs.python.org/3/reference/datamodel.html#context-managers)

> [!IMPORTANT]
> `@contextmanager` wraps a generator that *must* yield exactly once. Yielding twice raises `RuntimeError`; not yielding at all raises on enter.

## Related Concepts
- [[generators-iterators]] — `@contextmanager` is a generator with one yield
- [[secrets-management]] — temporary credential contexts use this pattern
- [[extract-function]] — many `try/finally` refactors become CMs via Extract Function
- [[asyncio-fundamentals]] — async context managers are the async counterpart

## Checklist (copy into PR reviews)
- [ ] Every `open(`, `socket(`, `connect(`, `acquire(` has an enclosing `with`
- [ ] No `__exit__` method returns truthy without a documented reason
- [ ] Generator-based CMs yield exactly once
- [ ] Async resources use `async with`, never plain `with`
- [ ] Multi-resource setups use `ExitStack`, not nested `try/finally`
- [ ] `ruff` SIM115 is enabled in CI

> [!TIP]
> **Senior move:** when patching global state for a test (env vars, `sys.path`, `warnings` filters, logging level), wrap it in a `@contextmanager` fixture. It turns flaky test pollution into a one-line `with patched_env(...)` and makes the intent obvious to the reviewer.
