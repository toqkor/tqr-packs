---
type: Runbook
title: "Runbook: Type-Driven Defensive Design"
description: "Mypy strict, Pydantic v2 strict mode, tagged unions, and illegal states unrepresentable."
tags: [coding, python, types, pydantic, mypy]
status: stable
generated: { by: "process:tqr-import-pipeline", at: "2026-10-20T07:40:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-10-20T07:40:00Z" }
stale_after: "2027-04-20"
ccm_layer: runbooks
domain: coding
subdomain: security
tqr_version: "2026.10.20"
---

# Stage 1a — Type-Driven Design

> **Time:** ~5 hours · **Prerequisites:** Stage 0 + Stage 1 parent · **Iceberg quadrant:** AI-augmentable
> **Learning objective:** Use Python's type system as the *first line of defense* — make illegal states unrepresentable, so internal code can stop checking and start trusting.
> **Environment:** stdlib + `pydantic`. See parent `environment.yml`.

---

## Why this sub-file matters

Most security bugs are "this value should not have been here" bugs. CWE-20 (Improper Input Validation) is the top of an enormous CWE family; CWE-1287 (Improper Validation of Specified Type of Input) is its close cousin. Both are best fixed not by adding more `if` statements but by **making the bad value unrepresentable in the type**.

A function that takes `role: str` is one f-string interpolation away from a privilege escalation bug. A function that takes `role: Literal["admin", "member", "guest"]` is not — `mypy --strict` rejects the bad call at lint time, and Pydantic rejects it at runtime.

This is the *Rust-influence-pays* moment for your leadership. The type-system discipline that Rust enforces by default is available in Python — with a little help — and the same intuition applies.

---

## Concept 1 — Why types help security

> *"Make illegal states unrepresentable."* — Yaron Minsky, 2011

The mechanism, Baptiste-style: every value in Python has a type. Python's type system is structural at runtime (duck typing) but can be made nominal at lint time (mypy/pyright) and at runtime (Pydantic validation). Tightening the type is equivalent to *removing* values from the set the function can be called with. The narrower the type, the smaller the set, the smaller the attack surface.

```python
# A "role" parameter typed as str: the set of legal calls is huge
def grant(role: str) -> None: ...
grant("admin")              # OK, intended
grant("ad min")             # also "OK" by the type system; bug at runtime
grant("admin\nMETADATA")    # also "OK"; CRLF injection waiting
grant(""); grant("x" * 10_000)   # also "OK"
```

```python
# A "role" parameter typed as Literal: the set is exactly three values
from typing import Literal
def grant(role: Literal["admin", "member", "guest"]) -> None: ...
grant("admin")              # OK
# grant("ad min")           # mypy --strict: error: Argument 1 to "grant" has incompatible type "Literal['ad min']"
```

The narrower type *removes* the bad calls. Narrow types are an anti-injection primitive.

**Connection to Stage 0.** This is *economy of mechanism* (Saltzer 1) plus *fail-safe defaults* (Saltzer 2): one mechanism — the type — does the work of dozens of `if` statements, and the default for any value not in the literal set is *rejection*.

---

## Concept 2 — Pydantic v2 in strict mode

Pydantic v2 ships with a Rust core (`pydantic-core`) that pre-compiles a validator tree per model. Three settings, set together via `model_config = ConfigDict(...)`, give you the security defaults:

```python
from pydantic import BaseModel, ConfigDict

class SafeBase(BaseModel):
    model_config = ConfigDict(
        strict=True,        # no string→int coercion; "1" stays "1"
        extra="forbid",     # unknown fields raise, never ignored or accepted
        frozen=True,        # post-construction mutation raises
    )
```

Every external input becomes a subclass of `SafeBase`. We will use this in every later sub-file.

### Why `strict=True`

By default Pydantic does *coercion*: `"1"` becomes `1`, `"true"` becomes `True`. Convenient for forms; dangerous for security. An attacker who can sneak a string where you expected a bool can flip behaviors. `strict=True` disables coercion.

