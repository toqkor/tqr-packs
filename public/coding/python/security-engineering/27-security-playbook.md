---
type: Reference
title: Security Playbook (2026)
description: 'Why → Standards refresh year: ASVS 5.0 (May 2025) and Top 10:2025 (Nov 2025) both landed. A03 Software Supply Chain Failures debuted — directly relevant for the conda graph service.'
tags:
- tqr
- coding
- python
- security-engineering
- supply-chain
status: stable
generated:
  by: process:tqr-import-pipeline
  at: '2026-11-14T21:20:00Z'
verified:
- by: human:maintainer
  at: '2026-11-14T21:20:00Z'
stale_after: '2027-05-14'
ccm_layer: L3
tqr_version: 2026.11.13
---

# Security Playbook (2026)

> **Scope:** OWASP ASVS 5.0, OWASP Top 10:2025, STRIDE/LINDDUN/PASTA, Defense-in-Depth, SAST/DAST tools.

**Why →** Standards refresh year: ASVS 5.0 (May 2025) and Top 10:2025 (Nov 2025) both landed. **A03 Software Supply Chain Failures debuted** — directly relevant for the conda graph service.

---

## The 2026 standards stack

| Standard | Version | What for |
|---|---|---|
| **OWASP ASVS** | **5.0** (May 30, 2025) | ~350 requirements, 17 chapters, L1/L2/L3 |
| **OWASP Top 10** | **2025** (Nov 2025 RC, finalizing) | Risk prioritization |
| **NIST SP 800-218 SSDF** | 1.1 + 800-218A (AI) | Secure dev framework |
| **CVSS** | v4.0 | Vulnerability scoring |
| **SLSA** | v1.2 (Nov 2025) | Supply chain — see [21-supply-chain-security.md](21-supply-chain-security.md) |

---

## OWASP Top 10:2025 — what changed

