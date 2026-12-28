---
name: python-defense-in-depth
type: Skill
description: Complete 20-layer security checklist execution harness across code, runtime, supply chain, and deployment for Python applications.
status: stable
tags:
- tqr
- skill
- python-defense-in-depth
ccm_layer: coding-security
tqr_version: 2026.10.20
generated:
  by: human:pack
  at: '2026-09-05T22:24:00Z'
verified:
- by: agent:antigravity
  at: '2026-10-25T13:00:00Z'
  note: OKF v0.2 batch harmonization
stale_after: '2027-04-25'
---
# Python Defense-in-Depth (DiD)

Comprehensive 20-layer security engineering harness for designing, implementing, auditing, and maintaining Python applications. Grounded in the principle that no single security control is sufficient: resilient systems deploy overlapping, independent layers of defense across the entire software development lifecycle.

---

## 1. Framing: The Asymmetric Advantage

Modern application security requires layered defense. While automated scanning and AI systems accelerate vulnerability discovery and code generation, the defender retains the structural advantage **if and only if** defense-in-depth is enforced continuously on every change:

1. **Layered Defense:** No single control is trusted alone. Prefer many cheap, composable layers over a single expensive barrier.
2. **Untrusted Perimeters:** External input—including AI-generated code, model responses, and webhooks—is strictly untrusted until parsed into typed structures.
3. **Capability Narrowing:** Minimize privileges and observable surface area.
4. **Living Threat Models:** Security architecture lives in living specifications (`docs/threat-models/`), not ephemeral comments.

---

## 2. The Complete 20-Layer Defense-in-Depth Checklist

When architecting, building, or reviewing Python code, systematically verify all 20 layers:

### Phase I: Design-Time (Architecture & Specifications)
1. **Threat Model (STRIDE / PASTA):** Formulate component-level STRIDE threats and mitigation tables before writing code. (See `Threat Modeling Runbook`).
2. **Trust Boundary Identification:** Enumerate all process, network, tenant, privilege, and data classification boundaries.
3. **Secure Defaults:** Configure components to be safe out of the box (`yaml.safe_load`, parameterized DB drivers, explicit permissions).
4. **Capability Narrowing:** Pass the most restricted interface necessary (e.g., a read-only stream instead of full filesystem access).
5. **Parse, Don't Validate:** Convert unstructured external inputs into strongly typed domain values immediately upon crossing trust boundaries.

### Phase II: Build-Time (Code Implementation)
6. **Type-Driven Design:** Enforce structural guarantees via Pydantic v2.13+, dataclasses with `__post_init__` validation, `typing.Final`, and `Protocol`.
7. **Perimeter Boundary Validation:** Impose strict length, charset, range, and regex bounds at the point of ingestion.
8. **Safe Deserialization (CWE-502):** Strictly eliminate `pickle`, `marshal`, `shelve`, `dill`, and unsafe YAML. Use `safetensors` for ML models, `tomllib`/`json` for data.
9. **Injection Prevention (CWE-78/89/94):** Use `subprocess.run(..., shell=False)`, parameterized SQL queries, and avoid dynamic `eval()`/`exec()`.
10. **Audited Cryptography:** Standardize on `pyca/cryptography`. Never use custom crypto, MD5, or SHA-1 for security. Use `secrets.token_urlsafe()` for secrets.
11. **Secrets Hygiene:** Isolate credentials in Pydantic `SecretStr`, scrub sensitive memory buffers, and prevent leaks in logs and stack traces.

### Phase III: Runtime Execution & Infrastructure
12. **Fail Closed:** Ensure the system defaults to deny when permissions, configuration, or external dependencies fail.
13. **Resource Limits & Anti-DoS:** Impose explicit timeouts on all network/disk I/O, bounded queues, memory limits, and circuit breakers.
14. **Audit Hooks (PEP 578):** Register `sys.addaudithook` to record security-relevant system operations (subprocesses, socket connections, file opens).
15. **Redacted Structured Telemetry:** Implement structured logging (`structlog`) with automatic scrubbing of keys matching sensitive patterns.
16. **Observability as Defense:** Instrument OpenTelemetry spans around authentication, authorization, and sensitive pack logic.

