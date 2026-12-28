---
type: Runbook
title: "Runbook: Boundary Parsing & Untrusted Inputs"
description: "Trust boundaries, safe path resolution, tomllib, and zip bomb mitigation."
tags: [coding, python, input-validation, boundaries]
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

# Stage 1b — Boundary Parsing

> **Time:** ~4 hours · **Prerequisites:** Stage 0 + Stage 1 parent + 02a · **Iceberg quadrant:** AI-augmentable
> **Learning objective:** Define your *trust boundaries* explicitly, parse external input into typed values *at* those boundaries, and structure code so internals trust the type.
> **Environment:** stdlib + `pydantic`. PyYAML only if you handle YAML. `jsonschema` when Pydantic doesn't fit.

---

## Why this sub-file matters

A trust boundary is the line between code you wrote (trusted) and bytes that arrived from somewhere else (untrusted). HTTP requests, environment variables, config files, command-line arguments, database rows from a different tenant, files from disk, pipes from subprocesses, messages from a queue — all are external. Every one of these crossing points is a place to **parse, not validate**.

The single largest category of Python security bugs is *trust-boundary blur* — code that "kind of" trusts the input, validates "most" of it, and lets the rest leak through. A clean boundary discipline eliminates the entire category. Think of it the way you think of `unsafe` blocks in Rust: the unsafe is allowed, but it must be *named*, *minimal*, and *audited*.

**Concrete motivation.** OWASP API3:2023 — Broken Object Property Level Authorization (BOPLA) — is the modern name for the Mass Assignment family. Attackers POST `{"name": "alice", "is_admin": true}` to your `PATCH /users/me` endpoint. If you accept the dict directly into a model that has an `is_admin` field, you just granted admin. The fix is one line of Pydantic config (`extra="forbid"`) plus a separate input model that doesn't even *have* an `is_admin` field. That's what this sub-file teaches.

---

## Concept 1 — What is a trust boundary?

A trust boundary is any place where data from one *trust domain* enters another. The threat model is: the source might be lying, broken, hostile, or simply different in version.

**External-to-internal boundaries** (the dangerous direction — input):
- HTTP request body / query string / headers / cookies
- Environment variables and command-line arguments
- Config files on disk (`.toml`, `.yaml`, `.json`, `.ini`)
- Files uploaded by users
- Database rows owned by *other* tenants
- Messages from queues (Kafka, RabbitMQ, SQS)
- Output of subprocesses (`subprocess.run(...).stdout`)
- API responses from third-party services
- Webhooks from third-party services
- ML model files (Stage 1d covers this)

**Internal-to-external boundaries** (the other dangerous direction — output):
- HTTP response body
- Logs (especially structured logs that flow to SIEM)
- Audit trails written to disk
- Outbound API calls
- Templates rendered to HTML/Markdown
- SQL queries built from parameters

**The discipline.** At the *external-to-internal* boundary, **parse**: turn `bytes` or `dict[str, Any]` into a typed value, validate every constraint, and never let the raw form propagate inward. At the *internal-to-external* boundary, **encode**: pick the format-appropriate escape (HTML escape, parameterized SQL, JSON serialization), and never let an internal value reach the outside without it.

```
   External world                              Your code
─────────────────────                       ─────────────────
  bytes / dict       ──parse──▶  TypedModel ──enterprise logic──▶  TypedModel ──encode──▶  bytes / response
                       ▲                                                                ▲
                       │                                                                │
                  Stage 1b                                                         Stage 1e
                  (this file)                                                  (Injection Prevention)
```

The function that parses is the **boundary parser**. Everything inside is internal code that may safely assume well-formed data. This is the structural reason `extra="forbid"` and `frozen=True` matter so much — they make the boundary parser's output a *trustworthy type*.

**Connection to Stage 0.** This is *complete mediation* (Saltzer 3) implemented in code: every external input is mediated *exactly once* — at the boundary — and never re-checked or re-trusted afterwards. The type is the proof.

---

## Concept 2 — Parsing config files (stdlib first)

Before any web framework or queue library, your code reads a config file. This is a trust boundary even when you wrote the file yourself — version drift, partial edits, and accidental misconfiguration all play attacker.

