---
type: Reference
id: input-validation
title: "Input validation and allow-lists"
domain: "Security Engineering"
subdomain: "validation"
tags: [input-validation, allow-list, canonicalization, owasp, cwe-20, defense-in-depth]
aliases: ["whitelist", "allowlist validation"]
difficulty: "intermediate"
bloom_levels: [apply, analyze, evaluate]
status: stable
last_reviewed: "2026-04-25"
related:
  - sql-injection
  - insecure-deserialization-pickle
  - dataclasses-vs-pydantic
  - secrets-management
standards_refs:
  owasp: ["A03:2021 Injection", "A04:2021 Insecure Design"]
  cwe: ["CWE-20", "CWE-179", "CWE-1287"]
  nist_ssdf: ["PW.5", "PW.7"]
  other: ["OWASP Input Validation Cheat Sheet", "ASVS v5 V5"]
generated: { by: "process:tqr-consolidation", at: "2026-09-06T08:48:00Z" }
---

# Input validation and allow-lists

> [!NOTE]
> **TL;DR:** Validate everything that crosses a trust boundary against an **allow-list** of known-good shapes; reject everything else. Reach for it at every edge — HTTP, files, queues, CLI, env vars. The biggest trap is deny-listing ("strip these characters") — attackers find the cases you didn't think of; allow-lists fail closed.

## Problem / Symptom / Diagnosis
A function trusts its inputs. A username field accepts 10 KB of XML, a "country code" accepts `../../etc/passwd`, an integer field accepts `"1; DROP TABLE"`. Errors surface deep inside the call stack as `TypeError`, `KeyError`, or — worse — silently corrupted state. **CWE-20** (Improper Input Validation) is consistently in CWE Top 25; **OWASP A03** (Injection) and **A04** (Insecure Design) both rest on it.

## ELI10 — Plain-language explanation
A nightclub bouncer with a guest list works better than one trying to remember every banned face. Allow-listing is checking the guest list — only listed names enter, everyone else turns around. Deny-listing is the bouncer trying to recognize troublemakers; the smart troublemakers wear new disguises. The list is shorter and more reliable.

## Metaphor / Analogy
Allow-list = airport whitelisted countries for visa-free entry; everything else needs a visa. Deny-list = "we don't allow these specific weapons"; people invent new weapons faster than the list updates.

## Why / When / How — the reference triad
**Why it exists:** programs trust their inputs by default. Bugs and exploits both arise where untrusted data meets trusting code. Validation at the edge stops both at once.

