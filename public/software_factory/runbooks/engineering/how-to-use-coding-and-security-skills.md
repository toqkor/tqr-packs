---
type: Runbook
title: "Runbook: How to Use Coding, Security & Cognitive Skills"
description: "Operational playbook detailing triggers, input/output contracts, step-by-step procedures, and execution examples for TQR skills."
tags: [coding, security, cognitive-os, skills, usage, playbooks, procedures]
status: stable
generated: { by: "process:tqr-import-pipeline", at: "2026-10-19T20:00:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-10-19T20:00:00Z" }
stale_after: "2027-04-19"
ccm_layer: runbooks
domain: coding
subdomain: engineering
tqr_version: "2026.10.20"
---

# Runbook: How to Use Coding, Security & Cognitive Skills

**Spine:** engineered context + validated spec + closable verification + measured harness.

This runbook provides hands-on instructions, invocation examples, and verification steps for engineers and autonomous agents utilizing the TQR skills library.

---

## 📋 1. Quick Reference: When to Use Which Skill

```text
Need to design a new service or feature?
  └─► Run threat-modeling-stride (identify boundaries & STRIDE threats)
        └─► Run python-project-scaffolding (generate src/ layout & pyproject.toml)

Writing or reviewing Python code?
  ├─► Implementing enterprise logic: apply python-defense-in-depth (20-layer DiD)
  ├─► Security hardening: check code-security (injection, safe deserialization, static tools)
  ├─► REST / FastAPI endpoints: check api-security-best-practices (BOLA/BFLA, ownership query)
  ├─► Secrets / API tokens: apply secrets-management (SecretStr, zero-leak logging)
  └─► Packaging & Dependencies: run supply-chain-security (PEP 740, hash pinning, SBOM)

Testing & Verification?
  ├─► Comprehensive tests: python-testing-patterns (Hypothesis, Mutmut, Atheris)
  ├─► Refactoring code: code-simplifier (Golden Master, AST refactoring)
  ├─► Diagnosing a failure: debugging-strategies (scientific hypothesis testing)
  └─► Pre-completion gate: verification-before-completion (execute proof witness)

Autonomous AI & Architecture Decisions?
  ├─► Orchestrating complex tasks: cognitive-agent-os (HTN planning, LATS, Saga WAL)
  ├─► Architectural trade-offs: apex-architect (5-stage crucible, epistemic cutoff)
  ├─► Designing documentation / routers: context-cascade-architect (CCM, token budgeting)
  ├─► Post-mortem defect analysis: learn (5-Whys root cause, smallest ratchet)
  └─► Scheduled cleanup: maintain (5S hygiene, monthly earn-or-delete)
```

---

## 🛠️ 2. Step-by-Step Skill Procedures

### Procedure A: Scaffolding a Secure Python Library
**Primary Skills:** [`python-project-scaffolding`](file://~/.local/share/tqr/skills/python-project-scaffolding/SKILL.md) $\to$ [`python-defense-in-depth`](file://~/.local/share/tqr/skills/python-defense-in-depth/SKILL.md)

1. **Verify Environment:** Ensure you are in Conda environment `gemini-env` (`python3`).
2. **Generate Canonical Directory Tree:**
   ```bash
   mkdir -p src/my_package tests
   touch src/my_package/__init__.py
   touch src/my_package/py.typed
   ```
3. **Configure `pyproject.toml`:**
   Ensure PEP 517 build system, package discovery (`where = ["src"]`), and strict Mypy/Ruff settings.
4. **Enforce Type Annotations & PEP 561:**
   Verify `py.typed` is packaged in wheels:
   ```bash
   python -m build --wheel
   python -m zipfile -l dist/*.whl | grep "py.typed"
   ```
5. **Run DiD Static Analysis:**
   ```bash
   ruff check src/ tests/ --select S
   mypy --strict src/
   ```

---

### Procedure B: Threat Modeling an API Component
**Primary Skill:** [`threat-modeling-stride`](file://~/.local/share/tqr/skills/threat-modeling-stride/SKILL.md)

1. **Map Trust Boundaries:**
   Identify untrusted inputs (public HTTP requests, third-party webhooks), privileged contexts (database, internal APIs), and credential boundaries.
2. **Execute STRIDE Evaluation:**
   - **S (Spoofing):** Verify JWT signature, issuer, and expiration.
   - **T (Tampering):** Verify HMAC or cryptographic signatures on payloads.
   - **R (Repudiation):** Enforce append-only audit logging with machine receipts.
   - **I (Information Disclosure):** Ensure Pydantic `SecretStr` masking and zero PII leaks.
   - **D (Denial of Service):** Enforce request body size caps (`1MB`) and explicit network timeouts (`15.0s`).
   - **E (Elevation of Privilege):** Enforce tenant ownership scoping in all DB queries (`where(tenant_id == current_user.tenant_id)`).
3. **Save Threat Model Spec:**
   Write output to `docs/threat-models/<component>.md`.

---

### Procedure C: Property-Based & Mutation Testing
**Primary Skill:** [`python-testing-patterns`](file://~/.local/share/tqr/skills/python-testing-patterns/SKILL.md)

1. **Write Hypothesis Property Tests:**
   For any parser or serialization function, assert roundtrip invariance:
   ```python
   from hypothesis import given, strategies as st
   from my_package.serializer import dumps, loads

   @given(st.dictionaries(st.text(min_size=1), st.integers()))
   def test_roundtrip_invariant(data):
       assert loads(dumps(data)) == data
   ```
2. **Run Coverage-Guided Fuzzing with Atheris (for binary/parsing routines):**
   ```bash
   python tests/fuzz_target.py -max_total_time=60
   ```
3. **Verify Test Armor via Mutmut:**
   ```bash
   mutmut run --paths-to-mutate src/my_package/
   mutmut results
   ```
   *Target: mutation score $\ge 85\%$. Kill surviving mutants by adding edge-case assertions.*

---

### Procedure D: Orchestrating an Autonomous Long-Running Task
**Primary Skills:** [`cognitive-agent-os`](file://~/.local/share/tqr/skills/cognitive-agent-os/SKILL.md) $\to$ [`measure-task`](file://~/.local/share/tqr/skills/measure-task/SKILL.md)

1. **Deconstruct with HTN Planning:**
   ```bash
   python ~/src/tqr/harness/htn_planner.py --goal "Refactor auth module"
   ```
2. **Log Every Atomic Action into the Saga WAL:**
   ```bash
   python ~/src/tqr/harness/saga_journal.py append --action "BACKUP_MODULE" --payload '{"path": "src/auth.py"}'
   ```
3. **Execute Steps Within Isolated Shadow Workspaces:**
   Stage code modifications in a scratch shadow workspace before copying to destination.
4. **Track Resource Telemetry:**
   Log task scorecard at completion:
   ```json
   {"task": "refactor-auth", "units": 4, "greps": 12, "fetches": 0, "edits": 3, "tok_in": 14200, "tok_out": 2100}
   ```

---

## 🔒 3. Mandatory Safety Rules (Poka-Yoke)

1. **Never use `shell=True`:** Always invoke subprocesses with `subprocess.run(["cmd", "arg1", "arg2"])`.
2. **Never leak tokens or secrets:** Redact all API keys with `[REDACTED_KEY]` before rendering output.
3. **Never guess commands or search `/usr/bin`:** Always run Python in `python3`.
4. **Never run unverified code without characterization tests:** When refactoring, lock down current behavior with snapshot tests first.
5. **Always respect the 24 KB skill cap:** Keep all `SKILL.md` documents concise and modular; link deep documentation to runbooks.
