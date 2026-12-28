---
type: Reference
title: "Classic AI-Driven TDD & Senior Code-Review Remediation Playbook"
description: World-class operational playbook combining Kent Beck, Uncle Bob ub-mode, Michael Feathers, RealPython AI-Driven TDD, and Bernstein parallel waves with email_service-apiv3-python PR #179 telemetry.
tags: [coding, python, tdd, testing, code-review, remediation, ub-mode, tqr]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-19T23:30:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-19T23:30:00Z" }
stale_after: "2027-05-19"
ccm_layer: runbooks
domain: coding
tqr_version: "2026.11.14"
---

# Classic AI-Driven TDD & Senior Code-Review Remediation Playbook

**Spine:** Engineered Context + Validated Spec + Closable Verification + Measured Harness.  
**Canonical Skill:** [`classic-tdd`](../../../../skills/classic-tdd/SKILL.md) · **Rule:** [`classic-tdd.md`](../../../../rules/classic-tdd.md) · **OKF Standard:** [`okf/standards/classic-tdd.md`](../../../../okf/standards/classic-tdd.md)

---

## 1. Theoretical & Engineering Pillars

1. **Kent Beck (*Test-Driven Development: By Example*):**
   - **Red $\rightarrow$ Green $\rightarrow$ Refactor** micro-rhythm: never debug two unknowns at once.
   - **Fake It Til You Make It**, **Triangulation** (two independent failing test inputs force genuine generalization over hardcoded special cases), and **Obvious Implementation**.
2. **Robert C. Martin (*Clean Craftsmanship* + TQR `ub-mode`):**
   - **Three Laws of TDD:** write no production code except to pass a failing unit test; write no more test than sufficient to fail; write no more production code than sufficient to pass.
   - **Make It Right (`ub-mode` AST Gates):** enforce `CRAP < 10`, structural AST clone similarity `< 0.80` (`DRY`), and zero assertion-free smoke tests after turning Green.
3. **Michael Feathers (*Working Effectively with Legacy Code*) & Martin Fowler (*Refactoring*):**
   - Freeze observable legacy behavior with **characterization tests** prior to altering architecture.
   - Strictly separate **behavior-preserving refactoring** from bug fixing so tests stay green at every intermediate commit.
4. **AI-Driven TDD Division of Labor (`realpython.com/tdd-ai-agents/`):**
   - **Epistemic Lock (`Planner`):** translates PR review findings or feature specs into executable failing regression tests before any production fix exists, eliminating prose ambiguity.
   - **Objective Truth Sensor (`Executor`):** synthesizes the minimal production fix until locked Red suites pass, iterating on real tracebacks rather than aesthetic intuition.
   - **Tamper Defense (`TQR_TEST_LOCK_FILE`):** locks regression tests in `PreToolUse` so implementation subagents cannot weaken assertions to force green builds.

---

## 2. Three-Stage Senior Code-Review Remediation Architecture

```text
Senior Review Report (#1..#N findings)
   │
   ▼  [tqr_classic_tdd / tqr pdd tdd --plan-waves]
┌──┴─────────────────────────────────────────────────────────┐
│ STAGE 0: Characterization & Tautology Purge                │
│  • Replace fake/hardcoded assertions in existing PR tests  │
│  • Lock test invariants with TQR_TEST_LOCK_FILE         │
└────────────────────────────┬───────────────────────────────┘
                             ▼
┌────────────────────────────────────────────────────────────┐
│ STAGE 1: Sequential Core Shared Contracts (Cycle 1..K)     │
│  For each shared core finding (#1, #2, #3, #7, #9a-c...):  │
│   1. Write tests/regression/test_<cycle>.py -> pytest RED  │
│   2. Implement minimal core diff -> pytest GREEN           │
│   3. Refactor (<10 CC, <0.80 DRY, __slots__, stubs, perf)  │
└────────────────────────────┬───────────────────────────────┘
                             ▼  [tqr_concurrency_gate: parallel_safe=True]
┌────────────────────────────────────────────────────────────┐
│ STAGE 2: Bernstein-Disjoint Parallel Subagent Waves        │
│  • Partition leaf subsystems (fuzz/scripts vs samples/CI)  │
│  • Enforce W_i∩W_j = ∅, R_i∩W_j = ∅, W_i∩R_j = ∅          │
│  • Each worker executes own Red -> Green -> ub-mode cycle  │
└────────────────────────────┬───────────────────────────────┘
                             ▼
┌────────────────────────────────────────────────────────────┐
│ STAGE 3: Full Verification Matrix & Attestation            │
│  pytest -W error --cov-branch | ruff | mypy --strict |     │
│  pyright | slotscheck | AST stubs | bandit | zizmor |      │
│  lychee --include-fragments | ub-mode | security-gate |    │
│  tqr pdd tdd + tqr pdd rationale (Quipu seal)        │
└────────────────────────────────────────────────────────────┘
```

