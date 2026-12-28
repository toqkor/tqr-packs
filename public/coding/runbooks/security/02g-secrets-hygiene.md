---
type: Runbook
title: "Runbook: Secrets Hygiene & Env Loading"
description: "pydantic-settings SecretStr, zero secret leakage in logs, memory scrubbing."
tags: [coding, python, secrets, env-hygiene]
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

# Stage 1g — Secrets Hygiene

> **Time:** ~3 hours · **Prerequisites:** Stage 0 + Stage 1 parent + 02a–02f · **Iceberg quadrant:** AI-augmentable
> **Learning objective:** Keep secrets out of code, out of logs, out of error messages, out of repr, and out of git history. Make the safe pattern automatic.
> **Environment:** stdlib + `structlog`. `pydantic-settings`, `python-dotenv` for env loading.

---

## Why this sub-file matters

The 2024 GitHub State of the Octoverse and multiple security-research reports consistently show *credential leakage in public repositories* as one of the highest-volume incident classes in software security. Tens of thousands of API keys, database URLs, and cloud credentials are exposed every month — almost always in plain code, in commit history, in log files, or in error responses.

Two very recent (2024–2025) examples:

- **Ultralytics PyPI compromise (Dec 2024)** — the attacker used a stolen long-lived PyPI API token with publish scope. The lesson: long-lived tokens *anywhere* are a liability; OIDC-issued ephemeral credentials (Stage 6) are the structural fix.
- **Persistent appearance of `.env` files in public repos** — every quarter, security researchers find tens of thousands of newly committed `.env` files containing AWS keys, Stripe secret keys, and Postgres passwords. The fix is `.gitignore` + a CI guard (`detect-secrets`, `gitleaks`).

The technical content of secrets hygiene is mostly small disciplines that compound:
1. Secrets live in environment variables or secret managers — never in code.
2. Secret-bearing types redact themselves in `__repr__` and `__str__`.
3. Logging filters strip known secret keys before they hit the log stream.
4. `.env` files are gitignored; `.env.example` documents the keys without values.
5. CI runs a secret-scanner (`detect-secrets` baseline; `gitleaks` for commit history).
6. Long-lived secrets get a rotation schedule; OIDC replaces them where possible.

This sub-file walks each.

---

## Concept 1 — Where secrets live

A secret is anything whose disclosure causes loss: API keys, OAuth client secrets, database passwords, JWT signing keys, encryption keys, webhook signing secrets, internal CA private keys, deployment SSH keys.

Where they should live, in increasing order of operational maturity:

1. **Environment variables, loaded at runtime.** Acceptable baseline. Available everywhere — local dev, Docker, Kubernetes, systemd. Limitation: env is process-wide; child processes inherit; visible in `/proc/<pid>/environ`.
2. **Secret manager** — HashiCorp Vault, AWS Secrets Manager, GCP Secret Manager, Azure Key Vault, 1Password Connect. Reads at runtime; supports rotation; audit log; per-secret IAM. The right answer for any non-trivial production system.
3. **Hardware Security Module (HSM)** — for signing keys that must never be exported (root CA, code-signing). Out of scope here; covered in Stage 6.

Where they should *not* live:

- ❌ In code (literal strings, module constants).
- ❌ In version control (`.env` files, `secrets.json`, anywhere git can see them).
- ❌ In logs.
- ❌ In error responses.
- ❌ In `__repr__` / `__str__`.
- ❌ In tracebacks the user sees.
- ❌ In URLs (query strings end up in access logs and referer headers).
- ❌ In environment variables of unrelated processes.

The rest of this sub-file enforces the negatives.

---

## Concept 2 — Loading secrets from the environment

The clean idiom uses `pydantic-settings` (introduced in Stage 1b) for typed loading.

```python
# >>> requires pydantic-settings; conda install pydantic-settings
from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

class Secrets(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="MYAPP_",
        env_file=".env",                        # local dev only; gitignored
        env_file_encoding="utf-8",
        extra="forbid",                         # rejects MYAPP_BACKDOOR
        frozen=True,
    )
    database_url: SecretStr
    jwt_signing_key: SecretStr
    stripe_api_key: SecretStr

# Load
s = Secrets()
print(s.database_url)
# >>> **********

# Access the actual value only when crossing into a library that needs it
print(type(s.database_url).__name__)
# >>> SecretStr
real = s.database_url.get_secret_value()
print(type(real).__name__, real[:8] + "…")
# >>> str postgres…
```

