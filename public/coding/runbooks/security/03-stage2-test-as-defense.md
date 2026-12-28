---
type: Runbook
title: "Runbook: Testing as Defensive Armor"
description: "Property-based testing (Hypothesis), mutation testing (mutmut), and fuzzing."
tags: [coding, python, testing, hypothesis, fuzzing]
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

# Stage 2 — Test as Defense

> **Time:** ~12 hours · **Prerequisites:** Stage 1 complete · **Iceberg quadrant:** AI-augmentable
> **Learning objective:** Treat tests as *proofs of negative-space behavior*. Use property-based testing, fuzzing, and mutation testing to catch the inputs you didn't think of, and turn every fixed CVE into a regression test.
> **Environment:** stdlib + `pytest`, `hypothesis`, `coverage`, `mutmut`. `atheris` for fuzzing (Linux/macOS only — no Windows wheels). Conda env at the bottom.

---

## Why this stage matters

Coverage measures *lines executed*, not *bugs prevented*. A test suite with 100% line coverage routinely ships CVE-class bugs because every assertion was about the happy path. Hypothesis is famous for finding bugs in code with 100% line coverage — its README catalogues bugs found in `mercurial`'s shelve extension, JSON encoders, and dozens of other "well-tested" libraries.

The discipline change in Stage 2:

1. **Coverage is necessary, not sufficient.** It tells you the lines ran; nothing about whether the suite *constrains* behavior.
2. **Property tests beat example tests for parsers and state machines.** You can't enumerate every input; let Hypothesis enumerate for you.
3. **Mutation testing measures the *strength* of tests.** If a mutated version of your code still passes all tests, your tests don't actually constrain behavior.
4. **Every fixed CVE deserves a regression test.** A test that would have caught the CVE on the pre-patch code, committed alongside the fix, is the single highest-leverage practice in this stage.
5. **Every endpoint deserves a negative-authz test.** "User X cannot access User Y's resource" — once per endpoint, mechanically. This eliminates BOLA structurally.

The AI-Era frame: writing example tests is increasingly AI-performable. The *judgment* of what properties to assert, what mutations to chase, and what negative cases to enumerate remains AI-resistant. Stage 2 invests in the judgment.

---

## Concept 1 — Why coverage is not enough

```python
# >>> stdlib only — a function with 100% line coverage but zero behavioral coverage
def absolute(x):
    if x < 0:
        return -x
    return x

# >>> Tests
def test_positive(): assert absolute(3) == 3
def test_negative(): assert absolute(-3) == 3

# Run: pytest --cov  ->  100% line coverage. Both branches executed.
```

Now suppose someone refactors:

```python
def absolute(x):
    return abs(x) + 0.0001     # introduced a bug
```

Both tests still pass (`absolute(3) == 3` because `3 + 0.0001 == 3.0001`, but the test is `== 3` and floating-point comparison is loose? No — `3.0001 == 3` is `False`). The example test catches this. But what about:

```python
def absolute(x):
    if x == -3: return 3       # special-case the test input
    return x                    # broken for any other negative
```

`test_positive` and `test_negative` both pass. Coverage is 100%. The bug is real.

The fix: tests that assert *properties*, not single examples.

```python
# >>> requires hypothesis
from hypothesis import given, strategies as st

@given(st.integers())
def test_absolute_is_nonnegative(x):
    assert absolute(x) >= 0

@given(st.integers())
def test_absolute_idempotent(x):
    assert absolute(absolute(x)) == absolute(x)
```

Now Hypothesis throws hundreds of integers at the function. The "special-case `-3`" bug fails immediately on `x = -4`, `x = -5`, etc. Hypothesis *shrinks* the failure to the smallest input that reproduces, so you see "fails on `x = -1`" — clear and actionable.

**Connection to Stage 1.** Type-driven design (02a) makes some bugs unrepresentable; property tests catch the bugs that remain in the *behavior* of correctly-typed inputs.

---

## Concept 2 — Hypothesis essentials

Hypothesis is a property-based testing library. Three components:

1. **Strategies** — generators for inputs. `st.integers()`, `st.text()`, `st.lists(st.integers())`, etc.
2. **Properties** — universal assertions about the function. `@given(strategy)` calls the function with many generated inputs.
3. **Shrinking** — when a failure is found, Hypothesis automatically searches for the smallest input that still fails.

### Basic strategies