| Rank | 2021 | 2025 |
|---|---|---|
| A01 | Broken Access Control | Broken Access Control (now includes SSRF) |
| A02 | Cryptographic Failures | **Security Misconfiguration** (was #5) |
| A03 | Injection | **Software Supply Chain Failures** *(NEW)* |
| A04 | Insecure Design | Insecure Design |
| A05 | Security Misconfiguration | Cryptographic Failures |
| A06 | Vulnerable Components | (Merged into A03) |
| A07 | Auth Failures | Auth Failures |
| A08 | Software & Data Integrity | Software & Data Integrity |
| A09 | Logging Failures | Logging & Alerting Failures |
| A10 | SSRF | **Mishandling of Exceptional Conditions** *(NEW)* |

Built from ~175k CVE → CWE mappings.

---

## ASVS 5.0 — what's new

1. **Restructured levels** — L1 lower friction.
2. **Post-quantum considerations** in crypto chapter.
3. **NIST SP 800-63 password alignment**.
4. **New chapters**: Web Frontend Security, Self-Contained Tokens.

**Target for the conda graph service: ASVS L2.**

Verification list: https://github.com/OWASP/ASVS

---

## Threat modeling — pick the right method

| Method | Use for | When |
|---|---|---|
| **STRIDE** | Design phase | Per-component threats (Spoofing, Tampering, Repudiation, Info disclosure, DoS, Elevation) |
| **LINDDUN** | Privacy | When PII is in scope |
| **PASTA** | Risk-driven | enterprise-critical systems; aligns risk → controls |
| **Attack Trees** | Specific scenario | "How could attacker do X?" |

For maintainer's pet project: STRIDE per data-flow boundary; LINDDUN if user identities enter the graph.

---

## Defense-in-Depth layers (Python)

Your DiD playbook applied to the pet project:

| Layer | Tools |
|---|---|
| 1. Input validation | Pydantic `extra='forbid'`, `BeforeValidator` |
| 2. Authn/Authz | OAuth 2.1 + JWT (short-lived), RBAC via FastAPI deps |
| 3. Transport | TLS 1.3, HSTS, certificate pinning for known peers |
| 4. Storage | Pgcrypto for sensitive cols, KMS for keys |
| 5. Secrets | AWS Secrets Manager, never env vars in repo |
| 6. Logging | Structured JSON, no secrets, correlation IDs |
| 7. Dependency hygiene | `pip-audit`, `uv audit`, Dependabot |
| 8. Supply chain | PEP 740, SLSA L3 — see doc 21 |
| 9. Runtime | Lambda least-privilege IAM, VPC isolation |
| 10. Detection | CloudWatch + Sentry alerts on anomalies |

---

## Python security toolchain

```yaml
# .github/workflows/security.yml
# Why: layered scanning — each catches what the others miss
jobs:
  sast:
    steps:
      - uses: returntocorp/semgrep-action@v1
        with: { config: 'p/owasp-top-ten p/python p/secrets' }
      - run: bandit -r src/ -f json -o bandit.json
  deps:
    steps:
      - run: uv audit  # OSV-backed
      - run: pip-audit --strict --requirement requirements.txt
  secrets:
    steps:
      - uses: gitleaks/gitleaks-action@v2
```

### Tools (2026 versions)

| Tool | Purpose | Notes |
|---|---|---|
| **Semgrep** | SAST | Updated all 4k+ rules to OWASP 2025; free OSS + Pro |
| **Bandit** | Python-specific SAST | Complementary to Semgrep |
| **pip-audit** | Dep scanning | PyPA, OSV-backed |
| **safety** | Dep scanning | Secondary check |
| **gitleaks** | Secrets in repo | Pre-commit + CI |
| **trufflehog** | Deep history scan | Schedule weekly |
| **CodeQL** | SAST | GitHub-native; complementary |

---

## Pydantic patterns for security

```python
# conda-helpers/security/safe_types.py
# Why: BeforeValidator at the boundary; strict=True everywhere inside
from typing import Annotated
from uuid import UUID
from pathlib import Path
from datetime import datetime
from ipaddress import IPv4Address
from pydantic import BeforeValidator

PathFromStr = Annotated[Path, BeforeValidator(lambda v: Path(v) if isinstance(v, str) else v)]
UUIDFromStr = Annotated[UUID, BeforeValidator(lambda v: UUID(v) if isinstance(v, str) else v)]
DateTimeFromStr = Annotated[datetime, BeforeValidator(
    lambda v: datetime.fromisoformat(v) if isinstance(v, str) else v
)]
IPv4FromStr = Annotated[IPv4Address, BeforeValidator(
    lambda v: IPv4Address(v) if isinstance(v, str) else v
)]
```

This is your `safeconf` lesson generalized. Use everywhere YAML/JSON parsing meets strict Pydantic.

---

## Auth patterns (FastAPI)

```python
# pet-project/api/auth.py
# Why: OAuth2 + PyJWT; short-lived access (15min) + refresh (7d)
from datetime import datetime, timedelta, UTC
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
import jwt

oauth2 = OAuth2PasswordBearer(tokenUrl="/auth/token")

def create_access_token(sub: str, ttl: timedelta = timedelta(minutes=15)) -> str:
    return jwt.encode({"sub": sub, "exp": datetime.now(UTC) + ttl},
                      key=settings.jwt_secret, algorithm="HS256")

async def current_user(token: Annotated[str, Depends(oauth2)]) -> User:
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=["HS256"])
        return await get_user(payload["sub"])
    except jwt.PyJWTError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED)
```

---

## Logging — what NOT to log

Never log: passwords, tokens, API keys, full SSNs, full credit cards, PHI, raw request bodies for auth endpoints.

```python
# conda-helpers/logging/safe_logger.py
# Why: filter known sensitive keys before structured logging emits
SENSITIVE_KEYS = {"password", "token", "api_key", "authorization", "cookie", "secret"}

def redact(record: dict) -> dict:
    return {k: ("***" if k.lower() in SENSITIVE_KEYS else v) for k, v in record.items()}
```

---

## Closing sections

**Lesson →** Security is layered (DiD) and economically scaled (BSSN). Hit ASVS L2 for non-critical services; L3 only when the threat model demands it. Spending L3 effort on L1 systems is the most common waste.

**For future →** When you publish the OSS utility, run it through Semgrep + Bandit + pip-audit in CI from commit one. Late-stage security retrofit is 10× the effort.

**Automate it →** `conda-helpers/security/security_baseline.py` — runs Semgrep + Bandit + pip-audit + gitleaks in one command; emits JSON for dashboards.

**Watch out for →**
1. Treating ASVS as a checklist instead of risk-driven. L3 on a static site is waste.
2. STRIDE without data-flow diagrams. The threats live at boundaries.
3. JWT secret in env var without rotation. Rotate quarterly minimum.
4. Logging request bodies "for debugging." That's how PII leaks happen.

**Post-mortem →** Incident → STRIDE-class it (was it Spoofing? Tampering?) → add to threat model → add detection. Without classification, post-mortems repeat themselves.

**Utility improvement →** `conda-helpers/security/{security_baseline.py, safe_types.py, redact_logger.py}`.

**Docs →** This playbook lives at `~/leadership/docs/reference/27-security-playbook.md`.