`SecretStr` is the load-bearing type. Its `__repr__` and `__str__` return `**********`; the actual string is reachable only via `.get_secret_value()`. This means:
- `print(s)` shows redacted secrets.
- Pydantic's `model_dump()` returns redacted by default; `model_dump(secret_mode=...)` is opt-in.
- Tracebacks that include the model don't leak the secret.
- Logging the model logs the redacted form.

Use `SecretBytes` for byte-shaped secrets (signing keys).

### When you can't use `pydantic-settings`

```python
# >>> stdlib only — minimal env loading; still wrap in a SecretStr-ish class
import os
from dataclasses import dataclass, field

@dataclass(frozen=True, slots=True)
class Secret:
    value: str = field(repr=False)              # never appears in repr
    def __str__(self) -> str: return "***"
    def reveal(self) -> str: return self.value

def load_required_secret(name: str) -> Secret:
    v = os.environ.get(name)
    if not v:
        raise RuntimeError(f"required secret env var {name!r} not set")
    return Secret(value=v)

api_key = load_required_secret("MYAPP_STRIPE_API_KEY")
print(api_key)               # >>> Secret(value=***)
print(api_key.reveal()[:6])  # >>> sk_liv  (or whatever the prefix is)
```

The pattern: a typed wrapper that hides itself in repr/str, with an explicit `.reveal()` (or `.get_secret_value()`) when the value must cross into a library.

---

## Concept 3 — Redacting `__repr__` and `__str__`

Frozen dataclasses give you `__repr__` for free; that repr includes every field. For secret-bearing classes, exclude the secret from repr.

### `field(repr=False)` for individual fields

```python
# >>> stdlib only
from dataclasses import dataclass, field

@dataclass(frozen=True, slots=True)
class APIClient:
    base_url: str
    timeout: float
    api_key: str = field(repr=False)             # not in repr

c = APIClient(base_url="https://api.example.com", timeout=10, api_key="sk_live_abc123")
print(c)
# >>> APIClient(base_url='https://api.example.com', timeout=10)
```

### `__str__` for log-friendly output

```python
@dataclass(frozen=True, slots=True)
class APIKey:
    value: str = field(repr=False)
    def __str__(self) -> str: return "***"

print(APIKey("sk_live_abc"))
# >>> ***

print(repr(APIKey("sk_live_abc")))
# >>> APIKey()
```

### Pydantic's `SecretStr` does this for you

```python
from pydantic import BaseModel, SecretStr
class Config(BaseModel):
    api_key: SecretStr

c = Config(api_key="sk_live_abc123")
print(c)                                          # >>> api_key=SecretStr('**********')
print(c.model_dump())                             # >>> {'api_key': SecretStr('**********')}
print(c.model_dump_json())                        # >>> {"api_key": "**********"}
```

Choose Pydantic `SecretStr` when you're already in a Pydantic model; choose the dataclass pattern for stdlib-only code.

### Anti-pattern: forgetting one field

```python
# Noncompliant — old-style mutable class; api_key in repr
class APIClient:
    def __init__(self, base_url, api_key):
        self.base_url = base_url
        self.api_key = api_key
    def __repr__(self):
        return f"APIClient(base_url={self.base_url!r}, api_key={self.api_key!r})"
```

```python
# Compliant — explicit hide
class APIClient:
    def __init__(self, base_url, api_key):
        self.base_url, self._api_key = base_url, api_key
    def __repr__(self):
        return f"APIClient(base_url={self.base_url!r})"
    def __str__(self): return self.__repr__()
```

The dataclass / Pydantic patterns are preferred because the redaction is a property of the *type*, not of every instantiation.

---

## Concept 4 — Logging filters that strip secrets

Even with redacting types, structured logging emits arbitrary key-value pairs. A logging filter scans the event dict and replaces known-secret-key values before the line is emitted.

### structlog filter (preferred for new code)

