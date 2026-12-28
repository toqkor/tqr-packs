---
type: Reference
title: Engineering Methodologies, Design by Contract, and Verification
description: Design by Contract (Meyer), SWEBOK 15 Knowledge Areas, TDD/property/fuzz/formal verification matrix, tracer bullets vs prototypes, Strangler Fig, and ADR/RFC lifecycle.
tags: [software-engineering, dbc, meyer, swebok, tdd, hypothesis, formal-methods, strangler-fig, adr]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-28T23:45:00Z" }
verified:
  - { by: "agent:antigravity", at: "2026-11-28T23:45:00Z" }
stale_after: "2027-05-29"
ccm_layer: L2
tqr_version: "2026.11.29"
---

# Engineering Methodologies, Design by Contract, and Verification

A payment settlement worker silently debits an account below its reserve floor because three callers assumed upstream validation had already run, while the service assumed callers would never pass a negative transfer. Unit tests passed because every mock returned valid amounts. That failure is a **contract boundary defect**: responsibilities between caller and supplier were implicit rather than executable.

---

## 1. Design by Contract (Bertrand Meyer, *OOSC*)

Bertrand Meyer's **Design by Contract (DbC)** treats every method call as a formal obligation between a **client** (caller) and a **supplier** (callee):

* **Precondition (`require`):** Obligation of the caller before invocation. If violated, the bug is in the caller; the supplier does not write defensive fallback code for invalid inputs.
* **Postcondition (`ensure`):** Obligation of the supplier upon normal return. If violated, the bug is in the supplier.
* **Class Invariant:** Predicate that every public method must preserve on entry and exit (after `__init__` completes).
* **Subcontracting Rule (LSP):** A subclass override may **weaken** preconditions (accept more inputs) and **strengthen** postconditions (guarantee more), never the reverse.

```python
from __future__ import annotations

from dataclasses import dataclass, field


class ContractError(AssertionError):
    """Raised when a caller or supplier violates an explicit contract."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ContractError(f"Precondition failed: {message}")


def ensure(condition: bool, message: str) -> None:
    if not condition:
        raise ContractError(f"Postcondition failed: {message}")


@dataclass
class SettlementAccount:
    """Ledger account enforcing balance and reserve invariants via DbC."""

    account_id: str
    reserve_floor_cents: int
    balance_cents: int = 0
    _tx_count: int = field(default=0, init=False)

    def __post_init__(self) -> None:
        require(self.reserve_floor_cents >= 0, "reserve floor must be non-negative")
        require(
            self.balance_cents >= self.reserve_floor_cents,
            "initial balance must meet reserve floor",
        )
        self._check_invariant()

    def _check_invariant(self) -> None:
        if self.balance_cents < self.reserve_floor_cents:
            raise ContractError(
                f"Invariant violated on {self.account_id}: "
                f"balance={self.balance_cents} < floor={self.reserve_floor_cents}"
            )
        if self._tx_count < 0:
            raise ContractError("Invariant violated: negative transaction count")

    def debit(self, amount_cents: int) -> int:
        self._check_invariant()
        require(amount_cents > 0, "debit amount must be strictly positive")
        require(
            self.balance_cents - amount_cents >= self.reserve_floor_cents,
            "insufficient available funds above reserve floor",
        )

        prior_balance = self.balance_cents
        prior_count = self._tx_count

        self.balance_cents -= amount_cents
        self._tx_count += 1

        ensure(
            self.balance_cents == prior_balance - amount_cents,
            "balance must decrease by exact debit amount",
        )
        ensure(self._tx_count == prior_count + 1, "tx_count must increment by 1")
        self._check_invariant()
        return self.balance_cents
```

### DbC vs. Defensive Programming

