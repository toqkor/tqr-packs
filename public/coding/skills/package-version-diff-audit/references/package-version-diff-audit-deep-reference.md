---
name: package-version-diff-audit
type: Skill
description: Compare two versions of any Python package (such as email_delivery_sdk or any SDK/library) across a release tag and a feature branch or stacked branch series before release, detecting breaking API, PEP 562 lazy-import, __slots__, mock-patch, typing, runtime-validation, and packaging changes against downstream consumer code.
version: 1.0.0
skill_kind: methodology
freedom: medium
status: stable
tags:
  - tqr
  - python
  - semver
  - api-contract
  - breaking-changes
  - release-audit
  - code-review
  - backwards-compatibility
ccm_layer: coding-standards
tqr_version: "2026.11.22"
generated:
  by: agent:antigravity
  at: "2026-11-22T10:00:00Z"
verified:
  - by: human:maintainer
    at: "2026-11-22T10:00:00Z"
stale_after: "2027-05-22"
metadata:
  okf_version: '0.3'
  icon: "🔍"
---
## 📐 TQR Concept Contract

```yaml
routing:
  when:
    [
      compare-versions,
      package-diff-audit,
      breaking-change-audit,
      release-contract-audit,
      stacked-branches-diff,
      semver-compatibility,
      api-delta,
      upgrade-audit,
    ]
  reads:
    - okf/standards/classic-tdd.md
    - okf/standards/proposal-rationale.md
    - domains/coding/ccm/README.md
  never_load:
    - okf/ccm-playbook.md
  tools: [call_mcp_tool, run_command, read_file, write_file, edit_file]
  computations:
    - skills/package-version-diff-audit/scripts/audit_package_delta.py
  artifact: optional
```

# Skill: Package Version & Stacked-Branch API Contract Auditor

Compare a released baseline tag (e.g. `v1.9.1`) against a target branch, `WORKTREE`, or stacked branch series (`wave-1..wave-N`). Cross-check AST, runtime, mock, typing, and packaging deltas against consumer code (`10,000+` LOC) to ship minor releases with zero breaks.

## ⚡ Core Execution & `tqr` Commands (First-100-Lines Core)

1. **Diff Against the Release Tag:** Fetch tags (`git fetch origin --tags`) and audit `base_tag..target_branch` (plus `--branches b1,b2,...`) so merged intermediate waves stay visible.
2. **Run Deterministic Probe ([scripts/audit_package_delta.py](../scripts/audit_package_delta.py)):** Check AST signatures, PEP 562 submodules, `__slots__` breaks, `mock.patch` targets, `pyproject.toml` floors, and baseline test replay.
3. **Classify Findings Across 5 Severities:** Use `BREAKING` | `BEHAVIORAL_SHIFT` | `TEST_MOCK_BREAK` | `TYPECHECK_BREAK` | `SAFE_ADDITION` (and `UNVERIFIED_EXTERNAL_ASSUMPTION` for server assumptions).
4. **Remediate Breaks via Classic TDD:** Write a failing Red test first, add the smallest non-breaking shim, and verify with `ub-mode` and `mypy --strict`.

```bash
# 1. Audit latest release tag vs target branch (or WORKTREE / stacked wave series) + optional consumer app:
python3 \
  ~/.local/share/tqr/skills/package-version-diff-audit/scripts/audit_package_delta.py \
  --repo /path/to/pkg-repo \
  --base v1.9.1 \
  --target wave-6-async-client \
  --branches wave-1,wave-2,wave-3,wave-4,wave-5,wave-6 \
  --consumer-repo /path/to/downstream-app \
  --run-base-tests \
  --emit-bundle /tmp/audit_bundle.txt \
  --json-out /tmp/audit_report.json

# 1b. Audit uncommitted working-tree shims directly before committing (`--target WORKTREE`):
python3 \
  ~/.local/share/tqr/skills/package-version-diff-audit/scripts/audit_package_delta.py \
  --repo /path/to/pkg-repo --base v1.9.1 --target WORKTREE

# 2. TQR CLI & MCP governance gates:
tqr battery run package-version-diff-audit --params '{"base": "v1.9.1", "target": "HEAD"}'
tqr battery run ub-mode --params '{"source_or_path": "pkg_dir/module.py"}' --json
tqr pdd rationale path/to/audit_report.md --json
```

```python
from tqr import TqrClient

client = TqrClient()
gate0 = client.gate0.inspect("audit_package_delta.py --base v1.9.1 --target HEAD")
tdd_plan = client.pdd.plan_tdd_waves(
    findings=[{"id": "#BC-1", "title": "PEP 562 lazy submodule parity", "scope": "core", "severity": "critical"}],
    partitions=[],
)
```

---

## 🎯 Six-Surface Pre-Release Contract Checklist

