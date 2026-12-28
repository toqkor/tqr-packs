---
type: Runbook
title: "Runbook: Defensive Error Handling"
description: "Exception hierarchies, raise from cause preservation, and zero info leakage."
tags: [coding, python, exceptions, error-handling]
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

# Stage 1c — Error Handling

> **Time:** ~3 hours · **Prerequisites:** Stage 0 + Stage 1 parent + 02a + 02b · **Iceberg quadrant:** AI-augmentable
> **Learning objective:** Treat error handling as a security control. Build a custom exception hierarchy, narrow every `except`, preserve cause chains, fail closed in privileged paths, and never leak internal details to attackers.
> **Environment:** stdlib only. `icontract` and `deal` are optional (third-party).

---

## Why this sub-file matters

OWASP Top 10:2025 added a new entry — **A10 Mishandling of Exceptional Conditions** — that captures a long-known truth: *how* a program reacts when something unexpected happens determines whether the bug becomes a CVE. The same untrapped exception that crashes a script gracefully in dev becomes a denial-of-service vector in prod, and the same `except Exception: pass` that "smooths over" a transient error in dev becomes an authorization bypass in prod.

Three concrete failure modes Stage 1c eliminates:

1. **`assert` as a runtime check** — `assert user.is_admin` looks defensive, but is *removed* by the optimizer (`python -O`). A production deploy that runs Python with `-O` has all your `assert`-based authorization checks silently disappear (CWE-617).
2. **Silent `except Exception: pass`** — masks real failures, including failures of authorization checks. The function "succeeds" on input it should have rejected (CWE-754).
3. **Leaked internal state in error responses** — stack traces, file paths, SQL fragments, internal class names. CWE-209 — Generation of Error Message Containing Sensitive Information. This is how attackers learn your stack.

The fixes are small. The discipline is consistent. By the end of this sub-file, your error handling is doing real security work.

---

## Concept 1 — Custom exception hierarchy

A flat catch on `Exception` cannot distinguish "user typed a bad email" from "the DB is on fire." A *hierarchy* lets each layer of code catch the error class it understands and re-raise the rest.

### The pattern

```python
# >>> stdlib only
class AppError(Exception):
    """Base for all application errors. Catch this at top-level handlers."""

# Subclass per domain
class ConfigError(AppError): ...
class AuthError(AppError): ...
class AuthorizationError(AuthError): ...
class AuthenticationError(AuthError): ...
class NotFoundError(AppError): ...
class ValidationError(AppError): ...     # distinct from pydantic.ValidationError
class ExternalServiceError(AppError): ...
class RateLimitError(AppError): ...
```

Three traits make this work:

1. **One root.** A top-level handler can `except AppError` and know it owns the response shape.
2. **Domain leaves.** Each module raises only the leaves it owns; never the root directly.
3. **No cross-cutting concerns at construction.** Don't put logging, metrics, or HTTP status codes in the exception's `__init__` — that couples the exception to the framework. Map them at the handler.

### Example

```python
# >>> stdlib only
class AppError(Exception): ...
class NotFoundError(AppError): ...
class AuthorizationError(AppError): ...

class UserNotFound(NotFoundError):
    def __init__(self, uid: int):
        self.uid = uid
        super().__init__(f"user {uid} not found")

class CannotAccessOrder(AuthorizationError):
    def __init__(self, oid: int, user_id: int):
        self.oid, self.user_id = oid, user_id
        super().__init__(f"user {user_id} cannot access order {oid}")

def get_order(oid: int, user_id: int) -> dict:
    o = db.get_order(oid)
    if o is None:
        raise UserNotFound(user_id)             # contrived example, but: typed
    if o["user_id"] != user_id:
        raise CannotAccessOrder(oid, user_id)
    return o
```

The handler matches on the *type*, not on the message:

```python
try:
    get_order(oid=42, user_id=7)
except CannotAccessOrder:
    return Response(status=404)                 # fail-closed; never reveal whether the order exists
except UserNotFound:
    return Response(status=404)
except AppError:
    log.exception("unhandled app error")        # logs the chain
    return Response(status=500)
```

### Why a custom hierarchy is a security control