```python
from pydantic import BaseModel, ConfigDict, ValidationError

class Loose(BaseModel):
    n: int

class Strict(BaseModel):
    model_config = ConfigDict(strict=True)
    n: int

print(Loose(n="42").n, type(Loose(n="42").n).__name__)
# >>> 42 int   ← coerced silently

try:
    Strict(n="42")
except ValidationError as e:
    print(e.errors()[0]["type"])
# >>> int_type
```

**Try this:** in a cell, predict what `Strict(n=True)` does. Then run. (Hint: in plain mode, `True` becomes `1`. In strict mode, it does not.)

### Why `extra="forbid"`

This is your defense against **Mass Assignment** (OWASP API3:2023 BOPLA, CWE-915). An attacker submits `{"name": "Alice", "is_admin": true}` to an endpoint that expects only `{"name": ...}`. Without `extra="forbid"`, Pydantic by default *ignores* the extra field — but if your codebase elsewhere reads the raw dict (logging, persistence, audit trail, framework introspection), the smuggled field travels.

```python
from pydantic import BaseModel, ConfigDict, ValidationError

class Loose(BaseModel):
    name: str

class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str

# Loose: ignores; pretends nothing happened
print(Loose(name="Alice", is_admin=True).model_dump())
# >>> {'name': 'Alice'}

# Strict: raises loudly
try:
    Strict(name="Alice", is_admin=True)
except ValidationError as e:
    print(e.errors()[0]["type"])
# >>> extra_forbidden
```

**Connection to Stage 4.** OWASP API3:2023 — BOPLA — is largely solved by `extra="forbid"` at the boundary plus a separate `UserOut` model that *omits* internal fields (e.g., `password_hash`, `role`) so they cannot leak in responses.

### Why `frozen=True`

Once parsed, the value should not change. `frozen=True` raises on attribute assignment. This protects against subtle bugs where downstream code mutates "validated" data into a now-invalid state.

```python
from pydantic import BaseModel, ConfigDict, ValidationError

class Frozen(BaseModel):
    model_config = ConfigDict(frozen=True)
    role: str

f = Frozen(role="member")
try:
    f.role = "admin"
except ValidationError as e:
    print(e.errors()[0]["type"])
# >>> frozen_instance
```

The companion to `frozen=True` for plain dataclasses is `@dataclass(frozen=True, slots=True)`. We'll see those in Concept 4.

### The five-line model that solves 80% of input validation

```python
from typing import Annotated
from pydantic import BaseModel, ConfigDict, Field

class SafeBase(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)
```

Inherit from `SafeBase` everywhere user input lands. This is your **Boundary Type** (Stage 1b).

---

## Concept 3 — `typing.Annotated`, `Literal`, `NewType`, `Final`

Pydantic uses these stdlib `typing` building blocks. They each pull weight in defensive code.

### `Annotated[T, Field(...)]` — constrained types

`Annotated` lets you attach metadata to a type. Pydantic reads `Field(...)` metadata; mypy ignores it but doesn't complain. The result: a single type that's both the type-checker's view and the validator's instructions.

```python
from typing import Annotated
from pydantic import BaseModel, ConfigDict, Field, ValidationError

PortNumber = Annotated[int, Field(ge=1, le=65535)]
NonEmptyStr = Annotated[str, Field(min_length=1, max_length=256, strip_whitespace=True)]
Username = Annotated[str, Field(pattern=r"^[a-z][a-z0-9_]{2,31}$")]

class Service(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)
    name: NonEmptyStr
    port: PortNumber
    owner: Username

print(Service(name="api", port=8080, owner="alice_42").model_dump())
# >>> {'name': 'api', 'port': 8080, 'owner': 'alice_42'}

try:
    Service(name="api", port=70000, owner="alice_42")
except ValidationError as e:
    print(e.errors()[0]["type"])
# >>> less_than_equal
```