---

## 3. Modern 2026 Python Verification Stack

| Layer | Mandatory Gate | Concrete Threshold / Purpose |
| :--- | :--- | :--- |
| **Correctness & Deprecations** | `pytest -q -W error --cov=<pkg> --cov-branch` | Warnings fail loudly (`0` suppressed warnings); `>= 90%` branch coverage (`98.82%` on PR #179) |
| **Property & Stateful Proofs** | `hypothesis` (`@given`, `RuleBasedStateMachine`) | Proves algebraic invariants (idempotence, roundtrip, stream cursor conservation) across shrunken counterexamples |
| **Assertion Strength & Fuzzing** | `mutmut` + Atheris libFuzzer + sanitized `.dict` | Kills surviving boundary mutants (`mutmut_paths`); fuzzes header/URI/body parsers crash-free |
| **Types, Memory & ABI Parity** | `mypy --strict`, `pyright`, `slotscheck`, AST `.pyi` check | Zero `Any` leaks, `__slots__` preserved cleanly across `53` classes, zero stub drift |
| **AST Quality & Performance** | `tqr battery run ub-mode`, `ruff`, boot & micro-benchmarks | `CRAP < 10`, `DRY < 0.80`, zero `O(n)` overhead regressions on hot `__getattr__` / builders |
| **Security, Docs & Rationale** | `bandit`, `zizmor`, `pip-audit`, `lychee --include-fragments`, `tqr_security_gate`, `tqr pdd rationale` | Zero `CWE` findings, workflow hardening, zero broken anchors/links, 5-layer rationale `100.0/100.0` |

---

## 4. Reference Case Study: `email_service-apiv3-python` PR #179 (`14/14` Findings Resolved)

- **Scope:** PR #179 (`wave-6-async-client`, `97` changed files), audited in `pr_179_code_review.md` (`8` Critical + `6` Suggestion findings).
- **Stage 1 (Cycles 1–7 Sequential Core):** Resolved case-insensitive `+json` `Content-Type` (`#1`), fail-closed blank webhook secret + `signed_timestamp` (`#2`), `trust_env=False` & proxy dict key bypass (`#3`), scoped `Idempotency-Key` + one-shot/non-zero-offset stream retries (`#7`), URL `?`/`#` + `patch()` ID + bounded `response_body` (`#9a–c`), async `Mockemail_serviceClient` + `builtins.TimeoutError` MRO + valid `dry_run` JSON + AST `check_stubs.py` + `CancelledError` + `sys.audit` leak (`#12`, `#14a–c`), and hot-path + `ub-mode` refactoring (`#10`, `#11`) — **`34/34` Stage 1 regression tests passed**.
- **Stage 2 (Bernstein-Disjoint Subagents):**
  - *Subagent A (Scripts & Fuzzing):* Red **`19 failed, 0 passed`** $\rightarrow$ Green **`27 passed`**, `bandit` `0` issues, `ub-mode` clean across `harvest_fuzzer_dict.py` (`39` functions) and `seed_harvester.py` (`15` functions).
  - *Subagent B (Samples, Packaging, CI & Docs):* Red **`40 failed, 6 passed`** $\rightarrow$ Green **`47 passed`**, fixed `14` samples, `.clusterfuzzlite`, `security.yml` `pip-audit`, `conda.recipe`, `publish.yml`, `pyproject.toml`, and `README.md`.
- **Stage 3 Final Verified Outcome:**
  - **`458 passed`** (`pytest -W error --cov=email_delivery_sdk --cov-branch --cov-fail-under=93` $\rightarrow$ **`98.82%`** branch coverage)
  - Routing latency improved **`651.75 ns` $\rightarrow$ `364.67 ns`** (`-44.0%`), `MessageBuilder.build()` **`10.69 µs` $\rightarrow$ `5.76 µs`** (`-46.1%`), cold boot **`0.184 s`** cProfile
  - `ub-mode` `13/13` modules `passed=True`, `tqr_security_gate` `27/27` `PASSED` (`quipu-ad8f254b2598`), `tqr_proposal_rationale` `100.0/100.0` (`quipu-f27a6d250583`), `lychee --include-fragments` `172/172 OK` (`0` errors).

---

## 5. Programmatic & CLI Execution

```python
from tqr import TqrClient

client = TqrClient()
plan = client.pdd.plan_tdd_waves(
    findings=[{"id": "#1", "title": "Core parser fix", "scope": "core", "severity": "critical"}],
    partitions=[{"task_id": "docs", "reads": ["README.md"], "writes": ["README.md"]}],
)
audit = client.batteries.invoke("classic-tdd", {"file_path": "remediation_report.md", "expected_findings": 14})
```

```bash
tqr pdd tdd --template --title "PR #179 Remediation" --findings "#1 Case Content-Type,#2 Webhook Secret"
tqr pdd tdd remediation_report.md --expected-findings 14 --json
```
