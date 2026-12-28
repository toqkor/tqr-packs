---
name: code-security
type: Skill
description: 'Security guidelines for writing secure code. Use when writing code, reviewing code for vulnerabilities, or asking about secure coding practices like ''check for SQL injection'' or ''review security''. IMPORTANT: Always consult this skill when writing or reviewing any code that handles user input, authentication, file operations, database queries, network requests, cryptography, or infrastructure configuration (Terraform, Kubernetes, Docker, GitHub Actions) — even if the user doesn''t explicitly mention security. Also use when users ask to ''review my code'', ''check this for bugs'', or ''is this safe''.'
status: stable
tags:
- tqr
- skill
- code-security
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
# Code Security Guidelines

Comprehensive defense-in-depth engineering standards for writing, analyzing, and refactoring secure software across modern technology stacks, with deep-tier specialization in Python, TypeScript/JavaScript, Go, and cloud infrastructure.

---

## 1. The 20-Layer Defense-in-Depth (DiD) Checklist

When writing or reviewing code, apply the 20-layer security checklist spanning the complete development lifecycle:

### Design-Time (Before Code)
1. **Threat Model:** Component-level STRIDE analysis, trust boundary mapping, LINDDUN for PII. (See `Threat Modeling Runbook`).
2. **Trust Boundaries:** Explicitly enumerate process, network, tenant, and privilege transitions.
3. **Secure Defaults:** Make APIs hard to misuse and safe by default (`yaml.safe_load`, parameterized DB drivers).
4. **Capability Narrowing:** Pass the least-privileged object required (`ReadOnlyBuffer`, not full `DatabaseSession`).
5. **Parse, Don't Validate:** Transform unvalidated external inputs into strongly typed domain objects at the system perimeter.

### Build-Time (Code Implementation)
6. **Type-Driven Design:** Pydantic v2.13+ schemas, strict dataclasses with invariants, `typing.Final`, `Protocol`.
7. **Perimeter Input Validation:** Strict size, charset, regex, and shape boundaries on untrusted inputs.
8. **Safe Deserialization:** Strictly prohibit `pickle`, `marshal`, `shelve`, `dill`, and unsafe YAML. Use `safetensors` for ML models, `tomllib`/`json` for data.
9. **Injection Prevention:** Parameterize all queries, shells, LDAP, and code evaluations. Zero string formatting into interpreters.
10. **Audited Cryptography:** Use `pyca/cryptography` or WebCrypto; never write custom crypto or use MD5/SHA1 for security.
11. **Secrets Hygiene:** Isolate secrets via Pydantic `SecretStr`, scrub memory buffers, and prevent leaks in logs and error traces.

### Runtime Execution
12. **Fail Closed:** Default deny on missing permissions, fail-safe degradation on downstream service crashes.
13. **Resource Limits & Anti-DoS:** Enforce explicit I/O timeouts, bounded queues, bounded caches, and circuit breakers.
14. **Audit Hooks:** Register runtime hooks (e.g. PEP 578 `sys.addaudithook`) for sensitive system calls and tool executions.
15. **Redacted Structured Logging:** Structured telemetry (`structlog`) with automated masking of credentials, tokens, and PII.
16. **Observability as Defense:** OpenTelemetry tracing on authentication, authorization, and administrative boundaries.

### Supply-Chain & Release
17. **Dependency Pinning & Hashing:** Lockfiles with SHA-256 hashes (`pylock.toml` PEP 751, `uv.lock`, `--require-hashes`).
18. **Signed Attestations & Provenance:** PEP 740 Sigstore attestations on PyPI via Trusted Publishers; cryptographically signed git commits.
19. **Continuous Security Scanning:** Automated CI gates with `pip-audit`, `osv-scanner`, `trivy`, and CodeQL.

### Maintenance
20. **Regression Armor:** Every resolved vulnerability MUST be paired with a characterization/negative test and property test to prevent regression.

*Reference:* Full 20-layer specification in `Defense-in-Depth Checklist Runbook`.

---

## 2. Injection Prevention (CWE-78, CWE-89, CWE-94)

Injection occurs when untrusted user input is concatenated directly into an interpreter or execution engine.

### CWE-78: OS Command Injection
- **Mechanism:** Passing unescaped shell metacharacters (`;`, `&`, `|`, `$()`, backticks) to system execution APIs.
- **Vulnerable Pattern:**
  ```python
  # ❌ VULNERABLE: shell=True with formatted command string
  import subprocess

  subprocess.run(f"ping -c 1 {user_ip}", shell=True)
  ```
- **Defensive Pattern:**
  ```python
  # ✅ SECURE: Argument vector sequence, shell=False, explicit timeout
  import subprocess

  subprocess.run(["ping", "-c", "1", user_ip], shell=False, check=True, timeout=5.0)
  ```
- **Invariant:** Never pass `shell=True`. Pass commands strictly as a `list[str]`. If user input must be formatted for an OS utility, sanitize against strict character allowlists (`^[a-zA-Z0-9_\-\.]+$`).

### CWE-89: SQL Injection
- **Mechanism:** Constructing SQL queries via string interpolation, format strings, or unescaped concatenation.
- **Vulnerable Pattern:**
  ```python
  # ❌ VULNERABLE: Direct f-string interpolation
  cursor.execute(f"SELECT * FROM users WHERE email = '{user_email}' AND tenant_id = {tenant_id}")
  ```