**Why this matters.** A `port` parameter that is `int` survives passing `-1` or `99999`. A `port` parameter that is `Annotated[int, Field(ge=1, le=65535)]` does not. You can no longer write a function that *accidentally* accepts a wrong port — and `mypy --strict` carries the constraint into every call site.

### `Literal[...]` — closed sets

When the legal values are known up front (roles, statuses, environments, log levels), use `Literal`.

```python
from typing import Literal
from pydantic import BaseModel, ConfigDict, ValidationError

Role = Literal["admin", "member", "guest"]
Env = Literal["dev", "staging", "prod"]
LogLevel = Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]

class User(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)
    role: Role
    env: Env
    log_level: LogLevel

User(role="admin", env="prod", log_level="INFO")   # OK
try:
    User(role="root", env="prod", log_level="INFO")
except ValidationError as e:
    print(e.errors()[0]["type"])
# >>> literal_error
```

mypy enforces `Literal` at static-analysis time; Pydantic enforces it at runtime. Defense in depth from a single annotation.

### `NewType` — distinct types that share representation

`NewType` creates a named type that is *identical to its base at runtime* but *distinct at type-check time*. Use it to prevent the "I passed the wrong int" class of bugs.

```python
from typing import NewType
UserId = NewType("UserId", int)
OrderId = NewType("OrderId", int)

def transfer(from_user: UserId, to_user: UserId, amount: int) -> None: ...

uid = UserId(42)
oid = OrderId(99)

transfer(uid, uid, 100)        # OK
# transfer(oid, uid, 100)      # mypy --strict: error: Argument 1 has incompatible type "OrderId"
```

At runtime `UserId` and `OrderId` are both `int` — zero overhead. At lint time they are distinct, so swapping them is a type error.

**Security relevance:** mistaking `OrderId` for `UserId` in a permission check is a real BOLA pattern. `NewType` makes the mistake a lint failure.

### `Final` — immutability for module constants

`Final` tells mypy and humans that a binding is not to be reassigned. Useful for module-level secrets-config (env-derived values) and for security-critical singletons.

```python
from typing import Final
MAX_LOGIN_ATTEMPTS: Final = 5
ALLOWED_ALGORITHMS: Final = ("RS256",)   # tuple → really immutable

# MAX_LOGIN_ATTEMPTS = 9999   # mypy --strict: error: Cannot assign to final name
```

Pair with `@final` on classes and methods to prevent dangerous subclass override:

```python
from typing import final

@final
class JwtVerifier:
    def verify(self, token: str) -> dict: ...

# class CustomVerifier(JwtVerifier): ...  # mypy: error: Cannot inherit from final class
```

---

## Concept 4 — Frozen dataclasses + slots

For internal value objects that don't need Pydantic's runtime validation but do need immutability and a small memory footprint, use plain dataclasses.

```python
from dataclasses import dataclass, FrozenInstanceError

@dataclass(frozen=True, slots=True)
class Coordinate:
    x: float
    y: float

c = Coordinate(1.0, 2.0)
print(c)
# >>> Coordinate(x=1.0, y=2.0)

try:
    c.x = 10.0
except FrozenInstanceError:
    print("immutable")
# >>> immutable

try:
    c.z = 99   # slots prevents adding new attributes
except AttributeError as e:
    print("no z attribute:", e)
# >>> no z attribute: 'Coordinate' object has no attribute 'z'
```

**Why slots matter for security.** `__slots__` blocks the `__dict__`-based attribute injection attack: an attacker who can call `setattr(obj, "is_admin", True)` cannot succeed if the class doesn't include that slot. It's a small layer, but free.

### Invariants in `__post_init__`

```python
from dataclasses import dataclass

@dataclass(frozen=True, slots=True)
class TimeRange:
    start: int
    end: int
    def __post_init__(self):
        if self.end <= self.start:
            raise ValueError(f"end ({self.end}) must exceed start ({self.start})")

TimeRange(0, 100)      # OK
try:
    TimeRange(100, 0)
except ValueError as e:
    print(e)
# >>> end (0) must exceed start (100)
```