```python
# >>> requires structlog; conda install structlog
import structlog

REDACT_KEYS = {
    "password", "passwd", "pwd",
    "token", "access_token", "refresh_token", "id_token",
    "api_key", "apikey", "secret", "client_secret",
    "authorization", "auth", "cookie", "set-cookie",
    "ssn", "credit_card", "cc_number",
}

def redact(_logger, _method, event_dict):
    for k in list(event_dict):
        if k.lower() in REDACT_KEYS:
            event_dict[k] = "***"
    return event_dict

structlog.configure(
    processors=[
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        redact,                                 # before any rendering
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer(),
    ],
)

log = structlog.get_logger("app")
log.info("login_attempt", user="alice", password="hunter2", ok=True)
# >>> {"event":"login_attempt","level":"info","user":"alice","password":"***","ok":true,...}
```

### stdlib `logging` filter (when you can't use structlog)

```python
# >>> stdlib only
import logging, re

REDACT_PATTERNS = [
    re.compile(r"(?i)(password|token|api[_-]?key|secret)=([^&\s]+)"),
    re.compile(r"(?i)(Bearer|Basic)\s+([A-Za-z0-9._\-=/+]{8,})"),
]

class RedactFilter(logging.Filter):
    def filter(self, record):
        msg = record.getMessage()
        for pat in REDACT_PATTERNS:
            msg = pat.sub(lambda m: f"{m.group(1)}=***" if "=" in m.group(0) else f"{m.group(1)} ***", msg)
        record.msg = msg
        record.args = ()
        return True

handler = logging.StreamHandler()
handler.addFilter(RedactFilter())
logging.basicConfig(level="INFO", handlers=[handler])
logging.info("call to https://api.example.com/v1/x?api_key=sk_live_abcdef")
# >>> INFO:root:call to https://api.example.com/v1/x?api_key=***
```

The stdlib version is regex-based; less reliable than the structlog key-based approach, but works without changing the logging library.

### Never log request/response bodies wholesale

```python
# Noncompliant — request body might contain password, PII
log.info("request", method=req.method, url=req.url, body=await req.body())
```

```python
# Compliant — log shape, not contents
log.info("request", method=req.method, path=req.url.path, content_length=len(body))
```

If you absolutely must log a body for debugging, do it behind a feature flag, and only in dev. Production never logs bodies wholesale.

---

## Concept 5 — `.env` and `.gitignore` discipline

The `.env` file pattern (popularized by `python-dotenv`) is convenient for local dev. The discipline:

1. `.env` is in `.gitignore` (and `.dockerignore`, and `.npmignore`, etc.).
2. `.env.example` is committed and shows every required key with a *placeholder*, not a real value.
3. `python-dotenv` (or `pydantic-settings` with `env_file`) loads `.env` only in dev.
4. CI never has `.env`; it injects values from the secret manager directly into the runner's env.

### Standard `.env.example` template

```bash
# .env.example — committed; documents the keys; NO real values
MYAPP_DATABASE_URL=postgres://user:password@localhost:5432/myapp
MYAPP_JWT_SIGNING_KEY=<generate via: openssl rand -base64 64>
MYAPP_STRIPE_API_KEY=sk_test_PLACEHOLDER
```

```bash
# .env — gitignored; real values; never committed
MYAPP_DATABASE_URL=postgres://real_user:actual_password@db.example.com:5432/myapp
MYAPP_JWT_SIGNING_KEY=Z3JlYXR0YnV0Tk9UQVJFQUxLRVk=
MYAPP_STRIPE_API_KEY=sk_live_actual_key
```

### `.gitignore` snippet

```
# Secrets
.env
.env.local
.env.*.local
*.pem
*.key
secrets.json
*.kdbx
```

### Verify with a CI check

```bash
# Pre-commit hook: refuse to commit a .env
$ cat .git/hooks/pre-commit
#!/bin/sh
if git diff --cached --name-only | grep -E "^\.env$"; then
    echo "Refusing to commit .env"
    exit 1
fi
```

---

## Concept 6 — Secret scanning in CI

Even with discipline, secrets leak. Run a scanner on every commit (`detect-secrets`) and on history (`gitleaks`).

### `detect-secrets` (Yelp) — baseline + diff

```bash
# Initial baseline: scan and accept current state
$ pip install detect-secrets
$ detect-secrets scan > .secrets.baseline

# Pre-commit: refuse new secrets that aren't in the baseline
$ cat .pre-commit-config.yaml
repos:
  - repo: https://github.com/Yelp/detect-secrets
    rev: v1.5.0
    hooks:
      - id: detect-secrets
        args: ["--baseline", ".secrets.baseline"]
```

