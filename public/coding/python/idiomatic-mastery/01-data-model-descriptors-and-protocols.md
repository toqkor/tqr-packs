---
type: Reference
title: Python Data Model, Descriptors & Protocols
description: Descriptors with __set_name__, __init_subclass__ over metaclasses, collections.abc, memoryview buffer protocol, weakref caches, and __slots__ frozen dataclasses.
tags: [python, descriptors, protocols, memoryview, weakref, dataclasses, slots]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-28T21:00:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-28T21:00:00Z" }
stale_after: "2027-05-28"
ccm_layer: L2
tqr_version: "2026.11.28"
---

# Python Data Model, Descriptors & Protocols

A class hierarchy duplicates range validation across twelve attributes, leaks memory because a global `dict` cache pins expired objects forever, and copies 200 MB byte slices on every network frame parse. Python's data model solves all three without metaclasses or C extensions.

## 1. Descriptors with `__set_name__` & `__slots__`

A **data descriptor** implements `__get__` and `__set__`. Using `__set_name__`, it binds cleanly to a mangled private slot on the instance—compatible with `slots=True` dataclasses and zero boilerplate.

```python
from __future__ import annotations

from dataclasses import dataclass, field


class BoundedFloat:
    """Reusable validating descriptor compatible with __slots__."""

    def __init__(self, low: float, high: float) -> None:
        self.low = low
        self.high = high
        self.storage_name = ""

    def __set_name__(self, owner: type[object], name: str) -> None:
        self.storage_name = f"_{name}"

    def __get__(self, instance: object | None, owner: type[object]) -> float | BoundedFloat:
        if instance is None:
            return self
        return getattr(instance, self.storage_name)

    def __set__(self, instance: object, value: float) -> None:
        if not (self.low <= value <= self.high):
            raise ValueError(f"{self.storage_name[1:]}={value} outside [{self.low}, {self.high}]")
        setattr(instance, self.storage_name, float(value))


@dataclass(slots=True)
class RiskLimit:
    max_drawdown: float = BoundedFloat(0.0, 1.0)
    _max_drawdown: float = field(init=False, repr=False, default=0.0)
```

For immutable value objects, `@dataclass(frozen=True, slots=True)` eliminates the per-instance `__dict__` (~100+ bytes saved per object) and prevents accidental mutation.

## 2. `__init_subclass__` Over Metaclasses

Reach for `__init_subclass__` (PEP 487) whenever you need plugin registration or subclass contract enforcement—avoid metaclasses unless you are altering class creation namespaces (`__prepare__`) or metaclass-level operators.

```python
from __future__ import annotations

from typing import ClassVar


class Codec:
    registry: ClassVar[dict[str, type[Codec]]] = {}
    media_type: ClassVar[str]

    def __init_subclass__(cls, *, media_type: str | None = None, **kwargs: object) -> None:
        super().__init_subclass__(**kwargs)
        if media_type is not None:
            cls.media_type = media_type
            Codec.registry[media_type] = cls


class MsgPackCodec(Codec, media_type="application/msgpack"):
    pass
```

## 3. `collections.abc` & `weakref` Caches

* **Inherit or register with `collections.abc`** (`Sequence`, `Mapping`, `MutableMapping`) so custom containers get `.keys()`, `.items()`, `.get()`, `__contains__`, and `isinstance` checks for free—implement only the abstract core (`__getitem__`, `__iter__`, `__len__`).
* **Use `weakref.WeakValueDictionary`** for object caches so entries are automatically garbage-collected when no live caller holds a reference.

```python
import weakref


class CompiledSchema:
    def __init__(self, name: str) -> None:
        self.name = name


_SCHEMA_CACHE: weakref.WeakValueDictionary[str, CompiledSchema] = weakref.WeakValueDictionary()


def get_schema(name: str) -> CompiledSchema:
    schema = _SCHEMA_CACHE.get(name)
    if schema is None:
        schema = CompiledSchema(name)
        _SCHEMA_CACHE[name] = schema
    return schema
```

## 4. Zero-Copy `memoryview` & Buffer Protocol

Slicing `bytes` (`buf[4:1024]`) allocates and copies memory. Wrapping a `bytearray` or `bytes` in `memoryview(buf)` creates zero-copy views for header/payload framing.

```python
def split_frame(packet: bytes) -> tuple[memoryview, memoryview]:
    view = memoryview(packet)
    return view[:4], view[4:]
```

## Trade-Offs

| Mechanism | Strengths | Costs / Pitfalls |
| :--- | :--- | :--- |
| **`__slots__`** | 30–50% lower RAM per instance; faster attribute lookup | Breaks dynamic attributes unless `__dict__` is in slots; multiple inheritance with non-empty slots fails |
| **`__init_subclass__`** | Simple, composable, zero metaclass conflicts | Runs at subclass definition time; cannot customize `__prepare__` |
| **`WeakValueDictionary`** | Prevents unbounded cache memory leaks | Built-in `dict`, `list`, `int`, `str` cannot be weakly referenced directly |

## When NOT to Use

* **Do NOT** write a custom metaclass when `__init_subclass__` or a class decorator solves the problem.
* **Do NOT** use `memoryview` for tiny (<1 KB) short-lived strings/bytes where readability matters more than allocation overhead.
* **Do NOT** add `__slots__` to classes with only a handful of singleton/config instances.