```python
# >>> requires hypothesis; conda install hypothesis
from hypothesis import given, strategies as st

@given(st.integers())
def test_int_property(x: int):
    assert isinstance(x, int)

@given(st.text())
def test_str_property(s: str):
    assert s.encode("utf-8").decode("utf-8") == s          # roundtrip

@given(st.lists(st.integers(), min_size=1))
def test_list_property(xs: list[int]):
    assert max(xs) >= min(xs)

@given(st.dictionaries(st.text(min_size=1), st.integers()))
def test_dict_property(d: dict[str, int]):
    for k, v in d.items():
        assert d[k] == v
```

Run with `pytest`. Hypothesis tries 100 examples per test by default; configurable via `@settings`.

### Composing strategies

```python
# >>> Build complex strategies from primitives
from hypothesis import given, strategies as st

@st.composite
def email_address(draw):
    local = draw(st.text(alphabet="abcdefghijklmnopqrstuvwxyz0123456789", min_size=1, max_size=20))
    domain_label = draw(st.text(alphabet="abcdefghijklmnopqrstuvwxyz", min_size=1, max_size=10))
    tld = draw(st.sampled_from(["com", "org", "net", "io"]))
    return f"{local}@{domain_label}.{tld}"

@given(email_address())
def test_email_round_trip(email):
    parts = email.split("@")
    assert len(parts) == 2
    assert "." in parts[1]
```

`@st.composite` lets you draw multiple values and compose them into a single result. Use it for domain types like emails, URLs, version strings, or any structured input your code accepts.

### Pydantic models from Hypothesis

```python
# >>> requires hypothesis + pydantic
from hypothesis import given, strategies as st
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from typing import Annotated

class UserCreate(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)
    name: Annotated[str, Field(min_length=1, max_length=100)]
    age: Annotated[int, Field(ge=0, le=130)]

@given(
    name=st.text(min_size=1, max_size=100),
    age=st.integers(min_value=0, max_value=130),
)
def test_user_create_accepts_valid(name, age):
    u = UserCreate(name=name, age=age)
    assert u.name == name and u.age == age

@given(age=st.integers().filter(lambda n: n < 0 or n > 130))
def test_user_create_rejects_invalid_age(age):
    try:
        UserCreate(name="x", age=age)
    except ValidationError:
        pass
    else:
        raise AssertionError(f"unexpectedly accepted age={age}")
```

The first test asserts that *any* valid input is accepted; the second that *any* invalid age is rejected. Together they pin down the behavior of the boundary parser.

### Shrinking in action

```python
# >>> requires hypothesis
from hypothesis import given, strategies as st

def buggy_max(xs):
    if len(xs) > 5: return xs[0]      # bug: returns first, not max, for long lists
    return max(xs)

@given(st.lists(st.integers(), min_size=1))
def test_max(xs):
    assert buggy_max(xs) == max(xs)

# Run: pytest will fail on a long list. Hypothesis shrinks to:
# Falsifying example: test_max(xs=[0, 1])    ← but wait, len([0,1]) is 2, not >5
# After more shrinking: test_max(xs=[0, 0, 0, 0, 0, 1])    ← length 6, smallest case
```

Shrinking finds the smallest list of length > 5 where the first element differs from the max. The output is immediately diagnostic.

---

## Concept 3 — Stateful testing with `RuleBasedStateMachine`

Property tests for stateful systems (parsers, state machines, caches, queues, dependency resolvers) are most valuable when Hypothesis can drive a *sequence* of operations and check invariants after each.

```python
# >>> requires hypothesis
from hypothesis import strategies as st
from hypothesis.stateful import RuleBasedStateMachine, rule, invariant, precondition

class ShoppingCart:
    def __init__(self):
        self.items: dict[str, int] = {}
    def add(self, item: str, qty: int = 1):
        if qty <= 0:
            raise ValueError("qty must be positive")
        self.items[item] = self.items.get(item, 0) + qty
    def remove(self, item: str):
        self.items.pop(item, None)
    def total_count(self) -> int:
        return sum(self.items.values())

class CartMachine(RuleBasedStateMachine):
    def __init__(self):
        super().__init__()
        self.cart = ShoppingCart()
        self.expected_total = 0

    @rule(item=st.text(min_size=1, max_size=8),
          qty=st.integers(min_value=1, max_value=10))
    def add_item(self, item, qty):
        self.cart.add(item, qty)
        self.expected_total += qty

    @rule(item=st.text(min_size=1, max_size=8))
    @precondition(lambda self: bool(self.cart.items))
    def remove_item(self, item):
        if item in self.cart.items:
            qty = self.cart.items[item]
            self.cart.remove(item)
            self.expected_total -= qty

    @invariant()
    def all_quantities_positive(self):
        assert all(v > 0 for v in self.cart.items.values())

    @invariant()
    def total_matches(self):
        assert self.cart.total_count() == self.expected_total

# Hypothesis composes random sequences of add/remove and checks invariants after each step
TestCart = CartMachine.TestCase
```