- Top-level handler maps `AuthorizationError` → 404 (not 403), denying an attacker the existence-oracle.
- Top-level handler maps any unexpected exception → generic 500 with no detail in the body.
- Internal code can `except RateLimitError` to retry with backoff without accidentally swallowing `AuthError`.

**Connection to Stage 0.** This is *complete mediation* (Saltzer 3) at the error path: every error is mediated through the same handler, which has the same policy for what to send back.

---

## Concept 2 — `raise … from` preserves cause

Python 3 introduced exception chaining (PEP 3134). When a new exception is raised while another is being handled, Python remembers the chain. Use it explicitly with `raise … from`.

```python
# >>> stdlib only
import json
class ConfigError(Exception): ...

def load(path: str) -> dict:
    try:
        with open(path) as f:
            return json.load(f)
    except FileNotFoundError as e:
        raise ConfigError(f"config missing: {path}") from e
    except json.JSONDecodeError as e:
        raise ConfigError(f"config malformed: {path}") from e

try:
    load("/nope.json")
except ConfigError as e:
    print(type(e).__name__, str(e))
    print("caused by:", type(e.__cause__).__name__)
# >>> ConfigError config missing: /nope.json
# >>> caused by: FileNotFoundError
```

Three reasons to chain:

1. **Forensics.** The chain is preserved in tracebacks for log analysis.
2. **Clarity.** Reviewers see *what* you caught and *why* you re-raised.
3. **Information control.** The `ConfigError` message is the public face; the `FileNotFoundError` is the private cause. Log the chain, return the wrapper.

### `from None` to suppress

When the cause leaks information you do *not* want in the response (e.g., a SQL error containing schema names), suppress with `from None`:

```python
try:
    db.execute_complex_query()
except DatabaseError as e:
    log.exception("db failure")                 # log full chain internally
    raise AppError("internal error") from None  # hide cause from public response
```

The `from None` form sets `__suppress_context__ = True`; user-facing tracebacks show only `AppError`.

---

## Concept 3 — Narrow `except`; never bare

The most dangerous line in Python is `except:` (or its near-twin, `except Exception:` used as a catch-all).

### What bare `except` actually catches

```python
# Noncompliant — catches *everything*, including KeyboardInterrupt, SystemExit, GeneratorExit
try:
    do_thing()
except:
    pass            # Ctrl+C now does nothing; sys.exit() is silently swallowed
```

`BaseException` is the parent of `Exception`. It also includes:
- `KeyboardInterrupt` — the user pressing Ctrl+C
- `SystemExit` — `sys.exit()` calls
- `GeneratorExit` — generator cleanup
- `MemoryError` — out of memory
- `AsyncioCancelledError` (3.7 reorganized; CancelledError moved out of Exception in 3.8)

`except:` swallows all of them. `except Exception:` is slightly safer (it stops at `Exception`), but is still over-broad in any but a top-level handler.

### The discipline

```python
# Compliant — narrow exceptions; let the unknown propagate
try:
    cfg = load_config()
except ConfigError:
    use_defaults()
# Anything else (MemoryError, OSError on a different code path, AppError) propagates
# to a higher handler that knows what to do with it.
```

### When wide catches are appropriate

Two narrow cases:

```python
# 1. Top-level event loop — log unexpected errors, keep the worker alive
def worker_loop():
    while True:
        try:
            handle_one_message()
        except AppError:
            log.warning("expected app error", exc_info=True)
        except Exception:
            log.exception("unexpected error in worker loop")
            # do NOT pass — at least log; consider retry/break logic

# 2. Cross-cutting transactional boundary — reraise after recording
def with_transaction(fn):
    tx = db.begin()
    try:
        result = fn()
        tx.commit()
        return result
    except Exception:
        tx.rollback()
        raise               # important — re-raise so callers see the failure
```

Both are wide on purpose, both still propagate or log loudly. Neither uses `pass`.

### Anti-pattern: `except Exception as e: log.error(e)`

```python
# Noncompliant — strips the traceback; debugging becomes guesswork
try:
    risky()
except Exception as e:
    log.error(e)            # logs only the message; no traceback
```

```python
# Compliant — log.exception() includes the full traceback
try:
    risky()
except AppError:
    log.exception("risky() failed")
    raise
```