### TOML — `tomllib` (stdlib, Python 3.11+)

`tomllib` is the modern stdlib choice. It is read-only by construction, with no executable surface.

```python
# >>> stdlib only
import tomllib

with open("pyproject.toml", "rb") as f:    # binary mode, per the docs
    cfg = tomllib.load(f)

print(type(cfg).__name__, list(cfg)[:3])
# >>> dict ['build-system', 'project', 'tool']
```

Note `"rb"` — `tomllib` requires bytes input, eliminating the encoding-confusion attack class.

`tomllib.loads(s: str)` accepts strings; use it when you already have decoded text.

### JSON — `json` (stdlib)

```python
# >>> stdlib only
import json

cfg = json.loads('{"host": "localhost", "port": 8443}')
print(cfg)
# >>> {'host': 'localhost', 'port': 8443}
```

`json` is safe by construction — it parses to Python primitives only, no callable execution. The only danger zone in `json` is `json.loads` with `object_hook` or `cls` arguments calling user-supplied code; don't do that on untrusted input.

### YAML — `yaml.safe_load` only

PyYAML's `yaml.load(stream)` (no Loader specified) was the canonical Python footgun for years. It deserializes arbitrary Python objects, including classes that execute code on construction. This is **CWE-502** — Deserialization of Untrusted Data.

```python
# Noncompliant — yaml.load is RCE-class
import yaml
yaml.load(some_bytes)               # DEPRECATED behavior; might run !!python/object payloads
```

```python
# Compliant — yaml.safe_load only
import yaml
cfg = yaml.safe_load(b"host: localhost\nport: 8443\n")
print(cfg)
# >>> {'host': 'localhost', 'port': 8443}
```

`safe_load` parses only YAML's safe subset (scalars, sequences, mappings) and ignores `!!python/object` tags. Modern PyYAML (≥5.1) emits a warning for `yaml.load()` without `Loader=`; treat that warning as a build-breaking error in CI.

**Stronger rule:** use TOML or JSON when you control the format; reach for YAML only when you must interoperate with a YAML-only ecosystem (Kubernetes manifests, GitHub Actions workflows, conda-forge recipes).

### INI — `configparser` (stdlib)

`configparser` is safe; just be aware that it returns strings only — coerce explicitly.

```python
# >>> stdlib only
import configparser
cp = configparser.ConfigParser()
cp.read_string("[server]\nport = 8443\ntls = true\n")
port = int(cp["server"]["port"])             # explicit int
tls = cp["server"].getboolean("tls")         # explicit bool — accepts true/yes/1/on
print(port, tls)
# >>> 8443 True
```

---

## Concept 3 — Pydantic at the boundary

After the format-specific parser turns bytes into a `dict`, the second step is *typing* the dict. This is where Pydantic earns its name.

### The five-line model from 02a, applied here

```python
# >>> requires pydantic
from pathlib import Path
from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

class AppConfig(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)
    host: Annotated[str, Field(min_length=1, max_length=253)]
    port: Annotated[int, Field(ge=1, le=65535)]
    tls: bool = False
    cert_path: Path | None = None
    key_path: Path | None = None
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"

    @model_validator(mode="after")
    def _tls_invariant(self):
        if self.tls and (self.cert_path is None or self.key_path is None):
            raise ValueError("tls=true requires cert_path and key_path")
        return self
```

### `model_validate` vs `model_validate_json` vs constructor

Three entry points, three trust models:

```python
# 1. Constructor — for code-internal construction; raw kwargs
cfg = AppConfig(host="localhost", port=8443)

# 2. model_validate(d) — for already-parsed dict (e.g., output of tomllib)
import tomllib
with open("app.toml", "rb") as f:
    raw = tomllib.load(f)
cfg = AppConfig.model_validate(raw)

# 3. model_validate_json(s) — for raw JSON bytes; Pydantic parses + validates in one step
cfg = AppConfig.model_validate_json(b'{"host": "localhost", "port": 8443}')
```

`model_validate_json` is faster (one Rust pass) and slightly safer (no intermediate Python dict to mishandle). Use it whenever you have JSON bytes.

