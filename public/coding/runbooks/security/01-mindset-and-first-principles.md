---
type: Runbook
title: "Runbook: Security Mindset & First Principles"
description: "Defender's asymmetric advantage, STRIDE, threat modeling, and Zero Trust."
tags: [coding, security, mindset, threat-modeling]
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

# Stage 0 — Mindset & First Principles

> **Time:** ~4 hours · **Prerequisites:** working Python 3.13 + Git installed · **Iceberg quadrant:** AI-resistant
> **Learning objective:** Internalize the eight Saltzer–Schroeder principles, the CIA-to-STRIDE mapping, the *parse-don't-validate* discipline, and the BSSN "free vs costly" layering — so every later decision has a default and you can name the principle violated by every CVE you read.
> **Environment:** stdlib only. Run examples in a Jupyter Notebook or a Google Colab cell.

---

## Why this stage matters

Every Python CVE that hits the news is the violation of a principle published in **1975**. *Log4Shell* (Java, December 2021) violated **economy of mechanism** — the lookup feature was too clever for any one engineer to fully understand. The PyYAML `yaml.load` family of CVEs (a long tail starting with the original `yaml.load` RCE warning) violates **fail-safe defaults** — the default loader could execute arbitrary Python objects. The **Ultralytics PyPI compromise of December 2024** (versions 8.3.41, 8.3.42, 8.3.45, 8.3.46 — a package with around 60 million downloads) succeeded because the project used a long-lived API token; that violates **least privilege**. **CVE-2022-29217** (PyJWT algorithm confusion) violates **complete mediation** — verification did not check that the key type matched the algorithm.

If you can name the principle violated, you can name the fix. That is the entire purpose of this stage.

The principles are forty-plus years old and still load-bearing. The frameworks change (OWASP Top 10 gets re-numbered, NIST SSDF revises, SLSA levels evolve). The **principles** do not. Master them once and you will read CVEs the way a structural engineer reads a collapsed building.

---

## Concept 1 — The eight Saltzer–Schroeder principles

In 1975 Jerome Saltzer and Michael Schroeder published *The Protection of Information in Computer Systems* in the Proceedings of the IEEE. The paper formalized eight design principles. Read them once in the original (`cs.virginia.edu/~evans/cs551/saltzer/`); keep them open as you work through the curriculum.

We'll walk all eight, each with a Python anchor: a one-line policy, a noncompliant pattern, a compliant pattern, and a runnable cell where useful.

### 1.1 Economy of mechanism

> "Keep the design as simple and small as possible."

**Why:** complex code hides bugs. Every line of mechanism is a place for a CVE to live.

**Python anchor.** Replace 200 lines of hand-rolled regex validation with 20 lines of Pydantic. Prefer one parser over three. Prefer the standard library over a new dependency.

```python
# Noncompliant — sprawling validation, hard to audit
def looks_like_email(s):
    if not isinstance(s, str): return False
    if "@" not in s: return False
    local, _, domain = s.partition("@")
    if not local or not domain: return False
    if "." not in domain: return False
    if any(c.isspace() for c in s): return False
    # ... 30 more rules ...
    return True
```

```python
# Compliant — one mechanism, audited, well-tested upstream
from pydantic import BaseModel, EmailStr, ConfigDict

class Recipient(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)
    address: EmailStr

# Try this in a cell:
r = Recipient(address="alice@example.com")
print(r)
# >>> address='alice@example.com'

try:
    Recipient(address="not an email")
except Exception as e:
    print(type(e).__name__, "raised")
# >>> ValidationError raised
```

### 1.2 Fail-safe defaults

> "Base access decisions on permission rather than exclusion."

**Why:** when something goes wrong — and it will — the safe state is *closed*. Default-deny survives misconfiguration; default-allow does not.

**Python anchors:**
- `Pydantic ConfigDict(extra="forbid")` rejects unknown fields by default.
- `tomllib.loads(...)` is read-only by construction; `yaml.safe_load(...)` instead of `yaml.load(...)`.
- `subprocess.run([...], shell=False)` is the default; `shell=True` is opt-in.

```python
# Noncompliant — extras silently allowed; attacker can smuggle an `is_admin` field
from pydantic import BaseModel
class UserCreateLoose(BaseModel):
    name: str
    email: str

u = UserCreateLoose(name="alice", email="a@b.c", is_admin=True)
# pydantic v2 ignores extras by default unless told otherwise; check what attributes survived
print(getattr(u, "is_admin", "absent"))
# >>> absent  (silent drop — but the API may have already used the dict elsewhere)
```