### Phase IV: Supply-Chain & Release Integrity
17. **Dependency Pinning & Hashing:** Lock all dependencies with SHA-256 hashes (`pylock.toml` PEP 751, `uv.lock`, `--require-hashes`).
18. **Signed Releases & Provenance:** Publish using PyPI Trusted Publishers (OIDC) with PEP 740 digital attestations and signed commits via `gitsign`.
19. **Continuous Vulnerability Auditing:** Automate dependency auditing in CI using `pip-audit`, `osv-scanner`, `trivy`, and CodeQL.

### Phase V: Maintenance & Evolution
20. **Regression Armor:** For every fixed vulnerability, commit a regression test (including negative authorization, property-based, or mutation tests) proving the bug cannot return.

---

## 3. Anti-Patterns vs. Defensive Patterns

| Anti-Pattern (Vulnerable) | Defensive Pattern (Secure) | Security Impact |
|:---|:---|:---|
| `subprocess.run(f"grep {query} file", shell=True)` | `subprocess.run(["grep", query, "file"], shell=False, timeout=5.0)` | Eliminates OS command injection (CWE-78). |
| `cursor.execute(f"SELECT * FROM items WHERE id={item_id}")` | `cursor.execute("SELECT * FROM items WHERE id=:id", {"id": item_id})` | Eliminates SQL injection (CWE-89). |
| `pickle.loads(untrusted_bytes)` | `safetensors.torch.load_file()` or Pydantic JSON validation | Prevents arbitrary remote code execution (CWE-502). |
| `eval(user_expression)` | Deterministic AST visitor / state machine | Eliminates arbitrary code injection (CWE-94). |
| `requests.get(url)` (no timeout) | `httpx.get(url, timeout=10.0)` | Prevents thread/socket starvation and DoS. |
| `password == stored_hash` | `hmac.compare_digest(hash_a, hash_b)` | Eliminates timing side-channel attacks. |
| `logger.info(f"User login: {user.dict()}")` | `logger.info("user_login", user_id=user.id)` (Pydantic `SecretStr`) | Prevents credential leaks in logging aggregation. |

---

## 4. Python Implementation Harness

### 1. Perimeter Type Boundary & Safe Parsing
```python
from pydantic import BaseModel, ConfigDict, Field, SecretStr
from typing import Annotated


class UserRegistrationRequest(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    username: Annotated[str, Field(min_length=3, max_length=32, pattern=r"^[a-zA-Z0-9_\-]+$")]
    email: Annotated[str, Field(min_length=5, max_length=254, pattern=r"^[^@]+@[^@]+\.[^@]+$")]
    password: SecretStr = Field(min_length=12, max_length=128)
```

### 2. PEP 578 Runtime Security Audit Hook
```python
import sys
import structlog

log = structlog.get_logger("security.audit")


def security_audit_hook(event_name: str, args: tuple) -> None:
    """Monitors sensitive runtime events across Python internals."""
    if event_name in {"subprocess.Popen", "socket.connect", "open"}:
        log.info("runtime_security_event", event=event_name, details=str(args)[:200])


# Register at process startup
sys.addaudithook(security_audit_hook)
```

### 3. Capability-Narrowed File Access
```python
import pathlib


def read_workspace_document(relative_path: str, base_dir: str = "/workspace") -> str:
    """Reads project documents while preventing path traversal outside base."""
    base = pathlib.Path(base_dir).resolve()
    target = (base / relative_path).resolve()

    # Boundary check: verify target path is strictly inside base
    if not target.is_relative_to(base):
        raise PermissionError(f"Access denied: path escapes {base_dir}")
    if not target.is_file():
        raise FileNotFoundError("Document not found")

    return target.read_text(encoding="utf-8")[:500_000]  # Bounded read size
```

---

## 5. Defense-in-Depth Verification Workflow

Before deploying or approving Python changes, run the following automated pipeline:

```bash
# 1. Static security analysis (Bandit rules)
ruff check --select S,B src/

# 2. Strict static typing
mypy --strict src/

# 3. Supply chain dependency scan
pip-audit --require-hashes -r requirements.lock

# 4. Property-based and regression tests
pytest -q tests/
```

*Reference Runbook:* For complete specifications, architecture deep-dives, and exercise labs, see `Defense-in-Depth Python Checklist Runbook`.

---

## 🛡️ TQR Package Integration
This skill operates strictly under the TQR framework and must always use the `tqr` Python package (`import tqr`, `from tqr import TqrClient`, or `tqr.batteries`) and the unified CLI (`tqr battery run python-defense-in-depth`) for all subroutines, verification checks, and state transitions. Never bypass the `tqr` runtime or Gate 0 security invariants.