`log.exception()` is shorthand for `log.error(..., exc_info=True)`.

---

## Concept 4 — `assert` is **not** a runtime check

This is the single most over-cited pitfall in Python security. Read it once, internalize it forever.

### The mechanism

`assert expr, msg` is compiled to:
```
if __debug__:
    if not expr:
        raise AssertionError(msg)
```

`__debug__` is a built-in constant. **It is `False` when Python runs with `-O`** (optimize). All `assert` statements are stripped at compile time when `-O` is used. CPython's `python -OO` strips them too and removes docstrings.

```python
# Noncompliant — production sites running python -O have no auth check
def grant_admin(user):
    assert user.is_admin, "must be admin"
    do_admin_thing()
```

```python
# Compliant — explicit if/raise; runs under -O
def grant_admin(user):
    if not user.is_admin:
        raise AuthorizationError("admin required")
    do_admin_thing()
```

### Why this still bites people

- Many cloud platforms run Python with `-O` by default in production images.
- pytest does *not* strip asserts (it overrides them). So `assert` works in tests and silently disappears in prod.
- IDEs don't visually distinguish "assertion" from "validation" — both look like Python code.

### The rule

Use `assert` only for invariants that should be impossible to violate by construction — *internal* sanity checks during development. Never for runtime input validation, never for authorization, never for security-relevant invariants. CWE-617.

```python
# Acceptable — internal sanity check; if it fails, you have a bug, not malicious input
def merge_sorted(a, b):
    assert all(a[i] <= a[i+1] for i in range(len(a)-1))
    assert all(b[i] <= b[i+1] for i in range(len(b)-1))
    ...
```

```python
# Not acceptable — security or runtime correctness
def withdraw(account, amount):
    assert amount > 0, "amount must be positive"        # MUST be if/raise
```

---

## Concept 5 — Fail closed in privileged paths

When an authorization check raises, the answer is *deny*, not *allow*. This is *fail-safe defaults* (Saltzer 2) in code form.

### The bug

```python
# Noncompliant — exception → granted access
def can_view(user, resource):
    try:
        return policy.check(user, resource)
    except Exception:
        return True             # WHY would you ever default to True??
```

This pattern shows up most often as a "temporary" workaround for a flaky policy service.

### The fix

```python
# Compliant — exception → denied
def can_view(user, resource):
    try:
        return policy.check(user, resource)
    except Exception:
        log.exception("policy check failed; denying", user=user.id, resource=resource.id)
        return False
```

### A fully-typed version

```python
# >>> stdlib only
import logging
log = logging.getLogger(__name__)

class PolicyDown(AppError): ...

def can_view(user, resource) -> bool:
    try:
        return policy.check(user, resource)
    except PolicyDown:
        log.warning("policy down; failing closed", extra={"user": user.id})
        return False
    except Exception:
        log.exception("unexpected policy error; failing closed")
        return False
```

Two reasons to handle `PolicyDown` explicitly:
1. The handler logs at `warning` (expected) instead of `error` (unexpected) — better signal-to-noise in the SIEM.
2. The metric for "policy down" is separable from "policy bug" — different oncall paths.

---

## Concept 6 — Information disclosure via error messages (CWE-209)

The wrong response body teaches an attacker your stack. The right response body says "no" and nothing else.

### The bug

```python
# Noncompliant — leaks file path, ORM internals, version numbers
@app.exception_handler(Exception)
def handle(req, exc):
    return JSONResponse(
        status_code=500,
        content={"error": str(exc), "traceback": traceback.format_exc()},
    )
```

A request that triggers any uncaught exception now responds with full traceback, file paths, and library versions — gold for an attacker.

### The fix — a two-channel error pipeline

