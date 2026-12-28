---
type: Reference
title: Structured Concurrency & Sans-I/O
description: PEP 654 ExceptionGroup/except*, asyncio.TaskGroup, contextvars, Sans-I/O protocol state machines, and PEP 562 lazy package exports.
tags: [python, asyncio, taskgroup, exceptiongroup, contextvars, sans-io, pep562]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-28T21:00:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-28T21:00:00Z" }
stale_after: "2027-05-28"
ccm_layer: L2
tqr_version: "2026.11.28"
---

# Structured Concurrency & Sans-I/O

Fire-and-forget `asyncio.create_task()` leaks orphaned background coroutines, drops unhandled exceptions silently until GC, and leaves sockets open when a parent request cancels. Meanwhile, mixing `socket.recv()` directly inside protocol parsers makes unit testing require live TCP servers.

## 1. `asyncio.TaskGroup` & PEP 654 `ExceptionGroup` / `except*`

Python 3.11+ **structured concurrency** (`asyncio.TaskGroup`) guarantees every spawned child task finishes or cancels before exiting the `async with` block. Concurrent failures raise an `ExceptionGroup` handled selectively by `except*`.

```python
from __future__ import annotations

import asyncio
from contextvars import ContextVar

request_id_var: ContextVar[str] = ContextVar("request_id", default="unset")


async def fetch_shard(shard: int) -> str:
    rid = request_id_var.get()
    await asyncio.sleep(0.01)
    if shard == 2:
        raise TimeoutError(f"shard={shard} rid={rid} timed out")
    return f"shard={shard}:ok:rid={rid}"


async def gather_shards(shards: list[int], rid: str) -> list[str]:
    token = request_id_var.set(rid)
    results: list[str] = []
    try:
        try:
            async with asyncio.TaskGroup() as tg:
                tasks = [tg.create_task(fetch_shard(s)) for s in shards]
            results = [t.result() for t in tasks]
        except* TimeoutError as eg:
            # Handle only TimeoutError sub-exceptions; other types propagate automatically
            for exc in eg.exceptions:
                results.append(f"degraded:{exc}")
        return results
    finally:
        request_id_var.reset(token)
```

Notice `contextvars.ContextVar`: `TaskGroup` copies the caller's context automatically to every child task without thread-local races, and `reset(token)` restores state cleanly.

## 2. Sans-I/O Protocol State Machines

A **Sans-I/O** protocol engine contains zero `socket`, `asyncio`, or `requests` imports. It accepts `bytes` in, updates a pure state machine, and returns outbound `bytes` + parsed domain events. The same core runs identically over `asyncio`, `trio`, `urllib3`, or deterministic in-memory unit tests.

```python
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class LineFrameMachine:
    """Pure Sans-I/O newline-delimited frame parser: zero I/O imports."""

    _buffer: bytearray = field(default_factory=bytearray)

    def receive_bytes(self, data: bytes) -> list[str]:
        self._buffer.extend(data)
        frames: list[str] = []
        while (idx := self._buffer.find(b"\n")) != -1:
            line = bytes(self._buffer[:idx]).decode("utf-8")
            del self._buffer[: idx + 1]
            frames.append(line)
        return frames

    def encode_frame(self, message: str) -> bytes:
        if "\n" in message:
            raise ValueError("Frame payload cannot contain newline")
        return f"{message}\n".encode("utf-8")
```

## 3. PEP 562 Lazy Package Exports (`__getattr__`)

Heavy scientific or SDK packages slow CLI startup if `__init__.py` eagerly imports every submodule. PEP 562 allows module-level `__getattr__` and `__dir__` for lazy attribute resolution while keeping `from pkg import HeavyClient` ergonomic.

```python
# Example package __init__.py pattern
import importlib

_EXPORTS = {
    "HeavyClient": "my_sdk.client",
}


def __getattr__(name: str) -> object:
    if name in _EXPORTS:
        module = importlib.import_module(_EXPORTS[name])
        value = getattr(module, name)
        globals()[name] = value
        return value
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__() -> list[str]:
    return sorted([*globals().keys(), *_EXPORTS.keys()])
```

## Trade-Offs

| Pattern | Benefit | Cost |
| :--- | :--- | :--- |
| **`TaskGroup`** | Automatic cancellation propagation & no leaked tasks | Cancels sibling tasks on first failure (use `return_exceptions` pattern via wrapper if partial success needed) |
| **Sans-I/O** | 100% deterministic tests; transport-agnostic | Thin I/O driver glue still required at the boundary |
| **PEP 562 lazy export** | Fast CLI/import startup | Static analyzers need `if TYPE_CHECKING:` blocks for autocomplete |

## When NOT to Use

* **Do NOT** wrap a single sequential `await` in `TaskGroup`; just `await` directly.
* **Do NOT** use `asyncio.gather(..., return_exceptions=True)` for new Python 3.11+ code where structured cancellation and `except*` are safer.
* **Do NOT** force Sans-I/O for trivial 30-line HTTP scripts that only call `httpx.get(...)`.