### `gitleaks` — full history scan

```bash
# One-shot: scan the whole history
$ gitleaks detect --source . -v

# In CI:
$ gitleaks detect --source . --report-format sarif --report-path leaks.sarif
```

`gitleaks` ships ready-made rules for AWS, GitHub, Stripe, GCP, Slack, Twilio, Square, etc. Add your own for internal token formats.

### Trufflehog — when you need entropy-based detection

`trufflehog` augments rule-based scanning with high-entropy string detection — it catches custom token formats that rule sets don't know. Slower; useful for periodic deep scans.

### When a secret leaks: the response

1. **Rotate the secret immediately** — assume it is already used.
2. **Scrub git history** — `git filter-repo` or BFG Repo-Cleaner. Force-push (and notify collaborators).
3. **Check provider audit logs** — most providers (AWS, Stripe, GitHub) log key usage; look for unfamiliar IPs or unusual patterns.
4. **Add the leak's pattern to `detect-secrets` baseline** so a recurrence is caught.
5. **Post-mortem** — was the leak a documentation gap, a workflow miss, or a tooling failure? Fix the systemic cause.

---

## Concept 7 — Lifecycle: rotation and OIDC

Long-lived secrets are a liability. Two practices reduce the blast radius:

### Rotation schedules

For each long-lived secret, write the rotation cadence into your `SECURITY.md`:

```markdown
| Secret | Rotation | Last rotated |
|---|---|---|
| Database password | 90 days | 2026-04-01 |
| JWT signing key | 180 days (with overlap window) | 2026-02-15 |
| Stripe API key | 365 days | 2026-01-10 |
| Internal CA cert | 730 days | 2025-09-01 |
```

Automate the rotation where possible (Vault and AWS Secrets Manager both support automatic rotation for many secret types).

### OIDC for CI/CD — the Trusted Publishers pattern

Long-lived API tokens for publishing artifacts (PyPI, npm, container registries) should be replaced with **OpenID Connect (OIDC)** tokens issued ephemerally per workflow run. Stage 6 covers this in depth; the principle is:

```yaml
# .github/workflows/release.yml
permissions:
  id-token: write       # OIDC token for the workflow
  contents: read
jobs:
  publish:
    environment: pypi   # protected GitHub Environment
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: python -m build
      - uses: pypa/gh-action-pypi-publish@release/v1
        # No token! PyPI's Trusted Publishers verifies the OIDC token from GitHub.
```

The OIDC token lives for minutes, not years. A stolen token is useless 5 minutes later. This is the structural fix that the Ultralytics breach (Dec 2024) demonstrated the absence of.

---

## Concept 8 — Memory hygiene (best-effort)

In Python, "secure erase" of secret material in memory is largely infeasible. Strings are interned, immutable, and reference-counted; you cannot safely zero them. Best practices are *minimization*, not erasure:

1. Hold secrets for the shortest possible time. `secret = load(); use(secret); secret = None` releases the binding.
2. Avoid creating extra references (`pwd_copy = pwd` is bad; `secret_list.append(pwd)` is bad).
3. Convert to `bytes` when interfacing with C extensions and use `bytearray` (mutable) when you need to overwrite — `cryptography` exposes some primitives that accept `bytearray`.
4. For high-assurance applications, run the security-sensitive code in a separate process and exit on completion (the OS reclaims pages).

The Python documentation explicitly notes that `getpass.getpass(prompt)` reads passwords without echoing — the right tool for interactive secret entry — but the resulting `str` is still subject to the limitations above.

```python
# >>> stdlib only — interactive secret entry
import getpass
password = getpass.getpass("Password: ")
# Use immediately; do not store
```

---

## Anti-pattern ↔ Safe-pattern catalog

### Pair 1 — Hardcoded secret (CWE-798)

```python
# Noncompliant
DATABASE_PASSWORD = "actual_production_password"
```

```python
# Compliant
import os
DATABASE_PASSWORD = os.environ["MYAPP_DATABASE_PASSWORD"]   # injected at runtime
```

### Pair 2 — Secret in `__repr__` (CWE-532)

