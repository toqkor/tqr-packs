---
type: Runbook
title: "Runbook: Threat Modeling & Architecture"
description: "Component-level STRIDE, PASTA, trust boundary analysis, and mitigation matrices."
tags: [coding, security, threat-modeling, stride, architecture]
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

# Stage 5 — Threat Modeling & Architecture

> **Time:** ~10 hours · **Prerequisites:** Stages 1–4 · **Iceberg quadrant:** AI-resistant
> **Learning objective:** Apply STRIDE, LINDDUN, and PASTA to your own components; design capability-narrow APIs and invariant-first data; document threat models as living artifacts that travel with code.
> **Environment:** stdlib only; pencils useful; `pytm` optional for threat-model-as-code.

---

## Why this stage matters

Stages 1–4 produced *defenses*. Stage 5 is about *deciding which defenses you need*. Defenses without a threat model are either over-engineered (a tax on every change) or wrong (you defended against the wrong attacker). The threat model is the spec for security — the document that says "these are the attackers we care about, these are the assets, these are the boundaries, these are the controls."

This is the *AI-resistant* core of your security leadership. AI is excellent at writing the defensive code in Stages 1–4; AI is mediocre at deciding *what to defend*. Threat modeling is judgment under uncertainty: you have an architecture, you have ambiguous adversaries, you have finite engineering budget, and you must rank threats and pick controls. That ranking is the durable value.

Three concrete payoffs:

1. **STRIDE per component** — given any new component crossing a trust boundary, fill the 6×N STRIDE table; the empty cells *are* your gaps. This is the highest-leverage 30 minutes you can spend on any new design.
2. **Capability-based design** — pass `ReadOnlyView`, not `Session`. The *function signature* becomes the security boundary. Type confusion can no longer cause privilege escalation because the type is narrow.
3. **Invariant-first design** — every class declares its invariant in `__post_init__` or `model_validator(mode="after")`. Once constructed, the invariant cannot be violated. Stages 1a and 1b previewed this; here it's the core architectural pattern.

The artifact this stage produces is one or more `docs/threat-models/<component>.md` files in your repos, reviewed quarterly.

---

## Concept 1 — Threat modeling, from cheap to thorough

Three established methodologies, in increasing depth and cost.

| Method | Lens | Depth | Cost | When |
|---|---|---|---|---|
| **STRIDE** | Per-component, per-threat-category | Medium | ~1 hour per component | Default — every new component |
| **LINDDUN** | Privacy-focused; STRIDE for personal data | Medium | ~1 hour per component | Any system handling PII |
| **PASTA** | 7 stages, enterprise-aligned, risk-centric | Deep | Days | Tier-1 systems; major architecture changes |

**Don't pick one.** Use STRIDE by default; add LINDDUN when personal data is involved; reach for PASTA on systems where enterprise risk needs explicit ranking (financial, regulated, safety-critical).

The threat model is a *living document*: written when the component is designed, reviewed quarterly, updated on every architectural change.

---

## Concept 2 — STRIDE per component (worked example)

STRIDE enumerates six threat categories: **S**poofing, **T**ampering, **R**epudiation, **I**nformation disclosure, **D**enial of service, **E**levation of privilege. For each component crossing a trust boundary, fill a row × column table.

### The template

```markdown
# Threat model: <component name>
Last reviewed: 2026-MM-DD
Owner: @handle
Risk rating (L/M/H):

## 1. Scope
- **In scope:** <files, processes, data classes>
- **Out of scope:** <upstream / downstream dependencies>
- **Assumptions:** <e.g., TLS terminated upstream; DB on private network only>

## 2. Assets
| Asset | Classification | Location |
|---|---|---|
| User credentials | Restricted | DB users.password_hash |
| Session tokens | Confidential | Redis (TTL 1h) |
| Audit log | Internal | Append-only log + S3 |

## 3. Trust boundaries
| From | To | Boundary | Authentication | Authorization |
|---|---|---|---|---|
| Internet | API gateway | TLS termination | JWT (RS256, audience-checked) | RBAC by role |
| API gateway | Service | mTLS within VPC | Service identity | None (trusted) |
| Service | DB | mTLS | DB credentials in Vault | per-table grants |

## 4. Data flow diagram
(ASCII or link to PNG)

## 5. STRIDE per component
| Component | S | T | R | I | D | E |
|---|---|---|---|---|---|---|
| Auth | … | … | … | … | … | … |
| Orders API | … | … | … | … | … | … |
| Order DB | … | … | … | … | … | … |

For each cell: threat → mitigation → verifying control (test from Stage 2 / lint rule from Stage 1h / runtime span from Stage 3).

## 6. LINDDUN (if personal data)

## 7. Residual risk
- Accepted: <list>
- Tracked: <issue links>

## 8. Review cadence
Quarterly + on every architectural change.
```