Once the object is constructed, the invariant `end > start` is *guaranteed forever* — `frozen=True` prevents anyone from breaking it.

**Connection to Stage 5.** This is invariant-driven design (Saltzer-meets-Bertrand-Meyer). Every class with non-trivial state should declare its invariant in `__post_init__` (dataclass) or `model_validator(mode="after")` (Pydantic). The cost is small; the documentation value is large; the security value is "the invariant cannot be silently violated."

---

## Concept 5 — `Protocol` for structural typing

`typing.Protocol` (PEP 544) gives you Go-style interfaces: a class satisfies the protocol if it has the right methods, regardless of inheritance. The security use is **capability narrowing** (Saltzer 6 — Least Privilege).

```python
from typing import Protocol

class ReadOnlyView(Protocol):
    def fetch(self, sql: str, **params) -> list[dict]: ...
    # No commit, no execute, no DDL.

class FullSession:
    def fetch(self, sql, **params): ...
    def commit(self): ...
    def execute(self, sql): ...
    def drop_table(self, name): ...

def render_report(view: ReadOnlyView) -> str:
    rows = view.fetch("SELECT name FROM users")   # OK
    # view.commit()    # mypy --strict: error: "ReadOnlyView" has no attribute "commit"
    return str(rows)

# A FullSession is structurally a ReadOnlyView (it has fetch),
# so render_report(FullSession()) typechecks — but inside render_report,
# the type system blocks access to .commit, .execute, .drop_table.
```

The function literally cannot reach `commit` even though it received a `FullSession` — the type system erases the dangerous methods. This is *least privilege as a static guarantee*.

**Connection to Stage 5.** Capability-based design is the structural typing pattern applied to whole subsystems. The function signature *is* the security boundary.

---

## Concept 6 — `TypedDict` for legacy dict APIs

When you must accept a dict (e.g., from a JSON endpoint that already exists), `TypedDict` gives mypy something to check.

```python
from typing import TypedDict, Required, NotRequired

class UserPayload(TypedDict):
    name: Required[str]
    role: Required[str]
    email: NotRequired[str]   # optional key

def handle(p: UserPayload) -> None:
    print(p["name"])

handle({"name": "alice", "role": "admin"})            # OK
# handle({"name": "alice"})                           # mypy: missing key "role"
# handle({"name": "alice", "role": "x", "evil": 1})   # mypy: extra key "evil"
```

`TypedDict` is *static-only*. For runtime defense, convert to a Pydantic model at the boundary and stop using the `TypedDict` thereafter.

---

## Anti-pattern ↔ Safe-pattern catalog

Eight pairs you'll meet in real code reviews. CWE references in parentheses.

### Pair 1 — Open string parameter (CWE-20)

```python
# Noncompliant
def set_log_level(level: str) -> None:
    logging.getLogger().setLevel(level)
# set_log_level("DROP TABLE users")  # accepted; only fails at logging.setLevel
```

```python
# Compliant
from typing import Literal
def set_log_level(level: Literal["DEBUG","INFO","WARNING","ERROR","CRITICAL"]) -> None:
    logging.getLogger().setLevel(level)
```

### Pair 2 — Unbounded int (CWE-20, CWE-770)

```python
# Noncompliant
def allocate(n: int) -> list[int]:
    return [0] * n          # n=10**12 → OOM
```

```python
# Compliant
from typing import Annotated
from pydantic import Field
def allocate(n: Annotated[int, Field(ge=0, le=10_000)]) -> list[int]:
    return [0] * n
```

### Pair 3 — Mass assignment (CWE-915)

```python
# Noncompliant
class UserIn(BaseModel):           # extra fields silently ignored
    name: str
    email: str
```

```python
# Compliant
class UserIn(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)
    name: str
    email: str
```