```python
# Compliant — explicit forbid
from pydantic import BaseModel, ConfigDict, ValidationError

class UserCreate(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)
    name: str
    email: str

try:
    UserCreate(name="alice", email="a@b.c", is_admin=True)
except ValidationError as e:
    print(e.error_count(), "errors,", e.errors()[0]["type"])
# >>> 1 errors, extra_forbidden
```

**Try this:** change `extra="forbid"` to `extra="allow"` and watch the model accept arbitrary attributes. Then change to `extra="ignore"` and observe silent drop. Three behaviors, one knob — pick the loud one.

### 1.3 Complete mediation

> "Every access to every object must be checked for authority."

**Why:** caching the authority check is what causes BOLA (Broken Object Level Authorization). Once a user is authenticated, the next ten endpoints "trust" the session and skip the *object-level* check. Attacker swaps the URL ID and walks out with another user's data.

**Python anchor.** Every endpoint authorizes against the *object*, not just the user.

```python
# Noncompliant — authentication present, authorization absent
@app.get("/orders/{oid}")
def get_order_bad(oid: int, user=Depends(current_user)):
    return db.get_order(oid)   # no check that this order belongs to `user`
```

```python
# Compliant — object-level check
@app.get("/orders/{oid}")
def get_order(oid: int, user=Depends(current_user)):
    o = db.get_order(oid)
    if o is None or o.user_id != user.id:
        raise HTTPException(404)   # 404, not 403 — don't oracle existence
    return o
```

We'll come back to this in Stage 4 (OWASP API1:2023 BOLA). Note here that the principle is older than HTTP.

### 1.4 Open design

> "The design should not be secret. The mechanisms should not depend on the ignorance of potential attackers."

**Why:** secrecy of mechanism is brittle. Secrecy of *keys* is robust.

**Python anchor.** Publish your threat model in `docs/threat-model.md`. Trust signed releases, not obscure URLs. Never roll your own crypto — Schneier's Law: anyone can design a cipher they themselves cannot break.

```python
# Noncompliant — "security" by URL obfuscation
SECRET_ADMIN_PATH = "/admin-7f9d3e1c"   # someone will find it; it's not security
```

```python
# Compliant — public path, real authentication
@app.get("/admin")
def admin(user=Depends(require_role("admin"))):
    ...
```

### 1.5 Separation of privilege

> "Where feasible, a protection mechanism that requires two keys to unlock it is more robust than one that allows access to the presenter of only a single key."

**Why:** one stolen credential should not be enough.

**Python anchors:** require code review *and* CI green *and* signed commit before publish. PyPI Trusted Publishers + protected `release` environment + required CODEOWNERS approvals enforce this naturally.

```yaml
# .github/workflows/release.yml — three keys: tag + environment + OIDC
on:
  push:
    tags: ["v*"]
permissions: { id-token: write, contents: read }
jobs:
  publish:
    environment: pypi      # protected — requires reviewer approval
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: python -m build
      - uses: pypa/gh-action-pypi-publish@release/v1   # OIDC, no token
```

### 1.6 Least privilege

> "Every program and every user of the system should operate using the least set of privileges necessary."

**Why:** the Ultralytics breach is the canonical Python lesson. The attacker stole a long-lived token with publish privileges; PyPI Trusted Publishers + ephemeral OIDC would have made the stolen credential expire minutes after the workflow ended. The same principle reaches into your application code: pass `ReadOnlyView`, not `Session`.

**Python anchor.** Functions receive *capabilities*, not *authorities*.

```python
# Noncompliant — function gets the whole DB session; can do anything
def render_report(session):
    rows = session.execute("SELECT ...")
    session.commit()        # surprise! a "render" can mutate
    return render(rows)
```

```python
# Compliant — narrow capability
class ReadOnlyView:
    def __init__(self, session): self._s = session
    def fetch(self, sql, **p): return self._s.execute(sql, p).fetchall()
    # no commit, no execute_many, no DDL

def render_report(view: ReadOnlyView):
    rows = view.fetch("SELECT ...")
    return render(rows)     # cannot mutate even if compromised
```

Your Rust intuition pays here: this is the type-system flavor of `&T` vs `&mut T`.

### 1.7 Least common mechanism

> "Minimize the amount of mechanism common to more than one user."

**Why:** shared mutable state is a covert channel and an authorization-bypass surface.

**Python anchors:** avoid module-level mutable globals shared across tenants; prefer per-request context. Beware `functools.lru_cache` on functions that take user-controlled arguments (cache poisoning + cross-tenant data leak).

