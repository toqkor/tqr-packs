---
type: Reference
title: GoF Patterns in Modern Python (3.14)
description: Why → GoF read cover-to-cover is dry. GoF found inside code you wrote is vivid and sticks. This is the catalog for "I see a pattern here — what's the Pythonic version?".
tags:
- tqr
- coding
- python
- architecture-and-patterns
status: stable
generated:
  by: process:tqr-import-pipeline
  at: '2026-11-14T21:20:00Z'
verified:
- by: human:maintainer
  at: '2026-11-14T21:20:00Z'
stale_after: '2027-05-14'
ccm_layer: L3
tqr_version: 2026.11.13
---

# GoF Patterns in Modern Python (3.14)

> **Scope:** Gang of Four patterns + Fowler refactorings, translated to Pythonic idioms. Reference for Phase 1 refactoring.

**Why →** GoF read cover-to-cover is dry. GoF found *inside code you wrote* is vivid and sticks. This is the catalog for "I see a pattern here — what's the Pythonic version?"

---

## Creational

### Factory / Factory Method

**GoF:** `Creator.createProduct()` returns one of several `Product` subclasses.

**Python:** classmethod constructors, `functools.singledispatch`, or Pydantic.

```python
# perseverance-python-buildout/src/sources/factory.py
# Why: dispatch on enum without a class hierarchy
from enum import StrEnum
from typing import Protocol
from functools import singledispatch

class SourceType(StrEnum):
    GITHUB = "github"
    PYPI = "pypi"
    LOCAL = "local"

class Source(Protocol):
    def fetch(self) -> bytes: ...

@singledispatch
def make_source(spec) -> Source:
    raise NotImplementedError

@make_source.register
def _(spec: dict) -> Source:
    return {"github": GitHubSource, "pypi": PyPISource}[spec["type"]](spec)
```

**In maintainer's code:** `aggregate-duct-tape` PR #23's `SourceType` StrEnum branching is a Factory in disguise.

### Builder

**GoF:** fluent construction of complex objects.

**Python:** Pydantic models with `.model_copy(update=...)`, or just kwargs.

```python
# Why: immutability + fluent updates via model_copy
config = BuildConfig(platform="linux-64")
debug_config = config.model_copy(update={"flags": ["-O0", "-g"]})
```

### Singleton

**GoF:** one instance.

**Python:** module-level instance. **Don't.** Use dependency injection.

---

## Structural

### Adapter

**GoF:** wrap one interface in another.

**Python:** Protocols + duck typing.

```python
# Why: structural interface; any object with .read() works
from typing import Protocol

class Readable(Protocol):
    def read(self) -> bytes: ...

def process(source: Readable) -> None: ...
```

### Decorator

**GoF:** wrap an object to add behavior.

**Python:** built-in `@decorator` syntax + `functools.wraps`.

```python
# conda-helpers/decorators/retry.py
# Why: stateless retry as decorator; preserves __name__ via wraps
from functools import wraps
import time

def retry(times: int = 3, delay: float = 1.0):
    def deco(fn):
        @wraps(fn)
        def wrapper(*a, **kw):
            for i in range(times):
                try: return fn(*a, **kw)
                except Exception:
                    if i == times - 1: raise
                    time.sleep(delay * 2 ** i)
        return wrapper
    return deco
```

### Facade

**GoF:** simplified interface to a complex subsystem.

**Python:** a module is already a facade. Expose what's needed in `__init__.py`.

### Proxy

**GoF:** placeholder for another object (lazy, remote, protection).

**Python:** `__getattr__` for lazy; `httpx.Client` is a remote proxy; Python 3.15's PEP 810 lazy imports are a language-level lazy proxy.

---

## Behavioral

### Strategy

**GoF:** family of interchangeable algorithms.

**Python:** first-class functions or `Protocol`.

```python
# pet-project/build/strategies.py
# Why: platform branching as functions; no class hierarchy needed
from typing import Callable

def linux_build(spec) -> None: ...
def osx_build(spec) -> None: ...
def win_build(spec) -> None: ...

STRATEGIES: dict[str, Callable] = {
    "linux-64": linux_build,
    "osx-arm64": osx_build,
    "win-64": win_build,
}

def build(spec):
    STRATEGIES[spec.platform](spec)
```

**In maintainer's code:** anywhere you switch behavior by platform.

### Chain of Responsibility

**GoF:** handler chain; each handler decides to handle or pass.

**Python:** iterable of handlers, or middleware (Starlette/FastAPI).

```python
# pet-project/validation/pipeline.py
# Why: each validator returns errors or None; early exit on first failure
from typing import Callable

Validator = Callable[[dict], list[str]]

def run_pipeline(spec: dict, validators: list[Validator]) -> list[str]:
    errors = []
    for v in validators:
        errors.extend(v(spec))
        if errors: break  # or remove break to collect all
    return errors
```

**In maintainer's code:** pre-commit hooks and CSV validation pipelines are exactly this.

### Observer

**GoF:** subjects notify observers on state change.

**Python:** `asyncio.Event` / `asyncio.Queue`; `blinker` signals; or pub-sub via SNS/EventBridge for distributed cases.

```python
# Why: in-process pub-sub; SNS for cross-process
from blinker import signal

build_completed = signal('build-completed')

@build_completed.connect
def on_build(sender, **kw):
    print(f"build done: {kw['feedstock']}")

build_completed.send(None, feedstock="numpy")
```

### Command

**GoF:** encapsulate request as object.

**Python:** callable objects, or dataclasses with `__call__`. Pydantic models as serializable commands for SQS message envelopes.

