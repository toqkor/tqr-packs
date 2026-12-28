---
type: Reference
title: Software Design Philosophy
description: Deep vs shallow modules, information hiding, defining errors out of existence, complexity taxonomy, orthogonality, seams, and Tidy First.
tags: [software-engineering, ousterhout, brooks, tidy-first, seams, modularity]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-28T21:00:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-28T21:00:00Z" }
stale_after: "2027-05-28"
ccm_layer: L2
tqr_version: "2026.11.28"
---

# Software Design Philosophy

A team splits a 200-line configuration loader into twelve "clean" classes: `ConfigPathResolver`, `ConfigFileOpener`, `ConfigTextReader`, `ConfigJsonDecoder`, `ConfigSchemaChecker`, and seven pass-through interfaces. Every change now requires editing four files, stack traces span fifteen frames, and callers still have to catch `FileNotFoundError`, `PermissionError`, `UnicodeDecodeError`, and `JSONDecodeError`. That is the trap of **shallow modules**: high interface surface area with minimal encapsulated complexity.

## 1. Deep Modules & Defining Errors Out of Existence (Ousterhout)

John Ousterhout (*A Philosophy of Software Design*) models module value as the ratio of **functionality** (depth) to **interface complexity** (width). A deep module hides substantial mechanism—caching, atomic writes, retry budgets, encoding—behind a narrow, boring interface.

Equally powerful is **defining errors out of existence**: instead of forcing every caller to handle edge-case exceptions (`KeyError` on delete, `FileNotFoundError` on cache eviction), make the normal semantics absorb them cleanly.

```python
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import os
import tempfile


@dataclass
class AtomicSnapshotStore:
    """Deep module: hides temp-file creation, fsync, atomic rename, and missing-key semantics."""

    root: Path
    _cache: dict[str, bytes] = field(default_factory=dict, init=False, repr=False)

    def __post_init__(self) -> None:
        self.root.mkdir(parents=True, exist_ok=True)

    def put(self, key: str, payload: bytes) -> None:
        target = self._path_for(key)
        fd, tmp_name = tempfile.mkstemp(dir=self.root, prefix=f".{target.name}.")
        tmp_path = Path(tmp_name)
        try:
            with os.fdopen(fd, "wb") as handle:
                handle.write(payload)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(tmp_path, target)
            self._cache[key] = payload
        except BaseException:
            tmp_path.unlink(missing_ok=True)
            raise

    def get(self, key: str, default: bytes | None = None) -> bytes | None:
        if key in self._cache:
            return self._cache[key]
        target = self._path_for(key)
        if not target.exists():
            return default
        data = target.read_bytes()
        self._cache[key] = data
        return data

    def delete(self, key: str) -> bool:
        """Defines missing-key deletion out of existence: returns False instead of raising."""
        self._cache.pop(key, None)
        target = self._path_for(key)
        try:
            target.unlink()
            return True
        except FileNotFoundError:
            return False

    def _path_for(self, key: str) -> Path:
        safe_key = key.replace("/", "_")
        return self.root / f"{safe_key}.bin"
```

### Information Hiding vs. Information Leakage

Information leakage occurs when a design decision (e.g., JSON vs. SQLite, or UTC epoch vs. ISO-8601) is exposed across multiple modules. If changing the storage format requires updating callers, the boundary is leaking.

## 2. Essential vs. Accidental Complexity (Fred Brooks)

Brooks (*No Silver Bullet*) separates:
* **Essential complexity:** irreducible difficulty inherent to the domain (e.g., tax jurisdiction rules, distributed consensus).
* **Accidental complexity:** difficulty we invent through tooling, over-abstraction, boilerplate, or framework ceremony.

| Complexity Type | Example | Correct Engineering Action |
| :--- | :--- | :--- |
| **Essential** | Multi-currency rounding with regulatory audit trails | Model explicitly with `Decimal` and immutable ledger events |
| **Accidental** | 6 layers of DTO mappers between identical schemas | Collapse layers; pass validated domain records directly |
| **Accidental** | Custom plugin metaclass when a `dict[str, Callable]` suffices | Replace metaclass with explicit registry dictionary |

## 3. Orthogonality & Tracer Bullets (Kernighan & Pike; Hunt & Thomas)

**Orthogonality** means changing component A does not force changes in component B. In Python, orthogonal components accept narrow protocols (`SupportsRead`, `Callable[[Event], None]`) rather than concrete orchestrators.

**Tracer bullets** (*The Pragmatic Programmer*) validate end-to-end architecture early by building a thin, working vertical slice—CLI → domain → persistence → output—rather than perfecting isolated layers in the dark.

**Law of Demeter (Principle of Least Knowledge):** avoid train-wreck navigation (`order.customer.billing_profile.default_card.last4`) that couples a caller to four internal object graphs. Expose a single behavioral method (`order.masked_payment_label()`).

## 4. Tidy First (Kent Beck) & Seams (Michael Feathers)

Kent Beck's *Tidy First?* separates **tidying** (small, behavior-preserving structural edits: guard clauses, dead-code removal, extracting a cohesive helper) from **behavioral changes** (features/bugfixes). Never mix them in the same commit; small tidyings reduce the cost of the next behavioral change.

Michael Feathers (*Working Effectively with Legacy Code*) defines a **seam** as a place where you can alter behavior without editing the legacy file itself—critical when adding characterization tests before refactoring.

```python
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable
import time


@dataclass
class InvoiceDispatcher:
    """Object seam: clock and transport are injectable without monkeypatching globals."""

    send_fn: Callable[[str, float], None]
    now_fn: Callable[[], float] = time.time

    def dispatch(self, invoice_id: str) -> float:
        # Guard clause (Beck Tidy First): fail fast, keep happy path unindented
        if not invoice_id.strip():
            raise ValueError("invoice_id must be non-empty")

        issued_at = self.now_fn()
        self.send_fn(invoice_id, issued_at)
        return issued_at
```

## Trade-Offs: Deep Modules vs. Fine-Grained Decomposition

| Dimension | Deep Modules | Fine-Grained Micro-Classes |
| :--- | :--- | :--- |
| **Cognitive Load** | Low; few concepts to hold in working memory | High; constant jumping across files |
| **Testability** | Tested via public contract + injected seams | Tested via dozens of mock-heavy unit tests |
| **Risk** | Can drift into a "God class" if responsibilities aren't cohesive | Pass-through boilerplate and shotgun surgery |

## When NOT to Use

* **Do NOT** collapse genuinely independent bounded contexts (e.g., billing and authentication) into one "deep" module; depth means hiding *mechanism* within one cohesive responsibility, not merging unrelated domains.
* **Do NOT** define errors out of existence for **security or invariant violations** (e.g., invalid HMAC signature, negative transfer amount); those must fail loudly and immediately.
* **Do NOT** spend days "tidying" code that is scheduled for deletion or never changes; tidy only in the path of active behavioral work.
