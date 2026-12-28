---
type: Runbook
title: "Runbook: API & Application Security"
description: "OWASP Top 10:2025, OWASP API Top 10:2023, FastAPI security, rate limiting."
tags: [coding, python, api-security, fastapi, owasp]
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

# Stage 4 — API & Application Security

> **Time:** ~14 hours · **Prerequisites:** Stages 1–3 · **Iceberg quadrant:** AI-augmentable
> **Learning objective:** Apply the Stage 1 reflexes and Stage 3 runtime disciplines to APIs and web applications: walk OWASP Top 10:2025 and OWASP API Top 10:2023 category by category with concrete Python and FastAPI patterns.
> **Environment:** stdlib + `fastapi`, `pydantic`, `pyjwt`, `argon2-cffi`, `httpx`, `slowapi`. Conda env at the bottom.

---

## Why this stage matters

OWASP Top 10:2025 (the 2021 edition's successor, released in 2025) and OWASP API Security Top 10:2023 are the two consensus references for "what goes wrong on the wire." Together they cover ~90% of the bugs that become public CVEs in web-facing Python services. Knowing the categories by name and having a Python pattern per category is the working knowledge of an Expert Builder for application security.

Three concrete examples that motivate the stage:

1. **CVE-2022-29217 — PyJWT algorithm confusion.** A library called `jwt.decode(token, key)` *without* an explicit `algorithms=` list. The token's own `alg` header chose the algorithm. An attacker who has the public key (often public!) of an RS256 issuer forges an HS256 token using the public key as the HMAC secret; the verifier accepts it. This is the canonical *complete-mediation* failure (Saltzer 3) on JWT. The fix is one parameter: `algorithms=["RS256"]`.
2. **OWASP API1:2023 — Broken Object Level Authorization (BOLA).** A `GET /orders/{oid}` endpoint authenticates the user but does not check that the order belongs to them. The attacker increments the ID and walks out with another user's data. A test from Stage 2 plus a one-line ownership check on the endpoint eliminates the entire category.
3. **OWASP API3:2023 — BOPLA (Mass Assignment).** A `PATCH /users/me` endpoint accepts the request body into the same model used internally. An attacker submits `{"role": "admin"}`. The fix: separate `UserIn` (no `role` field) from `UserStored`.

The stage walks every OWASP category, but the underlying disciplines are the ones from Stage 1: typed boundaries, parameterized APIs, fail-closed defaults, narrow capabilities. Stage 4 is the application of those disciplines at the network boundary.

---

## Concept 1 — OWASP Top 10:2025 with Python anchors

OWASP Top 10:2025 was published in November 2025 with the renumbering from 2021. The list:

| ID | Category | Python anchor |
|---|---|---|
| **A01** | Broken Access Control (now also includes SSRF) | `Depends(current_user)`, ownership-aware queries, URL allow-lists |
| **A02** | Security Misconfiguration | Flask-Talisman / FastAPI middleware bundle / Django `SECURE_*` |
| **A03** | Software Supply Chain Failures (new) | Stage 6 |
| **A04** | Cryptographic Failures | Stage 1f (`secrets`, `argon2`, `pyca/cryptography`) |
| **A05** | Injection | Stage 1e (subprocess argv, parameterized SQL, autoescape) |
| **A06** | Insecure Design | Stage 5 (threat modeling, capability design) |
| **A07** | Authentication Failures | argon2 + lockout + MFA + WebAuthn |
| **A08** | Software & Data Integrity Failures | Stage 6 (signed releases, SLSA) |
| **A09** | Security Logging & Alerting Failures | Stage 3 (audit hooks, OTel security spans) |
| **A10** | Mishandling of Exceptional Conditions (new) | Stage 1c (narrow except, fail closed, no info disclosure) |

Two are new versus 2021 — A03 (Supply Chain Failures, formerly part of A06 Vulnerable Components) and A10 (Mishandling of Exceptional Conditions, lifted from various subcategories). Treat both as first-class.

The Top 10 is the *taxonomy*; the Python patterns are scattered across this curriculum. This stage focuses on the network-facing categories that don't have dedicated stages — A01, A02, A07.

---

## Concept 2 — OWASP API Top 10:2023 with FastAPI

The API Top 10 is API-specific; ten distinct categories with concrete Python patterns. We walk all ten with code.

### API1:2023 — Broken Object Level Authorization (BOLA)

The most common API CVE. Endpoints check authentication but not *ownership* of the requested object.

```python
# >>> Vulnerable
from fastapi import APIRouter, Depends, HTTPException
router = APIRouter()

@router.get("/orders/{oid}")
def get_order_bad(oid: int, user=Depends(current_user)):
    return db.get_order(oid)        # ← no ownership check
```

```python
# >>> Safe — ownership-aware query, 404 (not 403) on miss-or-mismatch
@router.get("/orders/{oid}")
def get_order(oid: int, user=Depends(current_user)):
    o = db.get_order(oid, owner_id=user.id)    # filter at the data layer
    if o is None:
        raise HTTPException(404)              # 404 — never 403; no oracle
    return o
```

Two crucial details:
1. **Ownership check at the data layer**, not the controller. `get_order(oid, owner_id=...)` filters by both; the SQL `WHERE id = :oid AND user_id = :uid` returns nothing if either fails.
2. **404 not 403** — Stage 1c covered this; reinforced here. A 403 reveals the resource exists.

Stage 2's negative-authz tests are the test pattern. Add one mechanically per endpoint.

### API2:2023 — Broken Authentication

JWT hardening is the single biggest lever (covered fully in Concept 5). Plus: argon2 password hashing (Stage 1f), per-account lockout, MFA (Concept 6).

```python
# >>> Account lockout — track failed attempts in Redis or the DB
from slowapi.util import get_remote_address
from slowapi import Limiter

limiter = Limiter(key_func=get_remote_address)

@app.post("/login")
@limiter.limit("5/minute")
def login(creds: LoginIn):
    user = db.find_user(creds.email)
    if user is None or not verify_password(user.password_hash, creds.password):
        # constant-time delay regardless of branch
        return generic_failure_response()
    if user.lockout_until and user.lockout_until > now():
        return generic_failure_response()
    return issue_token(user)
```

Both branches return the *same* generic response (timing-aware) so an attacker cannot distinguish "user not found" from "wrong password."

### API3:2023 — Broken Object Property Level Authorization (BOPLA)

Mass Assignment + Excessive Data Exposure. Stage 1b's two-model pattern (`UserIn` vs `UserOut`) is the structural fix.

```python
# >>> requires pydantic
from pydantic import BaseModel, ConfigDict, EmailStr, Field
from typing import Annotated, Literal

class UserIn(BaseModel):                # what the user may submit
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)
    name: Annotated[str, Field(min_length=1, max_length=100)]
    email: EmailStr
    # No `role`, `id`, `is_admin`, `password_hash`, `created_at`

class UserOut(BaseModel):               # what the server may return
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)
    id: int
    name: str
    email: EmailStr
    role: Literal["admin", "member", "guest"]
    # No `password_hash`, no internal fields

class UserStored(BaseModel):            # internal; never crosses the wire
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)
    id: int
    name: str
    email: EmailStr
    role: Literal["admin", "member", "guest"]
    password_hash: str
    created_at: int
```

Three models, three trust contexts. The compiler refuses to confuse them.

### API4:2023 — Unrestricted Resource Consumption

Stage 3 covered this in detail. For APIs specifically:
- Pagination caps (`limit ≤ 100`).
- Body size limits.
- Per-user rate limits.
- Per-call timeouts.
- Connection pool caps.

```python
class Pagination(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)
    limit: Annotated[int, Field(ge=1, le=100)] = 20
    offset: Annotated[int, Field(ge=0, le=10_000)] = 0
```

### API5:2023 — Broken Function Level Authorization (BFLA)

Privileged endpoints (admin actions) authorized by URL path or JS-hidden buttons rather than by role.

```python
# >>> Vulnerable
@app.delete("/admin/users/{uid}")
def delete_user(uid: int):
    db.users.delete(uid)            # No role check at all
```

```python
# >>> Safe — explicit role dependency on every privileged route
def require_role(role: str):
    def _dep(user=Depends(current_user)):
        if user.role != role:
            raise HTTPException(404)    # again, 404 not 403
        return user
    return _dep

@app.delete("/admin/users/{uid}")
def delete_user(uid: int, _admin=Depends(require_role("admin"))):
    db.users.delete(uid)
```

Better: a single `RoleRouter` that requires the role for every endpoint registered on it, so you can't *forget* to add the dependency.

```python
admin_router = APIRouter(dependencies=[Depends(require_role("admin"))])

@admin_router.delete("/users/{uid}")
def delete_user(uid: int):
    db.users.delete(uid)
```

The role check is now the router's invariant; every nested route inherits it.

### API6:2023 — Unrestricted Access to Sensitive enterprise Flows

The API works as designed but the *enterprise logic* enables abuse: bots scraping inventory, automated promo-code redemption, account-creation farms.

Defenses are layered: CAPTCHA on signup; device-fingerprint on checkout; per-user rate limits on refunds; behavioral telemetry that distinguishes humans from bots. None is purely structural; this category is fundamentally about telemetry + judgment.

### API7:2023 — Server-Side Request Forgery (SSRF)

A endpoint accepts a URL and fetches it server-side. Attacker supplies `http://169.254.169.254/latest/meta-data/` (AWS instance metadata) or `http://localhost:6379` (internal Redis).

```python
# >>> Safe — URL allow-list and IP rejection
import ipaddress
import socket
import urllib.parse

ALLOWED_HOSTS = {"public-api.example.com", "cdn.example.com"}

def safe_fetch(url: str) -> bytes:
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in ("https",):
        raise ValueError("only https allowed")
    if parsed.hostname not in ALLOWED_HOSTS:
        raise ValueError(f"host {parsed.hostname} not in allow-list")
    # Resolve to IP and reject private/link-local/loopback
    addr = socket.gethostbyname(parsed.hostname)
    ip = ipaddress.ip_address(addr)
    if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved:
        raise ValueError(f"resolved address {ip} is not public")
    # Fetch the resolved IP directly (not the hostname) to avoid DNS rebinding
    return httpx.get(f"https://{addr}{parsed.path}",
                     headers={"Host": parsed.hostname},
                     timeout=5).content
```

Three defenses: protocol allow-list, host allow-list, post-resolution IP check. The IP check is critical — `evil.com` could resolve to `<bind_host>`.

For high-assurance: use a separate egress proxy (e.g., AWS PrivateLink, an internal HTTP CONNECT proxy) that has the allow-list configured at the network layer.

### API8:2023 — Security Misconfiguration

Catch-all for: default credentials, debug mode in production, missing security headers, permissive CORS, exposed admin panels, enabled `TRACE`/`OPTIONS` methods.

```python
# >>> FastAPI hardening defaults
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.middleware.httpsredirect import HTTPSRedirectMiddleware

app = FastAPI(
    docs_url=None if os.getenv("ENV") == "prod" else "/docs",   # hide docs in prod
    redoc_url=None if os.getenv("ENV") == "prod" else "/redoc",
    debug=False,
)

app.add_middleware(HTTPSRedirectMiddleware)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["api.myco.com", "*.myco.com"])
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://app.myco.com"],     # explicit; never "*"
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
    max_age=600,
)
```

Plus security headers (Concept 7).

### API9:2023 — Improper Inventory Management

Old `/v1/` endpoints still live next to `/v3/`. Staging environments exposed to the internet. Undocumented internal endpoints.

The defenses are operational:
- Auto-generate the OpenAPI inventory from code (FastAPI does this for you).
- Track every public endpoint in a registry; deprecate explicitly.
- Block staging from public internet at the network layer.
- Schemathesis (Stage 2) tests the spec against the running service so undocumented routes get caught.

### API10:2023 — Unsafe Consumption of APIs

Treating responses from upstream APIs as trusted data. Same Pydantic discipline as inbound.

```python
# >>> Vulnerable
import httpx
result = httpx.get("https://api.partner.com/users").json()
db.users.insert(result["data"])     # whatever shape the partner returns goes to DB
```

```python
# >>> Safe — validate upstream responses with the same rigor as inbound
from pydantic import BaseModel, ConfigDict, ValidationError, Field
from typing import Annotated

class PartnerUser(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)
    id: int
    name: Annotated[str, Field(min_length=1, max_length=100)]
    email: str

class PartnerResponse(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)
    data: list[PartnerUser]

resp = httpx.get("https://api.partner.com/users", timeout=10).json()
parsed = PartnerResponse.model_validate(resp)
db.users.bulk_insert([u.model_dump() for u in parsed.data])
```

The boundary discipline from Stage 1b applies in *both* directions — every byte from outside your code is external, even if it's from a trusted partner.

---

## Concept 3 — Authorization models: RBAC, ABAC, ReBAC

Three models in increasing expressive power.

### RBAC — Role-Based Access Control

Users have roles; roles have permissions.

```python
ROLES = {
    "admin":  {"users:read", "users:write", "users:delete", "orders:read", "orders:write"},
    "member": {"orders:read", "orders:write"},
    "guest":  {"orders:read"},
}

def can(user, permission: str) -> bool:
    return permission in ROLES.get(user.role, set())

# Usage
if not can(user, "users:delete"):
    raise HTTPException(404)
```

Cheap, coarse, hard to express "Alice can edit her own order but not Bob's."

### ABAC — Attribute-Based Access Control

Permissions depend on attributes of the subject, the resource, and the environment.

```python
def can_edit_order(user, order, now=None) -> bool:
    if user.role == "admin":
        return True
    if order.user_id != user.id:
        return False
    if order.status != "draft":             # only drafts editable
        return False
    if (now or time.time()) - order.created_at > 86400:    # within 24h
        return False
    return True
```

ABAC scales to fine-grained policy but the rules drift across the codebase. Tools like **OPA** (Open Policy Agent) externalize the policy into Rego; **Cedar** does the same in a domain language.

### ReBAC — Relationship-Based Access Control

The Google Zanzibar model. Permissions follow relationships: "Alice can edit Doc1 because Alice is a member of Group1, and Group1 has edit access to Doc1." Tools: **OpenFGA**, **SpiceDB**, **AuthZed**.

ReBAC is the right model for shared-document, multi-tenant, or social applications where permissions are graph-shaped. For most internal services, RBAC + targeted ABAC is sufficient.

### Default deny

Whichever model you choose, the default is *deny*. Authorization checks return `False` when:
- The role is unknown.
- The attribute is missing.
- The relationship is not found.
- The policy service is down.

This is *fail-safe defaults* (Saltzer 2) at the authorization layer.

---

## Concept 4 — JWT hardening (CVE-2022-29217 deep dive)

JWT is heavily mis-used. The right way to use PyJWT is conservative — explicit algorithm, mandatory claims, separate keys for sign and verify.

### The vulnerable pattern

```python
# >>> Vulnerable — algorithm confusion
import jwt
claims = jwt.decode(token, key)         # which algorithm? Token chose for you.
```

If the token has `alg: HS256` and `key` is the RS256 *public* key, PyJWT (in older versions) treats the public key as an HMAC secret. Attacker who has the public key forges a valid HS256 token. CVE-2022-29217.

### The hardened pattern

```python
# >>> requires pyjwt
import jwt
claims = jwt.decode(
    token,
    public_key,
    algorithms=["RS256"],                       # explicit; defeats algorithm confusion
    audience="api.myco.com",                    # who issued for; defeats token reuse across services
    issuer="auth.myco.com",                     # who signed; defeats forged issuer
    options={"require": ["exp", "iat", "aud", "iss"]},  # mandatory claims
    leeway=30,                                  # 30s clock skew tolerance
)
```

Six properties:
1. **`algorithms=["RS256"]`** — explicit algorithm. Never rely on the token's `alg` header.
2. **`audience=...`** — verifies `aud` claim; rejects tokens issued for a different service.
3. **`issuer=...`** — verifies `iss` claim; rejects tokens signed by a different authority.
4. **`require=["exp", "iat", "aud", "iss"]`** — refuses tokens missing these claims; otherwise an attacker can mint a token without `exp` and have it valid forever.
5. **`leeway=30`** — small clock-skew tolerance; production clocks aren't perfectly aligned.
6. **Separate keys** for signing and verifying (RS256 / Ed25519 — asymmetric). HS256 (symmetric) is acceptable for single-tenant where the same service signs and verifies, but the symmetric secret cannot be safely shared between services.

### Key rotation

Verifiers maintain a map of `kid` (key ID) → public key. Tokens carry `kid` in the header; the verifier looks up the right key.

```python
KEYS = {
    "k-2026-01": load_pubkey("/etc/jwt/k-2026-01.pem"),
    "k-2026-04": load_pubkey("/etc/jwt/k-2026-04.pem"),
}

def decode(token: str) -> dict:
    header = jwt.get_unverified_header(token)
    kid = header.get("kid")
    if kid not in KEYS:
        raise jwt.InvalidKeyError("unknown kid")
    return jwt.decode(token, KEYS[kid],
                      algorithms=["RS256"],
                      audience="api.myco.com", issuer="auth.myco.com",
                      options={"require": ["exp", "iat", "aud", "iss"]})
```

Rotation: introduce the new `kid` (verifier accepts both); switch signing to the new key; remove the old `kid` after all tokens have expired.

### When not to use JWT

For session tokens between your own browser and your own server, a **server-side session** (random opaque ID, look up in Redis/DB) is simpler and more secure than JWT — invalidation is trivial (delete the row). JWT shines for *cross-service* auth where the verifier doesn't share a database with the issuer. Don't use JWT for everything.

---

## Concept 5 — MFA, WebAuthn, account lockout

### Per-account lockout

Stage 4 Concept 2 covered the response shape. The state lives in the DB:

```python
class UserStored(BaseModel):
    # ... other fields
    failed_attempts: int = 0
    lockout_until: int | None = None     # epoch seconds

LOCKOUT_THRESHOLD = 5
LOCKOUT_SECONDS = 15 * 60

def on_login_failure(user):
    user.failed_attempts += 1
    if user.failed_attempts >= LOCKOUT_THRESHOLD:
        user.lockout_until = int(time.time()) + LOCKOUT_SECONDS

def on_login_success(user):
    user.failed_attempts = 0
    user.lockout_until = None
```

Plus per-IP rate limiting via `slowapi` (above) so attackers can't burn through 1000 accounts at 5 attempts each.

### TOTP (RFC 6238)

```python
# >>> requires pyotp; conda install pyotp
import pyotp, secrets

# At enrollment
secret = pyotp.random_base32()              # 32 base32 chars; store encrypted

# Generate a provisioning URI for QR codes
uri = pyotp.totp.TOTP(secret).provisioning_uri(
    name="alice@example.com", issuer_name="MyApp",
)

# At login
totp = pyotp.TOTP(secret)
if not totp.verify(submitted_code, valid_window=1):     # ±30s tolerance
    raise AuthError("bad code")
```

Store TOTP secrets encrypted at rest (Fernet from Stage 1f). After the user successfully enrolls, generate **backup codes** — one-time-use strings that bypass TOTP for emergencies; store them hashed (argon2) and burn them on first use.

### WebAuthn / Passkeys

WebAuthn (passkeys) is the modern standard. Phishing-resistant, hardware-backed, no shared secret.

```python
# >>> requires webauthn library; conda install webauthn (or pip install webauthn)
from webauthn import generate_registration_options, verify_registration_response
# ... full flow has registration + authentication; library handles the WebAuthn protocol.
```

For new applications, prefer WebAuthn over TOTP. TOTP remains a sensible second factor for users without WebAuthn-capable devices.

### MFA enrollment friction

The single biggest barrier to MFA adoption is *enrollment friction*. Make enrollment a 30-second flow during signup; let users add a backup factor later. MFA-enrolled-percent is a useful metric to track.

---

## Concept 6 — Framework hardening defaults

Each framework has a "secure defaults bundle" that gets you 80% there.

### FastAPI / Starlette

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.middleware.httpsredirect import HTTPSRedirectMiddleware

app = FastAPI(debug=False, docs_url=None if PROD else "/docs")
app.add_middleware(HTTPSRedirectMiddleware)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["api.myco.com"])
app.add_middleware(CORSMiddleware, allow_origins=["https://app.myco.com"],
                   allow_credentials=True, allow_methods=["GET","POST","PUT","PATCH","DELETE"],
                   allow_headers=["Authorization", "Content-Type"], max_age=600)