- **Defensive Pattern:**
  ```python
  # ✅ SECURE: Parameterized query binding
  cursor.execute(
      "SELECT id, username, email FROM users WHERE email = :email AND tenant_id = :tenant_id",
      {"email": user_email, "tenant_id": tenant_id},
  )
  ```
- **ORM Discipline:** When using SQLAlchemy, Peewee, or Django ORM, never use `text()` or raw SQL clauses without bind parameters. Always bind tenant identifiers to prevent multitenant cross-boundary data leakage.

### CWE-94: Code Injection
- **Mechanism:** Invoking `eval()`, `exec()`, or dynamic module loading on unvalidated external strings.
- **Vulnerable Pattern:**
  ```python
  # ❌ VULNERABLE: Arbitrary code execution
  result = eval(user_math_expression)
  ```
- **Defensive Pattern:**
  ```python
  # ✅ SECURE: Safe literal parsing or AST state machine
  import ast

  # For data literals:
  safe_data = ast.literal_eval(user_literal_string)

  # For mathematical expressions: use a dedicated arithmetic parser / AST visitor
  # that strictly allows only BinOp (+, -, *, /) and Constant(int, float).
  ```
- **Invariant:** Zero execution of untrusted text as code. Use deterministic parsers or sandboxed interpreters with formally bounded capabilities.

*Reference:* Full patterns in `Injection Prevention Runbook`.

---

## 3. Safe Deserialization (CWE-502)

Deserializing untrusted data with formats that support object instantiation or callable reconstruction leads to immediate Remote Code Execution (RCE).

### Dangerous Serializers (Prohibited on Untrusted Data)
- `pickle` (`pickle.loads`, `pickle.load` — execute arbitrary Python opcodes via `__reduce__`)
- `yaml.load(data)` (PyYAML default constructor can instantiate arbitrary Python classes; use `yaml.safe_load`)
- `marshal`, `shelve`, `dill`, `jsonpickle`

### Defensive Deserialization Patterns
1. **Structured Data:** Use standard `json` paired with Pydantic v2 `TypeAdapter` or strict Pydantic models with `extra="forbid"`.
   ```python
   from pydantic import BaseModel, ConfigDict


   class UserPayload(BaseModel):
       model_config = ConfigDict(strict=True, extra="forbid", frozen=True)
       user_id: int
       username: str


   # Parse safely at system boundary
   payload = UserPayload.model_validate_json(raw_json_str)
   ```
2. **Machine Learning Models & Tensors:** Use `safetensors` instead of `.bin` or `.pt` pickle checkpoints.
   ```python
   from safetensors.torch import load_file, save_file

   # Pure zero-copy tensor storage with zero executable code
   tensors = load_file("model.safetensors")
   ```
3. **Configuration Files:** Use standard library `tomllib` (`tomllib.loads`) or `yaml.safe_load`.

*Reference:* In-depth guide in `Safe Deserialization Runbook`.

---

## 4. Static Analysis Stack

Automate defensive verification through a strict, multi-layered static analysis pipeline:

| Analyzer | Target | Core Enforcement Rules |
|:---|:---|:---|
| **Ruff (`--select S`)** | Bandit Security Rules in Python | `S101` (assert in prod), `S102` (`exec`), `S105`/`S106` (hardcoded passwords), `S108` (insecure `/tmp`), `S602` (`subprocess(shell=True)`), `S301` (`pickle`). |
| **Semgrep** | Semantic & AST Pattern Matching | `p/python`, `p/owasp-top-ten`, `p/secrets`, custom rules enforcing parameterized queries and AST boundaries. |
| **Mypy (`--strict`)** | Type Invariants & Boundary Proofs | Disallow untyped defs, forbid implicit optionals, verify strict protocol compliance and type narrowing. |
| **pip-audit / osv-scanner** | Dependency Supply-Chain Audit | Scan all installed and locked packages against Open Source Vulnerabilities (OSV) database. |

### Verification Script Example
```bash
# Fast pre-commit / CI security gate
ruff check --select S,B,E,F src/
mypy --strict src/
semgrep scan --config auto --error src/
pip-audit --require-hashes -r requirements.lock
```

*Reference:* Configuration and rule setups in `Static Analysis Stack Runbook`.

---

## 5. Security Decision Matrix

| Threat Category | Primary Risk | Mandatory Defensive Pattern | Runbook Link |
|:---|:---|:---|:---|
| **Command Injection** | CWE-78 | `subprocess.run(list, shell=False, timeout=...)` | `02e-injection-prevention.md` |
| **SQL Injection** | CWE-89 | Parameterized bind variables, tenant-scoped queries | `02e-injection-prevention.md` |
| **Deserialization** | CWE-502 | `safetensors` for ML, Pydantic for JSON, `yaml.safe_load` | `02d-safe-deserialization.md` |
| **Static Verification** | Linters/SAST | Ruff S-rules + Semgrep + Mypy strict in CI | `02h-static-analysis-stack.md` |
| **Full Lifecycle DiD** | Multi-layer | 20-layer security checklist across development lifecycle | `defense-in-depth-python-checklist.md` |

---

## 🛡️ TQR Package Integration
This skill operates strictly under the TQR framework and must always use the `tqr` Python package (`import tqr`, `from tqr import TqrClient`, or `tqr.batteries`) and the unified CLI (`tqr battery run code-security`) for all subroutines, verification checks, and state transitions. Never bypass the `tqr` runtime or Gate 0 security invariants.
