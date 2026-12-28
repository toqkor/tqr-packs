---
type: Reference
id: type-hints-gradual
title: "Gradual typing strategy with type hints"
domain: "Python Development"
subdomain: "typing"
tags: [typing, mypy, pyright, pep-484, pep-604, gradual-typing, protocols]
aliases: ["type hints", "static typing in Python"]
difficulty: "advanced"
bloom_levels: [apply, analyze, evaluate, create]
status: stable
last_reviewed: "2026-04-25"
related:
  - dataclasses-vs-pydantic
  - context-managers
  - single-responsibility
  - cognitive-complexity
standards_refs:
  peps: ["PEP 484", "PEP 526", "PEP 544", "PEP 585", "PEP 604", "PEP 612", "PEP 695"]
  other: ["mypy docs", "pyright docs", "typing stdlib docs"]
generated: { by: "process:tqr-consolidation", at: "2026-09-06T08:48:00Z" }
---

# Gradual typing strategy with type hints

> [!NOTE]
> **TL;DR:** Python's type system is *gradual* — you opt in per module and let `Any` absorb the rest. Start at the edges (public APIs, domain models), enforce `--strict` on new code, and let legacy remain untyped until touched. The biggest trap is reaching for `Any` to silence errors; prefer `object`, a narrow `Union`, or a `Protocol`.

## Problem / Symptom / Diagnosis
Typeless Python is fast to write and slow to refactor. Bugs that a type checker catches in seconds — wrong argument order, `None` slipping through, `dict` vs `dataclass` confusion — become production incidents. But converting a large codebase to "fully typed" in one pass is a multi-quarter project nobody authorizes. You need a policy that adds value on week one.

## ELI10 — Plain-language explanation
Type hints are little labels you stick on variables and functions saying "this is a number" or "this is a list of names." Python itself doesn't check them at runtime — they're for a separate tool (like mypy) that reads your code and yells before you run it. "Gradual" means you can label some parts and leave others unlabeled; the tool trusts whatever you haven't labeled. You start by labeling the front door of your code — the functions other people call — and work inward.

## Metaphor / Analogy
Type hints are like luggage tags at an airport. You don't need tags for every bag, but the ones you *do* tag move faster, less often get misrouted, and when something goes wrong the airline can tell you exactly where it is. Gradual typing means: tag the suitcases first, worry about the carry-ons later.

## Why / When / How — the reference triad
**Why it exists:** to catch a class of bugs at author time that Python's runtime never would — and to serve as machine-checked documentation on function contracts.

**When to reach for it:**
- Any new module or package — start `--strict` from day one
- Public APIs crossing module or service boundaries
- Domain models (entities, value objects, DTOs)
- Anything you intend to refactor (types make the diff safe)

**When NOT to use it:**
- Throwaway scripts that will never be touched again
- Heavy metaprogramming where static types actively lie (fall back to `# type: ignore` with a comment)
- Dynamic plugin systems where the type is only known at runtime

**How it works (mechanics):** Annotations live in function signatures, variable assignments, and class bodies (PEP 526). The checker builds a structural model of your code, resolves imports, and reports violations. `typing` provides generics, `Protocol` (PEP 544) for duck typing, `TypeVar`, `ParamSpec` (PEP 612), and from 3.12 the `type X = ...` statement (PEP 695).

## Anti-pattern vs. Pattern

### ❌ Anti-pattern
```python
# filename: antipattern.py
from typing import Any

def process(data: Any) -> Any:          # Any erases the checker
    user = data["user"]                  # KeyError at runtime, silent here
    return user["email"].lower()         # AttributeError if email is None
```
**Why this is bad:**
- `Any` propagates: everything touching `data` is unchecked
- Hides two bugs: missing key, `None` email
- Silences the checker without fixing the problem

### ✅ Pattern
```python
# filename: pattern.py
from typing import TypedDict

class User(TypedDict):
    email: str | None

class Payload(TypedDict):
    user: User

def process(data: Payload) -> str:
    email = data["user"]["email"]
    if email is None:
        raise ValueError("user.email is required")
    return email.lower()
```
**Why this is better:**
- `TypedDict` models JSON-like structures without requiring dataclass conversion
- `str | None` forces the caller of the checker to handle the `None` branch
- Return type `str` guarantees downstream callers get a real string

## Trade-offs & Alternatives