```python
# Noncompliant — shared cache leaks cross-tenant
from functools import lru_cache
@lru_cache(maxsize=1024)
def get_profile(user_id: int):
    return db.fetch_profile(user_id)

# Tenant A and Tenant B share the cache; if user_id collides across tenants,
# Tenant A sees Tenant B's data. The bug is "can user_id collide?" — and the
# answer in many real systems is yes, because IDs are scoped per tenant.
```

```python
# Compliant — scope the cache by tenant or remove the cache
from functools import lru_cache
@lru_cache(maxsize=1024)
def get_profile(tenant_id: str, user_id: int):
    return db.fetch_profile(tenant_id, user_id)
```

### 1.8 Psychological acceptability

> "It is essential that the human interface be designed for ease of use, so that users routinely and automatically apply the protection mechanisms correctly."

**Why:** if security is ugly, developers route around it. The whole reason `pre-commit` works is that it removes friction: you `git commit`, the hook runs, the safe pattern is the default.

**Python anchors:**
- `pre-commit` runs Ruff S-rules, Bandit, mypy `--strict` automatically — no human needs to remember.
- `pyca/cryptography` provides one-line `Fernet.encrypt(plaintext)` so nobody hand-rolls AES-CBC.
- Pydantic gives clear error messages that point to the field — a developer fixes the right thing the first time.

A security control that requires every developer to remember to do the right thing is not a security control; it's a lottery ticket.

### Two more principles often added later

**9. Work factor.** The cost of breaking the system should exceed the value of what is protected.
**10. Compromise recording.** When prevention fails, detect. (Argues for audit hooks — see Stage 3.)

---

## Concept 2 — CIA × STRIDE mapping

The **CIA triad** (Confidentiality, Integrity, Availability) is what attackers attack. **STRIDE** is the catalog of *how*. Every Python CVE falls into a STRIDE category, and every STRIDE category attacks one or more legs of CIA.

| STRIDE                     | Attacks                               | Python smell that invites it                                                                         |
| -------------------------- | ------------------------------------- | ---------------------------------------------------------------------------------------------------- |
| **S**poofing               | Authenticity (extension of Integrity) | Unsigned releases; missing `aud`/`iss` claims in JWT; trusting client-supplied `User-Agent` for auth |
| **T**ampering              | Integrity                             | `pip install` without `--require-hashes`; pickled state from disk; un-signed config files            |
| **R**epudiation            | Non-repudiation                       | No audit log on admin actions; no signed commits                                                     |
| **I**nformation disclosure | Confidentiality                       | Stack traces in HTTP responses; secrets in `__repr__`; logs containing request bodies                |
| **D**enial of service      | Availability                          | Unbounded `re.findall`; missing `httpx.Timeout`; no `asyncio.Queue(maxsize=...)`                     |
| **E**levation of privilege | Authorization                         | BOLA; `subprocess(shell=True)` with user input; `eval` of config                                     |

**Try this:** for each Python smell in the right column, name a CWE. (Answers are seeded throughout Stage 1.)

---

## Concept 3 — Parse, don't validate (Alexis King → Pydantic)

In November 2019, Alexis King published *Parse, don't validate*. The essay is written in Haskell, but the central insight is a gift to Python: validation answers a yes/no question and forgets the answer; **parsing produces a more-strongly-typed value that the type system remembers forever**.

### The mechanism (Baptiste-style)

A **validator** in Python returns `bool` (or raises). A **parser** returns a *new type* whose existence is proof of the check. The shape of the proof matters: once you have a `Recipient`, no downstream code can accidentally treat it as a raw string.

```python
# >>> validator: returns bool, type system learns nothing
def is_valid_email(s: str) -> bool:
    return "@" in s and "." in s

def send_validate(to: str) -> None:
    if not is_valid_email(to):
        raise ValueError
    smtp.send(to)         # 30 functions later, was `to` ever validated? Re-check, just in case.
```

```python
# >>> parser: returns Recipient, type system enforces it
from pydantic import BaseModel, EmailStr, ConfigDict

class Recipient(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)
    address: EmailStr

def send(r: Recipient) -> None:
    smtp.send(r.address)  # caller had to construct a Recipient; proof is in the type
```

### Why this is a security primitive

CWE-20 (Improper Input Validation) is the parent of dozens of CWEs. Parse-don't-validate eliminates an entire failure mode: *forgetting to validate*. The compiler (or `mypy --strict`) will not allow you to call `send(r)` with a raw string.

### Try this

