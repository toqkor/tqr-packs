---
type: Runbook
title: "Runbook: OWASP Python Security Reference"
description: "Exhaustive Python security patterns and mitigations across 14 categories."
tags: [coding, python, owasp, security-patterns]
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

# OWASP Python Security Reference

> Comprehensive secure coding practices for Python development, package maintenance,
> CI/CD pipelines, and infrastructure. Synthesized from the OWASP Secure Coding Practices
> Checklist, 10 OWASP Cheat Sheets, and Python-specific security patterns.
>
> **Audience:** Python package maintainers, library authors, backend developers, DevSecOps engineers.

---

## Table of Contents

1. [Input Validation & Data Integrity](#1-input-validation--data-integrity)
2. [Injection Prevention](#2-injection-prevention)
3. [Output Encoding](#3-output-encoding)
4. [Authentication & Password Management](#4-authentication--password-management)
5. [Session Management](#5-session-management)
6. [Access Control](#6-access-control)
7. [Secrets Management](#7-secrets-management)
8. [Cryptographic Practices](#8-cryptographic-practices)
9. [Error Handling & Logging](#9-error-handling--logging)
10. [File Management & Uploads](#10-file-management--uploads)
11. [Communication Security](#11-communication-security)
12. [Database Security](#12-database-security)
13. [Dependency & Supply Chain Security](#13-dependency--supply-chain-security)
14. [Package Release Security](#14-package-release-security)
15. [CI/CD Pipeline Security](#15-cicd-pipeline-security)
16. [System & Environment Configuration](#16-system--environment-configuration)
17. [Memory & Resource Management](#17-memory--resource-management)
18. [General Coding Practices](#18-general-coding-practices)
19. [Email Handling Security](#19-email-handling-security)
20. [Automation & Toolchain](#20-automation--toolchain)

---

## 1. Input Validation & Data Integrity

**Why:** Input validation is the first line of defense. It reduces attack surface by rejecting
malformed data before it reaches enterprise logic, databases, or OS commands.

### Principles

- Validate on a **trusted system** (server-side, not client-side)
- Classify all data sources into **trusted** and **untrusted**
- Validate at **syntactic** (format) AND **semantic** (enterprise logic) levels
- **Allowlist > Denylist** — define what IS allowed, reject everything else
- Specify **character sets** (UTF-8) for all input sources; normalize before validating
- All validation failures must result in **input rejection**
- Validate **data type**, **range**, and **length** for every input
- Verify protocol header values contain only **ASCII** characters
- Validate data from **redirects** — treat them as untrusted
- Use **framework validators** (Django Validators, Pydantic) over custom regex
- Anchor all regex: `^...$` — never use bare `.` or `\S` wildcards
- If potentially hazardous input must be allowed, implement **additional controls**
- Use **canonicalization** to address obfuscation attacks

### Python Implementation

```python
# input_validators.py — centralized syntactic + semantic validation layer
from __future__ import annotations

import re
import unicodedata
from datetime import date


# Why: anchored regex with explicit char classes prevents ReDoS and injection
US_ZIP_RE = re.compile(r"^\d{5}(-\d{4})?$")
SAFE_NAME_RE = re.compile(r"^[\w\s\-'.]{1,100}$", re.UNICODE)


def validate_zip(value: str) -> str:
    """Syntactic: matches US ZIP format. Semantic: caller checks if ZIP exists."""
    if not US_ZIP_RE.match(value):
        raise ValueError(f"Invalid ZIP: {value!r}")
    return value


def validate_name(value: str) -> str:
    # Why: normalize Unicode BEFORE validation to prevent homoglyph bypasses
    normalized = unicodedata.normalize("NFC", value)
    if not SAFE_NAME_RE.match(normalized):
        raise ValueError(f"Invalid name characters: {value!r}")
    return normalized


def validate_date_range(start: date, end: date) -> None:
    """Semantic: enterprise rule — start must precede end."""
    if start >= end:
        raise ValueError(f"start ({start}) must be before end ({end})")


def validate_enum(value: str, allowed: set[str]) -> str:
    """Fixed-set validation — any mismatch is a tampering signal."""
    if value not in allowed:
        # Why: log as HIGH severity — indicates client-side bypass attempt
        raise ValueError(f"Invalid option: {value!r}")
    return value
```

### Free-Form Unicode Text

```python
# unicode_validator.py — safe Unicode input handling
import unicodedata


def validate_unicode_text(text: str, max_length: int = 10_000) -> str:
    """Validate free-form Unicode: normalize, check categories, enforce length."""
    if len(text) > max_length:
        raise ValueError(f"Text exceeds {max_length} chars")

    normalized = unicodedata.normalize("NFC", text)

    for i, ch in enumerate(normalized):
        cat = unicodedata.category(ch)
        # Why: allow Letters, Marks, Numbers, Punctuation, Spaces, Symbols
        # Block Control chars (Cc) except newline/tab, and surrogates (Cs)
        if cat.startswith("C") and ch not in ("\n", "\r", "\t"):
            raise ValueError(f"Disallowed control char at position {i}")

    return normalized
```

### Pydantic Model Example

```python
# models.py — type-safe validation with Pydantic
from pydantic import BaseModel, field_validator, Field
import re


class UserInput(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: str = Field(max_length=254)
    age: int = Field(ge=0, le=150)

    @field_validator("name")
    @classmethod
    def name_must_be_safe(cls, v: str) -> str:
        # Why: Pydantic handles type coercion; we add character allowlist
        if not re.match(r"^[\w\s\-'.]+$", v, re.UNICODE):
            raise ValueError("Name contains disallowed characters")
        return v
```

### Anti-Pattern Table

| Pattern | Risk | Fix |
|---|---|---|
| Client-side-only validation | Trivially bypassed | Always re-validate server-side |
| Denylist for bad chars | Incomplete — attackers find unlisted chars | Allowlist of permitted chars |
| `yaml.load(user_data)` | Arbitrary code execution | `yaml.safe_load()` |
| `pickle.load(untrusted)` | Remote code execution | JSON, MessagePack |
| `xml.etree.ElementTree` | XXE, billion laughs | `defusedxml` |
| Bare regex without anchors | Partial match bypasses | `^...$` anchors |
| No Unicode normalization | Homoglyph bypasses | `unicodedata.normalize("NFC", ...)` |

---

## 2. Injection Prevention

**Why:** Injection is OWASP #1. Affects SQL, LDAP, OS commands, `eval()`, XPath, template engines.

### Priority Defenses

1. **Use safe APIs** that avoid interpreters entirely
2. **Parameterize** all queries and commands
3. **Escape** only as last resort

### SQL — Always Parameterize

```python
# db_queries.py — parameterized queries for every DB operation
import sqlite3


def get_user(db: sqlite3.Connection, user_id: str) -> dict | None:
    # WRONG: f"SELECT * FROM users WHERE id = {user_id}"
    # RIGHT: parameterized — DB driver handles escaping
    row = db.execute(
        "SELECT id, name, email FROM users WHERE id = ?",
        (user_id,),
    ).fetchone()
    return dict(row) if row else None
```

### Never Use eval/exec on User Input

```python
# WRONG — code injection via eval
result = eval(user_expression)

# RIGHT — use ast.literal_eval for safe literal parsing
import ast
result = ast.literal_eval(user_expression)  # Only: str, int, float, tuple, list, dict, bool, None

# RIGHT — for math expressions, use a safe parser
from simpleeval import simple_eval  # pip install simpleeval
result = simple_eval(user_expression)
```

### OS Command Injection

```python
# command_safe.py — safe subprocess usage
import subprocess
import re

SAFE_FILENAME_RE = re.compile(r"^[a-zA-Z0-9._-]{1,255}$")


def safe_curl(url: str) -> bytes:
    """Download URL safely using subprocess list-form."""
    # Why: list-form prevents shell metacharacter injection (&, |, ;, etc.)
    # Why: '--' stops argument injection (e.g., url="--help" won't be a flag)
    result = subprocess.run(
        ["curl", "--max-time", "30", "--", url],
        capture_output=True, check=True,
        timeout=60,
    )
    return result.stdout


def safe_file_operation(filename: str) -> None:
    # Why: allowlist validation prevents path traversal and metachar injection
    if not SAFE_FILENAME_RE.match(filename):
        raise ValueError(f"Invalid filename: {filename!r}")
    subprocess.run(["stat", "--", filename], check=True)
```

### LDAP Injection Prevention

```python
# ldap_safe.py — escape LDAP special characters
def escape_ldap_filter(value: str) -> str:
    """Escape LDAP filter special chars per RFC 2254."""
    # Why: unescaped *, (, ), \, NUL allow filter injection
    replacements = {
        "\\": "\\5c", "*": "\\2a", "(": "\\28",
        ")": "\\29", "\x00": "\\00",
    }
    for char, escaped in replacements.items():
        value = value.replace(char, escaped)
    return value
```

### Command Injection Anti-Pattern Table

| Pattern | Risk | Fix |
|---|---|---|
| `os.system(f"cmd {user_input}")` | Full shell injection | `subprocess.run(["cmd", user_input])` |
| `subprocess.run(cmd, shell=True)` | Shell metachar injection | `subprocess.run(cmd_list)` |
| `subprocess.run(["curl", url])` | Argument injection (`--help`) | Add `"--"` before user args |
| No input validation on args | Unrestricted flag injection | Allowlist regex on each arg |
| `eval(user_input)` | Arbitrary code execution | `ast.literal_eval()` |

### Never Trust User Input For

| Context | Dangerous | Safe Alternative |
|---|---|---|
| SQL queries | String concatenation | Parameterized queries (`?`, `%s`) |
| OS commands | `os.system()`, `shell=True` | `subprocess.run(list_form)` |
| File paths | Direct user path | `Path.resolve()` + containment check |
| HTML output | Raw interpolation | Jinja2 `autoescape=True` |
| YAML loading | `yaml.load()` | `yaml.safe_load()` |
| Pickle | `pickle.load()` on untrusted data | JSON, MessagePack |
| XML parsing | `xml.etree.ElementTree` | `defusedxml` |
| Email display | Raw in HTML | HTML-escape before rendering |
| Eval/exec | `eval(user_input)` | `ast.literal_eval()` |
| Regex | Unbounded backtracking | `google-re2` or anchored patterns |
| Deserialization | Any format with code exec | JSON (no code exec by design) |
| Dynamic includes | `importlib.import_module(user_input)` | Fixed module allowlist |

---

## 3. Output Encoding

**Why:** Output encoding prevents stored/reflected XSS by neutralizing user-controlled
data before it reaches the rendering context (HTML, JSON, SQL, OS command, LDAP).

### Principles

- Conduct all output encoding on a **trusted system** (server-side)
- Use **standard, tested encoding routines** for each output type
- Specify character sets (UTF-8) for all outputs
- **Contextually encode** all data returned from untrusted sources
- Sanitize output of untrusted data for **SQL**, **XML**, **LDAP**, and **OS commands** separately

### Python Implementation

```python
# output_encoding.py — context-aware output encoding
import html
import json
import shlex
from markupsafe import escape as html_escape  # pip install markupsafe


def encode_for_html(value: str) -> str:
    """Encode for safe HTML rendering."""
    # Why: prevents XSS by escaping <, >, &, ", '
    return html.escape(value, quote=True)


def encode_for_json_response(data: dict) -> str:
    """Encode for JSON API responses."""
    # Why: ensure_ascii=True prevents Unicode-based injection in some contexts
    return json.dumps(data, ensure_ascii=True)


def encode_for_shell_display(value: str) -> str:
    """Encode for safe display in shell/log context — NOT for subprocess use."""
    # Why: shlex.quote wraps value so it's treated as a single token
    return shlex.quote(value)
```

### Jinja2 Autoescape

```python
# templates.py — Jinja2 with autoescape always enabled
from jinja2 import Environment, FileSystemLoader, select_autoescape

env = Environment(
    loader=FileSystemLoader("templates"),
    # Why: autoescape prevents XSS for HTML/XML templates
    autoescape=select_autoescape(["html", "xml"]),
)
```

---

## 4. Authentication & Password Management

**Why:** Authentication is the gatekeeper. Weak authentication = full system compromise.

### Principles

- Require authentication for **all pages/resources** except explicitly public ones
- Enforce all authentication on a **trusted system** (server-side)
- Use **standard, tested authentication services** — never roll your own crypto
- Use a **centralized** authentication implementation
- All authentication controls should **fail securely** (deny by default)
- Use **cryptographically strong one-way salted hashes** for password storage
- Authentication failure responses must **not reveal** which field was wrong
- Use only **HTTP POST** for transmitting authentication credentials
- Send passwords only over **encrypted connections** (TLS)
- Enforce **password complexity** and **length** requirements
- Enforce **account lockout** after N invalid attempts
- **Re-authenticate** before critical operations
- Use **MFA** for sensitive/high-value accounts
- Change all **vendor-supplied default passwords**

### Python Implementation

```python
# auth.py — secure password hashing and verification
import secrets
import hashlib
import hmac


def hash_password(password: str) -> str:
    """Hash password with scrypt (Python 3.11+ hashlib)."""
    # Why: scrypt is memory-hard, resistant to GPU/ASIC attacks
    salt = secrets.token_bytes(32)
    dk = hashlib.scrypt(
        password.encode(),
        salt=salt,
        n=2**14,  # CPU/memory cost
        r=8,      # block size
        p=1,      # parallelization
        dklen=64,
    )
    return f"{salt.hex()}:{dk.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Constant-time password verification."""
    salt_hex, dk_hex = stored_hash.split(":")
    salt = bytes.fromhex(salt_hex)
    dk = hashlib.scrypt(
        password.encode(),
        salt=salt,
        n=2**14, r=8, p=1, dklen=64,
    )
    # Why: hmac.compare_digest prevents timing attacks
    return hmac.compare_digest(dk.hex(), dk_hex)
```

### Using `argon2-cffi` (Preferred)

```python
# auth_argon2.py — recommended password hashing library
from argon2 import PasswordHasher  # pip install argon2-cffi

ph = PasswordHasher()


def hash_password(password: str) -> str:
    # Why: Argon2id won the Password Hashing Competition; safe defaults built-in
    return ph.hash(password)


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        return ph.verify(stored_hash, password)
    except Exception:
        # Why: fail securely — invalid hash format or wrong password both return False
        return False
```

### Anti-Enumeration Responses

```python
# Why: same response for valid and invalid usernames prevents user enumeration
GENERIC_LOGIN_FAILURE = "Invalid credentials"
GENERIC_RESET_MSG = "If an account with that email exists, a reset link has been sent."
```

---

## 5. Session Management

**Why:** Session IDs are temporarily equivalent to the user's strongest auth credential.
Weak session management = full account takeover.

### Principles

- Use the framework's **built-in session management** — don't build your own
- Create session IDs on a **trusted system** only (server-side)
- Use **CSPRNG** for session ID generation (≥128 bits entropy)
- Set **domain and path** for session cookies to the most restrictive value
- **Logout** must fully terminate the session
- Enforce **inactivity timeout** (as short as practical)
- **Regenerate session ID** on login, re-authentication, and privilege change
- **Disallow concurrent logins** with the same user ID
- **Never expose** session IDs in URLs, error messages, or logs
- Set **`Secure`**, **`HttpOnly`**, and **`SameSite`** cookie attributes
- Use **HTTPS consistently** — never switch between HTTP and HTTPS

### Flask Session Configuration

```python
# session_config.py — secure session configuration for Flask
import os
from datetime import timedelta
from flask import Flask

app = Flask(__name__)

# Why: at least 128 bits of randomness for session signing key
app.secret_key = os.urandom(32)

app.config.update(
    SESSION_COOKIE_NAME="id",                               # Why: generic name — no framework fingerprinting
    SESSION_COOKIE_HTTPONLY=True,                            # Why: blocks JavaScript access (XSS mitigation)
    SESSION_COOKIE_SECURE=True,                             # Why: transmitted only over HTTPS
    SESSION_COOKIE_SAMESITE="Lax",                          # Why: CSRF protection
    PERMANENT_SESSION_LIFETIME=timedelta(minutes=30),       # Why: limits hijack window
    SESSION_COOKIE_DOMAIN="yourdomain.com",
    SESSION_COOKIE_PATH="/",
)
```

### Session Fixation Prevention

```python
# Why: regenerate session after authentication to prevent session fixation
from flask import session, request, redirect


@app.route("/login", methods=["POST"])
def login():
    if authenticate(request.form["username"], request.form["password"]):
        session.clear()              # Why: destroy old session
        session["user_id"] = user.id # New session created automatically
        session.permanent = True
        return redirect("/dashboard")
```

### Session ID Requirements

| Property | Requirement |
|---|---|
| Entropy | ≥ 64 bits (128 recommended) |
| Generator | CSPRNG (`secrets`, `os.urandom`) |
| Content | Meaningless — no PII, no embedded user data |
| Name | Generic (`id`) — not `PHPSESSID` or `flask_session` |
| Transport | Cookie only — never in URL |
| Renewal | New session ID after login (prevents fixation) |
| Expiry | Absolute + idle timeout |

---

## 6. Access Control

**Why:** Broken access control is OWASP #1 (2021). Authorization checks must happen
on every request, on the server, with a default-deny posture.

### Principles

- Use **trusted system objects** (server-side session) for authorization decisions
- Use a **single site-wide component** for access checks
- Access controls should **fail securely** (deny by default)
- **Deny all access** if security config is unavailable
- Enforce authorization on **every request**, including server-side scripts
- **Segregate privileged logic** from other code
- Restrict access to URLs, functions, data, services, and direct object references to **authorized users only**
- Server-side rules and presentation-layer rules must **match**
- Encrypt and integrity-check **client-stored state data** on the server
- Enforce **rate limiting** per user/device to deter automated attacks
- Use `Referer` header as **supplemental check only** — never sole authorization
- Periodically **re-validate authorization** during long sessions
- Implement **account auditing** and disable unused accounts
- Use **least privilege** for service accounts

### Python Implementation

```python
# access_control.py — centralized authorization decorator
import functools
from flask import session, abort


def require_role(*allowed_roles: str):
    """Decorator: enforce role-based access on every request."""
    def decorator(f):
        @functools.wraps(f)
        def wrapper(*args, **kwargs):
            user_role = session.get("role")
            if not user_role:
                abort(401)  # Why: no session = unauthenticated
            if user_role not in allowed_roles:
                abort(403)  # Why: authenticated but unauthorized
            return f(*args, **kwargs)
        return wrapper
    return decorator


@app.route("/admin/users")
@require_role("admin")
def admin_users():
    ...


@app.route("/dashboard")
@require_role("admin", "user")
def dashboard():
    ...
```

### Rate Limiting

```python
# rate_limit.py — simple token-bucket rate limiter
import time
from collections import defaultdict


class RateLimiter:
    """Per-key rate limiter to deter brute-force and automated attacks."""
    def __init__(self, max_requests: int = 10, window_seconds: int = 60):
        self.max_requests = max_requests
        self.window = window_seconds
        self._hits: dict[str, list[float]] = defaultdict(list)

    def is_allowed(self, key: str) -> bool:
        now = time.monotonic()
        hits = self._hits[key]
        # Why: prune expired entries to prevent memory growth
        self._hits[key] = [t for t in hits if now - t < self.window]
        if len(self._hits[key]) >= self.max_requests:
            return False
        self._hits[key].append(now)
        return True
```

---

## 7. Secrets Management

**Why:** Hardcoded credentials in source code are the #1 secrets leak vector.
Secrets need lifecycle management: creation → rotation → revocation → expiration.

### Principles

- **Never** commit secrets to version control — use `.gitignore` + pre-commit hooks
- **Rotate** secrets on schedule; prefer dynamic/short-lived credentials
- **Audit** all secret access: who, what, when, approved/rejected
- **Encrypt** secrets at rest; use a secrets manager (Vault, AWS Secrets Manager)
- **TLS everywhere** — never transmit secrets in plaintext
- Store credentials for external systems in a **secure store**, never in source
- Never print, log, or expose secrets in **process listings or error messages**

### Python Implementation

```python
# secrets_handling.py — Python secrets best practices

# WRONG — immutable strings linger in memory, can't be zeroed
password = "<REDACTED_PLACEHOLDER>"

# BETTER — use bytearray for secrets that can be overwritten
password_bytes = bytearray(b"my_secret_password")
# ... use password_bytes ...
# Why: zeroing memory prevents extraction from memory dumps
for i in range(len(password_bytes)):
    password_bytes[i] = 0


# WRONG — hardcoded in source
API_KEY = "sk-1234567890"

# RIGHT — load from environment or secrets manager
import os

API_KEY = os.environ.get("API_KEY")
if not API_KEY:
    raise RuntimeError("API_KEY environment variable not set")
```

### Secure .env Loading

```python
# env_loader.py — secure .env file parsing without shell expansion
from pathlib import Path


def load_env_file(filepath: Path) -> dict[str, str]:
    """Load .env file without shell expansion or eval."""
    if not filepath.is_file():
        raise FileNotFoundError(f"No .env file at {filepath}")

    # Why: .env should not be world-readable
    mode = filepath.stat().st_mode
    if mode & 0o077:
        raise PermissionError(f".env file {filepath} is too permissive: {oct(mode)}")

    env_vars = {}
    for line in filepath.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue
        key, _, value = line.partition("=")
        # Why: strip quotes but never eval() or shell-expand
        value = value.strip().strip("'\"")
        env_vars[key.strip()] = value

    return env_vars
```

### Pre-Commit Secret Detection

```yaml
# .pre-commit-config.yaml — detect-secrets hook
repos:
  - repo: https://github.com/Yelp/detect-secrets
    rev: v1.5.0
    hooks:
      - id: detect-secrets
        args: ["--baseline", ".secrets.baseline"]
```

---

## 8. Cryptographic Practices

**Why:** Broken cryptography exposes all protected data. Use proven primitives,
never invent your own algorithms.

### Principles

- Implement all crypto on a **trusted system** (server-side)
- **Protect secrets** from unauthorized access
- Crypto modules should **fail securely** (deny on failure)
- Use the crypto module's **approved random number generator** for all randomness
- Establish a **key management policy**: generation → storage → rotation → revocation
- Use **FIPS 140-2 compliant** (or equivalent) cryptographic modules

### Python Implementation

```python
# crypto_practices.py — secure randomness and token generation
import secrets
import hashlib
import hmac


def generate_token(nbytes: int = 32) -> str:
    """Generate a cryptographically secure URL-safe token."""
    # Why: secrets module uses CSPRNG — os.urandom under the hood
    return secrets.token_urlsafe(nbytes)


def generate_api_key() -> str:
    """Generate an API key with sufficient entropy."""
    # Why: 32 bytes = 256 bits, far exceeding the 128-bit minimum
    return secrets.token_hex(32)


def constant_time_compare(a: str, b: str) -> bool:
    """Compare two strings in constant time to prevent timing attacks."""
    return hmac.compare_digest(a.encode(), b.encode())


def hash_for_integrity(data: bytes) -> str:
    """SHA-256 hash for data integrity verification (not passwords)."""
    # Why: SHA-256 for integrity checks; use argon2/scrypt for passwords
    return hashlib.sha256(data).hexdigest()
```

### What NOT to Use

| Deprecated | Replacement | Why |
|---|---|---|
| `random.random()` | `secrets.token_*()` | `random` is not cryptographically secure |
| MD5 for anything | SHA-256+ for integrity, Argon2 for passwords | MD5 is collision-vulnerable |
| SHA-1 | SHA-256+ | SHA-1 has known collisions |
| DES / 3DES | AES-256-GCM | DES has insufficient key length |
| ECB mode | GCM or CBC with HMAC | ECB leaks data patterns |
| Custom crypto | `cryptography` library | Custom crypto is always broken |

---

## 9. Error Handling & Logging

**Why:** Unhandled errors leak stack info, DB queries, file paths, and library versions.
Errors should be generic to users, detailed in logs.

### Error Handling Principles

- **Never expose**: stack traces, DB error messages, file paths, library versions
- Use **custom error pages** with generic messages
- All error handling should **deny access by default**
- **Free allocated memory** when errors occur (context managers in Python)
- Log full error details **server-side only**
- Use **RFC 7807** Problem Details format for API errors
- Monitor **5xx error rates** — they indicate application bugs

### Logging Principles

- Implement all logging on a **trusted system**
- Log both **success and failure** of security events
- Log entries with untrusted data must **not execute as code** in log viewers
- **Restrict log access** to authorized individuals only
- Use a **centralized logging routine**
- **Never log**: sensitive data, session IDs, passwords, system details
- Log: input validation failures, auth attempts (especially failures), access control failures, tampering events, invalid/expired session tokens, all exceptions, admin functions, crypto module failures, TLS failures
- Use a **cryptographic hash** to validate log entry integrity

### Flask Global Error Handler

```python
# error_handler.py — global error handler for Flask REST API
import logging
import traceback
from flask import Flask, jsonify

app = Flask(__name__)
logger = logging.getLogger(__name__)


@app.errorhandler(Exception)
def handle_unexpected_error(error):
    # Why: log full traceback server-side for debugging
    logger.error("Unhandled exception: %s", traceback.format_exc())
    # Why: generic message — never expose internals
    return jsonify({"message": "An error occurred, please retry"}), 500


@app.errorhandler(404)
def handle_not_found(error):
    return jsonify({"message": "Resource not found"}), 404


@app.errorhandler(400)
def handle_bad_request(error):
    return jsonify({"message": "Invalid request"}), 400
```

### Secure Logging Configuration

```python
# logging_config.py — structured secure logging
import logging
import logging.handlers


def configure_secure_logging(app_name: str) -> logging.Logger:
    """Configure logging with rotation and secure defaults."""
    logger = logging.getLogger(app_name)
    logger.setLevel(logging.INFO)

    # Why: rotate logs to prevent disk exhaustion attacks
    handler = logging.handlers.RotatingFileHandler(
        f"/var/log/{app_name}/{app_name}.log",
        maxBytes=10 * 1024 * 1024,  # 10 MB
        backupCount=10,
    )
    # Why: structured format enables automated log analysis
    formatter = logging.Formatter(
        "%(asctime)s %(levelname)s %(name)s %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S%z",
    )
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    return logger


def log_security_event(logger: logging.Logger, event: str, **context) -> None:
    """Centralized security event logging."""
    # Why: centralized routine ensures consistent format and required fields
    safe_context = {k: str(v)[:500] for k, v in context.items()}
    logger.warning("SECURITY_EVENT: %s | %s", event, safe_context)
```

---

## 10. File Management & Uploads

**Why:** File uploads can deliver malware, overwrite files, cause XSS, enable RCE,
or fill storage (zip bombs). File paths can enable directory traversal.

### File Management Principles

- **Never** pass user-supplied data directly to dynamic include functions
- Require **authentication** before allowing file uploads
- **Allowlist** file types (by enterprise need, not by extension alone)
- Validate file type by **magic bytes/headers**, not extension
- **Never** use user-provided filenames; generate random names
- Store uploads **outside the webroot** with no execute permissions
- Use **index values** mapped to pre-defined paths — never pass raw paths
- Never send **absolute file paths** to the client
- Keep application files **read-only**
- **Scan** uploaded files for viruses/malware

### Python Implementation

```python
# file_upload.py — defense-in-depth secure file upload handler
from __future__ import annotations

import hashlib
import os
import uuid
from pathlib import Path

import magic  # pip install python-magic

# --- Configuration ---
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".png", ".jpg", ".jpeg"}
ALLOWED_MIMES = {
    "application/pdf", "image/png", "image/jpeg",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
}
UPLOAD_DIR = Path("/srv/uploads")  # Why: outside webroot


class UploadError(Exception):
    pass


def secure_upload(file_bytes: bytes, original_filename: str) -> Path:
    """Full defense-in-depth file upload handler."""

    # 1. Size limit
    if len(file_bytes) > MAX_FILE_SIZE:
        raise UploadError("File too large")

    # 2. Extension allowlist
    ext = Path(original_filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise UploadError(f"Extension not allowed: {ext}")

    # 3. Double-extension bypass check (e.g., .php.jpg)
    stem = Path(original_filename).stem.lower()
    for dangerous in (".php", ".exe", ".sh", ".bat", ".cmd", ".ps1", ".py", ".pl"):
        if dangerous in stem:
            raise UploadError("Suspicious double extension")

    # 4. Null byte check
    if "\x00" in original_filename:
        raise UploadError("Null byte in filename")

    # 5. MIME type validation via magic bytes (not Content-Type header)
    detected_mime = magic.from_buffer(file_bytes[:2048], mime=True)
    if detected_mime not in ALLOWED_MIMES:
        raise UploadError(f"MIME mismatch: got {detected_mime}")

    # 6. Generate random filename — never use user-provided name
    safe_name = f"{uuid.uuid4().hex}{ext}"
    dest = UPLOAD_DIR / safe_name

    # 7. Store outside webroot with minimal permissions
    dest.write_bytes(file_bytes)
    os.chmod(dest, 0o440)  # Why: read-only, no execute

    return dest
```

### Path Traversal Prevention

```python
# path_safe.py — prevent directory traversal attacks
from pathlib import Path

SAFE_BASE = Path("/srv/data").resolve()


def safe_resolve(user_path: str) -> Path:
    """Resolve user-provided path safely within allowed base directory."""
    resolved = (SAFE_BASE / user_path).resolve()
    # Why: resolve() canonicalizes ../ and symlinks, then we check containment
    if not str(resolved).startswith(str(SAFE_BASE)):
        raise ValueError("Path traversal detected")
    return resolved
```

### Storage Priority (most secure first)

1. **Different host** — full segregation from application server
2. **Outside webroot** — only accessible via application handler
3. **Inside webroot, write-only** — no read/execute unless explicitly allowed

---

## 11. Communication Security

**Why:** Unencrypted communication exposes credentials, session tokens, and sensitive data
to eavesdropping and man-in-the-middle attacks.

### Principles

- **TLS for all sensitive data** transmission — connections and discrete file encryption
- TLS certificates must be **valid**, correct domain, not expired, with intermediate certs
- Failed TLS connections must **never fall back** to insecure connections
- Use a **single standard TLS implementation** configured correctly
- Specify **character encodings** for all connections
- Filter **sensitive parameters** from HTTP Referer when linking to external sites
- Use TLS for **all external system connections** involving sensitive data

### Python Implementation

```python
# http_security.py — secure HTTP client and server patterns
import ssl
import urllib.request


def create_secure_ssl_context() -> ssl.SSLContext:
    """Create a strict SSL context for outbound connections."""
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_2  # Why: TLS 1.0/1.1 are deprecated
    ctx.verify_mode = ssl.CERT_REQUIRED
    ctx.check_hostname = True
    ctx.load_default_certs()
    return ctx


def secure_fetch(url: str) -> bytes:
    """Fetch URL with strict TLS verification."""
    ctx = create_secure_ssl_context()
    req = urllib.request.Request(url)
    with urllib.request.urlopen(req, context=ctx) as resp:
        return resp.read()
```

### URL Validation

```python
# url_validator.py — safe URL parsing for redirect and callback validation
from urllib.parse import urlparse


ALLOWED_HOSTS = {"example.com", "api.example.com"}


def validate_url(url: str) -> str:
    """Validate URL against allowlist using strict hostname comparison."""
    parsed = urlparse(url)
    # Why: naive substring checks (in, endswith) are bypassable
    # "evil-example.com".endswith("example.com") is True
    if parsed.hostname not in ALLOWED_HOSTS:
        raise ValueError(f"Disallowed host: {parsed.hostname}")
    if parsed.scheme not in ("https",):
        raise ValueError(f"Insecure scheme: {parsed.scheme}")
    return url
```

### Security Headers (Flask)

```python
# security_headers.py — response headers for defense-in-depth
@app.after_request
def add_security_headers(response):
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Content-Security-Policy"] = "default-src 'self'"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    # Why: remove server version header to prevent fingerprinting
    response.headers.pop("Server", None)
    return response
```

---

## 12. Database Security

**Why:** SQL injection remains one of the most exploited vulnerabilities.
Least-privilege access and parameterized queries are non-negotiable.

### Principles

- Use **strongly typed parameterized queries** — always
- Validate input AND encode output, addressing **metacharacters**
- Use **strongly typed variables**
- Use the **lowest possible privilege** for database access
- Use **secure, non-hardcoded credentials** for database connections
- Store connection strings in a **separate encrypted config file** on a trusted system
- Use **stored procedures** to abstract data access when appropriate
- **Close connections** as soon as possible
- Remove/change all **default admin passwords**
- Turn off all **unnecessary database functionality**
- Remove **default vendor content** (sample schemas)
- Use **different credentials** for each trust level (user, read-only, admin)

### Python Implementation

```python
# db_security.py — secure database access patterns
import sqlite3
from contextlib import contextmanager
from typing import Generator


@contextmanager
def secure_db_connection(db_path: str) -> Generator[sqlite3.Connection, None, None]:
    """Context manager for secure database access with auto-close."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    # Why: enable WAL mode for better concurrent read performance
    conn.execute("PRAGMA journal_mode=WAL")
    # Why: enforce foreign keys — disabled by default in SQLite
    conn.execute("PRAGMA foreign_keys=ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        # Why: close as soon as possible to release resources
        conn.close()


def safe_query(conn: sqlite3.Connection, user_id: str) -> dict | None:
    """Always parameterized query — never string interpolation."""
    row = conn.execute(
        "SELECT id, name, email FROM users WHERE id = ?",
        (user_id,),
    ).fetchone()
    return dict(row) if row else None
```

### SQLAlchemy with Parameterized Queries

```python
# db_sqlalchemy.py — ORM-level protection
from sqlalchemy import text
from sqlalchemy.orm import Session


def get_user_by_name(session: Session, name: str) -> list:
    # Why: text() with :param syntax ensures parameterization via the ORM
    result = session.execute(
        text("SELECT * FROM users WHERE name = :name"),
        {"name": name},
    )
    return result.fetchall()
```

---

## 13. Dependency & Supply Chain Security

**Why:** Third-party dependencies inherit their vulnerabilities into your application.
A single compromised transitive dependency can compromise everything.

### Principles

- Scan dependencies from **project inception** — not as an afterthought
- Pin **exact versions** in lock files; use hash verification
- Audit **transitive dependencies** — they carry the same risk
- Automate **CVE scanning** in CI/CD
- Review all third-party code and libraries for **enterprise necessity and safe functionality**
- Implement **safe updating** using encrypted channels
- Use **checksums or hashes** to verify integrity of libraries and executables

### Python Toolchain

```bash
# pip-audit — scan installed packages against known CVEs
pip install pip-audit
pip-audit

# Safety — check requirements files
pip install safety
safety check -r requirements.txt

# Dependabot / Renovate — automated PR-based updates (GitHub)
# Configure in .github/dependabot.yml

# Snyk — commercial scanner with free tier
# snyk test --file=requirements.txt
```

### Pre-Commit Hook for Dependency Scanning

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/pypa/pip-audit
    rev: v2.7.0
    hooks:
      - id: pip-audit
        args: ["--require-hashes", "--disable-pip"]
```

### Dependabot Configuration

```yaml
# .github/dependabot.yml — automated dependency updates
version: 2
updates:
  - package-ecosystem: "pip"
    directory: "/"
    schedule:
      interval: "weekly"
    open-pull-requests-limit: 10
    # Why: group minor/patch updates to reduce PR noise
    groups:
      minor-and-patch:
        update-types: ["minor", "patch"]
```

### Decision Matrix When Vulnerability Found

| Case | Action |
|---|---|
| Patched version exists | Update dependency, run tests, deploy |
| No patch, workaround exists | Apply workaround (disable feature, add input filter) |
| No patch, no workaround | Assess exploitability; swap library or accept risk with CRO approval |
| Transitive dependency | Act on direct dependency — upgrading it may pull fixed transitive |

### Supply Chain Attack Vectors

| Attack | Defense |
|---|---|
| Typosquatting (`requets` vs `requests`) | Pin exact names in requirements; review new deps |
| Compromised maintainer account | Use `--require-hashes` with pip; verify signatures |
| Malicious post-install scripts | `pip install --no-build-isolation` + review `setup.py` |
| Dependency confusion (internal vs public) | Use `--index-url` (not `--extra-index-url`) for private packages |

---

## 14. Package Release Security

**Why:** A compromised release pipeline can inject malicious code into every downstream consumer.
Reproducible, verifiable builds are essential.

### Release Pipeline Hardening

```yaml
# .github/workflows/release.yml — secure release workflow
name: Release
on:
  push:
    tags: ["v*"]

permissions:
  contents: read  # Why: least privilege — only what's needed

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0  # Why: required for setuptools-scm version derivation

      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Build
        run: |
          pip install build
          python -m build

      - name: Verify wheel contents
        run: |
          # Why: sdist inclusion != wheel inclusion; always verify explicitly
          unzip -l dist/*.whl

      - name: Publish to PyPI
        uses: pypa/gh-action-pypi-publish@release/v1
        with:
          # Why: trusted publisher — no long-lived API tokens stored in secrets
          # Configure at pypi.org/manage/project/.../settings/publishing/
          attestations: true
```

### Version Tagging

```bash
# Why: annotated tags (not lightweight) carry metadata for audit trail
git tag -a v1.2.3 -m "Release 1.2.3: description of changes"
git push origin v1.2.3
```

### Package Signing and Verification

```bash
# Verify downloaded package hashes
pip download --no-deps --require-hashes -r requirements.txt

# Generate hash for pinning
pip hash dist/mypackage-1.0.0.tar.gz
```

### Release Checklist

1. All CI checks pass (lint, type-check, security scan, tests)
2. Dependency audit clean (`pip-audit`, `safety`)
3. Changelog updated (towncrier or manual)
4. Version tag is annotated and signed
5. Build artifacts verified (`unzip -l *.whl`)
6. RC tested via TestPyPI before final release
7. Published via trusted publisher (no API tokens in env)

---

## 15. CI/CD Pipeline Security

**Why:** CI/CD pipelines have elevated privileges and access to production credentials.
A compromised pipeline = compromised production.

### Principles

- Use **least-privilege permissions** for all CI jobs
- **Never** print, log, or expose secrets in CI output
- Use **ephemeral credentials** where possible
- **Pin action versions** by SHA, not mutable tags
- Isolate **development environments** from production networks
- Use a **software change control system** for all code changes

### GitHub Actions Security

```yaml
# .github/workflows/ci.yml — hardened CI configuration
name: CI
on:
  push:
    branches: [main]
  pull_request:

permissions:
  contents: read  # Why: explicit least-privilege

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Install dependencies
        shell: bash -el {0}  # Why: login shell for conda activation if needed
        run: pip install -e ".[dev]"

      - name: Security scan
        run: |
          pip install bandit pip-audit
          bandit -r src/ -ll            # Why: catches eval, exec, pickle, hardcoded passwords
          pip-audit --strict            # Why: fails on any known CVE

      - name: Lint and type-check
        run: |
          ruff check src/ tests/
          mypy src/

      - name: Tests
        run: pytest tests/ -v
```

### Secrets in CI/CD

```yaml
# WRONG — secret visible in process listing and logs
- run: curl -H "Authorization: ${{ secrets.API_KEY }}" https://api.example.com

# RIGHT — use environment variable, never interpolate in shell command
- name: Call API
  env:
    API_KEY: ${{ secrets.API_KEY }}
  run: |
    # Why: env var not visible in process listing (vs command-line arg)
    curl -H "Authorization: $API_KEY" https://api.example.com
```

### CI Security Checklist

| Check | Tool | When |
|---|---|---|
| Static security analysis | `bandit` | Every commit |
| CVE scanning | `pip-audit`, `safety` | Every commit |
| Linting + formatting | `ruff` | Every commit |
| Type checking | `mypy` | Every commit |
| Secret detection | `detect-secrets` | Pre-commit + CI |
| SAST | `semgrep`, `CodeQL` | Every PR |
| Dependency updates | Dependabot/Renovate | Weekly |

---

## 16. System & Environment Configuration

**Why:** Misconfigured servers, frameworks, and environments are a common attack vector.
Default settings are rarely secure.

### Principles

- Ensure servers and frameworks run the **latest approved version** with all patches
- Turn off **directory listings**
- Restrict processes to **least privileges** possible
- When exceptions occur, **fail securely**
- Remove all **unnecessary functionality**, test code, and files before deployment
- Prevent disclosure of directory structure in **robots.txt**
- Define which **HTTP methods** (GET/POST) are allowed per endpoint
- Disable **unnecessary HTTP methods**
- Remove **unnecessary information** from HTTP response headers (OS, server version, framework)
- Security config should be **auditable** in human-readable form
- Implement an **asset management system** for all components
- **Isolate** development from production environments

### Python Environment Hardening

```python
# config.py — environment-specific secure configuration
import os
from dataclasses import dataclass


@dataclass(frozen=True)
class SecureConfig:
    """Immutable configuration loaded from environment."""
    debug: bool = False
    secret_key: str = ""
    database_url: str = ""
    allowed_hosts: tuple[str, ...] = ()

    @classmethod
    def from_env(cls) -> "SecureConfig":
        debug = os.environ.get("DEBUG", "false").lower() == "true"
        if debug and os.environ.get("ENV") == "production":
            # Why: fail-fast — DEBUG must never be True in production
            raise RuntimeError("DEBUG=true is forbidden in production")

        secret_key = os.environ.get("SECRET_KEY", "")
        if not secret_key or len(secret_key) < 32:
            raise RuntimeError("SECRET_KEY must be at least 32 characters")

        return cls(
            debug=debug,
            secret_key=secret_key,
            database_url=os.environ.get("DATABASE_URL", ""),
            allowed_hosts=tuple(os.environ.get("ALLOWED_HOSTS", "").split(",")),
        )
```

### pyproject.toml Security Tooling

```toml
# pyproject.toml — security tool configuration
[tool.bandit]
targets = ["src"]
exclude_dirs = ["tests"]
severity = "low"

[tool.ruff]
target-version = "py312"

[tool.ruff.lint]
select = [
    "E", "W",    # pycodestyle
    "F",          # pyflakes
    "S",          # flake8-bandit (security)
    "B",          # flake8-bugbear
    "C4",         # flake8-comprehensions
    "UP",         # pyupgrade
    "SIM",        # flake8-simplify
]

[tool.mypy]
strict = true
warn_return_any = true
warn_unused_configs = true
```

---

## 17. Memory & Resource Management

**Why:** Memory issues cause information leaks, crashes, and denial-of-service.
While Python's GC handles most cases, secrets and large data need explicit management.

### Principles

- Use **input and output controls** for untrusted data (length, type, range)
- Check **buffer boundaries** and protect against overflow in C extensions
- **Close resources explicitly** — don't rely on garbage collection
- Properly **free allocated memory** at all exit points
- **Overwrite sensitive data** in memory at function exit points
- Avoid **known vulnerable functions** (C extensions: `strcpy`, `sprintf`, etc.)

### Python Implementation

```python
# resource_management.py — explicit resource and secret cleanup
from contextlib import contextmanager
from typing import Generator


@contextmanager
def secure_secret(initial: bytes) -> Generator[bytearray, None, None]:
    """Context manager that zeros secret bytes on exit."""
    secret = bytearray(initial)
    try:
        yield secret
    finally:
        # Why: zeroing prevents secret extraction from memory dumps
        for i in range(len(secret)):
            secret[i] = 0


# Usage
with secure_secret(b"my-api-key-bytes") as key:
    # ... use key ...
    pass
# key is zeroed here, even if an exception occurred


# Why: always use context managers for file/network resources
# WRONG
f = open("data.txt")
data = f.read()
f.close()  # Never reached if read() raises

# RIGHT
with open("data.txt") as f:
    data = f.read()
# Closed automatically, even on exception
```

### Large Data Processing

```python
# streaming.py — process large files without loading into memory
def process_large_file(path: str, chunk_size: int = 8192) -> None:
    """Stream-process to avoid memory exhaustion (DoS vector)."""
    with open(path, "rb") as f:
        while chunk := f.read(chunk_size):
            process_chunk(chunk)
```

---

## 18. General Coding Practices

**Why:** These cross-cutting practices reduce the attack surface regardless of domain.

### Principles

- Use **tested, approved managed code** rather than creating new unmanaged code
- Use **built-in APIs** for OS tasks — never issue commands directly to the OS
- Use **checksums/hashes** to verify integrity of code, libraries, executables, and config files
- Use **locking or synchronization** to prevent race conditions
- **Protect shared variables** from inappropriate concurrent access
- **Explicitly initialize** all variables at declaration or before first use
- When running with elevated privileges, **raise late, drop early**
- **Do not pass** user-supplied data to dynamic execution functions (`eval`, `exec`, `importlib`)
- **Restrict** users from generating or altering code at runtime
- Review all **third-party code** for enterprise necessity and safe functionality
- Implement **safe updating** using encrypted channels

### Python-Specific Patterns

```python
# safe_patterns.py — cross-cutting secure coding patterns


# 1. Explicit initialization — never rely on implicit state
class RequestHandler:
    def __init__(self):
        self.user = None          # Why: explicit init prevents AttributeError info leaks
        self.authenticated = False
        self.permissions = frozenset()  # Why: immutable default


# 2. Integrity verification for downloaded artifacts
import hashlib


def verify_checksum(filepath: str, expected_sha256: str) -> bool:
    """Verify file integrity after download."""
    sha256 = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(8192):
            sha256.update(chunk)
    return sha256.hexdigest() == expected_sha256


# 3. Thread-safe shared state
import threading

_counter_lock = threading.Lock()
_counter = 0


def increment_counter() -> int:
    global _counter
    # Why: lock prevents race condition on shared mutable state
    with _counter_lock:
        _counter += 1
        return _counter


# 4. Privilege dropping pattern
import os


def run_with_minimal_privileges(task_fn):
    """Drop elevated privileges as soon as possible."""
    # Why: minimize window of elevated privilege
    original_uid = os.getuid()
    try:
        task_fn()  # Run with current privileges
    finally:
        if os.getuid() == 0:
            # Why: drop root as soon as task completes
            os.setuid(original_uid)
```

---

## 19. Email Handling Security

**Why:** Email is an identity vector. Incorrect handling enables account takeover,
user enumeration, and homoglyph spoofing attacks.

### Python Implementation

```python
# email_validator.py — secure email handling for identity systems
import re
import unicodedata
from typing import NamedTuple


class CanonicalEmail(NamedTuple):
    original: str    # Preserve for display/communication
    canonical: str   # Normalize for comparison/storage


# Why: simple structural check — don't use complex regex that rejects valid addresses
BASIC_EMAIL_RE = re.compile(r"^[^@\s]{1,63}@[^@\s]{1,253}$")
DOMAIN_RE = re.compile(r"^[a-zA-Z0-9.-]+$")


def validate_email(email: str) -> CanonicalEmail:
    """Validate and canonicalize email for identity use."""
    email = email.strip()

    if not BASIC_EMAIL_RE.match(email):
        raise ValueError("Invalid email format")

    local, _, domain = email.rpartition("@")

    # Why: dangerous chars could enable header injection
    dangerous = set('`\'";\x00')
    if dangerous & set(local):
        raise ValueError("Invalid characters in email local part")

    # Why: domain is case-insensitive per SMTP spec
    if not DOMAIN_RE.match(domain):
        raise ValueError("Invalid domain characters")

    # Why: normalize Unicode to prevent homoglyph attacks (Cyrillic 'a' vs Latin 'a')
    normalized_local = unicodedata.normalize("NFC", local)
    normalized_domain = domain.lower()

    canonical = f"{normalized_local}@{normalized_domain}"
    return CanonicalEmail(original=email, canonical=canonical)
```

### Anti-Enumeration

```python
# Why: same response for existing and non-existing accounts prevents enumeration
GENERIC_RESET_MSG = "If an account with that email exists, a reset link has been sent."

@app.route("/reset-password", methods=["POST"])
def reset_password():
    email = request.form["email"]
    user = find_user_by_email(email)
    if user:
        send_reset_email(user)
    # Why: identical response + constant-time prevents timing side-channel
    return jsonify({"message": GENERIC_RESET_MSG})
```

---

## 20. Automation & Toolchain

**Why:** Automated security checks catch issues before they reach production.
Run these in CI/CD for every commit.

### Pre-Commit Configuration

```yaml
# .pre-commit-config.yaml — comprehensive security-aware pre-commit
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.8.0
    hooks:
      - id: ruff
        args: [--fix]
      - id: ruff-format

  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.13.0
    hooks:
      - id: mypy
        additional_dependencies: [types-all]

  - repo: https://github.com/PyCQA/bandit
    rev: 1.8.0
    hooks:
      - id: bandit
        args: ["-r", "src/", "-ll"]

  - repo: https://github.com/Yelp/detect-secrets
    rev: v1.5.0
    hooks:
      - id: detect-secrets
        args: ["--baseline", ".secrets.baseline"]

  - repo: https://github.com/pypa/pip-audit
    rev: v2.7.0
    hooks:
      - id: pip-audit
        args: ["--require-hashes", "--disable-pip"]

  - repo: https://github.com/codespell-project/codespell
    rev: v2.3.0
    hooks:
      - id: codespell
```

### CI Security Pipeline

```bash
# ci_security.sh — security checks for CI/CD
#!/usr/bin/env bash
set -euo pipefail

echo "=== Static Security Analysis ==="
bandit -r src/ -ll                 # Python security linter

echo "=== Dependency CVE Scan ==="
pip-audit --strict                 # Fails on any known CVE
safety check -r requirements.txt   # Alternative CVE scanner

echo "=== Lint + Type Check ==="
ruff check src/ tests/             # Includes flake8-bandit rules
mypy src/                          # Type errors catch input/output bugs

echo "=== Secret Detection ==="
detect-secrets scan --baseline .secrets.baseline

echo "=== SAST ==="
semgrep --config=auto src/         # Custom rules for injection patterns
```

### Tool Summary

| Tool | Purpose | When to Run |
|---|---|---|
| `bandit` | Python security linter (eval, exec, pickle, shell=True, hardcoded passwords) | Every commit |
| `pip-audit` | CVE scanning for installed packages | Every commit |
| `safety` | Alternative CVE scanner | Every commit |
| `ruff` | Linting including `S` (security) rules | Every commit |
| `mypy` | Type checking — catches input/output contract bugs | Every commit |
| `semgrep` | Custom SAST rules for SQL/command injection | Every PR |
| `CodeQL` | GitHub-native SAST | Every PR |
| `detect-secrets` | Prevent secrets from entering version control | Pre-commit + CI |
| `pre-commit` | Run all above before code reaches remote | Pre-push |
| `Dependabot` / `Renovate` | Automated dependency updates | Weekly |

---

## Quick Reference: OWASP Checklist Coverage Map

This table maps OWASP Secure Coding Practices Checklist sections to the corresponding
sections in this reference, ensuring full coverage.

| OWASP Checklist Section | This Reference Section |
|---|---|
| 2.1 Input Validation | §1 Input Validation & Data Integrity |
| 2.2 Output Encoding | §3 Output Encoding |
| 2.3 Authentication & Password Management | §4 Authentication & Password Management |
| 2.4 Session Management | §5 Session Management |
| 2.5 Access Control | §6 Access Control |
| 2.6 Cryptographic Practices | §8 Cryptographic Practices |
| 2.7 Error Handling & Logging | §9 Error Handling & Logging |
| 2.8 Data Protection | §7 Secrets Management + §8 Cryptographic Practices |
| 2.9 Communication Security | §11 Communication Security |
| 2.10 System Configuration | §16 System & Environment Configuration |
| 2.11 Database Security | §12 Database Security |
| 2.12 File Management | §10 File Management & Uploads |
| 2.13 Memory Management | §17 Memory & Resource Management |
| 2.14 General Coding Practices | §18 General Coding Practices |
| — (Python-specific additions) | §2 Injection, §13 Dependencies, §14 Releases, §15 CI/CD, §19 Email, §20 Toolchain |

---

## References

- [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/)
- [OWASP Top 10 2021](https://owasp.org/Top10/)
- [OWASP Secure Coding Practices Quick Reference](https://owasp.org/www-project-secure-coding-practices-quick-reference-guide/)
- [CWE Top 25](https://cwe.mitre.org/top25/)
- [Python `secrets` module](https://docs.python.org/3/library/secrets.html)
- [Bandit — Python Security Linter](https://bandit.readthedocs.io/)
- [pip-audit](https://pypi.org/project/pip-audit/)
- [defusedxml](https://pypi.org/project/defusedxml/)
- [argon2-cffi](https://pypi.org/project/argon2-cffi/)