```python
# Noncompliant
@dataclass
class Conn:
    host: str
    password: str        # leaks via repr in tracebacks
```

```python
# Compliant
from dataclasses import dataclass, field
@dataclass(frozen=True, slots=True)
class Conn:
    host: str
    password: str = field(repr=False)
```

### Pair 3 — Logging request body (CWE-532)

```python
# Noncompliant
log.info("request", body=await req.body())
```

```python
# Compliant
log.info("request", method=req.method, path=req.url.path, content_length=int(req.headers.get("content-length", 0)))
```

### Pair 4 — `.env` committed (CWE-538)

```bash
# Noncompliant — .env in git
$ git add .env && git commit
```

```bash
# Compliant
$ echo .env >> .gitignore
$ cp .env .env.example          # then sanitize values
$ git add .gitignore .env.example
```

### Pair 5 — Long-lived publish token (CWE-1392)

```yaml
# Noncompliant — long-lived PyPI API token in GitHub secret
- run: twine upload dist/* --password ${{ secrets.PYPI_TOKEN }}
```

```yaml
# Compliant — OIDC; no long-lived token
- uses: pypa/gh-action-pypi-publish@release/v1
  # No token — Trusted Publishers
```

### Pair 6 — Secret in URL (CWE-598)

```python
# Noncompliant
requests.get(f"https://api.example.com/v1/x?api_key={api_key}")
```

```python
# Compliant — header
requests.get("https://api.example.com/v1/x", headers={"Authorization": f"Bearer {api_key}"})
```

URLs end up in access logs, browser history, referer headers. Headers don't.

### Pair 7 — `print(config)` (CWE-532)

```python
# Noncompliant
print(config)              # if any field is a plain str secret, leaks
```

```python
# Compliant — Pydantic model with SecretStr; logs '**********'
print(config)              # Stage 1g pattern — secrets self-redact
```

### Pair 8 — Verbose error response (CWE-209, also touched in 02c)

```python
# Noncompliant — error includes connection string
return {"error": str(exc)}      # might be 'connection to postgres://user:pass@... failed'
```

```python
# Compliant — opaque incident ID; details in logs only (Stage 1c)
incident_id = uuid.uuid4().hex
log.exception("db_error", incident_id=incident_id)
return {"error": "internal", "incident_id": incident_id}
```

---

## Try-it-yourself prompts

```python
# 1. Predict what a SecretStr prints.
from pydantic import BaseModel, SecretStr
class C(BaseModel): k: SecretStr
c = C(k="sk_live_abc")
print(c)
print(c.model_dump_json())
print(c.k)
print(c.k.get_secret_value())
```

```python
# 2. Predict whether field(repr=False) hides the value.
from dataclasses import dataclass, field
@dataclass(frozen=True, slots=True)
class S:
    pub: str
    priv: str = field(repr=False)
s = S(pub="alice", priv="hunter2")
print(s)
print(repr(s))
# Will priv show?
```

```python
# 3. Predict the redaction.
import structlog
def red(_l, _m, ed):
    for k in list(ed):
        if k in {"password", "token"}:
            ed[k] = "***"
    return ed
structlog.configure(processors=[red, structlog.processors.JSONRenderer()])
log = structlog.get_logger()
log.info("login", user="alice", password="hunter2")
```

```python
# 4. Predict whether os.environ leaks parent secrets to subprocess.
import os, subprocess
os.environ["TEST_SECRET"] = "leak-me-or-not"
out = subprocess.run(["env"], capture_output=True, text=True).stdout
print("TEST_SECRET" in out)
# To prevent: pass env={} or a curated dict to subprocess.run
```

(Answers: 1 → `k=SecretStr('**********')`; `{"k":"**********"}`; `**********`; `sk_live_abc`. 2 → `S(pub='alice')` only. 3 → `password` becomes `***`. 4 → `True` — child inherits env. Pass `env={...}` curated explicitly to avoid.)

---

## Hands-on lab — `secret_logging` module

**Goal.** Build a small library that:

1. Provides a `Secret` typed wrapper hiding itself in repr/str.
2. Configures `structlog` with a redacting processor that strips a known set of keys (extensible by the caller).
3. Exposes a `subprocess_run_with_clean_env(argv, *, allow=())` helper that runs a subprocess with *only* the explicitly-allowed env vars (none, by default).
4. Includes a pytest-runnable demo.