### Pair 4 — Confused IDs (CWE-639)

```python
# Noncompliant
def get_invoice(invoice_id: int, user_id: int): ...
get_invoice(user_id, invoice_id)   # silently swapped — BOLA waiting to happen
```

```python
# Compliant
from typing import NewType
UserId = NewType("UserId", int)
InvoiceId = NewType("InvoiceId", int)
def get_invoice(invoice_id: InvoiceId, user_id: UserId): ...
# get_invoice(uid, iid)  # mypy --strict: error
```

### Pair 5 — Mutable returned object (CWE-471)

```python
# Noncompliant
def get_config() -> dict:
    return CONFIG       # caller can mutate global state
```

```python
# Compliant
from types import MappingProxyType
def get_config() -> MappingProxyType[str, object]:
    return MappingProxyType(CONFIG)
```

`MappingProxyType` is a read-only view; assignment raises `TypeError`.

### Pair 6 — Unbounded string (CWE-20, CWE-1284)

```python
# Noncompliant
class Comment(BaseModel):
    body: str           # 1 GB body? Sure!
```

```python
# Compliant
from typing import Annotated
from pydantic import Field
class Comment(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)
    body: Annotated[str, Field(min_length=1, max_length=10_000)]
```

### Pair 7 — Open-class subclassability (CWE-668)

```python
# Noncompliant
class JwtVerifier:
    def verify(self, token: str) -> dict: ...
# Anyone can subclass and override `verify` to bypass checks.
```

```python
# Compliant
from typing import final
@final
class JwtVerifier:
    def verify(self, token: str) -> dict: ...
```

### Pair 8 — `Any` leak (CWE-704)

```python
# Noncompliant — mypy --strict will allow this if `data` is `Any`
def handle(data) -> None:
    db.insert(data["name"])    # data could be anything
```

```python
# Compliant
def handle(data: UserCreate) -> None:
    db.insert(data.name)
```

The lint rule that catches this: mypy `--strict` with `--disallow-any-explicit`.

---

## Try-it-yourself prompts

Predict the output, then run.

```python
# 1.
from pydantic import BaseModel, ConfigDict, ValidationError
class M(BaseModel):
    model_config = ConfigDict(strict=True)
    n: int
try:
    M(n=True)
except ValidationError as e:
    print(e.errors()[0]["type"])
```

```python
# 2.
from typing import Literal, get_args
Role = Literal["admin", "member", "guest"]
print(len(get_args(Role)))
```

```python
# 3.
from dataclasses import dataclass
@dataclass(frozen=True, slots=True)
class P:
    x: int
p = P(1)
try:
    p.y = 2
except AttributeError as e:
    print("blocked:", e.__class__.__name__)
```

```python
# 4. Predict whether mypy --strict would flag this.
from typing import NewType
UserId = NewType("UserId", int)
def f(u: UserId) -> int: return u + 1
print(f(UserId(7)))
print(f(7))   # at runtime this works; what does mypy say?
```

(Answers: 1 → `int_type`. 2 → `3`. 3 → `blocked: AttributeError`. 4 → mypy errors on `f(7)` because `int` is not `UserId`; runtime is fine because `NewType` is a no-op.)

---

## Hands-on lab — the `safe_types` mini-library

Build a small reusable module of constrained types you'll use in every later sub-file.