```python
# Compliant — log internally, return generic externally
import logging, uuid
log = logging.getLogger(__name__)

class AppError(Exception): ...
class NotFoundError(AppError): ...
class AuthorizationError(AppError): ...
class ValidationError(AppError): ...

@app.exception_handler(AppError)
def app_error_handler(req, exc):
    if isinstance(exc, NotFoundError):
        return JSONResponse(status_code=404, content={"detail": "not found"})
    if isinstance(exc, AuthorizationError):
        return JSONResponse(status_code=404, content={"detail": "not found"})  # 404 not 403
    if isinstance(exc, ValidationError):
        return JSONResponse(status_code=400, content={"detail": "invalid input"})
    return JSONResponse(status_code=500, content={"detail": "internal error"})

@app.exception_handler(Exception)
def unexpected_handler(req, exc):
    incident_id = str(uuid.uuid4())
    log.exception("unhandled exception", extra={"incident_id": incident_id})
    # Public response carries an opaque ID the user can quote in support;
    # the actual stack lives in your logs only.
    return JSONResponse(status_code=500, content={"detail": "internal error", "incident_id": incident_id})
```

Three properties:
1. **Authorization errors return 404, not 403.** A 403 response confirms "the resource exists and you can't see it" — a valuable oracle for an attacker enumerating IDs. 404 says "doesn't exist *for you*" which is true and ambiguous.
2. **Validation errors get a generic message.** Field-level details leak schema; if you must give field hints, do so for *fields the user submitted* and never for fields they didn't.
3. **Unexpected errors get an incident ID.** Users can quote the ID; ops can find the stack. The internet sees an opaque UUID.

**Connection to Stage 4.** API1:2023 (BOLA) and API5:2023 (BFLA) both rely on the 404-vs-403 distinction. Stage 4 reinforces it.

---

## Concept 7 — Invariants via `icontract` or `deal` (optional)

When invariants are load-bearing, the stdlib `if/raise` discipline can be augmented by **design-by-contract** libraries. These add `@require` (preconditions), `@ensure` (postconditions), and `@invariant` (class invariants) decorators.

```python
# >>> requires icontract; conda install icontract
from icontract import require, ensure

@require(lambda amount: amount > 0)
@require(lambda balance: balance >= 0)
@ensure(lambda result, balance, amount: result == balance + amount)
def deposit(balance: int, amount: int) -> int:
    return balance + amount

deposit(100, 50)         # OK
# deposit(100, -1)       # ViolationError: amount > 0 violated
```

`deal` is the alternative; same model, different syntax.

### When contracts pay

- Functions where the precondition is non-obvious and easy to break.
- Modules with several authors over years — contracts document intent in code.
- Numerical / state-machine code where postconditions are concrete.

### When they don't

- Hot paths — contracts add per-call overhead.
- Public API endpoints — Pydantic boundary models cover the contract role and integrate with the framework.

Contracts are a *medium-cost* layer in the BSSN table from Stage 0. Take them where they pay.

---

## Concept 8 — `try`/`finally` and `with` for resource discipline

Errors during cleanup are how exception bugs become resource-leak bugs become DoS bugs.

### The pattern

```python
# Noncompliant — resource leak on any exception inside the block
f = open("/etc/secret.key")
data = f.read()
f.close()                   # never runs if read() raises
```

```python
# Compliant — guaranteed close
with open("/etc/secret.key") as f:
    data = f.read()
```

### `contextlib.ExitStack` for dynamic N-resource cases

```python
# >>> stdlib only
from contextlib import ExitStack

paths = ["/tmp/a.bin", "/tmp/b.bin", "/tmp/c.bin"]
with ExitStack() as stack:
    files = [stack.enter_context(open(p, "rb")) for p in paths]
    # all files guaranteed closed at exit, even if open() of a later one raises
    pass
```

### The `try/except/finally` security idiom

```python
# Noncompliant — secret leaks into log on success path because cleanup runs first
def use_secret():
    s = fetch_secret()
    try:
        do_work(s)
    finally:
        log.info("done", secret=s)        # NEVER do this; even on success
```

```python
# Compliant — never log secret; clear on cleanup
def use_secret():
    s = fetch_secret()
    try:
        do_work(s)
    finally:
        s = None        # let GC handle it; or use ctypes-based zeroing for high-assurance
        log.info("done")
```

(In CPython, "zeroing memory" of a Python `str` is generally infeasible because of interning and reference counting. Treat the principle as "minimize the lifetime of secrets" rather than "guarantee secure erasure." Stage 1g goes deeper.)

---

## Anti-pattern ↔ Safe-pattern catalog