```

### Flask + Flask-Talisman

```python
# >>> requires flask-talisman
from flask import Flask
from flask_talisman import Talisman

app = Flask(__name__)
csp = {
    "default-src": "'self'",
    "img-src": ["'self'", "data:", "https://cdn.myco.com"],
    "script-src": "'self'",
    "style-src": "'self'",
    "connect-src": "'self'",
    "frame-ancestors": "'none'",
}
Talisman(
    app,
    content_security_policy=csp,
    content_security_policy_nonce_in=["script-src"],
    force_https=True,
    strict_transport_security=True,
    strict_transport_security_max_age=63072000,    # 2 years
    strict_transport_security_include_subdomains=True,
    strict_transport_security_preload=True,
    session_cookie_secure=True,
    session_cookie_http_only=True,
    referrer_policy="strict-origin-when-cross-origin",
)
```

### Django

```python
# settings/production.py
DEBUG = False
SECURE_SSL_REDIRECT = True
SECURE_HSTS_SECONDS = 63072000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
X_FRAME_OPTIONS = "DENY"
ALLOWED_HOSTS = ["api.myco.com"]
```

Django ships its security middleware on by default; the settings above turn it from "ready" to "strict."

---

## Concept 7 — Security headers

The headers every HTTP response should carry, and what each defeats:

| Header | Value (typical) | Defeats |
|---|---|---|
| `Strict-Transport-Security` | `max-age=63072000; includeSubDomains; preload` | TLS downgrade; HTTP-as-default |
| `Content-Security-Policy` | `default-src 'self'; …` | XSS, click-jacking, exfiltration |
| `X-Content-Type-Options` | `nosniff` | MIME-type confusion |
| `Referrer-Policy` | `strict-origin-when-cross-origin` | Referer leakage to third parties |
| `Permissions-Policy` | `camera=(), microphone=()` | Unwanted feature use |
| `X-Frame-Options` | `DENY` (or CSP `frame-ancestors`) | Click-jacking |
| `Cross-Origin-Opener-Policy` | `same-origin` | Cross-origin window leakage |
| `Cross-Origin-Resource-Policy` | `same-origin` | Cross-origin resource read |
| `Cache-Control` | `no-store` for sensitive responses | Stale auth pages in shared caches |
| `Set-Cookie` | `Secure; HttpOnly; SameSite=Strict` | Session theft, CSRF |

**CSP** (Content-Security-Policy) deserves its own week of study — it's the strongest XSS defense available. Start with `default-src 'self'` and tighten from there. Use the `Report-Only` variant first to gather violations without breaking pages.

### Verify with `securityheaders.com` or `Mozilla Observatory`

After deploying, point both at your production URL. They grade A through F based on header presence and CSP strictness. Aim for A/A+; F is "you have no headers."

---

## Anti-pattern ↔ Safe-pattern catalog

### Pair 1 — JWT without `algorithms=` (CVE-2022-29217)

```python
# Noncompliant
jwt.decode(token, key)
```

```python
# Compliant
jwt.decode(token, key, algorithms=["RS256"], audience="...", issuer="...")
```

### Pair 2 — Same model for input/output (BOPLA, CWE-915, CWE-213)

```python
# Noncompliant
@app.post("/users")
def create(user: User) -> User: ...
```

```python
# Compliant
@app.post("/users")
def create(payload: UserIn) -> UserOut: ...
```

### Pair 3 — Object access without ownership check (BOLA, CWE-639)

```python
# Noncompliant
@app.get("/orders/{oid}")
def get(oid: int, user=Depends(current_user)):
    return db.get_order(oid)
