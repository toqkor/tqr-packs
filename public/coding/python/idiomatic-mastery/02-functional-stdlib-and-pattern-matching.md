---
type: Reference
title: Functional Stdlib & Structural Pattern Matching
description: PEP 634-636 structural matching vs anti-patterns, itertools.batched and groupby traps, functools.singledispatch/partial, ExitStack/AsyncExitStack, StrEnum/Flag, and classic Python traps.
tags: [python, pattern-matching, itertools, functools, contextlib, enum]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-28T21:00:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-28T21:00:00Z" }
stale_after: "2027-05-28"
ccm_layer: L2
tqr_version: "2026.11.28"
---

# Functional Stdlib & Structural Pattern Matching

A data pipeline calls `itertools.groupby(events, key=...)` without sorting first and silently produces duplicate group buckets. Meanwhile, a loop builds event callbacks `[lambda: send(i) for i in range(5)]` and every callback sends `4`. Python's functional stdlib is expressive, provided you respect its evaluation semantics.

## 1. Structural Pattern Matching (PEP 634–636) vs. Anti-Patterns

Use `match`/`case` when **destructuring nested shapes** (ASTs, JSON-RPC envelopes, tagged dataclasses). Do **not** use it as a verbose replacement for a flat `dict` lookup.

```python
from __future__ import annotations

from dataclasses import dataclass
from enum import Flag, StrEnum, auto
from functools import partial, singledispatch
import itertools


class Role(StrEnum):
    READER = "reader"
    EDITOR = "editor"
    ADMIN = "admin"


class Permission(Flag):
    READ = auto()
    WRITE = auto()
    DEPLOY = auto()


@dataclass(frozen=True, slots=True)
class AuditEvent:
    actor_role: Role
    action: str
    targets: tuple[str, ...]


def route_command(envelope: dict[str, object]) -> str:
    """Good match/case: destructures nested shape + binds variables + applies guard."""
    match envelope:
        case {"kind": "deploy", "env": ("staging" | "prod") as env, "sha": str(sha)} if len(sha) >= 7:
            return f"deploy:{env}:{sha[:7]}"
        case {"kind": "rollback", "steps": int(n)} if n > 0:
            return f"rollback:{n}"
        case _:
            raise ValueError(f"Invalid command envelope: {envelope!r}")
```

## 2. `itertools.batched` & the `groupby` Pre-Sort Trap

* **`itertools.batched(iterable, n)`** (Python 3.12+): lazy fixed-size chunking without materializing lists in memory.
* **`itertools.groupby(iterable, key)`**: groups **consecutive** equal keys only! Always sort by the exact same `key` first unless the stream is already pre-grouped.

```python
def group_by_role(events: list[AuditEvent]) -> dict[Role, list[AuditEvent]]:
    ordered = sorted(events, key=lambda e: e.actor_role)
    return {role: list(bucket) for role, bucket in itertools.groupby(ordered, key=lambda e: e.actor_role)}
```

## 3. `functools.singledispatch`, `partial` & `ExitStack`

* **`@singledispatch`**: open-closed polymorphism for functions over existing types (e.g., `bytes`, `Path`, `dict`) without monkeypatching.
* **`contextlib.ExitStack` / `AsyncExitStack`**: manage a dynamic number of context managers cleanly without nested `with` pyramids.

```python
from contextlib import ExitStack
from pathlib import Path


@singledispatch
def serialize_payload(value: object) -> bytes:
    raise TypeError(f"Unsupported type: {type(value).__name__}")


@serialize_payload.register
def _(value: str) -> bytes:
    return value.encode("utf-8")


@serialize_payload.register
def _(value: bytes) -> bytes:
    return value


def write_sharded(paths: list[Path], header: bytes) -> None:
    with ExitStack() as stack:
        handles = [stack.enter_context(p.open("wb")) for p in paths]
        for h in handles:
            h.write(header)
```

## 4. Classic Python Traps: Late-Binding Closures & Mutable Defaults

* **Late-binding closure trap:** `[lambda: process(i) for i in range(3)]` captures `i` by reference; all three call `process(2)`. Fix with `functools.partial(process, i)` or default-arg binding `lambda idx=i: process(idx)`.
* **Mutable default trap:** `def append_tag(tags: list[str] = []):` shares one list across all calls. Fix with `tags: list[str] | None = None` or `@dataclass` `field(default_factory=list)`.

## Trade-Offs

| Idiom | Use When | Avoid When |
| :--- | :--- | :--- |
| **`match`/`case`** | Destructuring nested shapes/ADTs with guards | Simple `key -> handler` dispatch (use `dict[str, Callable]`) |
| **`@singledispatch`** | Polymorphism on 1st arg across external types | Dispatching on 2+ arguments or internal domain methods |
| **`ExitStack`** | Dynamic count of files/locks/clients | Fixed 1–2 context managers (`with a, b:` is clearer) |

## When NOT to Use

* **Do NOT** use `match`/`case` with bare variable names like `case STATUS_OK:`—Python treats bare identifiers as capture patterns that always match! Always qualify constants (`Status.OK`) or use literals.
* **Do NOT** use `itertools.groupby` on unsorted streams expecting SQL-style global grouping.