**When to apply:**
- Every HTTP body, query string, header, cookie
- File uploads — content type, size, extension *and* magic bytes
- Queue/event messages from any other service (services aren't friends)
- Env vars and CLI args (a misconfigured K8s manifest is hostile input)
- Anything coming back from a third-party API

**When NOT to apply:**
- Already-validated values *re-used inside the same trust boundary* (don't re-validate forever)
- Pure internal computations on validated domain types
- Performance-critical loops where the value's been validated upstream and a type system enforces it

**How it works (mechanics):**
1. **Canonicalize** first — Unicode NFC, lowercase, decode percent-encoding, resolve relative paths. Validate the canonical form, not the input.
2. **Allow-list** the shape: types, length bounds, regex of permitted characters, set of permitted values.
3. **Reject** on first violation; never "fix" or "sanitize" silently.
4. **Re-encode** for the destination context (HTML, SQL, shell, JSON).
5. **Defense in depth** — validate at the edge *and* parameterize at the destination.

## Anti-pattern vs. Pattern

### ❌ Anti-pattern
```python
# filename: antipattern.py
import os
from flask import request

DENY = {"<", ">", "..", ";"}                    # deny-list — incomplete by design

def serve_avatar():
    name = request.args.get("name", "")
    for bad in DENY:
        name = name.replace(bad, "")             # silent "sanitization"
    path = os.path.join("/var/avatars", name)    # path traversal still trivial
    return open(path, "rb").read()
```
**Why this is bad:**
- Deny-list misses encoded variants (`%2e%2e%2f`), Unicode look-alikes, NUL bytes
- Silent stripping hides attacker probes from logs
- `os.path.join` doesn't sandbox; absolute paths win

### ✅ Pattern
```python
# filename: pattern.py
import re
from pathlib import Path
from pydantic import BaseModel, Field

AVATAR_DIR = Path("/var/avatars").resolve()
SAFE_NAME = re.compile(r"^[a-z0-9_-]{1,32}$")    # allow-list

class AvatarRequest(BaseModel):
    name: str = Field(min_length=1, max_length=32, pattern=r"^[a-z0-9_-]+$")

def serve_avatar(name: str) -> bytes:
    req = AvatarRequest(name=name)               # raises ValidationError on bad input
    candidate = (AVATAR_DIR / req.name).resolve()
    # second guard: ensure resolved path stays inside the directory
    if AVATAR_DIR not in candidate.parents:
        raise PermissionError("path traversal detected")
    return candidate.read_bytes()
```
**Why this is better:**
- Pydantic enforces type, length, and pattern at the edge
- Allow-list of characters; nothing else even compiles
- Defense-in-depth path check covers symlink/canonicalization edge cases

## Trade-offs & Alternatives

| Approach | Pros | Cons | Use when |
|---|---|---|---|
| Allow-list (regex / set / Pydantic schema) | Fail-closed, auditable | Must enumerate valid forms | Always, by default |
| Type narrowing + bounds | Composes with Python typing | Doesn't catch semantic errors | Internal narrowing |
| Schema validators (Pydantic, marshmallow, jsonschema) | Declarative, reusable | Library overhead | API edges |
| Deny-list / sanitizer | Easy to write | Trivially bypassable | Legacy fallback only |
| `eval` / `ast.literal_eval` on input | — | `eval` is catastrophic; `literal_eval` is OK for literals only | Never use `eval` |

Default: Pydantic at every external boundary; explicit allow-lists for identifiers, paths, and shell args.

## Common Pitfalls
- **Validating after use** — checking the path *after* opening it is too late.
- **Skipping canonicalization** — `..` survives URL-encoding, percent-encoding, double-encoding.
- **Trusting `Content-Type`** — clients lie; check magic bytes for binary uploads.
- **Length checks in characters not bytes** — UTF-8 multibyte chars blow size limits.
- **Trusting a regex without anchors** — `re.match("[a-z]+")` accepts `"abc&lt;script>"`.
- **Re-validating downstream after silent sanitization** — masks the real input.
- **Different validation per route** — inconsistency *is* the bug; centralize schemas.

## Verification / Testing

```python
# filename: test_validation.py
import pytest
from pydantic import ValidationError
from pattern import AvatarRequest, serve_avatar

@pytest.mark.parametrize("bad", [
    "../../etc/passwd",
    "name; DROP TABLE",
    "%2e%2e/secret",
    "\x00null",
    "A" * 33,
    "Name With Spaces",
])
def test_rejects_invalid_names(bad: str) -> None:
    with pytest.raises(ValidationError):
        AvatarRequest(name=bad)

def test_accepts_valid_name() -> None:
    assert AvatarRequest(name="alice_01").name == "alice_01"
```

## Prevention / Mitigation / Remediation
1. List every external input source (controllers, queue handlers, file readers, env loaders).
2. Define a Pydantic model — or equivalent schema — per source. No bare `dict` past the boundary.
3. Constrain types: `PositiveInt`, `EmailStr`, `Field(pattern=..., max_length=...)`.
4. Canonicalize before validating (NFC for text, `Path.resolve()` for paths, `urllib.parse` for URLs).
5. Centralize validators for shared shapes (one `Username`, one `Slug`, one `Currency` model).
6. Log rejections at INFO with a correlation ID; alert on rejection-rate spikes (probing).
7. Defense in depth — even with edge validation, parameterize SQL, encode HTML, allow-list shell args.

## Tools & Automation

| Tool | Purpose | Example invocation |
|---|---|---|
| `pydantic` / `marshmallow` | Declarative edge validation | `BaseModel` subclasses |
| `jsonschema` | Schema-first APIs | `validate(instance, schema)` |
| `bandit` | `B102` `exec`, `B307` `eval` | `bandit -r src/ -ll` |
| `semgrep` | Path-traversal & SSRF rules | `semgrep --config p/python src/` |
| `ruff` | `S102/S307` eval/exec; `S108` insecure-temp-file | `ruff check --select S src/` |
| `hypothesis` | Property-based fuzzing of validators | `pytest --hypothesis-show-statistics` |

## Standards & References
- **OWASP:** [Input Validation Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html); [A03:2021](https://owasp.org/Top10/2021/A03_2021-Injection/); [A04:2021](https://owasp.org/Top10/2021/A04_2021-Insecure_Design/)
- **CWE:** [CWE-20](https://cwe.mitre.org/data/definitions/20.html), [CWE-179](https://cwe.mitre.org/data/definitions/179.html) (incorrect canonicalization), [CWE-1287](https://cwe.mitre.org/data/definitions/1287.html)
- **ASVS v5:** Chapter V5 — Validation, Sanitization and Encoding
- **NIST SSDF:** PW.5 (well-secured software), PW.7 (review and test)

## Related Concepts
- [[sql-injection]] — input validation is the upstream defense
- [[insecure-deserialization-pickle]] — validation can't help once you `pickle.loads`
- [[dataclasses-vs-pydantic]] — Pydantic is the canonical edge tool
- [[secrets-management]] — env vars are *also* untrusted input

## Checklist (copy into PR reviews)
- [ ] Every external input has a Pydantic / jsonschema / marshmallow model
- [ ] Validation is allow-list (pattern / enum / bounds), not deny-list
- [ ] Canonicalization runs before validation
- [ ] Length limits are in bytes for binary, characters for text — chosen deliberately
- [ ] Path inputs resolved and confined to a base directory
- [ ] No silent sanitization — invalid input raises and is logged
- [ ] Edge validation is paired with destination encoding/parameterization

> [!TIP]
> **Senior move:** centralize the value objects. One `Username`, one `Email`, one `OrderId` Pydantic model used everywhere. When a new attack class lands (Unicode normalization, IDN homograph, line-terminator injection), you patch one file and every input boundary improves at once.