| Approach | Pros | Cons | Use when |
|---|---|---|---|
| `--strict` mypy/pyright on new code | Catches bugs, self-documents | Slow to retrofit | Default for all new modules |
| `TypedDict` for JSON shapes | No runtime overhead | Not validated at runtime | Internal API boundaries |
| Pydantic / attrs models | Runtime validation + types | Extra dependency, slight perf cost | External API boundaries, config |
| `Protocol` (structural typing) | Duck typing + checkability | Slightly more setup | Plugin interfaces, adapters |
| `Any` everywhere | Zero friction | Zero value | Never, as policy |

Default: `TypedDict` for data transport, dataclasses for domain, `Protocol` for interfaces, Pydantic at process edges.

## Common Pitfalls
- **Reaching for `Any`** — `object` is the safer escape hatch; it forces casts to narrow.
- **Forgetting `from __future__ import annotations`** — on 3.9 and earlier without it, forward references break. Not needed on 3.10+ when using `|` unions *at runtime*.
- **Typing `*args, **kwargs` as `Any`** — use `ParamSpec` and `TypeVarTuple` instead.
- **Mixing optional and default** — `x: int = None` should be `x: int | None = None`; the checker won't rescue you.
- **Ignoring third-party stubs** — install `types-requests`, etc., or pin `# type: ignore[import-untyped]` with justification.

## Verification / Testing

```python
# filename: test_types.py
import subprocess

def test_mypy_strict_on_new_code() -> None:
    # CI-style assertion: strict mode must pass on designated paths
    result = subprocess.run(
        ["mypy", "--strict", "src/new_module"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout
```
Assert: the checker exits 0 and emits no errors on the strict-mode path.

## Prevention / Mitigation / Remediation
1. Add `mypy` or `pyright` to CI with `--strict` scoped to new packages.
2. In `pyproject.toml` use per-module overrides: strict on `src/new_pkg/*`, lenient on legacy.
3. Adopt the **"boy scout"** rule — any file you touch must gain type hints on the functions you modify.
4. Run `mypy --install-types` to pull stubs for common libs.
5. For legacy: generate a baseline (`mypy --ignore-missing-imports`) and ratchet errors down week over week.

## Tools & Automation

| Tool | Purpose | Example invocation |
|---|---|---|
| `mypy` | The reference Python type checker | `mypy --strict src/` |
| `pyright` / `pylance` | Faster, editor-integrated | `pyright src/` |
| `ruff` | Annotation lints (`ANN`) | `ruff check --select ANN src/` |
| `monkeytype` | Infer annotations from runtime traces | `monkeytype run pytest` |
| `stubgen` | Generate `.pyi` stubs for untyped deps | `stubgen -p legacy_lib` |

## Standards & References
- **PEPs:** 484 (Type Hints), 526 (Variable Annotations), 544 (Protocols), 585 (Generic builtin types), 604 (`|` unions), 612 (`ParamSpec`), 695 (`type` statement)
- **Docs:** [mypy](https://mypy.readthedocs.io/), [pyright](https://microsoft.github.io/pyright/), [`typing`](https://docs.python.org/3/library/typing.html)
- **Books:** *Fluent Python* 2e Ch. 8 "Type Hints in Functions", Ch. 15 "More About Type Hints"

> [!IMPORTANT]
> PEP 563 (`from __future__ import annotations`) was never made the default. Don't rely on it being implicit; either add it to every file or accept evaluated annotations.

## Related Concepts
- [[dataclasses-vs-pydantic]] — type hints drive both
- [[single-responsibility]] — types expose when a function is doing two jobs
- [[cognitive-complexity]] — types lower mental load when reading code
- [[repository-pattern]] — `Protocol` gives you the interface without inheritance

## Checklist (copy into PR reviews)
- [ ] New module has `mypy --strict` passing
- [ ] No `Any` without a `# why-any: ...` comment
- [ ] Public functions annotate every parameter and return
- [ ] `Optional` / `| None` appears only where genuinely nullable
- [ ] External JSON shapes modeled as `TypedDict` or Pydantic
- [ ] Stubs installed for all third-party libs (`types-*`)
- [ ] `# type: ignore` entries carry a rule code and reason

> [!TIP]
> **Senior move:** introduce `Protocol` classes at the seam between your domain and infrastructure. Your domain depends on `class UserRepo(Protocol): ...`, not on the SQLAlchemy class. This gives you free mocking, structural duck typing, and a one-line test double — without touching the infrastructure code.