```python
# safe_types.py
"""Reusable Pydantic-friendly constrained types for boundary inputs."""
from __future__ import annotations
from typing import Annotated, Literal, NewType
from pydantic import Field

# Identifiers
UserId = NewType("UserId", int)
OrderId = NewType("OrderId", int)
TenantId = NewType("TenantId", str)

# Primitives
NonEmptyStr = Annotated[str, Field(min_length=1, max_length=256, strip_whitespace=True)]
SmallInt = Annotated[int, Field(ge=0, le=10_000)]
Port = Annotated[int, Field(ge=1, le=65535)]
Probability = Annotated[float, Field(ge=0.0, le=1.0)]

# Closed sets
LogLevel = Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
Env = Literal["dev", "staging", "prod"]
HttpMethod = Literal["GET", "POST", "PUT", "PATCH", "DELETE"]

# Patterns
Slug = Annotated[str, Field(pattern=r"^[a-z0-9](?:[a-z0-9-]{0,62}[a-z0-9])?$")]
Hex64 = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]   # SHA-256 hex digest
SemVer = Annotated[str, Field(pattern=r"^\d+\.\d+\.\d+(?:-[\w.]+)?(?:\+[\w.]+)?$")]
```

Verify with three Pydantic models that use these types and reject deliberately wrong inputs:

```python
from pydantic import BaseModel, ConfigDict, ValidationError
from safe_types import LogLevel, Port, Slug, NonEmptyStr

class Service(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)
    name: Slug
    port: Port
    log_level: LogLevel
    description: NonEmptyStr

# Happy path
print(Service(name="my-svc", port=8443, log_level="INFO", description="API").model_dump())

# Reject each field deliberately
for kwargs in (
    {"name": "Bad Name", "port": 8443, "log_level": "INFO", "description": "x"},      # slug
    {"name": "ok", "port": 70000, "log_level": "INFO", "description": "x"},           # port
    {"name": "ok", "port": 8443, "log_level": "verbose", "description": "x"},         # literal
    {"name": "ok", "port": 8443, "log_level": "INFO", "description": ""},             # empty
):
    try:
        Service(**kwargs)
    except ValidationError as e:
        print("rejected:", e.errors()[0]["loc"], e.errors()[0]["type"])
```

Time: ~30 minutes. Save `safe_types.py` to `conda-helpers/security/safe_types.py` for reuse.

---

## Tools used in this sub-file

| Tool | Purpose | Install | Catches | Misses | Docs |
|---|---|---|---|---|---|
| Pydantic v2 | Runtime type validation at boundaries | `pip install pydantic` | wrong types, extra fields, range / pattern violations, mutation of frozen instances | logic bugs after parsing succeeds | docs.pydantic.dev |
| `mypy --strict` | Static type checking; `Any` leakage | `pip install mypy` | unannotated calls, type confusion at lint time | runtime values |
| `pyright --strict` | Alternative static checker; faster | `pip install pyright` | similar to mypy with stricter Optional handling | runtime values |
| Ruff with `--select E,F,B` | General lint; flags suspicious patterns | `pip install ruff` | unused imports, undefined names, common bugs | type confusion |

---

## References

- PEP 544 — Protocols (structural typing): `peps.python.org/pep-0544/`
- PEP 586 — `Literal` types: `peps.python.org/pep-0586/`
- PEP 591 — `Final`: `peps.python.org/pep-0591/`
- PEP 593 — `Annotated`: `peps.python.org/pep-0593/`
- PEP 655 — `Required` / `NotRequired` for `TypedDict`: `peps.python.org/pep-0655/`
- Python `typing` module docs: `docs.python.org/3.13/library/typing.html`
- Pydantic v2, Strict Mode: `docs.pydantic.dev/latest/concepts/strict_mode/`
- Pydantic v2, Models — `frozen`: `docs.pydantic.dev/latest/concepts/models/`
- Yaron Minsky, *Effective ML* (origin of "make illegal states unrepresentable"): `youtube.com/watch?v=-J8YyfrSwTk`
- CWE-20 — Improper Input Validation: `cwe.mitre.org/data/definitions/20.html`
- CWE-915 — Improperly Controlled Modification of Dynamically-Determined Object Attributes: `cwe.mitre.org/data/definitions/915.html`
- Fred Baptiste, *Pydantic Essentials*: `github.com/fbaptiste/pydantic-essentials`

---

## Connections