### A worked example: `OrderService`

A small service with three components: an API gateway, the service itself, and a database.

```markdown
# Threat model: OrderService
Last reviewed: 2026-05-06
Owner: @maintainer
Risk rating: M

## 1. Scope
- In scope: src/order_service/, the OrderService FastAPI app
- Out of scope: API gateway TLS termination, payment processor
- Assumptions: TLS terminated at gateway; service-to-DB on private network

## 2. Assets
| Asset | Classification | Location |
|---|---|---|
| Order rows | Confidential | Postgres orders table |
| User IDs | Internal | Orders.user_id FK |
| Audit log | Internal | structlog → CloudWatch |

## 3. Trust boundaries
| From | To | Boundary | Auth | Authz |
|---|---|---|---|---|
| Internet | Gateway | TLS | None | None |
| Gateway | OrderService | JWT (RS256) | JWT.aud,iss | RBAC role check |
| OrderService | Postgres | mTLS within VPC | DB cred (Vault) | Row-level: orders.user_id = $USER |
```

### STRIDE per component (the heart of the document)

| Component | **S**poofing | **T**ampering | **R**epudiation | **I**nformation disclosure | **D**enial of service | **E**levation of privilege |
|---|---|---|---|---|---|---|
| **OrderService** | JWT forgery (CVE-2022-29217 class) → mitigation: explicit `algorithms=["RS256"]`, audience+issuer verification → verified by: regression test in `tests/regression/test_jwt_alg_confusion.py` | Order tampering via PATCH → mitigation: ownership check on every endpoint, server-side `updated_by` field → verified by: negative-authz test for cross-user PATCH | Admin actions not logged → mitigation: structlog event on every admin route + OTel span with `authz.outcome` → verified by: integration test asserts log line emitted | Leaked stack traces in 5xx → mitigation: incident_id pattern from Stage 1c → verified by: test asserts response body contains no `Traceback` | Unbounded queries → mitigation: Pagination model with `limit ≤ 100`; httpx timeout 5s; per-user rate limit 10/sec → verified by: load test, schemathesis | Privilege escalation via mass assignment → mitigation: `UserIn`/`UserOut`/`UserStored` separation, `extra="forbid"` → verified by: property test asserts unknown fields rejected |
| **Postgres** | Stolen DB cred → mitigation: short-lived Vault dynamic credentials, credential rotation 24h → verified by: cred-rotation runbook tabletop | Direct row tampering → mitigation: `WHERE user_id = $authenticated_user` on every query; row-level security policies → verified by: SQL audit | Unsigned writes → mitigation: append-only audit table with hash-chain → verified by: hash-chain integrity script in cron | Backup file leak → mitigation: backups encrypted at rest with KMS, encrypted in transit, IAM access logs → verified by: quarterly access review | Connection exhaustion → mitigation: PgBouncer pool with `max_connections=100`; query timeout `statement_timeout=10s` → verified by: load test | Privileged DB role exposure → mitigation: service uses limited role; admin role rotated separately → verified by: `\du` audit |

Filling this table for a single service takes ~1 hour. Empty cells are your gaps; document each as either *accepted* or *tracked*. Tracked goes into your project board.

### Where the rows come from — the data flow diagram first

Before the STRIDE table, draw the data flow diagram (DFD). Trust boundaries become your row labels; data flows become threats to enumerate. A 30-minute DFD on a whiteboard plus a 30-minute STRIDE pass is the BSSN-aligned threat model.