### Pair 1 — `assert` for runtime checks (CWE-617)

```python
# Noncompliant
def withdraw(amount: int):
    assert amount > 0
    ...
```

```python
# Compliant
def withdraw(amount: int):
    if amount <= 0:
        raise ValueError("amount must be positive")
    ...
```

### Pair 2 — Bare `except:` (CWE-755, CWE-754)

```python
# Noncompliant
try:
    parse_config()
except:
    pass
```

```python
# Compliant
try:
    parse_config()
except ConfigError:
    use_defaults()
```

### Pair 3 — Lost cause chain

```python
# Noncompliant
try:
    json.loads(s)
except json.JSONDecodeError:
    raise ConfigError("bad config")     # __cause__ is None
```

```python
# Compliant
try:
    json.loads(s)
except json.JSONDecodeError as e:
    raise ConfigError("bad config") from e
```

### Pair 4 — Fail-open authorization (CWE-754, CWE-732)

```python
# Noncompliant
def can_view(user, resource):
    try:
        return policy.check(user, resource)
    except Exception:
        return True                     # WHY?
```

```python
# Compliant
def can_view(user, resource) -> bool:
    try:
        return policy.check(user, resource)
    except Exception:
        log.exception("policy down; denying")
        return False
```

### Pair 5 — Information disclosure (CWE-209)

```python
# Noncompliant
@app.exception_handler(Exception)
def handle(req, exc):
    return {"error": str(exc), "traceback": traceback.format_exc()}
```

```python
# Compliant
@app.exception_handler(Exception)
def handle(req, exc):
    incident_id = str(uuid.uuid4())
    log.exception("unhandled", extra={"incident_id": incident_id})
    return {"detail": "internal error", "incident_id": incident_id}
```

### Pair 6 — Authorization 403 vs 404 (CWE-200, oracle)

```python
# Noncompliant — 403 confirms the resource exists
@app.get("/orders/{oid}")
def get(oid: int, user=Depends(current_user)):
    o = db.get_order(oid)
    if o is None: raise HTTPException(404)
    if o.user_id != user.id: raise HTTPException(403)        # oracle
    return o
```

```python
# Compliant — 404 is ambiguous between absence and lack of permission
@app.get("/orders/{oid}")
def get(oid: int, user=Depends(current_user)):
    o = db.get_order(oid)
    if o is None or o.user_id != user.id:
        raise HTTPException(404)
    return o
```

### Pair 7 — `except Exception as e: log.error(e)` strips traceback

```python
# Noncompliant
try: risky()
except Exception as e: log.error(e)
```

```python
# Compliant
try: risky()
except AppError:
    log.exception("risky failed")
    raise
```

### Pair 8 — Resource leak on exception

```python
# Noncompliant
f = open(p); data = f.read(); f.close()
```

```python
# Compliant
with open(p) as f: data = f.read()
```

---

## Try-it-yourself prompts

```python
# 1. Predict whether the assert runs under -O.
import sys
print("__debug__:", __debug__)        # True under default; False under -O
def f(x):
    assert x > 0, "must be positive"
    return x * 2
# Run with: python script.py
# Run with: python -O script.py    -- assert is removed; f(-1) returns -2 silently
```

```python
# 2. Predict the chain.
class A(Exception): ...
class B(Exception): ...
try:
    try:
        raise A("inner")
    except A as e:
        raise B("outer") from e
except B as exc:
    print("exc:", exc)
    print("cause:", exc.__cause__)
    print("suppress:", exc.__suppress_context__)
```

```python
# 3. Predict what runs.
def cleanup():
    print("cleanup")
try:
    raise KeyboardInterrupt
except Exception:
    print("caught")
finally:
    cleanup()
# Will "caught" print? Will "cleanup" print? Predict; then run.
```

(Answers: 1 → under `-O`, the assert is stripped; `f(-1)` returns `-2`. 2 → exc is "outer"; cause is the A inner; suppress is False because we used `from`, not `from None`. 3 → "caught" does NOT print (KeyboardInterrupt is BaseException, not Exception); "cleanup" does print.)

---

## Hands-on lab — exception hierarchy for `safeconf`

Extend the Stage 1b `boundary/` package with a real exception hierarchy and a top-level handler that demonstrates the two-channel error pipeline.