Run with `pytest`; Hypothesis generates dozens of random operation sequences and verifies the invariants after each step. If the invariant fails, Hypothesis shrinks to the smallest sequence (e.g., 3 operations) that still violates it.

This is gold for: state machines, dependency resolvers, parsers with state, queue implementations, and authorization caches.

---

## Concept 4 — The CVE regression test pattern

The single most leveraged practice in this stage. For *every* CVE you fix in your own code, write a test that fails on the pre-patch code and passes on the post-patch code. Commit the test alongside the fix.

### The recipe

1. **Read the CVE description carefully.** Identify the input that triggers the bug.
2. **Write the test first**, against the unpatched code. Verify it fails.
3. **Apply the fix.** Verify the test now passes.
4. **Commit the test in the same PR as the fix**, with the CVE ID in the test docstring.
5. **Add a Hypothesis property** that generalizes the input class — so future regressions of the same shape also fail.

### Example — JWT algorithm confusion (CVE-2022-29217 family)

```python
# tests/regression/test_cve_2022_29217.py
"""Regression for CVE-2022-29217 — algorithm confusion in PyJWT.

The original bug: jwt.decode without explicit `algorithms=` would accept the
algorithm declared in the token's header. An attacker who has the public key
(often public!) of an RS256 issuer can forge an HS256 token using the public
key as the HMAC secret, and the verifier will accept it.

Pre-patch: jwt.decode(token, key) would accept any algorithm.
Post-patch: jwt.decode(token, key, algorithms=["RS256"]) is required.

This test asserts: our code passes algorithms= explicitly and rejects HS256.
"""
import jwt, pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization

def make_keys():
    priv = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    pub_pem = priv.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    priv_pem = priv.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )
    return priv_pem, pub_pem

def test_hs256_token_rejected_when_rs256_required():
    priv_pem, pub_pem = make_keys()
    # Attacker forges an HS256 token using the public key as the secret
    forged = jwt.encode({"sub": "alice"}, pub_pem, algorithm="HS256")
    # Our verifier requires RS256 — the forgery must be rejected
    with pytest.raises(jwt.InvalidAlgorithmError):
        jwt.decode(forged, pub_pem, algorithms=["RS256"])
```

The test is short, focused, and would have caught the original bug class.

### Generalize with Hypothesis

```python
# tests/regression/test_jwt_algorithms_property.py
"""Property: any token with alg outside our whitelist must be rejected."""
import jwt
from hypothesis import given, strategies as st

@given(st.sampled_from(["HS256", "HS384", "HS512", "none", "None", "NONE"]))
def test_only_rs256_accepted(alg, monkeypatch):
    # If our verifier passes algorithms=["RS256"] explicitly, no other alg verifies
    # ... (exercise via your verifier wrapper from Stage 1f)
    ...
```

The CVE corpus from Stage 9 lives here: every CVE you fix becomes a regression test plus a property generalization. This is the single highest-leverage practice in Stage 2.

---

## Concept 5 — Negative-authz tests (BOLA prevention)

OWASP API1:2023 — Broken Object Level Authorization — is the single most common API CVE. The test pattern is mechanical: every endpoint that accesses an object gets a test asserting "user X cannot access user Y's resource."

### The pattern

```python
# tests/api/test_authz.py
"""Negative-authorization tests — for every endpoint that takes an object ID.

If a developer adds a new endpoint that doesn't authorize per-object, this
suite must fail. Ideally: parameterized over a registry of (path, method) pairs
discovered from the OpenAPI spec (see Stage 4 — Schemathesis)."""
import pytest

OBJECT_ENDPOINTS = [
    ("GET", "/orders/{oid}"),
    ("GET", "/invoices/{iid}"),
    ("PATCH", "/users/{uid}"),
    ("DELETE", "/comments/{cid}"),
]

@pytest.mark.parametrize("method,path_template", OBJECT_ENDPOINTS)
def test_user_cannot_access_other_users_object(client, alice, bob, method, path_template):
    # alice creates an object owned by alice
    obj_id = create_object_for(alice, kind=path_template)
    path = path_template.replace("{oid}", str(obj_id)) \
                        .replace("{iid}", str(obj_id)) \
                        .replace("{uid}", str(alice.id)) \
                        .replace("{cid}", str(obj_id))
    # bob attempts to access
    response = client.request(method, path, headers=bob.auth_headers)
    # Must be 404 (not 403 — see Stage 1c on the existence-oracle)
    assert response.status_code == 404, f"{method} {path} returned {response.status_code}"
```