```
+--------+    HTTPS    +-----------+    JWT    +----------------+    mTLS    +-----------+
| Client | --------->  |  Gateway  | --------> |  OrderService  | --------->  | Postgres  |
+--------+             +-----------+           +----------------+            +-----------+
                              ^                       |                            ^
                              | TLS termination       v                            |
                                              +---------------+                    |
                                              | structlog →   |                    |
                                              | CloudWatch    |                    |
                                              +---------------+                    |
```

Three boundaries on this diagram:
1. Internet ↔ Gateway (TLS)
2. Gateway ↔ OrderService (JWT)
3. OrderService ↔ Postgres (mTLS + DB cred)

Each boundary is a row in the STRIDE table for *each* component touching it.

---

## Concept 3 — LINDDUN for privacy

LINDDUN extends STRIDE with seven privacy-specific threat categories: **L**inkability, **I**dentifiability, **N**on-repudiation, **D**etectability, **D**isclosure of information, **U**nawareness, **N**on-compliance.

### When to use it

Whenever the component handles personal data — names, emails, addresses, IP addresses, device IDs, behavioral data. GDPR / CCPA compliance is partly a LINDDUN exercise.

### Worked rows

| Threat | Question | Mitigation example |
|---|---|---|
| **L**inkability | Can two records be linked to the same person across sessions / services? | Use unlinkable IDs per session; rotate cookie IDs |
| **I**dentifiability | Can a record be traced to a specific person? | k-anonymity in analytics; pseudonymization at storage |
| **N**on-repudiation (privacy) | Are users committed to actions they wished private? | Anonymous credentials for anonymous actions |
| **D**etectability | Can an outsider tell that a person used the service? | TLS, encrypted DNS, padding for traffic analysis |
| **D**isclosure | Can data leak via logs, errors, telemetry? | Stage 1g (redaction); audit pipeline |
| **U**nawareness | Are users informed and consenting? | Privacy policy, just-in-time consent UX |
| **N**on-compliance | Are GDPR/CCPA rights implementable? | `DELETE /users/{id}` (right-to-erasure), `GET /users/{id}/export` (portability) |

The right-to-erasure and right-to-portability are *code-level APIs*, not legal afterthoughts. Build them and test them.

### Privacy enhancing technologies (when warranted)

- **k-anonymity / l-diversity** — for analytics datasets exposed to internal teams.
- **Differential privacy** — for aggregate statistics published externally (Apple, Google, US Census use this).
- **Pseudonymization** — replace identifiers with stable but opaque tokens; map kept separately under stricter access control.
- **Tokenization** — for credit cards, SSNs; the sensitive value lives only in a vault.

These are deep topics; LINDDUN tells you when to invest in them.

---

## Concept 4 — PASTA in seven stages

PASTA (Process for Attack Simulation and Threat Analysis) is the heaviest of the three methods. Use it on tier-1 systems and at major architecture changes.

### The seven stages

1. **Define objectives** — enterprise goals, regulatory drivers, risk tolerance.
2. **Define technical scope** — boundaries, dependencies, assumptions.
3. **Application decomposition** — DFDs, components, trust boundaries.
4. **Threat analysis** — what attackers, what motivations, what capabilities.
5. **Vulnerability and weakness analysis** — apply STRIDE; map to CWEs; review code/config.
6. **Attack modeling** — attack trees; how would the attacker actually do it?
7. **Risk and impact analysis** — likelihood × impact, accept / mitigate / transfer / avoid.

PASTA is risk-centric — every threat is ranked by enterprise impact, not just technical severity. It's the right tool when stakeholders need to *prioritize* security work against other engineering needs.

The output is typically a 20–50 page document with the full data flow, threat catalogue, attack trees, and risk matrix. For most components, that's overkill; STRIDE plus LINDDUN is sufficient. Reserve PASTA for systems where regulators or auditors will read the document.

---

## Concept 5 — Attack trees

Attack trees decompose an adversary's goal into the steps they'd take.

### The structure