**Time:** ~45 minutes.

### Build steps

1. Refactor `boundary/errors.py` to a hierarchy:
   ```python
   class BoundaryError(Exception): ...
   class BoundaryParseError(BoundaryError): ...
   class BoundaryFormatError(BoundaryParseError): ...     # bad TOML, JSON, YAML
   class BoundaryIOError(BoundaryParseError): ...         # file missing, permission denied
   class BoundaryValidationError(BoundaryError): ...
   class BoundaryInvariantError(BoundaryValidationError): ... # multi-field invariant failed
   ```
2. Update `parse()` to raise the *most specific* leaf for each failure mode, with `from e` chaining the original cause.
3. Add a `boundary/handlers.py` module with `handle(exc) -> tuple[int, dict]` that maps any `BoundaryError` to a (status, body) tuple — generic message, opaque incident ID, never the underlying cause in the body.
4. Tests:
   - assert that `BoundaryFormatError` is raised for malformed TOML, with `__cause__` set to `tomllib.TOMLDecodeError`.
   - assert that `handle()` for any subclass returns a body without `cause` or `traceback`.
   - assert that `assert` is *not* used anywhere in the package — `grep "assert " boundary/` should return zero non-test hits.
5. Run `ruff check --select B`, `mypy --strict boundary`, `bandit -r boundary`. All must pass.

### Verification

```bash
$ python -c "from boundary import parse; parse('does_not_exist.toml')"
# >>> Traceback (most recent call last):
# >>>     ...
# >>> boundary.errors.BoundaryIOError: ...
# >>>     The above exception was the direct cause of the following exception:
# >>> ...

$ python -c "from boundary import parse; from boundary.handlers import handle
try: parse('does_not_exist.toml')
except Exception as e: print(handle(e))"
# >>> (404, {'detail': 'config error', 'incident_id': '...uuid...'})
```

---

## Tools used in this sub-file

| Tool | Purpose | Install | Catches | Misses | Docs |
|---|---|---|---|---|---|
| stdlib `logging` | Structured app log | included | crash bugs in handlers | redaction (Stage 1g covers it) | docs.python.org/3/library/logging.html |
| `traceback` | Programmatic traceback inspection | included | full stack — log only, never respond | nothing | docs.python.org/3/library/traceback.html |
| Ruff `--select B` (flake8-bugbear) | Catches bare `except`, ambiguous `raise`, mutable defaults | `conda install ruff` | many error-handling bugs | semantic | docs.astral.sh/ruff |
| Bandit | Catches `assert` in production paths (B101) | `conda install bandit` | the `assert` pitfall | logic |
| `icontract` (optional) | Design-by-contract decorators | `conda install icontract` | precondition/postcondition violations | runtime cost | github.com/Parquery/icontract |
| `deal` (alternative) | Same role as icontract | `pip install deal` | similar | not in conda-forge as of 2026 | github.com/life4/deal |

---

## References

- PEP 3134 — Exception chaining and embedded tracebacks: `peps.python.org/pep-3134/`
- PEP 409 — Suppressing exception context: `peps.python.org/pep-0409/`
- Python `logging` module: `docs.python.org/3/library/logging.html`
- Python `traceback` module: `docs.python.org/3/library/traceback.html`
- CWE-209 — Generation of Error Message Containing Sensitive Information: `cwe.mitre.org/data/definitions/209.html`
- CWE-617 — Reachable Assertion: `cwe.mitre.org/data/definitions/617.html`
- CWE-754 — Improper Check for Unusual or Exceptional Conditions: `cwe.mitre.org/data/definitions/754.html`
- CWE-755 — Improper Handling of Exceptional Conditions: `cwe.mitre.org/data/definitions/755.html`
- OWASP Top 10:2025 A10 Mishandling of Exceptional Conditions: `owasp.org/Top10/2025/`
- OWASP Cheat Sheet — Error Handling: `cheatsheetseries.owasp.org/cheatsheets/Error_Handling_Cheat_Sheet.html`
- icontract: `github.com/Parquery/icontract`
- deal: `github.com/life4/deal`
- Real Python — *Python Exceptions: An Introduction*: `realpython.com/python-exceptions/`