### Hypothesis the IDs

```python
# Once your fixtures are in place, Hypothesis can generate adversarial ID values
from hypothesis import given, strategies as st

@given(other_id=st.integers(min_value=1, max_value=10**9))
def test_other_user_ids_always_404(client, alice, other_id):
    response = client.get(f"/orders/{other_id}", headers=alice.auth_headers)
    # alice owns a known set of orders; any other ID must 404
    if other_id not in alice.owned_order_ids:
        assert response.status_code == 404
```

This pattern catches BOLA by *construction*: a developer who adds a new endpoint without per-object authorization causes this suite to fail loudly.

**Connection to Stage 4.** OWASP API Top 10 — every category gets a similar mechanical test pattern.

---

## Concept 6 — Atheris (coverage-guided fuzzing)

Atheris is Google's Python wrapper around libFuzzer. It runs your code with random byte strings, observes coverage, and mutates inputs to drive coverage upward — finding inputs that crash or exhibit unexpected behavior.

**Platform note.** Atheris ships wheels for Linux and macOS. **No Windows wheels** as of 2026; Windows users can run Atheris in WSL2 or Linux containers.

### Basic harness

```python
# fuzz/fuzz_parse_meta_yaml.py
"""Coverage-guided fuzzer for our YAML parser.

Run: python fuzz_parse_meta_yaml.py -atheris_runs=100000
"""
import sys
import atheris

with atheris.instrument_imports():
    from boundary.parser import parse_yaml_string  # Stage 1b artifact
    from boundary.errors import BoundaryError

def TestOneInput(data: bytes):
    try:
        s = data.decode("utf-8", errors="replace")
        parse_yaml_string(s)
    except BoundaryError:
        return    # expected — declared exception
    except UnicodeDecodeError:
        return    # also expected
    # Any other exception escaping is a bug Atheris will report

if __name__ == "__main__":
    atheris.Setup(sys.argv, TestOneInput)
    atheris.Fuzz()
```

Run for an hour or a day. Any uncaught exception is a finding — usually a bug. Atheris saves the offending input so you can reproduce.

### Targets that benefit most

- **Parsers** (CSV, JSON, YAML, TOML, INI, custom DSLs).
- **Codecs** (base64 variants, percent-encoding, custom serializers).
- **Regex evaluators** (catastrophic backtracking — Stage 1e).
- **State machines** (protocol parsers, finite automata).
- **C / Rust extensions** wrapped in Python — Atheris hooks libFuzzer for native code too.
- **Cryptographic format readers** (X.509 parsers, JWT libraries — these have a long CVE history).

### OSS-Fuzz integration