### The `@model_validator(mode="after")` pattern for invariants

Constraints that span multiple fields go in `model_validator(mode="after")`. The validator runs after individual field validation, so you can rely on every field being typed correctly.

```python
# >>> requires pydantic
from pydantic import BaseModel, ConfigDict, ValidationError, model_validator

class TimeRange(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)
    start: int
    end: int

    @model_validator(mode="after")
    def _ordered(self):
        if self.end <= self.start:
            raise ValueError(f"end ({self.end}) must exceed start ({self.start})")
        return self

print(TimeRange(start=0, end=100))
# >>> start=0 end=100

try:
    TimeRange(start=100, end=0)
except ValidationError as e:
    print(e.errors()[0]["msg"])
# >>> Value error, end (0) must exceed start (100)
```

Once constructed, the invariant `end > start` holds for the lifetime of the object — `frozen=True` prevents anyone from breaking it. This is the building block for capability-based design in Stage 5.

---

## Concept 4 — Input models vs output models (BOPLA prevention)

The single most leveraged Pydantic pattern in API security: **never use the same model for input and output**.

### The bug

```python
# Noncompliant — one User model used for both create and respond
class User(BaseModel):
    id: int
    name: str
    email: str
    role: str
    password_hash: str

# Endpoint creates from request body, returns the same model
@app.post("/users")
def create(payload: User) -> User:
    return db.insert(payload)
```