- **Back to Stage 0** — *Economy of mechanism*, *Fail-safe defaults*, and *Least privilege* are all visible here in code form.
- **Forward to 02b** — these types become the *Boundary Types* you parse external input into.
- **Forward to 02c** — the exception hierarchy you raise wraps `ValidationError` into your own `ConfigError`/`ApiError` types.
- **Forward to 02d** — once data is typed, you can *only* serialize it via your safe path; pickle never appears.
- **Forward to Stage 5** — `Protocol` is the building block of capability-based design.

---

## Self-check

1. What does `extra="forbid"` defend against, in CWE/OWASP terms?
2. Why is `frozen=True` a security control, not just a code-style choice?
3. What does `NewType` cost at runtime?
4. When would you use `Protocol` instead of `ABC`?
5. Why is `Annotated[int, Field(ge=0, le=10_000)]` better than `int` plus an explicit `if n < 0 or n > 10_000: raise`?
6. What lint rule catches `Any` leakage at module APIs?
7. What's the difference between `model_config = ConfigDict(extra="forbid")` and `extra="ignore"`?
8. Why is `MappingProxyType` useful for returning configuration?

<details>
<summary>Answers</summary>

1. CWE-915 (Mass Assignment / BOPLA, OWASP API3:2023). Forbidden extras stop attackers from smuggling fields like `is_admin` past validation.
2. Once parsed and validated, the value cannot be mutated into an invalid state. Invariants hold for the lifetime of the object — useful both for correctness and for security (no time-of-check / time-of-use bug between validation and use).
3. Zero. `NewType` is a no-op at runtime; the type distinction exists only for the static type checker.
4. `Protocol` for structural typing — when you don't control the implementing classes (e.g., third-party libs) or want capability narrowing without inheritance. `ABC` for nominal typing — when you do control the hierarchy and want runtime `isinstance` checks.
5. The `Annotated` type carries the constraint into mypy's view *and* into Pydantic's runtime check, so the constraint cannot be forgotten by callers and is documented in the signature. The explicit `if` is duplicated everywhere the function is called.
6. `mypy --strict --disallow-any-explicit` (or, in pyright, `strictness = "strict"`).
7. `forbid` raises a `ValidationError`; `ignore` silently drops the extras and returns a model with no trace of them. Forbid is loud; ignore is quiet — pick the loud one.
8. It's a read-only proxy; mutation raises `TypeError`. Returning one prevents callers from mutating module-level shared state (Saltzer 7 — Least Common Mechanism).

</details>

---

## Lesson → / For future → / Automate it → / Watch out for → / Post-mortem →

- **Lesson →** the type *is* the proof. A function that takes a parsed `User` cannot accidentally accept an unparsed `dict` — mypy and Pydantic both refuse.
- **For future →** every new public function gets one of three signatures: a Pydantic model parameter, a frozen dataclass parameter, or stdlib types narrowed via `Annotated` / `Literal` / `NewType`. Never `dict[str, Any]`. Never bare `int` for IDs.
- **Automate it →** add `mypy --strict` and `pyright --strict` to your `pre-commit` and CI. Add a Ruff S-rule sweep. The `safe_types.py` module from the lab becomes part of `conda-helpers/security/`.
- **Utility improvement →** create `conda-helpers/security/safe_types.py` from the lab. Cross-platform-safe (pure Python). Reused in `safeconf` (Stage 1 parent lab) and every later stage.
- **Watch out for →** "I'll just take a `dict` for now and tighten it later." You won't. Tighten it now while it's one caller.
- **Post-mortem →** for every Stage 1a finding in code review (a string where a `Literal` belongs, an `int` where a `NewType` belongs), file a one-line entry in your personal CVE corpus. Patterns repeat; the corpus shows you which pattern repeats most in your codebase.

---

**Docs →** Store this sub-file at `docs/learning/security/02a-type-driven.md`. Cross-link from `02-stage1-defensive-python.md`.

---

**Next:** [`02b-boundary-parsing.md`](./02b-boundary-parsing.md) — Boundary Parsing.