Once you have a stable harness, contribute to **OSS-Fuzz** (Google's free continuous-fuzzing infrastructure for OSS). They run your harness on dozens of hosts continuously and report findings privately.

---

## Concept 7 — Mutation testing with `mutmut`

Mutation testing measures the *strength* of a test suite by introducing small bugs (mutants) into the source and checking whether the tests catch them.

### Workflow

```bash
$ pip install mutmut
$ mutmut run --paths-to-mutate src/myapp
# >>> mutmut runs each mutation, runs the tests, records:
# >>>   killed   — test caught the mutant
# >>>   survived — test missed it (gap!)
# >>>   timeout  — mutant caused infinite loop or hang
# >>>   error    — mutant broke imports

$ mutmut results
# 23 killed, 4 survived, 1 timeout, 0 errors

$ mutmut show 5     # show the surviving mutant #5 — your test gap
```

A surviving mutant means: the line was changed in a meaningful way, all tests still passed, *therefore the suite does not constrain that line*. Either the line is dead code, or your tests don't exercise it well enough.

### What "good" looks like

- For **security-critical modules** (auth, crypto, parsing), target ≥ 80% mutation score.
- For **UI / glue code**, mutation testing is often noise — skip it.
- Mutation testing is *slow* (each mutant requires a full test run); run on changed files in CI, full sweep weekly.

### `cosmic-ray` as alternative

`cosmic-ray` is a mature alternative with a different operator set. Either works; `mutmut` is faster on small projects, `cosmic-ray` more configurable on large ones.

### Anti-pattern: chasing 100%

Some surviving mutants are equivalent (the mutation produces semantically identical code). Marking those as "skip" is fine. The goal is *not* 100%; it is the *signal* of a meaningful gap.

---

## Concept 8 — Coverage on changed lines, branch coverage on

Coverage.py is the stdlib-adjacent baseline. Configuration matters:

```toml
# pyproject.toml
[tool.coverage.run]
branch = true                       # branch coverage, not just line
source = ["src"]
omit = ["tests/*", "*/_vendored/*"]

[tool.coverage.report]
fail_under = 80                     # global floor; tighter per-file via .coveragerc
show_missing = true
exclude_lines = [
    "pragma: no cover",
    "raise NotImplementedError",
    "if TYPE_CHECKING:",
]
```

### Branch coverage

`branch = true` requires both `if`-true and `if`-false to be exercised. Without it, an `if x: log("yes")` line counts as covered when `x` is always true in tests — even though the `False` branch is never run.

### Coverage on changed lines (PR-only)

```bash
# diff-cover compares coverage.xml to the diff
$ pip install diff-cover
$ pytest --cov=src --cov-report=xml
$ diff-cover coverage.xml --compare-branch=origin/main --fail-under=95
# >>> Required 95% on changed lines; PR fails if below
```

Per-PR enforcement of 95% on *changed lines* is much stronger than a global 80%; it catches new code without paralyzing legacy code that's hard to retrofit.

### What coverage cannot do

Coverage cannot tell you whether the test *constrains* the line — only whether the line was *executed*. Pair with mutation testing for security-critical modules.

---

## Anti-pattern ↔ Safe-pattern catalog

### Pair 1 — Example tests for a parser

```python
# Noncompliant — single example
def test_parse_normal():
    assert parse("name: alice") == {"name": "alice"}
```

```python
# Compliant — property test + Hypothesis
from hypothesis import given, strategies as st

@given(st.text(max_size=10_000))
def test_parse_only_raises_known_exceptions(s):
    try: parse(s)
    except ParseError: pass
    # Any other exception = bug
```

### Pair 2 — Coverage as success metric (CWE-1059)

```python
# Noncompliant — claim "secure" because coverage = 100%
```

```python
# Compliant — coverage + mutation score + Hypothesis property tests + negative-authz tests
```

### Pair 3 — CVE fixed without regression test

```python
# Noncompliant — fix the bug; close the CVE; ship
```

```python
# Compliant
# 1. Test fails on pre-patch code (verify by checking out the parent commit)
# 2. Apply the fix; test now passes
# 3. Commit test + fix + Hypothesis generalization in same PR
```

### Pair 4 — `assert` in tests catching anything

```python
# Noncompliant
def test_endpoint():
    response = client.get("/orders/9999")
    assert response.status_code in (200, 404)   # too permissive
```

```python
# Compliant
def test_other_user_resource_returns_404():
    response = client.get("/orders/9999", headers=other_user_headers)
    assert response.status_code == 404
    assert "detail" not in response.json()      # no details that confirm existence
```

### Pair 5 — `==` for floating-point equality

```python
# Noncompliant — flaky test
@given(st.floats(allow_nan=False, allow_infinity=False))
def test_round_trip(x):
    assert deserialize(serialize(x)) == x       # FP drift!
```

```python
# Compliant
import math
@given(st.floats(allow_nan=False, allow_infinity=False, width=32))
def test_round_trip(x):
    y = deserialize(serialize(x))
    assert math.isclose(y, x, rel_tol=1e-6, abs_tol=1e-9)
```

### Pair 6 — `time.sleep` in tests

```python
# Noncompliant — flaky, slow
def test_rate_limit():
    for _ in range(10): client.get("/x")
    time.sleep(60)                              # wait for window to reset
    assert client.get("/x").status_code == 200
```

```python
# Compliant — inject a clock the test controls
def test_rate_limit(monkeypatch):
    fake_now = [0.0]
    monkeypatch.setattr(rate_limiter, "now", lambda: fake_now[0])
    for _ in range(10): client.get("/x")
    fake_now[0] += 60.0
    assert client.get("/x").status_code == 200
```

### Pair 7 — Tests in production builds

```python
# Noncompliant — tests shipped in package
$ pip install mypackage
$ python -c "from mypackage.tests import *"     # tests are importable
```

```python
# Compliant — tests excluded
[tool.setuptools.packages.find]
where = ["src"]
exclude = ["tests*"]
```

### Pair 8 — `pytest -x` masking later failures

```bash
# Noncompliant — stop at first failure
$ pytest -x
```

```bash
# Compliant — see all failures; CI gets full picture
$ pytest --tb=short
# Use -x only locally for fast iteration
```

---

## Try-it-yourself prompts

```python
# 1. Predict what Hypothesis shrinks to
from hypothesis import given, strategies as st
def buggy(xs):
    if len(xs) > 3 and xs[0] > 100:
        return xs[1]    # bug
    return max(xs) if xs else 0

@given(st.lists(st.integers(), min_size=1))
def test_buggy(xs):
    assert buggy(xs) == max(xs)

# Run pytest. What's the minimal failing input Hypothesis finds?
```

```python
# 2. Predict the property test result on round-tripping
from hypothesis import given, strategies as st
import json
@given(st.recursive(
    st.one_of(st.none(), st.booleans(), st.integers(), st.text()),
    lambda children: st.lists(children) | st.dictionaries(st.text(), children),
    max_leaves=20))
def test_json_roundtrip(value):
    assert json.loads(json.dumps(value)) == value
# Predict: pass, fail, or fail with a specific input class?
```

```python
# 3. Predict the stateful test invariant
from hypothesis.stateful import RuleBasedStateMachine, rule, invariant
from hypothesis import strategies as st

class CounterMachine(RuleBasedStateMachine):
    def __init__(self):
        super().__init__()
        self.n = 0
    @rule(d=st.integers(min_value=-5, max_value=5))
    def add(self, d):
        self.n += d
    @invariant()
    def in_range(self):
        assert -1_000_000 < self.n < 1_000_000

# Predict whether this passes or fails, and why
```

```python
# 4. Run mutmut on a tiny module, observe surviving mutants
$ cat > tiny.py <<'EOF'
def absolute(x):
    if x < 0: return -x
    return x
EOF
$ cat > test_tiny.py <<'EOF'
from tiny import absolute
def test_pos(): assert absolute(3) == 3
def test_neg(): assert absolute(-3) == 3
EOF
$ mutmut run --paths-to-mutate tiny.py
# Predict the mutation score; identify a surviving mutant.
```

(Answers: 1 → minimal failing input is `xs=[101, 0, 0, 0]` (length 4, first > 100). 2 → passes; the recursive strategy generates JSON-shaped values that round-trip. 3 → passes within the bound, but an attacker who can call `add` thousands of times trivially escapes; the invariant is loose. 4 → mutmut likely flags a surviving mutant on `< 0` being mutated to `<= 0` since `absolute(0)` is the same either way.)

---

## Hands-on lab — Hypothesis property tests for `safeconf`

**Goal.** Add a `tests/property/` suite to the `safeconf` (Stage 1b) project that:

1. Tests that `boundary.parse` on any byte string either succeeds (returns an `AppConfig`) or raises a `BoundaryError` subclass — *never* any other exception.
2. Generates valid `AppConfig` payloads via Hypothesis and verifies they round-trip through TOML, JSON, and YAML.
3. Generates *invalid* payloads (extra fields, out-of-range port, missing required fields) and verifies they raise `BoundaryValidationError`.
4. Adds a stateful test for a `ConfigCache` (loads, evicts, reloads); invariant: cache returns the most recently set value or raises `CacheMissError`.
5. Adds a CVE regression test: *if* you previously had a YAML parsing bug (any), reproduce it.

**Time:** ~90 minutes.

### Starter code

```python
# tests/property/test_safeconf_properties.py
"""Property tests for boundary parser. See Stage 2 — Test as Defense."""
from __future__ import annotations
import json, tomllib, pytest
from hypothesis import given, strategies as st, settings, HealthCheck
from boundary import parse, AppConfig
from boundary.errors import BoundaryError, BoundaryValidationError

# Strategy: only valid AppConfig payloads
valid_config = st.fixed_dictionaries({
    "host": st.text(min_size=1, max_size=253).filter(lambda s: s.strip() == s and "\x00" not in s),
    "port": st.integers(min_value=1, max_value=65535),
    "tls": st.just(False),    # avoid the multi-field invariant for now
    "log_level": st.sampled_from(["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]),
})

@given(payload=valid_config)
@settings(suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_valid_payload_round_trips_json(payload, tmp_path):
    path = tmp_path / "app.json"
    path.write_text(json.dumps(payload))
    cfg = parse(path)
    assert cfg.host == payload["host"]
    assert cfg.port == payload["port"]

@given(arbitrary_bytes=st.binary(max_size=10_000))
def test_arbitrary_bytes_only_raises_boundary_error(arbitrary_bytes, tmp_path):
    """Property: parse() raises only BoundaryError subclasses or returns AppConfig."""
    path = tmp_path / "junk.toml"
    path.write_bytes(arbitrary_bytes)
    try:
        result = parse(path)
        assert isinstance(result, AppConfig)
    except BoundaryError:
        pass    # expected
    # Any other exception escaping is a bug
```

### Add a stateful test

```python
# tests/property/test_cache_machine.py
"""Stateful test for the SignedJsonCache from Stage 1d."""
from hypothesis import strategies as st
from hypothesis.stateful import RuleBasedStateMachine, rule, invariant, precondition
import secrets, tempfile, pathlib
from memo.cache import SignedJsonCache, CacheMissError

class CacheMachine(RuleBasedStateMachine):
    def __init__(self):
        super().__init__()
        self.tmp = tempfile.mkdtemp()
        self.cache = SignedJsonCache(self.tmp, secret=secrets.token_bytes(32))
        self.shadow: dict[str, object] = {}    # what we expect to be stored

    @rule(key=st.text(min_size=1, max_size=20),
          value=st.one_of(st.text(), st.integers(), st.lists(st.integers())))
    def set_kv(self, key, value):
        self.cache.set(key, value)
        self.shadow[key] = value

    @rule(key=st.text(min_size=1, max_size=20))
    def get_kv(self, key):
        if key in self.shadow:
            assert self.cache.get(key) == self.shadow[key]
        else:
            try:
                self.cache.get(key)
                raise AssertionError("cache returned a value for unset key")
            except CacheMissError:
                pass

TestCache = CacheMachine.TestCase
```

### Verification

```bash
$ pytest tests/property/ -v
# >>> tests/property/test_safeconf_properties.py::test_valid_payload_round_trips_json PASSED
# >>> tests/property/test_safeconf_properties.py::test_arbitrary_bytes_only_raises_boundary_error PASSED
# >>> tests/property/test_cache_machine.py::TestCache::runTest PASSED

# With coverage
$ pytest --cov=boundary --cov=memo --cov-branch tests/property/
# >>> ... branch coverage report

# Run mutmut on the parser
$ mutmut run --paths-to-mutate src/boundary
$ mutmut results
# Address surviving mutants by tightening Hypothesis strategies
```

The artifacts: drop the property-tests directory into your project; add `tests/regression/` for CVE regressions when you ship them.

---

## Tools used in this stage

| Tool | Purpose | Install | Catches | Misses | Docs |
|---|---|---|---|---|---|
| `pytest` | Test runner | `conda install pytest` | nothing automatically — runs your tests | weak suites | docs.pytest.org |
| `hypothesis` | Property-based testing | `conda install hypothesis` | inputs you didn't enumerate; counterexamples | semantic correctness of properties (you write those) | hypothesis.readthedocs.io |
| `coverage` (`coverage.py`) | Line + branch coverage | `conda install coverage` | unexecuted lines/branches | strength | coverage.readthedocs.io |
| `diff-cover` | Coverage on changed lines (PR gate) | `pip install diff-cover` | new code without tests | overall | github.com/Bachmann1234/diff_cover |
| `mutmut` | Mutation testing | `pip install mutmut` | weak tests | equivalent mutants (manual filter) | mutmut.readthedocs.io |
| `cosmic-ray` | Mutation testing alternative | `pip install cosmic-ray` | as above; different operators | as above | cosmic-ray.readthedocs.io |
| `atheris` | Coverage-guided fuzzing | `pip install atheris` (Linux/macOS) | uncaught exceptions in parsers | semantic correctness | github.com/google/atheris |
| `pytest-asyncio` | Async test support | `conda install pytest-asyncio` | nothing — enables async tests | async-specific concurrency bugs | pytest-asyncio.readthedocs.io |
| `pytest-randomly` | Randomized test order | `pip install pytest-randomly` | hidden test interdependencies | semantics | github.com/pytest-dev/pytest-randomly |
| `schemathesis` | API property testing from OpenAPI | `conda install schemathesis` | API drift, contract bugs | enterprise logic | schemathesis.readthedocs.io |

---

## References

- Hypothesis documentation: `hypothesis.readthedocs.io`
- Hypothesis stateful testing: `hypothesis.readthedocs.io/en/latest/stateful.html`
- Hypothesis settings: `hypothesis.readthedocs.io/en/latest/settings.html`
- Atheris: `github.com/google/atheris`
- OSS-Fuzz: `github.com/google/oss-fuzz`
- mutmut: `mutmut.readthedocs.io`
- cosmic-ray: `cosmic-ray.readthedocs.io`
- Coverage.py: `coverage.readthedocs.io`
- diff-cover: `github.com/Bachmann1234/diff_cover`
- pytest: `docs.pytest.org`
- Schemathesis: `schemathesis.readthedocs.io`
- Talk Python To Me, *Property-based testing with Hypothesis* (David MacIver): `talkpython.fm/episodes/show/67/property-based-testing-with-hypothesis`
- David MacIver, *In praise of property-based testing*: `hillelwayne.com/post/property-based-testing/`
- Hillel Wayne, *Property-Based Testing in Python*: `hillelwayne.com/post/contract-python/`
- John Hughes, *QuickCheck: A Lightweight Tool for Random Testing of Haskell Programs* (foundational paper): `dl.acm.org/doi/10.1145/351240.351266`
- Real Python — *Hypothesis: Test-Driven Development with Python*: `realpython.com/python-hypothesis/`

---

## Connections

- **Back to Stage 1** — every Stage 1 sub-file's lab gets a property-test suite; the boundary parser, the password module, the signed cache, the safe-shell wrapper.
- **Forward to Stage 4** — Schemathesis tests OpenAPI specs with Hypothesis underneath; the negative-authz pattern goes mechanical.
- **Forward to Stage 5** — invariants from threat models become Hypothesis stateful test invariants.
- **Forward to Stage 7** — every CVE you fix gets a regression test (this stage's pattern); Stage 7 wires that into the disclosure runbook.

---

## Self-check

1. Why is 100% line coverage insufficient as a security metric?
2. What is the difference between an example test and a property test?
3. What does Hypothesis "shrinking" do?
4. Why is the CVE regression test pattern the highest-leverage practice in this stage?
5. What does mutation testing measure that coverage cannot?
6. Why is Atheris not available on Windows in 2026?
7. When would you use `RuleBasedStateMachine` over `@given`?
8. What's the difference between line coverage and branch coverage?

<details>
<summary>Answers</summary>

1. Coverage measures *line execution*, not *behavioral constraint*. A line can run during tests and still hide a bug because no assertion checks the relevant property. Mutation testing measures the constraint; property testing increases the constraint.
2. An example test asserts the function's behavior on a specific input. A property test asserts a universal property (e.g., "for any list, sorted(sorted(xs)) == sorted(xs)") and lets Hypothesis generate inputs.
3. When a property fails on a generated input, Hypothesis searches for the *smallest* (in a strategy-defined sense) input that still causes the failure. The result is a minimal, diagnostic counterexample.
4. Every CVE represents a class of bug; the regression test is concrete (catches the exact bug) and the Hypothesis generalization is broad (catches the class). The pair prevents recurrence and adjacent regressions for negligible cost.
5. The *strength* of tests: whether the suite actually constrains behavior, by introducing controlled mutations and observing whether tests catch them. Surviving mutants are gaps.
6. Atheris ships pre-built wheels for Linux and macOS only because libFuzzer integration with CPython on Windows requires platform-specific build infrastructure that the maintainers have not invested in. WSL2 or Linux containers are the workaround.
7. When the system has *state* and operations interact: parsers, caches, queues, finite state machines, dependency resolvers. `@given` tests one call in isolation; `RuleBasedStateMachine` tests sequences and invariants between calls.
8. Line coverage: each line was executed at least once. Branch coverage: each branch (if-true and if-false) was executed at least once. Branch coverage is strictly stronger and required for meaningful security claims.

</details>

---

## Lesson → / For future → / Automate it → / Watch out for → / Post-mortem →

- **Lesson →** every parser, state machine, codec, and security-critical module deserves a property test and a mutation-test sweep. Coverage is a starting line, not a finish line.
- **For future →** every CVE you ship in your projects ends with a regression test in `tests/regression/test_cve_<id>.py` and a Hypothesis property generalization in `tests/property/`. The regression tests accumulate into your personal CVE corpus (Stage 9).
- **Automate it →** `pytest --cov --cov-branch --cov-fail-under=80` in CI; `diff-cover --fail-under=95` on PRs; `mutmut run` weekly via cron with results posted to a dashboard; Atheris harnesses for every parser submitted to OSS-Fuzz.
- **Utility improvement →** `conda-helpers/security/test_helpers.py` — a small library exporting common Hypothesis strategies (`safe_text()`, `safe_email()`, `port_number()`, `valid_user_payload()`) that match the `safe_types.py` constraints from Stage 1a. Reused across every project's property tests.
- **Watch out for →** flaky property tests due to nondeterminism — pin `@settings(deadline=None, derandomize=True)` only when justified, and document the reason in a comment. Slow Hypothesis runs are usually a strategy bug (over-broad alphabet, unbounded sizes), not a property bug.
- **Post-mortem →** for every production incident, ask three questions: (a) which property would have caught this? (b) which mutant would have demonstrated the gap? (c) which negative-authz test would have failed? File the answers in your CVE corpus.

---

**Docs →** Store this stage at `docs/learning/security/03-stage2-test-as-defense.md`. Cross-link from `00-master-index.md`.

---

**Next:** [`04-stage3-runtime-security.md`](./04-stage3-runtime-security.md) — Runtime Security.