```
Goal: Read other users' invoices
├── (OR) Compromise the application
│   ├── (AND) Find an SQL injection
│   │   ├── Enumerate parameters
│   │   └── Find one that's not parameterized
│   ├── Find a BOLA endpoint
│   └── Find an SSRF that accesses internal billing API
├── (OR) Compromise the database directly
│   ├── (AND) Reach the DB network
│   │   ├── Compromise a bastion host
│   │   └── Use stolen DB cred
│   └── Read backups from S3
└── (OR) Compromise an admin
    ├── (AND) Phish admin
    │   ├── Find admin email
    │   └── Bypass MFA
    └── Compromise admin laptop
```

Each leaf gets a cost-to-attacker estimate (rough: easy/medium/hard). Mitigate the cheapest leaves first — they're the actual attack path.

### Why attack trees pay

Attack trees force you to think like the attacker. The OWASP categories (Stage 4) are *defender-organized*; attack trees are *attacker-organized*. Both viewpoints are needed.

### Tooling

- **OWASP Threat Dragon** (`owasp.org/www-project-threat-dragon/`) — free GUI; exports JSON.
- **pytm** (`github.com/izar/pytm`) — threat-model-as-code in Python.
- **Microsoft Threat Modeling Tool** — Windows-only; STRIDE-focused.
- **draw.io / Lucidchart** — for the DFD; threat catalogue in Markdown.

Pick one; consistency across teams matters more than tool choice.

---

## Concept 6 — Capability-based design (Rust intuition pays off)

The single highest-leverage architectural pattern in this stage: pass *capabilities*, not *authorities*.

### The principle

A capability is a typed reference to do *one specific thing*. An authority is a typed reference to do *many things*, of which the function uses one. Passing authorities is convenient and dangerous; passing capabilities is verbose and safe.

### Example

```python
# Vulnerable / over-broad
class Database:
    def query(self, sql, **params): ...
    def execute(self, sql, **params): ...
    def commit(self): ...
    def rollback(self): ...
    def drop_table(self, name): ...

def render_report(db: Database) -> str:
    rows = db.query("SELECT * FROM orders")
    return format(rows)
    # render_report could call .drop_table(), .commit(), anything
```

```python
# Safe — capability narrowed
from typing import Protocol

class ReadOnlyDB(Protocol):
    def query(self, sql: str, **params) -> list[dict]: ...
    # No execute, no commit, no drop_table.

def render_report(db: ReadOnlyDB) -> str:
    rows = db.query("SELECT * FROM orders")
    # db.commit()  # mypy --strict: error: "ReadOnlyDB" has no attribute "commit"
    return format(rows)
```

The function *cannot* mutate even if you pass it the full `Database` — `mypy --strict` blocks the call. Type confusion can no longer cause privilege escalation. This is `Protocol` (PEP 544) doing the structural work that Rust's borrow checker does in `&T` vs `&mut T`.

### Composing capabilities

A typical request handler needs several capabilities — read the user, write the order, send a notification.

```python
class UserReader(Protocol):
    def get_user(self, uid: int) -> User: ...

class OrderWriter(Protocol):
    def create_order(self, owner_id: int, **fields) -> Order: ...

class Notifier(Protocol):
    def notify(self, user_id: int, message: str) -> None: ...

def place_order(payload: OrderIn, *,
                users: UserReader,
                orders: OrderWriter,
                notifier: Notifier) -> OrderOut:
    user = users.get_user(payload.user_id)
    o = orders.create_order(owner_id=user.id, items=payload.items)
    notifier.notify(user.id, f"order #{o.id} placed")
    return OrderOut.model_validate(o)
```

Three capabilities, each narrow. The function cannot drop the user, modify another order, or send to other users — the type system says no. Tests inject fakes for each capability. Real code injects the production implementations.

### When capabilities pay

- Privileged code paths (admin actions).
- Code that processes untrusted data (a user-script runner).
- Code reused across trust contexts (a "common" utility used by several services).
- Boundary code that crosses tenant lines.

### When they're overkill

For a 50-line script with one author, one purpose, and no privileged path, capability narrowing is bureaucracy. Apply where the trust complexity warrants the discipline.