**Time:** ~45 minutes.

### Starter code

```python
# secret_logging/__init__.py
from .secret import Secret
from .logging import configure, REDACT_KEYS
from .subprocess import run_with_clean_env

__all__ = ["Secret", "configure", "REDACT_KEYS", "run_with_clean_env"]
```

```python
# secret_logging/secret.py
from dataclasses import dataclass, field

@dataclass(frozen=True, slots=True)
class Secret:
    """Holds a secret string. Hides itself in repr and str.
    Use .reveal() to obtain the underlying value at the call site."""
    value: str = field(repr=False)
    def __str__(self) -> str: return "***"
    def __format__(self, _spec: str) -> str: return "***"
    def reveal(self) -> str: return self.value
```

```python
# secret_logging/logging.py
import structlog

REDACT_KEYS = {
    "password", "passwd", "pwd",
    "token", "access_token", "refresh_token", "id_token",
    "api_key", "apikey", "secret", "client_secret", "private_key",
    "authorization", "auth", "cookie", "set-cookie",
    "ssn", "credit_card", "cc_number",
}

def _redactor(extra: set[str] = frozenset()):
    keys = REDACT_KEYS | set(extra)
    def proc(_logger, _method, event_dict):
        for k in list(event_dict):
            if k.lower() in keys:
                event_dict[k] = "***"
        return event_dict
    return proc

def configure(extra_keys: set[str] = frozenset(), level: str = "INFO") -> None:
    structlog.configure(
        wrapper_class=structlog.make_filtering_bound_logger(getattr(__import__("logging"), level)),
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            _redactor(extra_keys),
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.JSONRenderer(),
        ],
    )
```

```python
# secret_logging/subprocess.py
import subprocess

def run_with_clean_env(argv, *, allow: tuple[str, ...] = (), **kwargs) -> subprocess.CompletedProcess:
    """Run a subprocess with a curated env: only the allow-listed vars.
    Forbids `env=` keyword (we control it); refuses shell=True."""
    if "env" in kwargs:
        raise TypeError("env is controlled by run_with_clean_env; pass allow=(...) instead")
    if kwargs.get("shell") is True:
        raise ValueError("shell=True is not permitted")
    import os
    env = {k: os.environ[k] for k in allow if k in os.environ}
    return subprocess.run(argv, env=env, shell=False, check=kwargs.pop("check", True),
                          timeout=kwargs.pop("timeout", 30), **kwargs)
```

### Tests

```python
# tests/test_secret_logging.py
import io, json, pytest, structlog
from secret_logging import Secret, configure, run_with_clean_env

def test_secret_hides_in_str():
    s = Secret("hunter2")
    assert str(s) == "***"
    assert "hunter2" not in repr(s)
    assert "hunter2" not in f"value: {s}"
    assert s.reveal() == "hunter2"

def test_redaction(capsys):
    configure()
    log = structlog.get_logger("t")
    log.info("login", user="alice", password="hunter2", api_key="sk_live_abc")
    out = capsys.readouterr().out
    assert '"password": "***"' in out
    assert '"api_key": "***"' in out
    assert "alice" in out
    assert "hunter2" not in out

def test_clean_env(monkeypatch):
    monkeypatch.setenv("MY_SECRET", "leaky")
    monkeypatch.setenv("PATH", "/usr/bin")
    r = run_with_clean_env(["env"], allow=("PATH",), capture_output=True, text=True)
    assert "MY_SECRET" not in r.stdout
    assert "PATH=/usr/bin" in r.stdout

def test_shell_refused():
    with pytest.raises(ValueError):
        run_with_clean_env(["echo", "x"], shell=True)
```

### Verification

```bash
$ pytest -q tests/test_secret_logging.py
# >>> ....                                            [100%]

$ ruff check --select S secret_logging
# >>> All checks passed!

$ bandit -r secret_logging
# >>> No issues identified.
```

The artifact: drop into `conda-helpers/security/secret_logging/`. Cross-platform pure Python.

---

## Tools used in this sub-file

