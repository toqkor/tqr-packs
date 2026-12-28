---
type: Reference
id: secrets-management
title: "Secrets management"
domain: "Security Engineering"
subdomain: "credentials"
tags: [secrets, credentials, vault, env-vars, rotation, cwe-798]
aliases: ["credential management", "API keys"]
difficulty: "intermediate"
bloom_levels: [apply, analyze, evaluate]
status: stable
last_reviewed: "2026-04-25"
related:
  - sql-injection
  - dependency-injection
  - input-validation
  - context-managers
standards_refs:
  owasp: ["A07:2021 Identification and Authentication Failures", "A02:2021 Cryptographic Failures"]
  cwe: ["CWE-798", "CWE-522", "CWE-312"]
  cve_examples: ["CVE-2021-44228"]
  nist_ssdf: ["PO.5", "PS.1", "PS.2"]
  other: ["OWASP Secrets Management Cheat Sheet", "ASVS v5 V6", "12-Factor #3 Config"]
generated: { by: "process:tqr-consolidation", at: "2026-09-06T08:48:00Z" }
---

# Secrets management

> [!NOTE]
> **TL;DR:** Never commit secrets to source; inject them at runtime from a secrets manager or environment, load them once at startup, and rotate on a schedule. Reach for this on day one of any project touching an external service. The biggest trap is `.env` files that get committed, or logging config objects that include the secret field.

## Problem / Symptom / Diagnosis
API keys, DB passwords, TLS private keys appear in `config.py`, `.env` files tracked in git, or as inline arguments in Dockerfiles. A leaked repo, stolen laptop, or log scraper exposes credentials. Rotation is manual and rare because it's painful. **CWE-798** (hard-coded credentials) and **CWE-522** (insufficiently protected credentials) cover the family; **OWASP A07:2021** captures the authentication consequences.

## ELI10 — Plain-language explanation
Your house keys shouldn't be taped to the front door with a note saying "keys." You also shouldn't photocopy them for every friend who visits. A secrets manager is a locksmith on call: when your app needs a key, it asks the locksmith, uses the key, then throws it away. If a key is lost, you change one lock instead of all of them.

## Metaphor / Analogy
Hard-coded secrets are like PIN codes written on the ATM card. Env-var secrets are a PIN memorized. Vault-backed secrets are a one-time code that changes each time — if someone shoulder-surfs, they got nothing useful.

## Why / When / How — the reference triad
**Why it exists:** credentials are the blast radius of a breach. One committed password can compromise a DB, a cloud account, or every customer.

**When to apply:**
- Every external service: DB, message queue, S3, third-party APIs
- Every environment, including dev and CI
- On every codebase, from day one — retrofitting is painful

**When NOT to apply:**
- Truly public data (a published API key with no write scope) — but think twice
- Local-only dev credentials with no production value — still keep out of git

**How it works (mechanics):** a secrets manager (Vault, AWS Secrets Manager, GCP Secret Manager, Doppler, 1Password) stores secrets encrypted at rest and accessible via IAM-gated APIs. The app receives a short-lived token at startup (ideally via workload identity — SPIFFE, OIDC, IAM role) and fetches secrets once. No secret ever lives in source, image, or log.

## Anti-pattern vs. Pattern

### ❌ Anti-pattern
```python
# filename: antipattern.py
# Secrets in source — CWE-798
DB_PASSWORD = "s3cretPassw0rd!"
STRIPE_KEY = "sk_live_51H..."

# Or from an env file committed "just for dev"
import os
conn = connect(password=os.environ["DB_PASSWORD"])  # set from .env tracked in git
print(f"config: {vars()}")                           # leaks to logs — CWE-532
```
**Why this is bad:**
- Password in git history, forever
- `.env` tracked in git → same problem, one layer deeper
- Printing `vars()`/the config dumps secrets to logs (CWE-532)

### ✅ Pattern
```python
# filename: pattern.py
import os
from dataclasses import dataclass
from functools import lru_cache
from pydantic import SecretStr, Field
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    db_password: SecretStr = Field(..., alias="DB_PASSWORD")
    stripe_key: SecretStr = Field(..., alias="STRIPE_KEY")

    class Config:
        env_file = None         # never read .env at runtime in prod

@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()           # read once at startup

# SecretStr repr is '**********' — safe to log the whole Settings object
settings = get_settings()
print(settings)                 # db_password=SecretStr('**********') ...
conn = connect(password=settings.db_password.get_secret_value())
```
**Why this is better:**
- No literal secrets in source
- `SecretStr` prevents accidental logging
- Env vars populated by the orchestrator from a secrets manager

## Trade-offs & Alternatives