---

## Connections

- **Back to Stage 0** — *Fail-safe defaults* (Saltzer 2): exceptions in privileged paths default to deny.
- **Back to 02b** — the boundary parser raises typed `BoundaryError` subclasses; the handler maps them.
- **Forward to 02d** — `pickle.UnpicklingError` is a subclass of `Exception`; you'll see it in the safe-deserialization patterns.
- **Forward to 02g** — secrets must never reach exception messages or tracebacks.
- **Forward to Stage 3** — audit hooks fire on `sys.excepthook` and on `compile`/`exec` events; runtime observability is built on top of this hierarchy.
- **Forward to Stage 4** — 404-vs-403 oracle prevention; OWASP API1:2023 enforcement.

---

## Self-check

1. What does `python -O` do to `assert` statements?
2. Why is `except:` worse than `except Exception:`?
3. What does `from None` do that `from e` doesn't?
4. Why is 404 preferable to 403 for an authorization failure on an existing resource?
5. Name two reasons to define a custom exception hierarchy.
6. What does `log.exception` do that `log.error(e)` doesn't?
7. When should you use `assert` in Python code?
8. Why is "log the secret in finally for debug" a bug, even on the success path?

<details>
<summary>Answers</summary>

1. Removes them. `__debug__` becomes `False`; assert statements are stripped at compile time. Any security check expressed as `assert` disappears.
2. `except:` catches `BaseException`, which includes `KeyboardInterrupt`, `SystemExit`, `GeneratorExit`. `except Exception:` is narrower (stops at `Exception`); still over-broad in non-top-level handlers.
3. `from None` sets `__suppress_context__ = True`. The original cause is logged but suppressed from user-facing tracebacks. `from e` includes the cause in the chain.
4. 403 confirms the resource exists, giving an attacker an oracle to enumerate IDs. 404 is ambiguous between "doesn't exist" and "you can't see it" — preserves confidentiality of existence.
5. (a) Top-level handlers can match on type, mapping to consistent responses. (b) Domain code can selectively catch and handle different failure modes without coupling to the framework.
6. `log.exception` includes the full traceback (`exc_info=True`); `log.error(e)` logs only the exception's `__str__`, losing the stack trace. Always prefer `log.exception` inside an `except` block.
7. Only as an internal sanity check in development — invariants that should be impossible by construction. Never for runtime input validation, authorization, or any security-relevant check.
8. Even on success, the log line travels out of the process — to disk, to centralized logging, possibly to third-party SIEM. The secret now lives in many places. Logs are not a private debug channel.

</details>

---

## Lesson → / For future → / Automate it → / Watch out for → / Post-mortem →

- **Lesson →** error handling is a security control. Every `except` clause is a policy statement: what does my system do when this layer fails? Make it deliberate, narrow, and fail-closed in privileged paths.
- **For future →** every project starts with an `errors.py` module containing the project's exception hierarchy and a `handlers.py` mapping the hierarchy to user-facing responses. The two files are 100 lines and prevent dozens of CVEs.
- **Automate it →** Bandit B101 (`assert_used`) on; Ruff `B904` (`raise … from …`) on; Ruff `BLE001` (broad except) on; mypy `--strict` on; CI grep for `assert ` outside `tests/`.
- **Utility improvement →** add `conda-helpers/security/error_handlers.py` — a small library exporting `make_handler(logger)` that returns a function mapping any `Exception` subclass to `(status, body)` with incident IDs. Reused across `perseverance-python-buildout`, `aggregate-duct-tape`, and any new service.
- **Watch out for →** "I'll just catch `Exception` here for now and tighten later." It always becomes an authorization bypass. Tighten on first write.
- **Post-mortem →** for every production incident, ask three questions: (1) which `except` clause caught the wrong thing? (2) did any privileged path fail open instead of closed? (3) did any error response leak internal state? File the answers in your personal CVE corpus.

---

**Docs →** Store this sub-file at `docs/learning/security/02c-error-handling.md`. Cross-link from `02-stage1-defensive-python.md`.

---

**Next:** [`02d-safe-deserialization.md`](./02d-safe-deserialization.md) — Safe Deserialization.