```

```python
# Compliant
@app.get("/orders/{oid}")
def get(oid: int, user=Depends(current_user)):
    o = db.get_order(oid, owner_id=user.id)
    if o is None: raise HTTPException(404)
    return o
```

### Pair 4 — Permissive CORS (CWE-942)

```python
# Noncompliant
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True)
```

```python
# Compliant
app.add_middleware(CORSMiddleware,
                   allow_origins=["https://app.myco.com"],
                   allow_credentials=True,
                   allow_methods=["GET","POST","PUT","PATCH","DELETE"])
```

### Pair 5 — Admin route without role check (BFLA)

```python
# Noncompliant
@app.delete("/admin/users/{uid}")
def delete(uid: int): ...
```

```python
# Compliant
admin = APIRouter(dependencies=[Depends(require_role("admin"))])
@admin.delete("/users/{uid}")
def delete(uid: int): ...
```

### Pair 6 — SSRF without allow-list (CWE-918, OWASP API7)

```python
# Noncompliant
@app.post("/fetch")
def fetch(url: str):
    return httpx.get(url).text
```

```python
# Compliant
@app.post("/fetch")
def fetch(url: str):
    return safe_fetch(url)              # allow-list + IP check
```

### Pair 7 — Login without lockout / rate limit

```python
# Noncompliant
@app.post("/login")
def login(creds: LoginIn): ...
```

```python
# Compliant
@app.post("/login")
@limiter.limit("5/minute")
def login(creds: LoginIn):
    if user.lockout_until and user.lockout_until > now():
        return generic_failure_response()
    ...