| Tool | Purpose | Install | Catches | Misses | Docs |
|---|---|---|---|---|---|
| `structlog` | Structured logs with custom processors | `conda install structlog` | unredacted secrets in logs | the developer who logs `req.body()` regardless | structlog.org |
| `pydantic-settings` | Typed env loading + `SecretStr` | `conda install pydantic-settings` | typos, missing required, secret-in-repr | runtime env changes | docs.pydantic.dev |
| `python-dotenv` | `.env` parsing for dev | `conda install python-dotenv` | nothing automatically — discipline | committed `.env` | github.com/theskumar/python-dotenv |
| `detect-secrets` (Yelp) | Pre-commit secret scan + baseline | `pip install detect-secrets` | known token formats | unknown / custom formats — augment with entropy detector | github.com/Yelp/detect-secrets |
| `gitleaks` | Full-history secret scan | (Go binary) | broad ruleset incl. AWS/GH/Stripe/etc. | custom internal formats — write rules | gitleaks.io |
| `trufflehog` | Entropy-based deep scan | (Go binary) | high-entropy strings; verifiers for many providers | false positives on legitimate hashes | trufflesecurity.com |
| Bandit B105/B106/B107 | Hardcoded passwords/tokens | `conda install bandit` | obvious literals | obfuscated/encoded | bandit.readthedocs.io |
| Ruff `--select S` | Lint-speed equivalents | `conda install ruff` | obvious literals | obfuscated/encoded | docs.astral.sh/ruff |

---

## References

- PEP 668 — Externally-managed environments (relevant for `.env` and pipx workflows): `peps.python.org/pep-0668/`
- Python `getpass` docs: `docs.python.org/3/library/getpass.html`
- Python `os.environ` docs: `docs.python.org/3/library/os.html#os.environ`
- pydantic `SecretStr` / `SecretBytes`: `docs.pydantic.dev/latest/concepts/types/#secret-types`
- structlog: `www.structlog.org`
- python-dotenv: `github.com/theskumar/python-dotenv`
- detect-secrets (Yelp): `github.com/Yelp/detect-secrets`
- gitleaks: `gitleaks.io`
- trufflehog: `github.com/trufflesecurity/trufflehog`
- BFG Repo-Cleaner: `rtyley.github.io/bfg-repo-cleaner/`
- `git filter-repo`: `github.com/newren/git-filter-repo`
- OWASP Cheat Sheet — Secrets Management: `cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html`
- OWASP Cheat Sheet — Logging: `cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html`
- OWASP Cheat Sheet — Logging Vocabulary: `cheatsheetseries.owasp.org/cheatsheets/Logging_Vocabulary_Cheat_Sheet.html`
- CWE-200 Information Exposure: `cwe.mitre.org/data/definitions/200.html`
- CWE-209 Error Message with Sensitive Info: `cwe.mitre.org/data/definitions/209.html`
- CWE-532 Insertion of Sensitive Info into Log File: `cwe.mitre.org/data/definitions/532.html`
- CWE-538 Insertion of Sensitive Info into File for Unauthorized Actor: `cwe.mitre.org/data/definitions/538.html`
- CWE-598 Information Exposure Through Query Strings in GET Request: `cwe.mitre.org/data/definitions/598.html`
- CWE-798 Use of Hardcoded Credentials: `cwe.mitre.org/data/definitions/798.html`
- CWE-1392 Use of Default Credentials: `cwe.mitre.org/data/definitions/1392.html`
- Ultralytics PyPI compromise post-mortem: `blog.pypi.org/posts/2024-12-11-ultralytics-attack-analysis/`
- Real Python — *Working with Environment Variables in Python*: `realpython.com/python-dotenv/`

---

## Connections

- **Back to Stage 0** — *Least privilege* (Saltzer 6): no token has more scope or duration than the use case requires.
- **Back to 02b** — `pydantic-settings` is the typed env loader; this sub-file adds the `SecretStr` discipline on top.
- **Back to 02c** — error responses must never carry secrets; the `incident_id` pattern from Stage 1c is the safe alternative.
- **Back to 02f** — passwords go through argon2; storing a plaintext password in any field is a compounding error.
- **Forward to Stage 3** — audit hooks plus structured logging are the runtime observability stack; the redaction filter from this lab is its first member.
- **Forward to Stage 6** — Trusted Publishers (OIDC) replaces every long-lived publish token; the supply-chain stage details the workflow.
- **Forward to Stage 7** — when a secret leak is discovered, the response runbook is in the disclosure stage.

