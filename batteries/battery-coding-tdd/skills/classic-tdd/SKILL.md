---
name: classic-tdd
type: Skill
description: Enforce Plan-Gated AI-Driven Classic TDD (Red -> Minimal Green -> AST/Benchmark Refactor) as the default methodology for Python engineering and Senior Code Review remediation in TQR.
version: 1.0.0
skill_kind: encoded_preference
freedom: medium
status: stable
tags:
  - tqr
  - tdd
  - testing
  - code-review
  - remediation
  - python
  - refactoring
  - clean-code
ccm_layer: coding-standards
tqr_version: "2026.11.14"
generated:
  by: agent:antigravity
  at: "2026-11-19T23:30:00Z"
verified:
  - by: human:pack
    at: "2026-11-19T23:30:00Z"
stale_after: "2027-05-19"
metadata:
  okf_version: '0.3'
  icon: 🧪
---
## 📐 TQR Concept Contract

```yaml
routing:
  when:
    [
      tdd,
      test-driven-development,
      code-review-remediation,
      regression-test,
      red-green-refactor,
      bugfix,
      python-development,
      refactor,
    ]
  reads:
    - okf/standards/classic-tdd.md
    - rules/classic-tdd.md
    - domains/coding/runbooks/engineering/classic-tdd-and-review-remediation-playbook.md
  never_load:
    - okf/ccm-playbook.md
  tools: [call_mcp_tool, run_command, read_file, write_file, edit_file]
  artifact: optional
```

# Skill: Classic AI-Driven TDD & Code-Review Remediation

Enforces Kent Beck's canonical **Red $\rightarrow$ Minimal Green $\rightarrow$ Clean Refactor** cycle, Robert C. Martin's Three Laws, Michael Feathers's characterization locking, and AI-Driven Planner/Executor role separation (`realpython.com/tdd-ai-agents/`) across all Python engineering and **Comprehensive Senior Engineering Code Review** remediations.

## ⚡ Core Checklist & `tqr` Execution (First-100-Lines Core)

1. **Stage 0 — Premise Attack, Test-Lock & Wave Partition:** Freeze interfaces and acceptance criteria (`plan.md`), write/lock characterization tests (`TQR_TEST_LOCK_FILE` + `PreToolUse`), and partition review findings into Stage 1 Sequential Core vs Stage 2 Bernstein-disjoint parallel leaves (`tqr_concurrency_gate`).
2. **Stage 1 — RED (Failing Witness First):** Write non-tautological regression tests and **observe exact failure reasons** (`AssertionError`, `DID NOT RAISE`, exact parser diff) under `pytest -W error` *before* touching production modules.
3. **Stage 2 — GREEN (Minimal Compliant Code):** Implement the smallest production delta passing locked Red tests with zero speculative wrappers (`YAGNI`), keeping test assertions untouched unless tests themselves violate the locked contract. Enforce bugfix test-file write lock via `tqr.review.check_bugfix_test_write_lock()` and verify undo-the-fix witness failure via `tqr.review.verify_undo_fix_witness()` (T3.3, T3.6).
4. **Stage 3 — REFACTOR (`ub-mode` + Benchmarks + Rationale):** Eliminate AST clones (`DRY < 0.80`), hold complexity `CRAP < 10`, protect `__slots__`/hot paths, document decisions with 5-Layer First-Principles Rationale (`tqr pdd rationale`), and pass `pytest -W error --cov-branch`, `ruff`, `mypy --strict`, `pyright`, `bandit`, and `tqr_security_gate`.

```python
from tqr import TqrClient

client = TqrClient()
waves = client.pdd.plan_tdd_waves(
    findings=[
        {"id": "#1", "title": "Case-insensitive Content-Type parser", "scope": "core", "severity": "critical"},
        {"id": "#4", "title": "Safe harvester CLI script", "scope": "scripts", "severity": "normal"},
    ],
    partitions=[{"task_id": "scripts_worker", "reads": ["scripts/harvester.py"], "writes": ["scripts/harvester.py", "tests/regression/test_scripts_tdd.py"]}],
)
tpl = client.pdd.tdd_template("PR Review Remediation", findings=["#1 Header parser", "#4 Harvester CLI"])
report = client.pdd.verify_tdd(tpl, strict_order=True, expected_findings=2)
```

```bash
# Plan waves, generate templates, audit TDD ledgers, and verify AST hygiene:
tqr pdd tdd --template --title "Review Remediation" --findings "#1 Auth fix,#2 Proxy map"
tqr pdd tdd path/to/tdd_remediation_report.md --expected-findings 14 --json
tqr battery run classic-tdd --text path/to/tdd_remediation_report.md --json
tqr battery run ub-mode --params '{"source_or_path": "pkg/module.py"}' --json
```

---

## 🎯 World-Class Methodology & Division of Labor