Defensive programming checks every input at every internal layer and either coerces it or swallows anomalies—masking caller bugs and multiplying code paths. DbC validates untrusted external input **once** at the system perimeter (Parse, Don't Validate) and uses executable contracts internally so violations fail immediately at the exact fault line.

* **When NOT to Use:** Do not use runtime `assert`-based contracts for untrusted user or network input—Python `-O` strips `assert` statements, and external inputs require typed domain errors (`ValueError`, HTTP 400/422) rather than contract crashes. Do not evaluate $O(N)$ postconditions (e.g., scanning an entire sorted index) on hot inner loops in production; gate heavy checks behind a debug flag or test profile.

---

## 2. SWEBOK Knowledge Areas (IEEE SWEBOK v4)

The *Guide to the Software Engineering Body of Knowledge* partitions the discipline into 15 Knowledge Areas (KAs). Treating software engineering as "just writing code" leaves requirements drift, configuration entropy, and maintenance economics unmanaged.

| # | Knowledge Area | Primary Artifact / Output | Common Failure Mode When Neglected |
| :--- | :--- | :--- | :--- |
| 1 | **Software Requirements** | Elicited specs, acceptance criteria | Building the wrong system cleanly |
| 2 | **Software Architecture** | C4 views, ADRs, quality attributes | Unbounded coupling; latency or scaling walls |
| 3 | **Software Design** | Module boundaries, domain contracts | Shallow wrappers, shotgun surgery |
| 4 | **Software Construction** | Tested code, linters, type checks | Silent edge-case bugs, tech debt |
| 5 | **Software Testing** | Unit, property, integration suites | Regression blind spots, flaky CI |
| 6 | **Software Maintenance** | Seams, refactoring, deprecation | Fear of touching legacy modules |
| 7 | **Configuration Management** | Lockfiles, Git tags, SBOMs | "Works on my machine" drift |
| 8 | **Engineering Management** | Roadmaps, risk registers, budgets | Death marches, unowned incidents |
| 9 | **Engineering Process** | CI/CD gates, release checklists | Ad-hoc hotfixes bypassing review |
| 10 | **Models & Methods** | State machines, UML/TLA+, DDD | Ambiguous concurrency or lifecycle rules |
| 11 | **Software Quality** | SLOs, static analysis, postmortems | Chronic outages normalized as noise |
| 12 | **Engineering Practice** | Code review, pairing, runbooks | Tribal knowledge silos |
| 13 | **Engineering Economics** | Build-vs-buy, TCO, cloud unit cost | Over-engineered infra burning runway |
| 14 | **Computing Foundations** | Algorithms, OS, networks, DBs | Quadratic stalls, lock contention |
| 15 | **Mathematical & Eng. Foundations** | Logic, discrete math, queuing, stats | Broken benchmarks, flawed capacity plans |

---

## 3. Verification Matrix: TDD, Property-Based, Fuzzing, and Formal Methods

Example-based unit tests verify known cases. They miss the unexpected input combinations—empty strings, surrogate pairs, leap seconds, or interleaved state transitions—that break production.

| Technique | What It Proves | Input Generation | Runtime Cost | Best Target |
| :--- | :--- | :--- | :--- | :--- |
| **TDD (Example-Based)** | Known behaviors and regression locks | Hand-written fixtures | Milliseconds | enterprise rules, API contracts |
| **Property-Based (`hypothesis`)** | Universal invariants across random inputs | Shrinking generators | Seconds | Parsers, serializers, math, codecs |
| **Coverage-Guided Fuzzing** | Absence of crashes, hangs, memory errors | Mutated byte corpora | Minutes–Hours | Untrusted binary/text decoders, C FFI |
| **Formal Methods (TLA+, Z3)** | Exhaustive state-space invariants | Model checker / SMT solver | Minutes–Hours | Consensus, locks, Saga state machines |

```python
# Property-based test pattern (runnable with pytest + hypothesis)
from hypothesis import given, strategies as st


def encode_varint(value: int) -> bytes:
    if value < 0:
        raise ValueError("varint requires non-negative integer")
    out = bytearray()
    while value >= 0x80:
        out.append((value & 0x7F) | 0x80)
        value >>= 7
    out.append(value)
    return bytes(out)


def decode_varint(buf: bytes) -> tuple[int, int]:
    result = 0
    shift = 0
    for idx, byte in enumerate(buf):
        result |= (byte & 0x7F) << shift
        if not (byte & 0x80):
            return result, idx + 1
        shift += 7
    raise ValueError("truncated varint")


@given(st.integers(min_value=0, max_value=2**64 - 1))
def test_varint_roundtrip_property(n: int) -> None:
    encoded = encode_varint(n)
    decoded, consumed = decode_varint(encoded)
    assert decoded == n
    assert consumed == len(encoded)
```

* **When NOT to Use:** Do not write TLA+ specs for CRUD endpoints with standard ACID transactions—the modeling overhead exceeds the risk. Do not force TDD on exploratory spikes where the interface changes every ten minutes; spike first, discard, then apply TDD to the production slice.

---

## 4. Delivery & Legacy Evolution: Tracer Bullets, Prototypes, and Strangler Fig

### Tracer Bullets vs. Throwaway Prototypes (Hunt & Thomas)

* **Prototype:** Built to answer one risky question (e.g., "Can this PDF parser handle 500-page scans under 2 seconds?"). Ignore edge cases, skip tests, and **delete the code** once the question is answered.
* **Tracer Bullet:** Production code forming the thinnest end-to-end vertical slice—CLI/HTTP handler, domain rule, persistence, and telemetry—shipped early to prove the architecture connects under real constraints. Keep it and thicken it iteratively.

### Strangler Fig Pattern (Martin Fowler)

Big-bang rewrites fail because the legacy system keeps accruing features while the rewrite chases a moving target. The **Strangler Fig** routes traffic through an interception proxy or facade, migrating one bounded capability at a time:

1. **Intercept:** Place a routing facade (API gateway, feature flag, or adapter seam) in front of the legacy module.
2. **Shadow / Parity:** Run the new slice in shadow mode or compare outputs against the legacy path before switching writes.
3. **Cut Over & Retire:** Flip traffic per capability, verify error budgets, then delete the dead legacy branch.

* **When NOT to Use:** Do not apply Strangler Fig to a 1,500-line cohesive script that can be cleanly replaced and verified in a single sprint—the routing facade adds more accidental complexity than the rewrite itself.

---

## 5. ADR and RFC Lifecycle

Architecture decisions rot when rationale lives only in Slack threads. Separate **RFCs** (forward-looking proposals seeking consensus) from **ADRs** (immutable historical records of a binding choice).

| Artifact | Purpose | Lifecycle States | Mutation Rule |
| :--- | :--- | :--- | :--- |
| **RFC (Request for Comments)** | Explore trade-offs, gather cross-team critique | `Draft` → `In Review` → `Accepted` / `Rejected` | Editable until closed |
| **ADR (Architecture Decision Record)** | Record context, decision, and consequences | `Proposed` → `Accepted` → `Superseded by ADR-N` | **Never** rewrite an `Accepted` ADR; append a new ADR |

Every ADR fits on one page: **Title**, **Status**, **Context** (forces and constraints), **Decision** (the chosen option), and **Consequences** (both positive gains and accepted trade-offs).

* **When NOT to Use:** Do not require an ADR for easily reversible, local implementation choices (renaming internal helpers, choosing a private data structure inside one module). Reserve ADRs for decisions that are expensive to reverse: storage engines, wire protocols, auth boundaries, and cross-service contracts.