```python
from pydantic import BaseModel, ConfigDict, ValidationError, Field
from typing import Annotated

# A NewType that the type checker tracks distinctly
class Username(BaseModel):
    model_config = ConfigDict(strict=True, frozen=True)
    value: Annotated[str, Field(pattern=r"^[a-z][a-z0-9_]{2,31}$")]

ok = Username(value="alice_42")
print(ok.value)
# >>> alice_42

try:
    Username(value="Alice With Spaces")
except ValidationError as e:
    print(e.errors()[0]["type"])
# >>> string_pattern_mismatch
```

Predict before running: what happens for `value="A"`? `value="0bob"`? `value="x"*40`? Then run.

---

## Concept 4 — BSSN applied to security: free layers vs costly layers

The Best Simple System for Now (BSSN) discipline says: **adopt controls in cost-to-value order**. Free first, cheap next, modest next, costly only when the spec demands it.

| Layer | One-time cost | Ongoing cost | Take by default? |
|---|---|---|---|
| `pre-commit` with Ruff S-rules + Bandit + mypy `--strict` | ~30 min | ~0 | Yes, always |
| `pip-audit` + `osv-scanner` in CI | ~30 min | ~0 | Yes, always |
| Renovate / Dependabot | ~1 h | low | Yes, always |
| PEP 740 attestations via Trusted Publishers | ~1 h | ~0 | Yes, for any PyPI package |
| Signed commits via gitsign | ~30 min/contributor | ~0 | Yes, always |
| CodeQL in CI | ~2 h | low | Yes, for non-trivial projects |
| Hypothesis property tests | ~1 day | medium | Yes, for parsers/state machines |
| Atheris fuzzing | days | medium-high | Only for parsers, codecs, native extensions |
| Mutation testing (mutmut/cosmic-ray) | ~1 day | high (slow CI) | Security-critical modules only |
| Structured audit log (PEP 578 + structlog + OTel) | days | medium | Yes, for any user-facing service |
| SBOM (PEP 770) | hours | low | Yes, for redistributed packages |
| Formal threat model per component | days | low (yearly review) | Yes, for any production service |
| LINDDUN privacy model | days | low | Yes if handling personal data |
| Coordinated disclosure + GHSA workflow | ~1 day | low per incident | Yes, for any library or package |
| Runtime sandboxing (seccomp / VM) | high | high | Only for untrusted code execution |

**The BSSN security rule:**
- Take every free layer. No discussion.
- Take every cheap layer unless you can name a specific reason not to.
- Take modest layers when the project's risk profile warrants them.
- Document costly layers in an SDD spec — explicitly justify them.

The temptation in security is always to skip the cheap layer for the dramatic one. Resist it.

---

## Hands-on lab — your personal principles file

**Goal.** Write a `docs/learning/security/00-principles.md` that is *yours*. Eight Saltzer principles, each with:
- A one-sentence definition in your own words.
- A real CVE you've read about that violated it (anything from this curriculum's references will do).
- A Python pattern from your own code that *applies* the principle.
- A pre-commit or CI rule that automates it.

**Time:** 45 minutes.