| Phase | Owner / Model Role | Artifact & Witness Requirement | Hard Gate |
| :--- | :--- | :--- | :--- |
| **0. Spec & Partition** | Planner (`Orchestrator`) | Frozen contract, interface signatures, Bernstein read/write partition sets | `tqr_concurrency_gate` (`parallel_safe=True`) |
| **1. RED** | Planner / Author | Regression & property tests executed *before* production edits | Observed non-tautological failure output (`pytest -W error`) |
| **2. GREEN** | Executor / Subagent | Minimal production diff matching contract; test files protected by `TQR_TEST_LOCK_FILE` | All new + existing suite tests pass (`0` warnings-as-errors) |
| **3. REFACTOR** | Executor + Cross-Pool Verifier | Sans-I/O extraction, `< 10` CC helpers, `__slots__`, benchmark parity, docs/stubs synced | `tqr battery run ub-mode` (`passed=True`), `mypy --strict`, `pyright` |
| **4. ATTEST** | Coordinator (`tqr`) | 6-gate TDD ledger + 5-Layer Rationale + DiD security scan | `tqr pdd tdd`, `tqr pdd rationale`, `tqr_security_gate` (`quipu-` seal) |

### Why AI-Driven TDD Solves the Two Core LLM Failure Modes
1. **Unambiguous Executable Specification:** Prose instructions leave corner-case semantics underspecified; executable failing Red tests pin exact return types, exception classes, boundary inputs, and wire invariants (`Content-Type: application/problem+json`, `trust_env=False`, empty HMAC keys).
2. **Objective Hallucination Filter:** Synthesized code frequently *looks* idiomatic while harboring subtle edge bugs (`TOCTOU`, silent `0`-offset seeks on slices, unclosed resources, `TimeoutError` MRO omissions). Observing Red $\rightarrow$ Green transitions defeats confirmation bias.

---

## 🔧 3-Stage Senior Code-Review Remediation Workflow

### Stage 0 — Characterization & Anti-Tautology Guard
Before fixing any finding in a PR or legacy subsystem:
- Lock existing working behaviors with characterization tests (Feathers's Golden Master).
- Inspect existing tests in the diff for **tautological assertions** (e.g., asserting a hardcoded dict rather than an observed result — recall `#14a` in PR #179) and replace them with Red-failing falsifiable tests first.
- Use **Triangulation** (Beck): write at least two distinct edge examples per invariant (e.g., `"content-type": "application/problem+json"` AND `"CONTENT-TYPE": "application/merge-patch+json"`) so hardcoding one literal cannot stay Green.

### Stage 1 — Sequential Core Shared Contracts
Findings touching shared modules (`client.py`, `endpoint.py`, `config.py`, `errors.py`, shared utils) **must** execute sequentially in small Cycles (`Cycle 1`, `Cycle 2`, ...):
1. Write targeted regression tests in `tests/regression/` for 1–2 coupled findings.
2. Run `pytest -q tests/regression/test_<cycle>.py` and capture exact failure count + exception/assertion text.
3. Implement minimal production code; run regression tests + affected unit/integration suites until 100% Green.
4. Immediately refactor any function flagged by `ub-mode`, verify performance benchmarks (`test_perf.py`, `test_boot.py`), and sync `.pyi` stubs (`AST` check) before moving to the next Cycle.

### Stage 2 — Bernstein-Disjoint Parallel Subagent Waves
Once core contracts are frozen:
- Partition remaining leaf findings (scripts/fuzz targets vs samples/packaging/CI/docs) into **strictly disjoint** read/write sets and verify via `tqr_concurrency_gate` (`workspace: "share"` or isolated non-overlapping file paths).
- Each subagent enforces its own Red (`N failed`) $\rightarrow$ Green (`N passed`) $\rightarrow$ `ub-mode` Refactor cycle independently and returns exact commands, test counts, and modified file lists.

### Stage 3 — Full Verification Pyramid & Attested Rationale
After Stage 2 merges cleanly, run the complete matrix **after the final edit**:
- **Tests & Warnings-As-Errors + Branch Coverage:** `pytest -q -W error --cov=<pkg> --cov-branch --cov-fail-under=90`
- **Property, Stateful & Fuzz Gates:** Hypothesis strategies / `RuleBasedStateMachine`, `mutmut`, Atheris libFuzzer dictionary/target smoke checks.
- **Static & Memory Gates:** `ruff check .`, `ruff format --check`, `mypy --strict`, `pyright`, AST `.pyi` parity, `slotscheck`.
- **Security, Docs & Supply-Chain Gates:** `bandit`, `zizmor`, `typos`, `pip-audit`, `lychee --include-fragments`, `tqr_security_gate`.
- **Ledger & 5-Layer Rationale Seal:** Audit the remediation report with `tqr pdd tdd` + `tqr pdd rationale`.

---

## 🚫 Forbidden Anti-Patterns (Fail Gate Immediately)
- Writing production fixes **before** observing a Red failure on a new regression test.
- Mixing structural refactoring with behavioral bug fixes inside the same unverified step.
- Weakening or rewriting locked test assertions (`TQR_TEST_LOCK_FILE`) just to force Green builds.
- Launching parallel writers on overlapping core files (`tqr_concurrency_gate` `WRITE_WRITE_HAZARD`).
- Using unsafe string shell execution (always use strict `list[str]` argv sequences via `tqr.security.subprocess_safe`).
- Claiming completion without running the full suite after the **final** edit (`verification-before-completion`).

---

## 🛡️ TQR Package Integration
This skill operates strictly under the TQR framework and must always use the `tqr` Python package (`import tqr`, `from tqr import TqrClient`, or `tqr.batteries`), MCP tool `tqr_classic_tdd`, and the unified CLI (`tqr battery run classic-tdd` / `tqr pdd tdd`) alongside `okf/standards/classic-tdd.md`, `rules/classic-tdd.md`, and the `PR #179 Case Study Runbook`. Always honor Gate 0 invariants and safety boundaries.