```

### Pair 8 — Verbose error response (CWE-209)

```python
# Noncompliant
@app.exception_handler(Exception)
def handler(req, exc): return {"error": str(exc), "trace": traceback.format_exc()}
```

```python
# Compliant
@app.exception_handler(Exception)
def handler(req, exc):
    incident_id = uuid.uuid4().hex
    log.exception("unhandled", extra={"incident_id": incident_id})
    return {"detail": "internal error", "incident_id": incident_id}
```

---

## Try-it-yourself prompts

```python
# 1. Predict the JWT outcome with explicit RS256
import jwt
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization

priv = rsa.generate_private_key(65537, 2048)
priv_pem = priv.private_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PrivateFormat.PKCS8,
    encryption_algorithm=serialization.NoEncryption())
pub_pem = priv.public_key().public_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PublicFormat.SubjectPublicKeyInfo)

# Attacker forges HS256 with public key as secret
forged = jwt.encode({"sub": "alice"}, pub_pem, algorithm="HS256")

# Predict: does this raise? Which exception?
try:
    jwt.decode(forged, pub_pem, algorithms=["RS256"])
except Exception as e:
    print(type(e).__name__)
```

```python
# 2. Predict CORS response shape
import httpx
# Suppose your FastAPI app has allow_origins=["https://app.myco.com"]
# What does an OPTIONS preflight from https://attacker.com get?
# (Conceptual; predict the Access-Control-Allow-Origin header.)
```

```python
# 3. Predict BOPLA outcome
from pydantic import BaseModel, ConfigDict
class UserIn(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    name: str
try:
    UserIn.model_validate({"name": "alice", "is_admin": True})
except Exception as e:
    print(type(e).__name__)
```

(Answers: 1 → `InvalidSignatureError` (the public key is not the signing key for RS256). 2 → No `Access-Control-Allow-Origin` for `https://attacker.com`; the browser blocks the cross-origin request. 3 → `ValidationError` (extra_forbidden).)

---

## Hands-on lab — harden a 4-route FastAPI app

**Goal.** Take a small FastAPI app with `/login`, `/orders/{oid}`, `/admin/users/{uid}`, `/fetch?url=`. Apply Stage 4 disciplines:
1. Login: argon2 + per-IP rate limit + per-account lockout + generic error response.
2. Orders: ownership-aware query + 404 not 403.
3. Admin: require-role dependency on the router.
4. Fetch: SSRF allow-list + post-resolution IP check + timeout.
5. Hardened middleware bundle: HTTPSRedirect + TrustedHost + CORS allow-list + security headers.
6. Custom exception handler with incident IDs (no stack traces in responses).
7. Property tests from Stage 2: negative-authz tests for `/orders/{oid}` and `/admin/...`.

**Time:** ~90 minutes.

### Verification

```bash
$ pytest -q tests/api/
# all negative-authz tests pass

$ curl -i https://localhost/orders/9999 -H "Authorization: Bearer $ALICE"
# >>> HTTP/2 404
# >>> {"detail": "not found"}

$ curl -i https://localhost/admin/users/1 -H "Authorization: Bearer $MEMBER"
# >>> HTTP/2 404

$ curl -i https://localhost/fetch?url=http://169.254.169.254/
# >>> HTTP/2 400
# >>> {"detail": "host not in allow-list"}

# Security headers check (use Mozilla Observatory or curl -I)
$ curl -sI https://localhost/orders/1 | grep -E "Strict-Transport|Content-Security|X-Frame"
```

The artifact: drop into `conda-helpers/security/fastapi_hardened.py` — a tiny module exporting `harden(app, *, allowed_hosts, allowed_origins)` that bundles the middleware + exception handlers + headers in one call. Reused on every new FastAPI service.

---

## Tools used in this stage

| Tool | Purpose | Install | Catches | Misses | Docs |
|---|---|---|---|---|---|
| `fastapi` | Modern API framework | `conda install fastapi` | per-route deps, OpenAPI | nothing automatically — discipline | fastapi.tiangolo.com |
| `flask-talisman` | Flask security headers | `conda install flask-talisman` | missing security headers | logic bugs | github.com/wntrblm/flask-talisman |
| `pyjwt` | JWT signing + verification | `conda install pyjwt` | expired/wrong-issuer tokens | misuse (must pass `algorithms=`) | pyjwt.readthedocs.io |
| `pyotp` | TOTP (RFC 6238) | `conda install pyotp` | enrollment + verification | nothing on its own | pyauth.github.io/pyotp |
| `webauthn` | Passkeys / WebAuthn | `pip install webauthn` | phishing-resistant auth | needs HTTPS & user-verification UX | github.com/duo-labs/py_webauthn |
| `slowapi` | Rate limiting | `conda install slowapi` | brute-force, scraping | distributed attackers | github.com/laurentS/slowapi |
| `schemathesis` | API property testing from OpenAPI | `conda install schemathesis` | inventory drift, contract bugs | semantics | schemathesis.readthedocs.io |
| Mozilla Observatory | External header check | web service | missing/weak security headers | application-level bugs | observatory.mozilla.org |
| `securityheaders.com` | External header check | web service | as above | as above | securityheaders.com |

---

## References

- OWASP Top 10:2025: `owasp.org/Top10/2025/`
- OWASP API Security Top 10:2023: `owasp.org/API-Security/editions/2023/en/0x11-t10/`
- OWASP ASVS 5.0: `owasp.org/www-project-application-security-verification-standard/`
- OWASP Cheat Sheet — REST Security: `cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html`
- OWASP Cheat Sheet — JSON Web Token: `cheatsheetseries.owasp.org/cheatsheets/JSON_Web_Token_for_Java_Cheat_Sheet.html`
- OWASP Cheat Sheet — Session Management: `cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html`
- OWASP Cheat Sheet — Authentication: `cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html`
- OWASP Cheat Sheet — Multifactor Authentication: `cheatsheetseries.owasp.org/cheatsheets/Multifactor_Authentication_Cheat_Sheet.html`
- OWASP Cheat Sheet — Content Security Policy: `cheatsheetseries.owasp.org/cheatsheets/Content_Security_Policy_Cheat_Sheet.html`
- OWASP Cheat Sheet — Server-Side Request Forgery: `cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html`
- CVE-2022-29217 details: `github.com/jpadilla/pyjwt/security/advisories/GHSA-ffqj-6fqr-9h24`
- PyJWT documentation: `pyjwt.readthedocs.io`
- FastAPI security tutorial: `fastapi.tiangolo.com/tutorial/security/`
- Flask-Talisman: `github.com/wntrblm/flask-talisman`
- Django security middleware: `docs.djangoproject.com/en/stable/ref/middleware/#module-django.middleware.security`
- WebAuthn spec: `w3.org/TR/webauthn-3/`
- Passkeys: `passkeys.dev`
- Mozilla Observatory: `observatory.mozilla.org`
- Real Python — *FastAPI tutorials*: `realpython.com/tutorials/fastapi/`

---

## Connections

- **Back to Stage 1** — every defensive Python pattern surfaces in API code.
- **Back to Stage 2** — negative-authz tests are the test pattern for BOLA/BFLA.
- **Back to Stage 3** — the runtime disciplines (audit hooks, OTel, timeouts, fail-closed) feed the API hardening.
- **Forward to Stage 5** — threat modeling formalizes the OWASP categories per component.
- **Forward to Stage 6** — supply-chain security covers A03 and A08 of the 2025 Top 10.
- **Forward to Stage 7** — coordinated disclosure is what you do when one of these CVE classes lands in your code.

---

## Self-check

1. What is the structural fix for OWASP API3:2023 (BOPLA)?
2. Why prefer 404 over 403 on authorization failure?
3. What does `algorithms=["RS256"]` defend against in `jwt.decode`?
4. When is RBAC sufficient and when do you need ABAC or ReBAC?
5. Name three security headers and what each defeats.
6. Why is `allow_origins=["*"]` with `allow_credentials=True` particularly bad?
7. What is the difference between authentication and authorization in API security?
8. Why must SSRF defenses include a post-DNS-resolution IP check?

<details>
<summary>Answers</summary>

1. Separate input and output Pydantic models with `extra="forbid"` and `frozen=True`. Internal storage gets a third model. The compiler refuses to confuse them; attackers can't smuggle properties past validation.
2. 403 confirms the resource exists and the user lacks permission — an oracle attackers use to enumerate IDs. 404 is ambiguous between "doesn't exist" and "you can't see it"; preserves confidentiality of existence.
3. Algorithm confusion (CVE-2022-29217). Without explicit `algorithms`, the token's `alg` header chooses; an attacker who knows the public key can forge HS256 tokens using the public key as the HMAC secret.
4. RBAC for coarse role/permission mapping (admin/member/guest); ABAC when permissions depend on resource attributes (only the owner can edit; only during enterprise hours); ReBAC when permissions follow a graph of relationships (Zanzibar-style — Alice can view Doc1 because she's in Group2 which has access).
5. (a) HSTS — TLS downgrade. (b) CSP — XSS, exfiltration, click-jacking. (c) X-Content-Type-Options nosniff — MIME confusion. (d) X-Frame-Options DENY — click-jacking. (e) Referrer-Policy — referrer leakage. Pick three.
6. The browser's CORS spec forbids that combination — `Access-Control-Allow-Credentials: true` requires an explicit, non-wildcard origin. Setting `*` with credentials means *every* origin can read responses authenticated with the user's cookies. CSRF-on-steroids.
7. Authentication = "who are you?" (verifying identity). Authorization = "what can you do?" (verifying permission). API1 (BOLA) is an authorization failure even when authentication succeeds — the user is correctly identified but the system fails to check what they're allowed to access.
8. The hostname in the URL might resolve to a private IP. `evil.com` could resolve to `<bind_host>` (DNS rebinding). Hostname allow-list alone is insufficient; resolve to IP, reject private/loopback/link-local, then connect to the *resolved* IP (or use a network-layer egress proxy).

</details>

---

## Lesson → / For future → / Automate it → / Watch out for → / Post-mortem →

- **Lesson →** API security is the OWASP Top 10 + API Top 10 walked one category at a time. Each category has a Python pattern; each pattern has a test (Stage 2); each pattern has a static check (Stage 1h). Mechanical, not heroic.
- **For future →** every new FastAPI / Flask / Django service is created from a hardened scaffold (`conda-helpers/security/fastapi_hardened.py`) that wires the middleware bundle, exception handlers, security headers, and example negative-authz tests on day one.
- **Automate it →** Schemathesis on every PR; Mozilla Observatory weekly cron on staging URLs; pre-commit refuses any new `verify=False`, `allow_origins=["*"]`, or `jwt.decode(...)` without `algorithms=`. Bandit / Ruff / Semgrep enforce the patterns.
- **Utility improvement →** `conda-helpers/security/fastapi_hardened.py` (the lab artifact) plus `conda-helpers/security/jwt_helpers.py` (a wrapper around `jwt.decode` that requires `algorithms=` and `audience=` or refuses to call) — two small durable modules.
- **Watch out for →** "we'll fix the CORS / CSP later" — both are write-once, deploy-once concerns; they don't get fixed in a future sprint. Set them strict from day one; loosen only with a documented reason.
- **Post-mortem →** for every API CVE you read, name (a) the OWASP category, (b) the Python pattern that would have prevented it, (c) the test from Stage 2 that would have caught it. The corpus reveals which categories your codebase is most exposed to.

---

**Docs →** Store this stage at `docs/learning/security/05-stage4-api-and-application-security.md`. Cross-link from `00-master-index.md`.

---

**Next:** [`06-stage5-threat-modeling-and-architecture.md`](./06-stage5-threat-modeling-and-architecture.md) — Threat Modeling & Architecture.