---

## Concept 7 — Invariant-first design

Every class with non-trivial state should declare its invariant *in code*, where it cannot be missed and cannot be silently violated.

### Pydantic — `model_validator(mode="after")`

```python
# >>> requires pydantic
from pydantic import BaseModel, ConfigDict, model_validator
from typing import Annotated
from pydantic import Field

class TimeRange(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)
    start: int
    end: int

    @model_validator(mode="after")
    def _ordered(self):
        if self.end <= self.start:
            raise ValueError(f"end ({self.end}) must exceed start ({self.start})")
        return self
```

Once constructed, `end > start` holds for the lifetime of the object. `frozen=True` prevents anyone from breaking it.

### Frozen dataclasses — `__post_init__`

```python
from dataclasses import dataclass

@dataclass(frozen=True, slots=True)
class Port:
    value: int
    def __post_init__(self):
        if not (1 <= self.value <= 65535):
            raise ValueError(f"port {self.value} out of range")
```

Same property: invariants enforced at construction; immutability prevents subsequent violation.

### When invariants pay

- Domain types (PortNumber, EmailAddress, AccountId).
- State transitions (Order goes draft → submitted → paid → shipped — illegal transitions raise).
- Aggregate invariants (a Cart's total equals the sum of its items).

### Pair with `Final` and `@final`

```python
from typing import Final, final

@final
class JwtVerifier:
    """Cannot be subclassed; defenders cannot accidentally weaken it."""
    ALG: Final = "RS256"
    def verify(self, token: str) -> dict: ...
```

`@final` blocks subclassing at lint time. `Final` blocks reassignment of class attributes. Both prevent a future maintainer from "extending" the class to weaken its invariants.

---

## Concept 8 — Hyrum's Law and the limits of internal contracts

> "With a sufficient number of users of an API, it does not matter what you promise in the contract: all observable behaviors of your system will be depended on by somebody." — Hyrum Wright

Anything observable about your code becomes API. Error messages, exception chaining depth, dict iteration order, the *fact* that a function is synchronous — every observable becomes a thing some downstream depends on.

### Implications for security

1. **Minimize observable behavior.** Mark internals `_private`. Use `__all__`. Use `@final` on classes that should not be extended.
2. **Document what you commit to.** Distinguish *committed contract* from *current behavior*. Stage 7's `SECURITY.md` should declare the supported version line and the deprecation policy.
3. **Mark provisional APIs.** Use `@deprecated` (PEP 702) for things you intend to remove; `# stability: provisional` comments for things you reserve the right to break.

### Practical example

```python
# >>> stdlib only
class _Private:                 # leading underscore: not part of the public API
    pass

class Public:
    """Public API; commit to this signature."""

__all__ = ["Public"]            # only this is exported by `from mod import *`
```

Future maintainers (including you, six months from now) know what's promised and what's not. The boundary between committed and provisional is a security boundary too — provisional APIs can be tightened to fix security bugs without breaking the contract.

---

## Concept 9 — SDD applied to security

Spec-Driven Design (SDD): code is an artifact of upstream documents (spec → plan → tasks). Stage 5 is where SDD meets security: the threat model **is** part of the spec.

### The four layers, security-augmented

1. **Spec** — intent, in-scope, out-of-scope, constraints, acceptance criteria. **Security additions:** assets, threat actors, residual-risk acceptance.
2. **Plan** — approach, trade-offs, risks, integration points. **Security additions:** STRIDE per component, control selections, costs.
3. **Tasks** — discrete units with dependencies. **Security additions:** "implement audit hook," "add negative-authz tests," "configure CSP," etc.
4. **Implementation** — traceable back through tasks → plan → spec.

### Where the threat model lives

```
docs/
├── specs/
│   └── pkg-8303-py3-14-buildout.md             # the SDD spec
└── threat-models/
    └── pkg-8303-py3-14-buildout.md             # the STRIDE / LINDDUN tables
```

Cross-link from the spec to the threat model. Reviewed in the same PR.

### When the threat model changes

A change in the architecture (new component, new boundary, new data class) updates the threat model *first*, then the code. Conversely, a CVE that lands in your code updates the threat model with a new row (so the residual-risk register is honest).

### Quarterly reviews

Calendar-driven: every quarter, walk every threat model in the repo, flag stale rows, update assumptions, close completed mitigation tasks. Rotate the reviewer; fresh eyes catch what the original author normalized.

---

## Anti-pattern ↔ Safe-pattern catalog

### Pair 1 — No threat model

```
src/order_service/
└── (just code)
```

```
src/order_service/
├── docs/threat-model.md
└── (code)
```

### Pair 2 — God-object DB session everywhere

```python
def render_report(db: Database): ...                # full authority
```

```python
def render_report(db: ReadOnlyDB): ...              # narrow capability
```

### Pair 3 — Mutable domain object

```python
@dataclass
class Order:
    user_id: int
    status: str          # any string at any time; nothing prevents Order().status = "lol"
```

```python
from typing import Literal
@dataclass(frozen=True, slots=True)
class Order:
    user_id: int
    status: Literal["draft", "submitted", "paid", "shipped"]
    def __post_init__(self):
        if self.user_id <= 0:
            raise ValueError("user_id must be positive")
```

### Pair 4 — Subclassable security class

```python
class JwtVerifier:
    def verify(self, token): ...
```

```python
from typing import final
@final
class JwtVerifier:
    def verify(self, token): ...
```

### Pair 5 — "We'll write the threat model later"

```
docs/
├── architecture.md
└── (threat model: TODO)
```

Counter-example: a threat model written *before* the architecture decision document is finalized changes the architecture in ways that pay back many times. Write the threat model concurrent with the architecture, never after.

### Pair 6 — Hyrum's-Law-violating internal exposure

```python
# Module exposes internal fields that callers depend on
class Service:
    _internal_cache = {}   # but exported because no __all__; downstream depends on it
```

```python
class Service:
    """Public API. Internals not committed."""
__all__ = ["Service"]      # only `Service` is exported
```

### Pair 7 — Single trust domain assumption

A monolith treats everything inside as trusted; an internal compromise (compromised dependency, stolen worker credential) gives full access.

```
[Internet] → [Trust Wall] → [Everything inside is trusted]
```

vs

```
[Internet] → [Gateway] → [Service A] → [Service B trusts only A's signed claims]
```

Multiple trust domains internally — *zero trust* — is the modern default.

### Pair 8 — Threat model written once, never reviewed

```
docs/threat-model.md           Last edited: 2023-08-15
```

vs

```
docs/threat-model.md           Last reviewed: 2026-04-01 (next: 2026-07-01)
```

Calendar-driven quarterly reviews. The model is alive; the calendar reminder is the discipline.

---

## Try-it-yourself prompts

```python
# 1. Predict whether mypy --strict catches the capability violation
from typing import Protocol
class ReadOnly(Protocol):
    def get(self, k: str) -> str: ...
class Full:
    def get(self, k: str) -> str: return "x"
    def set(self, k: str, v: str) -> None: pass

def render(store: ReadOnly) -> None:
    print(store.get("x"))
    store.set("x", "y")     # mypy --strict: ?

# Will mypy reject `store.set` even though Full does have `set`?
```

```python
# 2. Predict the invariant behavior
from pydantic import BaseModel, ConfigDict, model_validator
class TR(BaseModel):
    model_config = ConfigDict(strict=True, frozen=True)
    start: int; end: int
    @model_validator(mode="after")
    def _o(self):
        if self.end <= self.start: raise ValueError("end > start")
        return self
try:
    t = TR(start=10, end=20)
    t.start = 50    # frozen — what error?
except Exception as e:
    print(type(e).__name__)
```

```python
# 3. Predict the @final behavior at lint time
from typing import final
@final
class V:
    def verify(self, t): ...

class W(V):                 # mypy: error?
    def verify(self, t): ...
```

(Answers: 1 → mypy rejects `store.set` because `ReadOnly` Protocol has no `set` method, even though the runtime object has one. 2 → `ValidationError` (frozen_instance). 3 → mypy errors on `class W(V)`: "Cannot inherit from final class.")

---

## Hands-on lab — threat-model one of your real projects

**Goal.** Pick one of your active projects and produce a real `docs/threat-models/<project>.md` using the template from Concept 2.

**Time:** ~90 minutes for the first one (faster after that).

### Steps

1. **Identify components and trust boundaries.** Open the repo; sketch the data flow on a whiteboard. Where does data enter from outside? Where does it leave? What are the trust boundaries?
2. **List assets.** What's worth attacking? Source code, build artifacts, signing keys, CI tokens, package metadata, recipe files, build outputs.
3. **Fill the STRIDE table per component.** One row per component; six columns; each cell is *threat → mitigation → verifying control*.
4. **Highlight residual risk.** Cells you decided not to mitigate, with rationale. Cells tracked as future work, with issue links.
5. **Set the review cadence.** Add a calendar reminder for the next review (quarterly).
6. **Cross-link.** From `README.md`, from `SECURITY.md`, from any related Jira tickets.

### Verification

- **Three reviewers** — read the document independently. Each must be able to identify the highest-priority unmitigated threat in under 5 minutes.
- **One non-engineer** — your PM or a support engineer reads the *Scope* and *Assets* sections. They should be able to say "yes, that's what this service does" without engineering jargon.
- **The empty cells are honest.** Resist the urge to fill cells with "TBD" — empty is more honest, and gets noticed at review.

The artifact: a real `docs/threat-models/` directory in one of your repos. Each subsequent project's threat model is faster — the format is now reflex.

---

## Tools used in this stage

| Tool | Purpose | Install | Catches | Misses | Docs |
|---|---|---|---|---|---|
| OWASP Threat Dragon | GUI threat modeling | web app | drift between drawing and code | code-level invariants | owasp.org/www-project-threat-dragon/ |
| pytm | Threat-model-as-code | `pip install pytm` | drift; export to STRIDE tables | architectural taste | github.com/izar/pytm |
| draw.io / Lucidchart | DFD diagrams | web | architecture clarity | text-based reviews | draw.io |
| Microsoft Threat Modeling Tool | Visual STRIDE | Windows app | as above | non-Windows | learn.microsoft.com/en-us/azure/security/develop/threat-modeling-tool |

For most teams, the combination of draw.io + Markdown templates is sufficient. Reach for `pytm` when the threat model is large enough to need code-level diff review.

---

## References

- STRIDE: `learn.microsoft.com/en-us/azure/security/develop/threat-modeling-tool-threats`
- LINDDUN: `linddun.org`
- PASTA: `threat-modeling.com/pasta-threat-modeling/`
- Adam Shostack, *Threat Modeling: Designing for Security* (2014) — the canonical book
- Microsoft SDL: `microsoft.com/en-us/securityengineering/sdl`
- CISA Secure by Design: `cisa.gov/securebydesign`
- OWASP Threat Modeling: `owasp.org/www-community/Threat_Modeling`
- OWASP Threat Dragon: `owasp.org/www-project-threat-dragon/`
- pytm: `github.com/izar/pytm`
- PEP 544 — Protocols: `peps.python.org/pep-0544/`
- PEP 591 — `Final`: `peps.python.org/pep-0591/`
- PEP 593 — `Annotated`: `peps.python.org/pep-0593/`
- PEP 702 — `@deprecated`: `peps.python.org/pep-0702/`
- Bertrand Meyer, *Object-Oriented Software Construction* (foundational on Design by Contract)
- Hillel Wayne, *Practical Tla+* (formal methods for the working programmer): `learntla.com`
- Hyrum's Law: `hyrumslaw.com`
- Real Python — *Python Type Checking*: `realpython.com/python-type-checking/`

---

## Connections

- **Back to Stage 0** — Saltzer's *Least Privilege* and *Separation of Privilege* are formalized here as capability-based design and trust boundary mapping.
- **Back to Stage 1a** — `Protocol`, `Final`, frozen dataclasses, `model_validator(mode="after")` were introduced in 02a; this stage applies them at architecture level.
- **Back to Stage 4** — every OWASP category fits into a STRIDE cell. The threat model is the upstream of the API hardening.
- **Forward to Stage 6** — supply-chain threat modeling (SLSA tracks); your build pipeline is a component with its own STRIDE table.
- **Forward to Stage 7** — disclosure flow is part of the threat model (who reports, who triages, who decides on embargo).
- **Forward to Stage 8** — agent-system threat modeling is STRIDE on the agent's tools, prompts, and memory.

---

## Self-check

1. When does STRIDE alone suffice, and when do you add LINDDUN or PASTA?
2. What does a capability differ from an authority?
3. Why does `Protocol` give you Rust-like safety in Python?
4. What is Hyrum's Law and why does it matter for security?
5. What is the difference between an empty STRIDE cell and a "TBD" cell?
6. Why is the threat model part of the spec, not separate?
7. When would you reach for `@final`?
8. Where do the threat-model files live, and what's the review cadence?

<details>
<summary>Answers</summary>

1. STRIDE for any new component crossing a trust boundary (default). Add LINDDUN when personal data is involved (GDPR/CCPA). Reach for PASTA on tier-1 systems where enterprise risk needs explicit ranking, or when regulators / auditors will read the document.
2. A *capability* is a typed reference to do *one specific thing*. An *authority* is a reference that allows many actions, only one of which the function uses. Pass capabilities; the type system blocks misuse.
3. `Protocol` (PEP 544) gives structural typing — a callee declares the *shape* it needs, not the concrete class. mypy `--strict` then refuses calls that exceed the declared shape, even if the actual object has more methods. This is the structural twin of Rust's `&T` discipline.
4. Anything observable about your API will be depended on by someone — error messages, traceback depth, dict order, sync vs async. Implication: minimize observable behavior; document what you commit to; mark provisional explicitly. Otherwise tightening security later breaks downstream users.
5. Empty cells are honest — "we have not yet considered this." TBD cells lie — they suggest the work is started; they pass review without scrutiny. Empty is loud; TBD is quiet.
6. The threat model says *what to defend against* — the same role the spec plays for *what to build*. Splitting them lets each drift independently. Together they're the upstream artifact code is generated from.
7. On any class whose subclassing would weaken security invariants — `JwtVerifier`, `AuthorizationService`, anything where overriding a method could bypass a check. mypy's `--strict` blocks subclassing at lint time.
8. `docs/threat-models/<component>.md`, alongside the spec. Reviewed quarterly (calendar-driven) and on every architectural change. Rotated reviewer; fresh eyes catch normalized assumptions.

</details>

---

## Lesson → / For future → / Automate it → / Watch out for → / Post-mortem →

- **Lesson →** the threat model is the spec. STRIDE in 30 minutes per component beats no threat model in 30 days. Capability-based design and invariant-first classes turn the threat model into mechanical type-system enforcement.
- **For future →** every new component opens with `docs/threat-models/<component>.md` from the template; no implementation PR merges without an updated threat-model row. Quarterly review on the calendar. Subsequent threat models take 30 minutes; the first one is the apprenticeship.
- **Automate it →** add a CI check that fails if a new file in `src/` lacks a corresponding `docs/threat-models/` entry. Add a quarterly cron-driven reminder to revisit each model.
- **Utility improvement →** `conda-helpers/templates/threat-model.md` (the §2 template) — drop into every new project. Add `conda-helpers/templates/security-spec-snippet.md` with the threat-model section to paste into SDD specs.
- **Watch out for →** STRIDE-fatigue. Cap per-session at 30 minutes; rotate facilitator; if the table is half-empty after an hour, the component is too big — break it down.
- **Post-mortem →** every incident generates a *new threat-model row*. The model is alive; the post-mortem is its growth ring.

---

**Docs →** Store this stage at `docs/learning/security/06-stage5-threat-modeling-and-architecture.md`. Cross-link from `00-master-index.md`. The lab artifact (a real threat model for one of your projects) belongs in that project's `docs/threat-models/` directory.

---

**Next:** [`07-stage6-supply-chain-security.md`](./07-stage6-supply-chain-security.md) — Supply-Chain Security.