Inspect every changed hunk in `git diff <base_tag>..<target_ref> -- <pkg>/ pyproject.toml setup.py setup.cfg` against these six high-risk surfaces:

| # | Contract Surface | High-Frequency Subtle Regressions to Catch | Non-Breaking 1.x Remediation Pattern |
| :- | :--- | :--- | :--- |
| **1** | **Runtime Validation & Exceptions** | Stricter URL/SSRF/path guards, `bool`-vs-`int` guards (`isinstance(x, bool)`), fail-loud stream/JSON parsing, exception MRO changes, retry exhaustion error classes. | Keep genuine CWE security blocks; preserve exception base classes (`issubclass(NewErr, OldErr)`); document input cast requirements for callers. |
| **2** | **`__slots__`, PEP 562 & Module Splits** | **(a)** PEP 562 `__init__.py` resolving `pkg.Class` but breaking `import pkg; pkg.submod` (`AttributeError` in fresh processes); **(b)** adding `__slots__` without `__dict__` breaking `monkeypatch.setattr(instance, "method", ...)`; **(c)** local `from pkg.sub import Cls` bypassing `patch("pkg.mod.Cls")`; **(d)** extracted helpers bypassing overridden `self._hook()` methods on subclasses. | **(a)** Add allowlisted `_LAZY_SUBMODULES` in `pkg/__init__.py` + subpackages; **(b)** document class-level `patch.object(Cls, ...)` or provide `MockClient`; **(c)** check `globals().get("Cls")` before lazy import; **(d)** dispatch via `self._hook()` with $O(1)$ `cls._hook is not Base._hook` fast-skip. |
| **3** | **Serialization, Headers & Fingerprints** | Case-sensitive `Content-Type` lookups vs case-insensitive header overrides (`CWE-436`), `MappingProxyType` JSON serialization crashes, multipart boundary stripping, `Idempotency-Key` digest input changes. | Scan header keys with `k.lower() == "content-type"`, match `"+json"`, coerce `Mapping` via `dict(data)`, and flag digest changes for golden-header tests. |
| **4** | **Transport, Env Isolation & Lifecycle** | Flipping `trust_env` (`True` $\rightarrow$ `False`) ignoring corporate `HTTPS_PROXY` / `REQUESTS_CA_BUNDLE` / `.netrc`, disabling redirects (`allow_redirects=False`), `dry_run` empty response bodies breaking `.json()`, closed-session re-entry. | Expose opt-in `Config(trust_env=True)`, populate valid synthetic JSON on `dry_run`, and self-heal session pools on context re-entry. |
| **5** | **Static Typing (`.pyi` & `py.typed`)** | `.pyi` stubs importing optional extras (`httpx2`, `orjson`), narrowing `Mapping` to `dict`, omitting `__getattr__` fallback on dynamic routers, or `async def` vs `def` on `AsyncGenerator` methods. | Test standalone `mypy --strict` and `pyright` in a clean `venv` **without** optional extras installed; sync `.pyi` via deterministic AST script. |
| **6** | **Packaging & Dependency Floors** | Accidental promotion of optional extras into `[project].dependencies`, `requires-python` floor bumps in minor releases, missing `*.pyi` / `py.typed` in `[tool.setuptools.package-data]`, or Conda `run` vs `run_constrained` leaks. | Keep `[project].dependencies` minimal; gate extras under `[project.optional-dependencies]`; verify wheel contents (`unzip -l dist/*.whl`). |

---

## 📋 Required Audit Finding Format

Report every non-trivial delta using this exact five-field schema:

- **Severity**: `BREAKING` | `BEHAVIORAL_SHIFT` | `TEST_MOCK_BREAK` | `TYPECHECK_BREAK` | `SAFE_ADDITION`
- **Source**: Exact file, symbol, and diff line range in `<PACKAGE_DIFF>`.
- **Baseline vs. Target Delta**: Exact runtime, wire, or type-checker behavior before and after.
- **Impacted Call Sites**: Exact `file:line` references in internal suites/samples or `<APPLICATION_CODE>` (or `None found in scanned codebase`).
- **Action Required**: Minimal non-breaking SDK shim (implemented via Classic TDD) or downstream caller/test adjustment.

Mark any unverified upstream API behavior explicitly as `UNVERIFIED_EXTERNAL_ASSUMPTION`.

---

## 🛡️ TQR Governance & Safety Invariants

- Operates under TQR Gate 0 (`tqr_gate0_inspect`), Classic TDD (`tqr_classic_tdd`), `tqr battery run ub-mode`, and `tqr_security_gate` (`quipu-` attestation).
- Never invokes shell subprocess execution; `scripts/audit_package_delta.py` uses strict `list[str]` argv sequences, isolated temp directories, and zero network calls.