| Approach | Pros | Cons | Use when |
|---|---|---|---|
| Vault / AWS Secrets Manager / GCP | Central, audited, rotatable | Ops overhead | Production, multi-service |
| Env vars from K8s/ECS secrets | Native to orchestrator | Still in memory | Containerized apps |
| `.env` file, gitignored, dev only | Simple | One slip = leak | Local dev only |
| Encrypted config file (SOPS, age) | Commit-safe, git-tracked | Key management | GitOps workflows |
| Hard-coded | Simplest | Catastrophic | Never |

Default: secrets manager in prod; env vars in containers; gitignored `.env` locally; `SecretStr` wrappers everywhere.

## Common Pitfalls
- **`.env` in git** — add to `.gitignore` on day zero; scan with `git-secrets` / `trufflehog`.
- **Logging config** — printing `settings.dict()`, `repr(conn)`, or tracebacks including kwargs leaks secrets.
- **Client-side secrets** — anything shipped to a browser or mobile app is public.
- **Long-lived tokens** — static keys that never rotate turn every leak into a standing breach.
- **Secrets in CI logs** — GitHub/GitLab mask `***`, but `echo $KEY` or error traces can leak.
- **Over-broad IAM** — app has `secretsmanager:GetSecretValue` on `*` instead of specific ARNs.
- **Shared secrets across envs** — dev and prod sharing a DB password is a standing incident.

## Verification / Testing

```python
# filename: test_secrets.py
import pytest
from pydantic import SecretStr

def test_secretstr_hides_in_repr() -> None:
    s = SecretStr("s3cret")
    assert "s3cret" not in repr(s)
    assert "s3cret" not in str(s)
    assert s.get_secret_value() == "s3cret"

def test_settings_fails_if_secret_missing(monkeypatch) -> None:
    monkeypatch.delenv("DB_PASSWORD", raising=False)
    from pydantic import ValidationError
    from pattern import Settings
    with pytest.raises(ValidationError):
        Settings()
```

## Prevention / Mitigation / Remediation
1. Add `.env`, `*.pem`, `*.p12`, `*.key`, `credentials.json` to `.gitignore` immediately.
2. Install a pre-commit hook with `detect-secrets` or `trufflehog`.
3. Move existing secrets out of source; **rotate** every secret that touched git (`git log --all -p -S "sk_live"`).
4. Wrap every secret value in `SecretStr` (Pydantic) or a custom class with neutered `__repr__`.
5. Narrow IAM to specific secret ARNs; grant via workload identity (OIDC/IRSA), not long-lived keys.
6. Log `settings` at INFO at startup to confirm your redaction works.
7. Schedule rotation (automated where possible); alert on secrets aged > N days.

## Tools & Automation

| Tool | Purpose | Example invocation |
|---|---|---|
| `detect-secrets` | Pre-commit scan | `pre-commit install` with the hook |
| `trufflehog` | Deep scan, high-entropy strings | `trufflehog git file://.` |
| `gitleaks` | Alternative scanner | `gitleaks detect --source .` |
| `pydantic-settings` / `dynaconf` | Typed settings with `SecretStr` | — |
| `bandit` | `B105`/`B106` hard-coded passwords | `bandit -r src/ -ll` |
| `hashicorp/vault`, `aws-cli secretsmanager` | Runtime secret retrieval | — |

## Standards & References
- **OWASP:** [Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html); [A07:2021](https://owasp.org/Top10/2021/A07_2021-Identification_and_Authentication_Failures/)
- **CWE:** [CWE-798](https://cwe.mitre.org/data/definitions/798.html), [CWE-522](https://cwe.mitre.org/data/definitions/522.html), [CWE-312](https://cwe.mitre.org/data/definitions/312.html)
- **NIST SSDF:** PO.5 (implement supporting toolchains), PS.1 (protect all forms of code), PS.2 (provide a mechanism for verifying code integrity)
- **12-Factor:** Factor III — Config

## Related Concepts
- [[sql-injection]] — the DB password protects the SQL-injectable resource
- [[dependency-injection]] — inject the loaded `Settings`, don't import globals
- [[input-validation]] — same edge mentality, different asset
- [[context-managers]] — short-lived credentials fit naturally in `with` blocks

## Checklist (copy into PR reviews)
- [ ] No literals resembling API keys / passwords in the diff
- [ ] `.env`, `*.pem`, `*.key` in `.gitignore`
- [ ] Pre-commit secret scanner enabled
- [ ] All secret values wrapped in `SecretStr`
- [ ] `print`/`log` of config objects produces redacted output in a test
- [ ] IAM grants scoped to specific secret ARNs
- [ ] Workload identity preferred over static keys
- [ ] Rotation cadence documented and alerted on

> [!TIP]
> **Senior move:** after an incident or a near-miss, run `git log --all -p | grep -iE "key|password|secret"` and make a list of every secret that *ever* existed. Rotate every one of them — not just the leaked one. Version control is forever; the cost of over-rotating is small, the cost of missing one is a post-mortem.