**Why this lab matters.** Reading the principles is not knowing them. Writing them in your own voice with your own examples *is*. This is **Feynman Technique** (Master Methodology #2) and **Schema Activation** in your standing framework.

**Verification.** Read the file aloud to yourself. If a sentence is unclear, rewrite it. If a CVE doesn't fit, find a better one.

**Reference solution.** None provided — yours is the right answer.

---

## Tools used in this stage

This stage is intentionally tool-light. The tools come in Stage 1.

---

## References

- Saltzer & Schroeder, *The Protection of Information in Computer Systems* (1975) — `cs.virginia.edu/~evans/cs551/saltzer/`
- Alexis King, *Parse, don't validate* (2019) — `lexi-lambda.github.io/blog/2019/11/05/parse-don-t-validate/`
- Microsoft, *STRIDE threat model* — `learn.microsoft.com/en-us/azure/security/develop/threat-modeling-tool-threats`
- NIST, *Defense in depth* glossary — `csrc.nist.gov/glossary/term/defense_in_depth`
- CISA, *Secure by Design* — `cisa.gov/securebydesign`
- Pydantic v2 docs, *Strict mode* — `docs.pydantic.dev/latest/concepts/strict_mode/`
- OWASP Top 10:2025 — `owasp.org/Top10/2025/`
- *Ultralytics PyPI compromise post-mortem* — `blog.pypi.org/posts/2024-12-11-ultralytics-attack-analysis/`
- Real Python, *Python iterators and iterables* (style reference for runnable cells) — `realpython.com/python-iterators-iterables/`
- Fred Baptiste, *Python 3 Deep Dive* — `github.com/fbaptiste/python-deepdive` (style reference for first-principles narrative)

---

## Connections

- **Forward to Stage 1** — every defensive Python pattern in Stage 1 is one of these eight principles in code form.
- **Forward to Stage 5** — STRIDE per component is the systematized application of the CIA × STRIDE table.
- **Forward to Stage 6** — Trusted Publishers and signed commits are *separation of privilege* and *least privilege* applied to the supply chain.
- **Forward to Stage 7** — the embargo discipline is *complete mediation* applied to disclosure.
- **Forward to Stage 8** — the lethal trifecta is *least privilege* applied to LLM agents.

---

## Self-check

Predict your answer; then check below.

1. Which Saltzer principle does `yaml.load(open("config.yaml"))` violate?
2. STRIDE category for "API returns 200 with another user's data when ID is incremented"?
3. After parsing, why does the caller no longer need to re-check the input?
4. Why is `pre-commit` an instance of *psychological acceptability*?
5. Name one place in your own codebase where you have a *common mechanism* shared across users that should not be.
6. The Ultralytics breach violated which Saltzer principle most directly?
7. CVE-2022-29217 (PyJWT algorithm confusion) violates which principle?
8. Why is "secrecy of mechanism" weaker than "secrecy of keys"?
9. Why does BSSN say to take Hypothesis tests as a default for parsers?
10. What is the difference between *validation* and *parsing*?

<details>
<summary>Answers</summary>

1. **Fail-safe defaults** — the dangerous loader is the default; a safe default would have made you opt in to the unsafe one.
2. **Information disclosure** (the disclosure of confidential data) — also categorized as BOLA in OWASP API:2023.
3. The type itself is the proof; the type system enforces that the parsed value cannot be confused with an unparsed one.
4. It eliminates the need for any human to remember to run the security check. Friction → 0.
5. (Your answer.) Common candidates: a module-level cache, a singleton DB session, a global thread-local that crosses tenants.
6. **Least privilege** — long-lived tokens with publish scope. Trusted Publishers (OIDC, ephemeral, scoped to one workflow) is the fix.
7. **Complete mediation** — verification did not check that the key type matched the algorithm; the check was incomplete.
8. Mechanism leaks (someone reads your code, decompiles your binary, or watches your traffic). Keys can be rotated; mechanism cannot.
9. The cost is medium and the value is high — Hypothesis routinely finds CVE-class bugs in code with 100% line coverage. The cost-value ratio puts parsers and state machines firmly in the "default-yes" zone.
10. Validation answers yes/no and discards the answer; parsing returns a stronger type whose existence is the proof. Validation is dynamic and re-checkable; parsing is static and remembered.

</details>

---

## Lesson → / For future → / Automate it → / Watch out for → / Post-mortem →

- **Lesson →** name the principle before naming the fix. Every CVE is a principle violation; the fix is the principle restored.
- **For future →** keep the eight Saltzer principles printed at your desk. Re-read after every incident, every CVE you triage, every threat model you write. They are your durable leadership value — they outlast every framework.
- **Automate it →** your `pre-commit` config IS your "fail-safe defaults". Build it once in Stage 1 and let it carry every project forward.
- **Utility improvement →** add `conda-helpers/security/principles_check.py` — a tiny script that, given a file path, scans for the explicit anti-patterns from this stage (`yaml.load(`, `pickle.loads(`, `subprocess.*shell=True`, `eval(`, `exec(`, `assert ` as a runtime check) and reports each as a principle violation. Three lines per pattern; under 80 LOC total. Make it a `pre-commit` hook in any project that doesn't yet have Bandit configured.
- **Watch out for →** "we'll secure it later." There is no later — every postponed control is a CVE in flight.
- **Post-mortem →** for every CVE you read in the news this month, write a one-line note: *which Saltzer principle was violated, and what would have prevented it?* After 20 entries, patterns emerge that no curriculum can teach.

---

**Docs →** Store this stage at `docs/learning/security/01-stage0-mindset-and-first-principles.md`. Cross-link from `00-master-index.md`.

**Spec artifact →** None for Stage 0 — the artifact is your personal `00-principles.md` from the lab. That file becomes a living document; revisit it at each quarterly review.

---

**Next:** [`02-stage1-defensive-python.md`](./02-stage1-defensive-python.md) — the parent hub for the eight defensive-Python sub-files.