```python
# pet-project/commands.py
# Why: Pydantic Command serializes cleanly to SQS body
from pydantic import BaseModel

class RebuildGraph(BaseModel):
    feedstock: str
    cascade: bool = True

    def execute(self, graph): ...
```

### State

**GoF:** behavior changes with internal state.

**Python:** enum + `match` statement; or Pydantic discriminated unions.

```python
# Why: match on state; compile-time exhaustiveness with mypy --strict
from enum import StrEnum

class BuildState(StrEnum):
    PENDING = "pending"; BUILDING = "building"; DONE = "done"; FAILED = "failed"

def next_state(s: BuildState, event: str) -> BuildState:
    match (s, event):
        case (BuildState.PENDING, "start"):  return BuildState.BUILDING
        case (BuildState.BUILDING, "ok"):    return BuildState.DONE
        case (BuildState.BUILDING, "error"): return BuildState.FAILED
        case _: raise ValueError(f"bad transition: {s} +{event}")
```

### Iterator

**GoF:** sequential access to a collection without exposing internals.

**Python:** generators. The Pythonic answer was always built-in.

```python
# Why: lazy traversal; O(1) memory
def walk_deps(graph, root):
    seen = set()
    stack = [root]
    while stack:
        node = stack.pop()
        if node in seen: continue
        seen.add(node); yield node
        stack.extend(graph.get(node, []))
```

### Visitor

**GoF:** add operations to object structures without modifying them.

**Python:** `functools.singledispatch` or structural pattern matching (`match`).

```python
# Why: singledispatch is the Pythonic Visitor
from functools import singledispatch

@singledispatch
def render(node): raise NotImplementedError

@render.register
def _(node: PkgNode): return f"pkg:{node.name}"

@render.register
def _(node: DepNode): return f"dep:{node.constraint}"
```

### Template Method

**GoF:** algorithm skeleton with overridable steps.

**Python:** ABC with concrete + abstract methods. Often replaced by Strategy injection.

### Mediator

**GoF:** centralize communication between objects.

**Python:** the event bus / message broker (SNS, EventBridge). For in-process: a coordinator object.

### Memento

**GoF:** capture/restore state.

**Python:** Pydantic `.model_dump()` / `.model_validate()`. Or `dataclasses.replace()`.

---

## Python 3.14 features that change pattern choices

| Feature | Affects |
|---|---|
| **PEP 750 t-strings** | Builder/Command for safer composition (SQL, shell) |
| **PEP 649 deferred annotations** | Cleaner Protocol forward references |
| **PEP 768 zero-overhead debugger** | Observer/State debugging via `pdb -p PID` |
| **`match` statement** (3.10+) | Replaces Visitor in many cases |
| **PEP 798 comprehension unpacking** (3.15) | Iterator pipelines more expressive |
| **PEP 810 lazy imports** (3.15) | Proxy at language level for slow imports |

---

## Refactoring catalog (Fowler 2nd ed) — top hits for Python

| Refactoring | When | Python tooling |
|---|---|---|
| Extract Function | Method >20 lines, multiple concerns | VS Code refactor, Ruff |
| Inline Function | One-line function called once | Manual |
| Replace Conditional with Polymorphism | Long `if/elif` chain on type | `singledispatch` or Strategy dict |
| Replace Primitive with Object | Stringly-typed args | Pydantic models, StrEnum |
| Move Function | Belongs to different module | VS Code refactor |
| Introduce Parameter Object | Function with >4 args | dataclass / Pydantic |
| Replace Magic Number with Symbolic Constant | Magic literal | Module constant or Enum |
| Encapsulate Variable | Module-level mutable state | Property + private attr, or just function |

**Stringly-typed CLI invocations fail silently** (maintainer's own lesson): Replace Primitive with Object — wrap commands in Pydantic models, validate at construction.

---

## Refactoring Kata for Phase 1

One refactor per week:

1. Find a function in `perseverance-python-buildout` >50 lines.
2. Identify the pattern hiding inside (Strategy, Chain, Factory).
3. Refactor into named module with the pattern explicit.
4. Commit message: `refactor(pattern): name the <pattern> in <module>`.

---

## References

- **Refactoring** (Fowler, 2nd ed, 2018) — concept reference; JavaScript examples translate cleanly.
- **refactoring.guru** — free, Python examples, all 22 GoF + Fowler catalog.
- **Python `typing.Protocol`** — https://docs.python.org/3/library/typing.html#typing.Protocol
- **`functools.singledispatch`** — https://docs.python.org/3/library/functools.html#functools.singledispatch
- **PEP 750 t-strings** — https://peps.python.org/pep-0750/

---

## Closing sections

**Lesson →** Python's standard library and idioms have absorbed most GoF patterns. "Use a class hierarchy" is rarely the right Python answer — `singledispatch`, `Protocol`, generators, decorators, and `match` cover ~80% of GoF.

**For future →** Build the pattern-catalog reflex: when reviewing code, name the pattern living inside it. Naming is half the refactor.

**Automate it →** `conda-helpers/refactoring/pattern_finder.py` — AST walker that flags `if/elif` chains >5 branches as "candidate for Strategy or singledispatch."

**Watch out for →**
1. Over-applying patterns. YAGNI. If you don't have the branching now, don't introduce a Strategy.
2. Class hierarchies where a `dict` of functions would do.
3. Singleton (just don't). Module-level instance + DI is cleaner.

**Post-mortem →** When a refactor breaks tests, the question is: did I rename the pattern, or did I change the behavior under the new name? Patterns must be behavior-preserving.

**Utility improvement →** `conda-helpers/refactoring/{pattern_finder.py, dispatch_audit.py}`.

**Docs →** This catalog lives at `~/leadership/docs/reference/13-gof-patterns-in-python.md`.