Two failures here:
1. **Input** — attacker sets `role="admin"` (Mass Assignment, CWE-915, OWASP API3:2023).
2. **Output** — every response includes `password_hash` (Excessive Data Exposure, OWASP API3:2023's other half).

### The fix — separate input, output, and storage models

```python
# >>> requires pydantic
from pydantic import BaseModel, ConfigDict, EmailStr
from typing import Annotated, Literal
from pydantic import Field

class UserIn(BaseModel):                         # what the user may submit
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)
    name: Annotated[str, Field(min_length=1, max_length=100)]
    email: EmailStr
    password: Annotated[str, Field(min_length=12, max_length=200)]
    # NOTE: no `role`, no `id`, no `is_admin`

class UserOut(BaseModel):                        # what the server may return
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)
    id: int
    name: str
    email: EmailStr
    role: Literal["admin", "member", "guest"]
    # NOTE: no `password_hash`, no `password`, no internal fields

class UserStored(BaseModel):                     # what lives in the DB; never crosses the wire
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)
    id: int
    name: str
    email: EmailStr
    role: Literal["admin", "member", "guest"]
    password_hash: str
```

Three models, three trust contexts. The compiler (and Pydantic) refuse to confuse them.

```python
# Now the endpoint cannot leak password_hash and cannot accept role
def create(payload: UserIn) -> UserOut:
    stored = UserStored(
        id=next_id(),
        name=payload.name,
        email=payload.email,
        role="member",                           # role is set server-side
        password_hash=hash_password(payload.password),
    )
    db.insert(stored)
    return UserOut(id=stored.id, name=stored.name, email=stored.email, role=stored.role)
```

This pattern eliminates BOPLA *structurally*. There is no `is_admin` field on `UserIn` for the attacker to populate.

**Connection to Stage 4.** OWASP API3:2023 lives here. We'll see this pattern again in the FastAPI chapter; it's the same code.

---

## Concept 5 — `jsonschema` for non-Pydantic boundaries

When you can't use Pydantic — wire format compatibility, schema-as-data requirement, public-facing schema (e.g., OpenAPI) — the canonical alternative is `jsonschema` (the Python library implementing JSON Schema, the spec).

```python
# >>> requires jsonschema; conda install jsonschema
import jsonschema

schema = {
    "type": "object",
    "additionalProperties": False,                 # the JSON Schema equivalent of extra="forbid"
    "required": ["host", "port"],
    "properties": {
        "host": {"type": "string", "minLength": 1, "maxLength": 253},
        "port": {"type": "integer", "minimum": 1, "maximum": 65535},
        "tls":  {"type": "boolean"},
    },
}

valid = {"host": "localhost", "port": 8443, "tls": True}
jsonschema.validate(valid, schema)               # raises ValidationError on bad input

invalid = {"host": "localhost", "port": 8443, "is_admin": True}
try:
    jsonschema.validate(invalid, schema)
except jsonschema.ValidationError as e:
    print(e.message)
# >>> Additional properties are not allowed ('is_admin' was unexpected)
```

Use `additionalProperties: false` everywhere — it is the JSON Schema spelling of `extra="forbid"`.

### When to choose Pydantic vs jsonschema

| Need | Pydantic | jsonschema |
|---|---|---|
| Static type checking via mypy | yes | no |
| Best ergonomics inside Python code | yes | no |
| Schema as a portable artifact (other languages) | export via `model_json_schema()` | native |
| FastAPI / Litestar integration | native | adapter required |
| Streaming validation (multi-MB documents) | partial | better with `format_checker` |
| Custom validators in code | very ergonomic | possible but verbose |

Default: Pydantic for code-internal boundaries; export the JSON Schema (via `Model.model_json_schema()`) when you need to publish a portable schema.

---

## Concept 6 — Environment variables and CLI args

Environment variables are external input. They cross a trust boundary on every process start.

### `pydantic-settings` — typed env loading

```python
# >>> requires pydantic-settings; conda install pydantic-settings
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Annotated

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="MYAPP_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="forbid",        # unknown MYAPP_* env vars raise
        frozen=True,
    )
    host: Annotated[str, Field(min_length=1, max_length=253)]
    port: Annotated[int, Field(ge=1, le=65535)]
    debug: bool = False

# At import time, Settings() loads MYAPP_HOST, MYAPP_PORT, MYAPP_DEBUG from env or .env
settings = Settings()
```

Three security wins:
1. The boundary is **named** — every external env var has a typed home.
2. `extra="forbid"` rejects unknown `MYAPP_*` env vars — typo-killing and supply-chain-safe (a malicious wrapper can't smuggle `MYAPP_BACKDOOR` past you).
3. `.env` is gitignored; the discipline is enforced by the loader.

### CLI args — `argparse` (stdlib) + manual conversion to Pydantic

```python
# >>> stdlib only
import argparse
from pydantic import BaseModel, ConfigDict, ValidationError
from typing import Annotated
from pydantic import Field

class CliConfig(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)
    workers: Annotated[int, Field(ge=1, le=64)]
    output: str

p = argparse.ArgumentParser()
p.add_argument("--workers", type=int, required=True)
p.add_argument("--output", type=str, required=True)
ns = p.parse_args(["--workers", "4", "--output", "report.json"])

cfg = CliConfig.model_validate(vars(ns))         # vars(ns) → dict; Pydantic validates
print(cfg)
# >>> workers=4 output='report.json'
```

Why two-step: `argparse` understands the *grammar* of CLI args (flags, optional, required), Pydantic understands the *types*. Compose, don't conflate.

---

## Anti-pattern ↔ Safe-pattern catalog

### Pair 1 — `yaml.load` (CWE-502)

```python
# Noncompliant
import yaml
cfg = yaml.load(open("config.yaml"))            # may execute Python objects from YAML
```

```python
# Compliant
import yaml
cfg = yaml.safe_load(open("config.yaml", "rb"))
```

### Pair 2 — Implicit dict propagation (CWE-915)

```python
# Noncompliant — raw dict travels into enterprise logic
def update_user(payload: dict):
    db.users.update(**payload)      # whatever is in payload reaches the DB
```

```python
# Compliant — boundary parses; internals see typed model
def update_user(payload: UserIn):
    db.users.update(name=payload.name, email=payload.email)
```

### Pair 3 — Same model for input and output (CWE-213, CWE-915)

```python
# Noncompliant
@app.get("/users/{uid}")
def get(uid: int) -> User:
    return db.users.get(uid)         # leaks password_hash, role, internal fields
```

```python
# Compliant
@app.get("/users/{uid}")
def get(uid: int) -> UserOut:
    s = db.users.get(uid)
    return UserOut(id=s.id, name=s.name, email=s.email, role=s.role)
```

### Pair 4 — Open env loading (CWE-15)

```python
# Noncompliant — any env var matters; typos silent
import os
host = os.environ["HOST"]                    # what if HOST is unset?
port = int(os.environ.get("PORT", "8080"))   # what if PORT is "🦀"?
```

```python
# Compliant — typed Settings model
settings = Settings()                        # typed, validated, prefixed
```

### Pair 5 — `additionalProperties` defaulted (CWE-915)

```python
# Noncompliant — JSON Schema with no additionalProperties allows anything
schema = {"type": "object", "properties": {"name": {"type": "string"}}}
```

```python
# Compliant
schema = {
    "type": "object",
    "additionalProperties": False,
    "properties": {"name": {"type": "string"}},
    "required": ["name"],
}
```

### Pair 6 — Re-validating internally (CWE-20, redundant; usually a smell)

```python
# Noncompliant — defensive re-checks scattered everywhere
def send_email(to: str):
    if "@" not in to: raise ValueError       # re-validating "just in case"
    ...
```

```python
# Compliant — internals trust the type
def send_email(to: EmailAddress):            # already parsed at the boundary
    ...
```

---

## Try-it-yourself prompts

```python
# 1. tomllib refuses text mode
import tomllib
try:
    with open("pyproject.toml", "r") as f:
        tomllib.load(f)
except TypeError as e:
    print("blocked:", str(e)[:50])
# Predict the message; then run.
```

```python
# 2. Pydantic's frozen model can still be re-validated to produce a new copy
from pydantic import BaseModel, ConfigDict
class M(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)
    x: int

m = M(x=1)
m2 = m.model_copy(update={"x": 2})
print(m, m2, m is m2)
# Predict the booleans.
```

```python
# 3. JSON parses but the boundary model rejects
import json
from pydantic import BaseModel, ConfigDict, ValidationError
raw = json.loads(b'{"name": "alice", "is_admin": true}')
class UserIn(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)
    name: str
try:
    UserIn.model_validate(raw)
except ValidationError as e:
    print(e.errors()[0]["type"])
# Predict the type code; then run.
```

(Answers: 1 → "File must be opened in binary mode" (paraphrased). 2 → both prints are different `M` instances; `m is m2` → False. 3 → `extra_forbidden`.)

---

## Hands-on lab — multi-format boundary parser

**Goal.** A `boundary.parse(path)` function that:
1. Reads any of `.toml` / `.json` / `.yaml` / `.yml`.
2. Returns a typed `AppConfig` Pydantic model.
3. Rejects unknown top-level keys (Mass Assignment defense).
4. Enforces a multi-field invariant: if `tls=true`, both `cert_path` and `key_path` must be set and absolute.
5. Exports the JSON Schema for portable consumers.

**Time:** ~45 minutes.

### Starter code

```python
# boundary/__init__.py
from .errors import BoundaryError, BoundaryParseError, BoundaryValidationError
from .parser import parse, AppConfig

__all__ = ["parse", "AppConfig",
           "BoundaryError", "BoundaryParseError", "BoundaryValidationError"]
```

```python
# boundary/errors.py — minimal hierarchy (Stage 1c will deepen this)
class BoundaryError(Exception): ...
class BoundaryParseError(BoundaryError): ...
class BoundaryValidationError(BoundaryError): ...
```

```python
# boundary/parser.py
from __future__ import annotations
import json, tomllib
from pathlib import Path
from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator
from .errors import BoundaryParseError, BoundaryValidationError

class AppConfig(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)
    host: Annotated[str, Field(min_length=1, max_length=253)]
    port: Annotated[int, Field(ge=1, le=65535)]
    tls: bool = False
    cert_path: Path | None = None
    key_path: Path | None = None
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"

    @model_validator(mode="after")
    def _tls_invariant(self):
        if self.tls and (self.cert_path is None or self.key_path is None):
            raise ValueError("tls=true requires cert_path and key_path")
        if self.tls:
            for p in (self.cert_path, self.key_path):
                if not p.is_absolute():
                    raise ValueError(f"{p} must be absolute under tls=true")
        return self

def _read(path: Path) -> dict:
    suffix = path.suffix.lower()
    try:
        if suffix == ".toml":
            with path.open("rb") as f:
                return tomllib.load(f)
        if suffix == ".json":
            with path.open("rb") as f:
                return json.load(f)
        if suffix in (".yaml", ".yml"):
            try:
                import yaml
            except ImportError as e:
                raise BoundaryParseError("PyYAML required for .yaml/.yml") from e
            with path.open("rb") as f:
                return yaml.safe_load(f) or {}
        raise BoundaryParseError(f"unsupported extension: {suffix}")
    except (OSError, ValueError) as e:
        raise BoundaryParseError(str(e)) from e

def parse(path: str | Path) -> AppConfig:
    p = Path(path)
    raw = _read(p)
    try:
        return AppConfig.model_validate(raw)
    except ValidationError as e:
        raise BoundaryValidationError(str(e)) from e
```

### Verification

Make six fixtures: a valid TOML, a valid JSON, a valid YAML, an invalid TOML (extra field `is_admin`), an invalid JSON (port out of range), an invalid YAML (`tls: true` without certs). Verify:

```bash
$ python -c "from boundary import parse; print(parse('valid.toml'))"
# >>> host='localhost' port=8443 tls=False ...

$ python -c "from boundary import parse; print(parse('mass_assignment.toml'))"
# >>> Traceback... BoundaryValidationError: ... extra_forbidden ...

$ python -c "from boundary.parser import AppConfig; import json; print(json.dumps(AppConfig.model_json_schema(), indent=2)[:200])"
# >>> {... "additionalProperties": false, ...}
```

### Reference solution

Save the package to `conda-helpers/security/boundary/`. This is the artifact you reuse in `safeconf` (Stage 1 parent lab) and beyond.

---

## Tools used in this sub-file

| Tool | Purpose | Install | Catches | Misses | Docs |
|---|---|---|---|---|---|
| `tomllib` | TOML parsing (stdlib, 3.11+) | included | malformed TOML | dict-level constraints (use Pydantic after) | docs.python.org/3/library/tomllib.html |
| `json` | JSON parsing (stdlib) | included | malformed JSON | dict-level constraints | docs.python.org/3/library/json.html |
| `yaml.safe_load` (PyYAML) | YAML parsing without code execution | `conda install pyyaml` | malformed YAML | non-safe tags (silently dropped — that's the point) | pyyaml.org |
| Pydantic v2 | Boundary type validation | `conda install pydantic` | type, range, pattern, extra fields, invariants | semantics after parse | docs.pydantic.dev |
| `pydantic-settings` | Typed env-var loading | `conda install pydantic-settings` | typos, missing required, extra prefixed env vars | runtime env changes mid-process | docs.pydantic.dev |
| `jsonschema` | JSON Schema validation (when Pydantic isn't appropriate) | `conda install jsonschema` | `additionalProperties` violations, format errors | mypy-time checks | python-jsonschema.readthedocs.io |

---

## References

- PEP 680 — `tomllib` in stdlib: `peps.python.org/pep-0680/`
- Python `tomllib` docs: `docs.python.org/3/library/tomllib.html`
- Python `json` security note: `docs.python.org/3/library/json.html#repeated-names-within-an-object`
- PyYAML `yaml.safe_load` docs: `pyyaml.org/wiki/PyYAMLDocumentation`
- Pydantic v2 — Models: `docs.pydantic.dev/latest/concepts/models/`
- Pydantic v2 — Validators: `docs.pydantic.dev/latest/concepts/validators/`
- pydantic-settings: `docs.pydantic.dev/latest/concepts/pydantic_settings/`
- JSON Schema: `json-schema.org`
- python-jsonschema: `python-jsonschema.readthedocs.io`
- OWASP API3:2023 — BOPLA: `owasp.org/API-Security/editions/2023/en/0xa3-broken-object-property-level-authorization/`
- CWE-502 — Deserialization of Untrusted Data: `cwe.mitre.org/data/definitions/502.html`
- CWE-915 — Mass Assignment: `cwe.mitre.org/data/definitions/915.html`
- CWE-213 — Exposure of Sensitive Information Through Data Queries: `cwe.mitre.org/data/definitions/213.html`
- Alexis King, *Parse, don't validate* — `lexi-lambda.github.io/blog/2019/11/05/parse-don-t-validate/`
- Real Python, *Working with JSON Data in Python* — `realpython.com/python-json/`

---

## Connections

- **Back to Stage 0** — *Complete mediation* (Saltzer 3): every external input mediated exactly once at the boundary.
- **Back to 02a** — the typed models you build here use `Annotated`, `Literal`, `NewType`, `frozen`, and `Protocol` from 02a.
- **Forward to 02c** — the `BoundaryError` hierarchy started here is fleshed out into a full custom exception hierarchy.
- **Forward to 02d** — once you commit to typed boundaries, `pickle` cannot be your serializer; safer alternatives are next.
- **Forward to Stage 4** — input/output Pydantic models are the structural fix for OWASP API3:2023 (BOPLA) and a large chunk of OWASP API1:2023 (BOLA).

---

## Self-check

1. What is a *trust boundary*?
2. Why does `tomllib` require `"rb"` mode?
3. Name three reasons to prefer TOML or JSON over YAML for new config files.
4. What's the JSON Schema spelling of `extra="forbid"`?
5. Why use a separate `UserIn` and `UserOut` instead of a single `User` model?
6. When does `model_validate_json` outperform `json.loads` followed by `model_validate`?
7. What does `pydantic-settings` give you that bare `os.environ` does not?
8. Should internal functions re-validate already-parsed boundary types?

<details>
<summary>Answers</summary>

1. The line between data from one trust domain and another — typically the line between code you wrote and bytes you didn't.
2. `tomllib` reads bytes to control the encoding (UTF-8 by spec); accepting a text stream means trusting whoever opened the file to have decoded it correctly.
3. (a) TOML and JSON have no executable surface (no `!!python/object` analog). (b) Both have stdlib parsers; YAML requires PyYAML. (c) TOML and JSON have unambiguous specs; YAML's spec ambiguities have caused real bugs (e.g., the "Norway problem" with `no` parsed as `False`).
4. `additionalProperties: false`.
5. Different trust contexts: `UserIn` is what an attacker may submit (no `id`, no `role`, no `password_hash`); `UserOut` is what the server may return (no `password_hash`); `UserStored` is internal. Single-model designs leak both directions — Mass Assignment in *and* Excessive Data out.
6. Whenever input is JSON bytes — Pydantic does parse-and-validate in one Rust pass with no intermediate Python `dict` to mishandle.
7. Typed models, prefix scoping, `extra="forbid"` on env vars, `.env` loading, frozen output. The bare-`os.environ` flow is unscoped, untyped, and silent on typos.
8. No — internals trust the type. Re-validating is a smell that the boundary is unclear; fix the boundary instead.

</details>

---

## Lesson → / For future → / Automate it → / Watch out for → / Post-mortem →

- **Lesson →** every byte that didn't come from your own code is *external*. Parse at the boundary; trust the type within. Re-validation is a smell.
- **For future →** every new project starts with `boundary/` (config + env + CLI parser) using `tomllib` + Pydantic + `pydantic-settings` — a five-file scaffold that scales from a script to a service.
- **Automate it →** add a CI check that fails if `yaml.load(` (without `Loader=`) appears anywhere in the codebase. Add a Bandit rule for the same. Forbid `dict[str, Any]` at module-level public functions via mypy `--strict --disallow-any-explicit`.
- **Utility improvement →** the `boundary/` package from the lab becomes `conda-helpers/security/boundary/`. Cross-platform (pure Python). One module per format — easier to swap if PyYAML is later replaced with `ruamel.yaml`.
- **Watch out for →** the helpful framework that auto-decodes JSON for you (FastAPI, Flask). It is happy to give you `dict`. Convert to a Pydantic model *immediately* — don't let the dict propagate.
- **Post-mortem →** for every BOPLA / Mass Assignment / Excessive Data Exposure incident you see in the news, ask: would *separate input and output models* have prevented it? Almost always yes. Make the pattern automatic in your team.

---

**Docs →** Store this sub-file at `docs/learning/security/02b-boundary-parsing.md`. Cross-link from `02-stage1-defensive-python.md`.

---

**Next:** [`02c-error-handling.md`](./02c-error-handling.md) — Error Handling.