---

## Self-check

1. Why is hardcoding `DATABASE_PASSWORD = "..."` worse than reading from env, even on a private repo?
2. What does `pydantic.SecretStr` give you that a plain `str` does not?
3. Name three places a secret should never end up.
4. Why is logging `req.body()` a security finding, even in dev?
5. What is the structural fix that would have prevented the Ultralytics PyPI breach?
6. Why is `field(repr=False)` better than overriding `__repr__` manually?
7. What does `gitleaks` detect that `detect-secrets` doesn't?
8. Why is "memory zeroing" of Python strings infeasible?

<details>
<summary>Answers</summary>

1. (a) Repository visibility changes — private becomes public during a fork or accidental publish. (b) Git history is forever — once committed, the secret is in every clone. (c) Commit logs and CI logs may include diffs. (d) Anyone with read access has the secret, even if they don't need it. Env loading scopes the secret to the running process.
2. `SecretStr` overrides `__repr__` and `__str__` to return `**********`, integrates with Pydantic's `model_dump` and `model_dump_json` to redact by default, and enforces an explicit `.get_secret_value()` to extract — so secrets cannot leak via `print` / `log` / `traceback` accidentally.
3. (a) Code / module constants. (b) Logs (without redaction). (c) Error responses. (d) URLs / query strings. (e) `__repr__` / `__str__`. (f) Git history. (g) `.env` committed. (h) Subprocess env when not needed. Pick three.
4. Request bodies often contain passwords (login), API tokens (webhooks), PII (signup), or signed data the user didn't intend to disclose. Even in dev, the log line travels to disk, to backups, to centralized logging, possibly to third-party SIEM. Logs are not a private debug channel.
5. OIDC-issued ephemeral credentials via PyPI Trusted Publishers — the stolen long-lived token would have been replaced by a 5-minute-lived OIDC token tied to a specific GitHub workflow.
6. Manual `__repr__` is per-class; one new field added without updating `__repr__` re-exposes the secret. `field(repr=False)` is per-field metadata applied automatically by `@dataclass`; no future maintainer can re-expose it without explicitly removing the marker.
7. `gitleaks` scans full git history (every commit, every branch). `detect-secrets` is most often used as a pre-commit on the staged diff with a baseline. Use both: detect-secrets pre-commit, gitleaks in CI / scheduled.
8. Python strings are immutable, interned (small strings deduplicated process-wide), and reference-counted with no zeroing on free. Even if you del the only reference, the bytes may persist in memory until the page is overwritten. Best-effort: minimize lifetime, prefer `bytearray` for byte-level secrets, run high-assurance code in a separate short-lived process.

</details>

---

## Lesson → / For future → / Automate it → / Watch out for → / Post-mortem →

- **Lesson →** secrets hygiene is structural, not behavioral. A type that hides itself in repr is more reliable than a developer who remembers not to log it.
- **For future →** every new project starts with: `pydantic-settings` for env loading, `Secret`/`SecretStr` types for any plaintext secret, `structlog` with the redaction processor, `.env` in `.gitignore`, `.env.example` committed, `detect-secrets` pre-commit hook with a baseline.
- **Automate it →** `detect-secrets` pre-commit, `gitleaks` in CI, Bandit B105/B106/B107 active. Pre-commit refuses any new `print(config)` or `log.info(..., body=...)` patterns.
- **Utility improvement →** `conda-helpers/security/secret_logging/` (this lab — three small modules) is the durable artifact. Reused across `perseverance-python-buildout`, `aggregate-duct-tape`, and any new project.
- **Watch out for →** "I'll just print this for debugging" — that's how every secret-in-log incident starts. Use a log call with explicit fields; the redactor catches the known keys; the rule becomes structural.
- **Post-mortem →** for every secret-leak incident you read about, ask three questions: (a) where did the secret live (code/git/env/log/error)? (b) which rotation cadence missed? (c) which CI guard was absent? Pattern repeats — the post-mortem builds reflex.

---

**Docs →** Store this sub-file at `docs/learning/security/02g-secrets-hygiene.md`. Cross-link from `02-stage1-defensive-python.md`.

---

**Next:** [`02h-static-analysis-stack.md`](./02h-static-analysis-stack.md) — Static Analysis Stack.
