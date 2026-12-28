---
type: Runbook
title: "Runbook: Python Refactoring & Code Quality Playbook"
description: "Non-negotiable refactoring invariants, 2026 toolchain, AST simplification."
tags: [coding, python, refactoring, code-quality]
status: stable
generated: { by: "process:tqr-import-pipeline", at: "2026-10-20T07:40:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-10-20T07:40:00Z" }
stale_after: "2027-04-20"
ccm_layer: runbooks
domain: coding
subdomain: refactoring
tqr_version: "2026.10.20"
---

# Python Refactoring & Code Quality Playbook (2026)

> **Scope.** A portable, actionable playbook for refactoring any Python package or script so it is *fast, secure, readable, maintainable, clean, robust, reliable*, and cross-platform.
> **Philosophy.** BSSN (Best Simple System for Now) + CUPID + SOLID + Defense-in-Depth. Refactor preserves behavior; everything else is a follow-up.
> **Companion docs.** Security layers are not duplicated here — they live in `Defense-in-Depth for Python` (project docs). This playbook references them.
> **How to use.** Walk the sections in order on any codebase. Skip sections that do not apply (BSSN). Commit this file to `docs/` in every repo so the whole team operates from the same checklist.

---

## 0. Refactoring invariants — non-negotiable rules

1. **Refactoring never changes observable behavior.** If behavior must change, that is a *feature change*, done as a separate commit with its own test.
2. **No refactor without tests.** If tests are missing, *characterization tests* come first (pin current behavior; refactor under green).
3. **Small, reversible commits.** Each commit is a single refactoring technique (extract, rename, inline). Revert ability is a feature.
4. **Separate refactoring commits from bug-fix commits from feature commits.** Mixing them is the single most common cause of regressions in refactored code (source: Fowler, *Refactoring* 2ed; reinforced by TechTarget 2025 refactoring best-practice guidance).
5. **Measure before and after.** Capture baseline metrics *before* changing code; compare after. Claims like "this is cleaner" without numbers are opinions, not engineering.
6. **Human-comprehensibility is a hard requirement.** If a competent teammate cannot read and reason about the result in one sitting, the refactor failed — regardless of how "clever" it is. (DiD playbook §10.)

---

## 1. Pre-refactoring foundations

**Before touching a single line.**

1. **Lock the behavior contract.** List the public API, observable side effects, exit codes, log formats, and CLI output that callers depend on. This is what your refactor must preserve (Hyrum's Law: anything observable *is* part of the contract).
2. **Add characterization tests** if the area is under-tested. Pytest + `syrupy` (snapshot) or golden-file tests pin current outputs without requiring you to understand them yet.
3. **Baseline metrics.** Record:
   - Lines of code, cyclomatic complexity (`radon cc -s -a`), maintainability index (`radon mi`).
   - Test coverage (`pytest --cov --cov-branch`) — branch coverage on.
   - Lint issue count (`ruff check --statistics`).
   - Type coverage (`mypy --strict` or `pyright --stats`).
   - Performance baseline for the hot path (`pytest-benchmark`, `cProfile`).
4. **Establish a rollback plan.** Create a branch; keep `main` deployable.
5. **Write the goal on one line.** E.g. "extract URL parsing into `urls.py`; reduce `cli.py` from 800 → 400 LOC; no behavior change." If you cannot write it on one line, split it.

> Learning through **Personal CI Simulation** and **Technical Debt Mapping**: set the merge gate before refactoring, not after.

---

## 2. The 2026 Python toolchain (one-time setup, reused forever)

The **single stack** that covers environment, lint, format, type, test, security, and release. All actions take minutes to enable; reject this stack only with explicit justification.

### 2.1 Environment & dependencies — `uv` (Astral)

1. `uv init` — creates `pyproject.toml`, `.python-version`, `uv.lock`.
2. `uv add <pkg>` — resolves, installs, updates lockfile in one step.
3. `uv run <cmd>` — runs inside the locked env; no `source venv/bin/activate` rituals.
4. `uv sync` — reproducible install from lockfile.
5. `uvx <tool>` — one-off tool invocation (equivalent to `pipx run`).

**Why →** one Rust binary replaces `pip + pip-tools + pipx + poetry + pyenv + virtualenv + build`. Typical resolution 10–100× faster than pip; cache is hard-linked across projects.

**Note.** In March 2026, Astral entered an agreement to join OpenAI's Codex team. The tools remain MIT/Apache and widely adopted (ruff has ~180M monthly PyPI downloads, used by FastAPI, pandas, Airflow, Pydantic, Hugging Face). Track the governance question, but it does not change the technical recommendation today.

### 2.2 Lint + format — `ruff`

- Single tool replaces `flake8 + black + isort + pydocstyle + pyupgrade + eradicate + autoflake + some mypy rules`.
- `ruff format` — formatter (black-compatible).
- `ruff check --fix` — lint + autofix.
- Enable rulesets in `pyproject.toml`: `E, F, W, I, B, UP, S, ASYNC, RUF, PL, SIM, PTH, TCH, N, D, ANN, C4, RET, ERA, T20, TRY, FAST, PERF`.
  - `S` = Bandit rules (security).
  - `B` = `flake8-bugbear` (likely-bug patterns).
  - `UP` = `pyupgrade` (modern-syntax autofixes).
  - `SIM` = `flake8-simplify`.
  - `PTH` = use `pathlib` over `os.path`.
  - `TRY` = idiomatic error handling.
  - `PERF` = performance anti-patterns.
- `--unsafe-fixes` only when you are reviewing each change.

### 2.3 Type checker — pick one and run `--strict`

| Tool | When to pick it |
|---|---|
| **mypy `--strict`** | Most mature; best plugin ecosystem (SQLAlchemy, Django, attrs); slower. Default choice for stable projects. |
| **pyright `--strict`** | Fast, excellent VS Code integration (Pylance). Often the best dev-loop experience. |
| **ty** (Astral, beta → 1.0 in 2026) | Fastest (10–100× mypy/pyright), strict-by-default, good diagnostics. Try on new projects; re-evaluate for legacy. |

Whichever you pick, **run it strict in CI**. `--strict` forbids silent `Any`, untyped defs, unreachable branches. See §6 for type discipline.

### 2.4 Testing — `pytest` + `hypothesis` + `pytest-cov` + `pytest-benchmark`

- `pytest` — runner; use parametrize, fixtures, markers.
- `hypothesis` — property-based tests for anything that transforms data.
- `pytest-cov` — coverage with `--cov-branch`.
- `pytest-benchmark` — perf regression detection.
- `pytest-xdist` — parallel test runs on large suites.
- `mutmut` or `cosmic-ray` — mutation testing on critical modules (measure test *strength*, not just coverage).
- `atheris` — coverage-guided fuzzing for parsers/codecs/binary formats.
- `syrupy` — snapshot/golden tests for stable outputs (CLI, rendered HTML, serialized data).

### 2.5 Security & supply chain — zero-to-low cost, always on

- `pip-audit` and `osv-scanner` on the lockfile in CI.
- `Dependabot` or `Renovate` for automated PRs.
- `bandit` (or `ruff`'s `S` rules — mostly equivalent).
- `semgrep` with `p/python p/owasp-top-ten p/supply-chain p/command-injection`.
- `CodeQL` with `security-extended,security-and-quality`.
- `zizmor` — linter for GitHub Actions workflows (catches permissions leaks, injection via `${{ github.event.* }}`).
- `gitleaks` — secret scanning in pre-commit + CI.

### 2.6 Performance observability — measure, don't guess

- `cProfile` + `snakeviz` — CPU profile, flamegraph.
- `py-spy` — sampling profiler, attachable to a running process without restart.
- `memray` — memory profiler with stack traces (Bloomberg/Meta).
- `pyroscope` — continuous profiling across services.
- `yappi` — high-precision wall-clock + CPU time, thread-aware.
- `line_profiler` — per-line timing (add `@profile`, run `kernprof -lv`).

### 2.7 Pre-commit — the merge gate

Install `pre-commit` and wire: `ruff format` → `ruff check --fix` → type-checker → `gitleaks`. This is the non-negotiable cheap defense. Time cost: ~30 minutes, one-time. See §11 for the CI extensions.

---

## 3. Code-smell → refactoring-technique lookup

Ordered from most common to most subtle. For each smell: the *rule of thumb*, the *refactoring technique*, and the *automation* that would have caught it.

| # | Smell | Threshold | Fix (technique) | Automate |
|---|---|---|---|---|
| 1 | Long function | > 25–40 lines / CC > 10 | **Extract function**, **Extract class** | ruff `PLR0915`, `C901`, radon `cc` |
| 2 | Deeply nested blocks | > 3 levels | **Guard clauses** / **Return early** / **Decompose conditional** | ruff `PLR0912`, `SIM`, `RET` |
| 3 | Long parameter list | > 5 positional | **Introduce parameter object** (dataclass/Pydantic); keyword-only (`*`) | ruff `PLR0913` |
| 4 | Duplicated code | Any N > 1 non-trivial copy | **Extract function** / **Extract method** / **Pull up method** | `similarity-py`, `jscpd`, semgrep equivalence rules |
| 5 | Large class (God class) | > 300 LOC / >15 methods | **Extract class**, **Move method** | radon `mi`, review on LOC thresholds |
| 6 | Feature envy | Method reaches deep into another object | **Move method** onto that object | human review; semgrep custom |
| 7 | Data clumps | Same 3+ params keep traveling together | **Introduce parameter object**; encapsulate as value object | naming review |
| 8 | Primitive obsession | `str` for email, `int` for user_id, etc. | **Replace primitive with domain type** (`NewType`, `dataclass(frozen=True)`) | type checker; pydantic at boundary |
| 9 | Magic numbers / strings | Unexplained literals | **Replace magic number with named constant**; `Enum` for sets of sentinels | ruff `PLR2004` |
| 10 | Mutable default argument | `def f(x=[])` | **Introduce `None` sentinel**: `def f(x=None): x = x or []` | ruff `B006` |
| 11 | Broad except | `except:` or `except Exception: pass` | **Narrow exception** + custom hierarchy + `raise ... from e` | ruff `BLE001`, `TRY`, `E722` |
| 12 | Boolean flag parameter | `f(x, flag=True)` branching inside | **Split function** into `f_when_flag` and `f_when_not` | ruff `FBT001/2/3` |
| 13 | Swallowed exceptions | `except X: pass` | **Log + re-raise or handle deliberately**; never drop | ruff `S110` |
| 14 | Dead code / commented-out code | — | **Delete** (Git remembers); `ruff` + `eradicate` | ruff `ERA001` |
| 15 | Inconsistent naming | mix of `userId`/`user_id` | **Rename symbol** (PyCharm / IDE refactor) | ruff `N` series |
| 16 | Missing type hints | public API without annotations | **Add types**; `--strict` forbids missing annotations | mypy/pyright/ty `--strict` |
| 17 | Global mutable state | module-level `CACHE = {}` mutated at runtime | **Encapsulate** in a class or pass explicitly | hard to automate; design review |
| 18 | Circular imports | `ImportError` at import time | **Move shared types to a leaf module**; use `TYPE_CHECKING` + `from __future__ import annotations` | ruff `TCH` |
| 19 | Shotgun surgery | One change touches 15 files | **Move method** / **Inline class** to collocate related code | coupling metrics; manual review |
| 20 | Speculative generality | Abstraction used once, interface "for the future" | **Collapse hierarchy**; **Inline class**; YAGNI | design review |
| 21 | `if len(x) > 0` / `if x == True` | — | **Use truthiness** (`if x:`) | ruff `PLC1802`, `E712` |
| 22 | String path manipulation | `os.path.join` + f-strings | **Use `pathlib.Path`** | ruff `PTH` |
| 23 | `open()` without context manager | — | **Use `with`** / `contextlib.ExitStack` | ruff `SIM115` |
| 24 | `datetime.utcnow()` / naive datetimes | — | **Timezone-aware** `datetime.now(tz=UTC)` | ruff `DTZ` |
| 25 | `random` for security | tokens, salts, session ids | **`secrets` module** | ruff `S311` |

> Learning through **Error Message Cataloging** and **Pattern Recognition Training**: the table *is* the catalog. Grow it per team.

### 3.1 Core refactoring techniques (Fowler's catalog, Python-idiomatic)

- **Extract Function / Method** — the single most used technique. IDE: PyCharm `⌥⌘M`, VS Code `Ctrl+Shift+R`.
- **Inline Function / Variable** — when the indirection costs more than it saves.
- **Rename** — use IDE refactor, never find-and-replace.
- **Change Function Declaration** — keyword-only args (`*`) force callers to name; add/remove parameters via intermediate function + deprecate.
- **Replace Conditional with Polymorphism** — Strategy pattern or `functools.singledispatch`.
- **Decompose Conditional** — named helper for each branch's condition and body.
- **Consolidate Conditional Expression** — merge `if a: if b: if c:` into `if a and b and c:`.
- **Replace Nested Conditional with Guard Clauses** — return early; reduce indentation.
- **Introduce Parameter Object** — `dataclass(frozen=True, slots=True)` is the canonical Python form.
- **Extract Class / Inline Class** — split a God class; merge a trivial one.
- **Replace Type Code with Subclasses / Strategy** — for type-based branching.
- **Replace Loop with Pipeline** — comprehensions, generators, `itertools`, `more-itertools`.
- **Replace Primitive with Value Object** — `NewType`, `@dataclass(frozen=True)`, Pydantic model.
- **Parse, Don't Validate** (Alexis King) — turn `dict[str, Any]` into a validated domain type *at the boundary*; the internal code only ever sees the domain type.

---

## 4. Readability & Clean Code (make it cheap to read)

Rules stated as commands. Each has a lint rule or static check that catches it.

1. **Intention-revealing names.** `user_count` not `n`; `price_in_cents: int` not `price: int`. If you must comment what a variable means, rename it.
2. **Functions do one thing, at one level of abstraction.** Mixing "open file + parse + compute + render" in one body is the most common readability killer.
3. **Return early; guard-clause the edge cases.** Nesting is a tax.
4. **Avoid negative conditions** when a positive one is clearer. `if is_valid:` > `if not is_invalid:`.
5. **Command-Query Separation (CQS).** A function either changes state *or* returns a value, not both (with documented exceptions — `list.pop`).
6. **Keyword-only parameters for anything non-obvious.** `def send(*, to: str, subject: str, body: str)`.
7. **Enums over string sentinels.** `class Status(StrEnum): RUNNING = "running"` beats bare `"running"`.
8. **`pathlib.Path` everywhere.** No `os.path.join`, no string concatenation of paths.
9. **`f-strings` for display; lazy `%` for logging.** `logger.info("got %s", x)` defers formatting if the log level is off.
10. **No flag parameters.** Split `send(x, dry_run=True)` into `send(x)` and `send_dry_run(x)` when branching is material.
11. **Short modules, short functions, short classes** — not because "short is beautiful" but because cognitive load is linear in size.
12. **Consistent docstring style.** Google/NumPy/Sphinx — pick one, enforce with `ruff` `D` rules.
13. **Public API explicitly declared.** `__all__ = [...]` at module top; `_name` / `__name` convention for internal.
14. **Imports at the top, grouped** (stdlib, third-party, local) — `ruff` isort rules.
15. **Delete commented-out code.** Git remembers. `ruff` `ERA001`.

> Learning through **Feynman Technique** and **Dialect Reduction**: if you cannot explain what a line does to a colleague in one sentence, rewrite the line.

---

## 5. Maintainability (design-level — SOLID + CUPID)

### 5.1 SOLID, translated into Python

- **S — Single Responsibility.** A module/class/function has *one reason to change*. If a class serves two stakeholders, split it.
- **O — Open/Closed.** Extend via `Protocol` + composition (Strategy); avoid editing established classes to add cases.
- **L — Liskov Substitution.** Subclass contracts: pre-conditions no stronger, post-conditions no weaker, invariants preserved. Prefer composition when Liskov is hard to meet.
- **I — Interface Segregation.** Small `Protocol`s (duck-typed, structural) beat fat ABCs. Callers depend on the minimum they need.
- **D — Dependency Inversion.** Depend on `Protocol`/ABC, inject the concretion. Enables test doubles without patching.

### 5.2 CUPID (the BSSN-aligned modernization of SOLID)

- **Composable** — small, orthogonal, composable units.
- **Unix philosophy** — do one thing well; text-in/text-out; pipelines.
- **Predictable** — same input → same output; no spooky action (no global mutation, no thread-local magic).
- **Idiomatic** — Python feels like Python, not translated-Java.
- **Domain-based** — language in the code matches language used by users/stakeholders.

### 5.3 Concrete moves

1. **Composition over inheritance.** Inheritance is a strong, fragile coupling. Use it only for true IS-A; prefer passing collaborators.
2. **Dependency injection.** Pass `Clock`, `FileSystem`, `HttpClient`, `Random` in; do not `import time; time.time()` inside enterprise logic. Makes testing and substitution trivial.
3. **Pure functions where possible.** Isolate side effects at the edges (functional core, imperative shell).
4. **Immutable value objects.** `@dataclass(frozen=True, slots=True)` for value types. `tuple` over `list` when the size is fixed. `types.MappingProxyType` for module-level "constants" that are dicts.
5. **Module boundaries.** Each package has a clear public API (`__init__.py` exports; `__all__`). Consumers import only from the top-level package.
6. **Layered architecture.** Domain → Application → Infrastructure. Inner layers do not import outer layers.
7. **Explicit error types.** Domain exceptions (`UserNotFoundError(DomainError)`), not bare `ValueError` everywhere.
8. **Feature flags for risky migrations.** Switch over in code; decommission once stable (Strangler Fig).

---

## 6. Robustness — types, exceptions, contracts, resources

This is where "works in dev" becomes "works everywhere".

### 6.1 Strict typing

1. `from __future__ import annotations` at top of every module (PEP 563; future-compatible behavior).
2. `mypy --strict` / `pyright --strict` / `ty` strict in CI. No green CI without type-clean.
3. Use the *narrowest* type that describes the value:
   - `Literal["a", "b"]` not `str`.
   - `TypedDict` for structural dicts with known keys.
   - `Protocol` for duck-typed parameters.
   - `NewType("UserId", int)` to prevent `int`-for-`int` confusion.
   - `Annotated[int, Ge(0)]` + Pydantic for validated values.
   - `Final[...]` for constants.
   - `Self` (PEP 673) for fluent/builder returns.
4. Generics: `TypeVar`, PEP 695 syntax (`def f[T](x: T) -> T: ...`) on Python 3.12+.
5. No `Any` without a `# type: ignore[...]` with a reason comment.
6. Run `ty`/`pyright` in watch mode locally; fixes drift before it lands.

### 6.2 Exception discipline

1. Build a **custom exception hierarchy**: `AppError → DomainError → SpecificDomainError`. Callers catch the layer they care about.
2. `raise DomainError("...") from original` (PEP 3134) — never swallow the cause.
3. **Narrow `except`**. Never bare `except:`. Never `except Exception: pass`. If you must silence, log and raise — or justify in a comment.
4. `assert` is **not** a runtime check — stripped under `python -O`. Use `if not cond: raise ValueError(...)` for validation.
5. **Fail fast at boundaries; be lenient inside only where specified.** Parse-don't-validate means the internal code can assume well-formed data.
6. For heavy invariants, use `icontract` or `deal` (pre/post/invariant decorators).

### 6.3 Resource lifecycle

1. Every file/socket/lock/subprocess in a `with`. No bare `open(path).read()`.
2. `contextlib.ExitStack` for dynamic/N-way resource management.
3. Timeouts on every network call (`httpx.Client(timeout=10)`, `requests.get(..., timeout=(5, 30))`).
4. Retries with exponential backoff for transient failures (`tenacity`, `backoff`).
5. Circuit breakers for external services (`pybreaker`) when cascading failure is a concern.

### 6.4 Boundary validation

- **Pydantic v2** `ConfigDict(strict=True, extra="forbid", frozen=True)` for every external input (HTTP body, YAML/JSON config, CSV row).
- `jsonschema` or `pydantic` for message validation.
- `tomllib` (stdlib, 3.11+) for config, not `yaml` unless you need YAML.
- `yaml.safe_load` only — never `yaml.load` without `SafeLoader`.
- Never `pickle.loads` on untrusted input — ever.

---

## 7. Security — Defense-in-Depth (see project docs)

The full security layering lives in `Defense-in-Depth for Python: Layered Security for Code and Runtime.md` §2. For refactoring work, walk these layers as a checklist:

1. **Boundary parsing** — Pydantic strict + frozen + extra=forbid.
2. **Narrow types** — `Literal`, `TypedDict`, `Protocol`, `Annotated`, `NewType`, `Final`.
3. **Error surface** — custom exception hierarchy, `raise ... from`, narrow `except`.
4. **Contracts vs asserts** — `raise ValueError` for runtime invariants; `assert` only for dev sanity.
5. **Least privilege in code** — `__all__`, frozen dataclasses, `MappingProxyType`.
6. **Resource lifecycle** — `with`, `ExitStack`.
7. **Safe deserialization** — no pickle on untrusted, `yaml.safe_load`, `tomllib`.
8. **Safe subprocess** — `shell=False`, argv list, `timeout=`, `check=True`.
9. **Injection prevention** — parameterized SQL, `Path.resolve().is_relative_to(base)`, Jinja2 autoescape on.
10. **Secrets hygiene** — `secrets` module, `hmac.compare_digest`, never log secrets.
11. **Crypto canonicalization** — `pyca/cryptography`, `argon2-cffi`/`bcrypt` for passwords.
12. **Runtime isolation** — subprocess + `resource.setrlimit` + seccomp/container for anything processing untrusted code.
13. **Observability** — `structlog` + `sys.addaudithook` (PEP 578).
14. **Framework hardening** — Flask-Talisman / FastAPI TrustedHost+CORS / Django security middleware, autoescape on.
15. **Auth hardening** — PyJWT with explicit `algorithms=["RS256"]`; reject `alg=none` by construction.
16. **Test-as-defense** — negative cases, Hypothesis property tests, Atheris fuzz, mutmut on security modules.

**Refactoring caveat.** When refactoring security-sensitive code, the *regression test comes first*. Write a test that would have caught the original CVE/bug, verify it fails on the original code, then refactor to green.

---

## 8. Performance — measure, then act

Rules first; optimizations second. Premature optimization is a real cost; performance work without measurement is guessing.

### 8.1 Discipline

1. **Profile before optimizing.** `cProfile` + `snakeviz` for a script; `py-spy` for a live process; `memray` for memory; `line_profiler` for per-line CPU.
2. **Benchmark before and after.** `pytest-benchmark` with stored baselines; fail CI on regressions > X%.
3. **Pareto: ~80% of time in ~20% of code.** Optimize the hot path, not the whole codebase.
4. **Algorithmic first.** O(n log n) > O(n²) beats any micro-optimization.
5. **Data-structure fit.** `set`/`dict` for membership (O(1)); `list` for ordered iteration; `collections.deque` for queues; `heapq` for priority; `bisect` for sorted inserts.

### 8.2 Python-specific speed moves

1. **Generators** for large sequences; `yield` streams instead of materializing.
2. **`functools.lru_cache` / `functools.cache`** for idempotent pure functions.
3. **`__slots__`** on classes instantiated at high volume; cuts memory and attribute lookup.
4. **Avoid repeated attribute lookups** in hot loops (`local = self.attr` before the loop).
5. **Vectorize** with NumPy, Polars, or DuckDB for tabular work. Polars routinely outperforms pandas 5–50×.
6. **Concurrency model** by workload:
   - **I/O-bound, many tasks** → `asyncio` with `httpx`/`aiohttp`.
   - **I/O-bound, small N, blocking libs** → `concurrent.futures.ThreadPoolExecutor`.
   - **CPU-bound** → `concurrent.futures.ProcessPoolExecutor` or native extensions.
   - **CPU-bound, hot kernel** → Cython, Numba, `mypyc`, Rust via PyO3, or C via CFFI.
7. **Free-threaded Python (PEP 703, 3.13 experimental → 3.14 supported).** Removes the GIL in the free-threaded build. For CPU-bound multi-threaded workloads it is transformative; confirm extension compatibility before committing.
8. **JIT path** — PEP 744 copy-and-patch JIT (CPython 3.13+, experimental). Often 0–15% today; watch the headline numbers but verify for *your* workload.
9. **Connection pooling** — `httpx.Client`, SQLAlchemy pool, reuse `ssl.SSLContext`.
10. **Batch writes** (DB, file, API) — cut round-trips.
11. **Cache expensive, deterministic computation.** In-process (`lru_cache`); cross-process (Redis, DiskCache). Cache invalidation is a distinct problem — document the invalidation rule.
12. **Avoid copying.** Pass `memoryview` / `bytes` slices; use `io.BytesIO` for buffer reuse.

### 8.3 Cross-cutting

- **Regression gates.** Store `pytest-benchmark` JSON artifacts on main; compare PR runs; fail on > 10% slowdown of a flagged benchmark.
- **Continuous profiling** (`pyroscope`) for services — catches drift before a user reports it.

---

## 9. Testing — the only proof the refactor did not break anything

### 9.1 Structure

1. **Test pyramid.** Many unit, fewer integration, even fewer end-to-end. Inverted pyramids are slow and flaky.
2. **Arrange-Act-Assert** per test; one assertion concept per test.
3. **Parametrize** instead of duplicating tests.
4. **Isolate** with fixtures (`pytest` fixtures with `scope=` control).
5. **No network, no filesystem writes outside tmp_path, no time, no randomness** in unit tests (inject them).

### 9.2 Techniques

1. **Characterization tests** before refactoring legacy code (snapshot / golden file).
2. **Property-based testing** with Hypothesis — for every data-transforming function. `@given(st.integers())` catches what handwritten examples miss. Essential for parsers, state machines, round-trip encoders.
3. **Mutation testing** with `mutmut` — does the test suite *detect* changes? Score ≥ 80% on security-critical modules.
4. **Fuzzing** with `atheris` — for parsers, codecs, binary formats, any function that takes bytes.
5. **Regression test for every bug.** Rule: bug appears → test that reproduces → verify test fails on HEAD → fix → verify test passes. Check in the test with the fix in the same PR.
6. **Coverage** — branch coverage on; ≥ 90% on *changed lines* (not the whole codebase — you are not testing code that already works).
7. **Snapshot tests** with `syrupy` for stable outputs (rendered HTML, generated files, serialized payloads).
8. **Differential testing** for refactors — run old and new side by side on a shared corpus; diff outputs.
9. **Contract tests** for service boundaries (consumer/provider pacts).

### 9.3 Edge cases you should always test

- Empty, single element, one-past-capacity.
- Unicode (especially combining marks, RTL, emoji).
- Locale / timezone boundaries (DST transitions, non-UTF-8 locales).
- Large inputs (stream, don't slurp).
- Concurrent access where applicable.
- Partial failure (network drop mid-call).
- Trailing whitespace, BOM, mixed line endings.

---

## 10. Reproducibility & cross-platform

UX = "it works on my colleague's machine too." This section is the difference between *software* and *a script that worked once*.

1. **Lockfile committed.** `uv.lock` (or `poetry.lock`). CI installs from lockfile.
2. **`requires-python = ">=3.11,<3.14"`** (or your project's range) in `pyproject.toml`. Match what you test.
3. **CI matrix** across OS (Linux, macOS, Windows) × Python versions (the ones you support). No exceptions for Windows ("we're Linux-first" breaks user trust).
4. **Always specify encoding.** `open(path, encoding="utf-8")`, `.read_text(encoding="utf-8")`. The default is platform-dependent on some configurations.
5. **`pathlib.Path` and `os.path.sep` awareness.** Never hardcode `/` in paths.
6. **Timezone-aware datetimes.** `datetime.now(tz=UTC)`; store UTC, display local via `zoneinfo.ZoneInfo`.
7. **Locale-independent string ops** in code paths that need determinism (`str.lower()` is locale-dependent in principle; use `casefold()` where relevant).
8. **Deterministic iteration order** in tests. Sort keys when comparing dumps.
9. **Subprocess shells.** `shell=False` is cross-platform safer. `shlex.quote` is POSIX-only (PEP 787 notes Windows pitfalls); use argv lists.
10. **Newline handling.** `"\n"` is safe in most places; set `newline=""` when writing CSV.
11. **Reproducible builds.** Set `SOURCE_DATE_EPOCH`; deterministic zip/wheel builds; committed `.python-version`.
12. **Containerize for parity.** `Dockerfile` + devcontainer lowers "works on my machine" to near zero.

---

## 11. CI/CD merge gates

The goal is a single green checkmark that means "this is ready to deploy."

### 11.1 Pre-commit (local, ~seconds)

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.15.7
    hooks:
      - id: ruff-format
      - id: ruff-check
        args: [--fix]
  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.18.0
    hooks:
      - id: mypy
        args: [--strict]
  - repo: https://github.com/gitleaks/gitleaks
    rev: v8.30.0
    hooks:
      - id: gitleaks
```

### 11.2 CI (GitHub Actions, per PR)

Required jobs:

1. **Lint + format + type check** — `ruff check && ruff format --check && mypy --strict` (or `pyright --strict`, or `ty`).
2. **Tests on OS × Python matrix** — `pytest --cov --cov-branch --cov-fail-under=90 -n auto`.
3. **Dependency audit** — `pip-audit` and `osv-scanner` on the lockfile.
4. **SAST** — CodeQL (`security-extended,security-and-quality`) + Semgrep (OWASP rulesets).
5. **Container scan** — Trivy on built image (if Dockerfile present).
6. **Actions lint** — `zizmor` on `.github/workflows/`.
7. **Benchmark regression** — `pytest-benchmark` compare against main baseline.
8. **Mutation score** (nightly or on security modules) — `mutmut run && mutmut results`.

### 11.3 Release

1. **Semantic versioning** (SemVer) for libraries; **CalVer** for apps where age-of-build matters. Document your choice.
2. **Changelog** in *Keep a Changelog* format with an explicit `### Security` section. Enforce news fragments via `towncrier` or `git-cliff`.
3. **Signed commits** required on protected branches (GPG, SSH signing, or `gitsign` via Sigstore).
4. **PEP 740 Trusted Publishers** for PyPI — no long-lived API tokens.
5. **SBOM** attached to the release (`cyclonedx-py` or PEP 770 when adopted).
6. **Release artifact signing** with Sigstore / cosign.
7. **Deprecation policy published** — `@typing_extensions.deprecated` (PEP 702) surfaces to type checkers.

### 11.4 PR checklist (add to `.github/PULL_REQUEST_TEMPLATE.md`)

- [ ] Tests added/updated; regression test for any fix.
- [ ] `ruff check` + type checker clean.
- [ ] `pip-audit` / `osv-scanner` clean.
- [ ] CHANGELOG entry under the right section.
- [ ] Public API changes reflected in docstrings.
- [ ] Threat-model impact evaluated (does this cross a trust boundary, add a parser, add a dep, change a default?).
- [ ] No secrets in diff; `gitleaks` clean.
- [ ] Cross-platform considered (Windows line endings, path separators, encoding).

---

## 12. Documentation & knowledge transfer

1. **README.md** — one-screen quickstart; install, run, link to full docs.
2. **CHANGELOG.md** — Keep a Changelog format; `### Security` section; every CVE fix links to GHSA.
3. **SECURITY.md** — supported versions, disclosure contact, 72-hour ack SLA.
4. **CONTRIBUTING.md** — dev setup, merge gate, commit style.
5. **ADRs** (`docs/adr/NNNN-title.md`) — every non-trivial architectural decision. Context, options, decision, consequences. Keep them; never delete.
6. **docstrings** — one style (Google/NumPy/Sphinx); enforce with `ruff` `D` rules.
7. **Examples/** — runnable scripts demonstrating the public API.
8. **Generated docs** — `mkdocs-material` (simpler) or `sphinx` (richer) for larger libraries.
9. **Inline ADRs** via `# spec §X` style references when a non-obvious line of code satisfies a specific requirement. (This matches your SDD traceability format.)
10. **Doctest** for tiny, stable examples in docstrings.

---

## 13. AI-era refactoring discipline

AI accelerates mechanical refactoring. It does not replace judgment. Rules:

1. **AI output = untrusted PR.** Read every line. Run all tests. Diff against the pre-change state before accepting.
2. **Bulk mechanical refactors** (rename, f-string migration, `pathlib` conversion, type-hint add) — delegate to `ruff --fix` first (deterministic), AI second (context-aware), never only-AI.
3. **Test-first with AI.** Ask the model to write the failing test before it writes the fix. Verify the test fails on the pre-fix code.
4. **Variant analysis.** "Find every call site in this repo matching the pattern in CVE-YYYY-NNNNN. Report file:line." Commit findings as issues, not as auto-fixes.
5. **Docstring / changelog drafts** — AI-drafted, human-edited for intent. The judgment (what to communicate, to whom) is yours.
6. **Never paste private source / secrets** into an AI tool without an enterprise data-handling agreement.
7. **Human-comprehensibility is a hard gate.** Clever-but-opaque AI suggestions get rejected. If a teammate cannot audit it, it is not an acceptable refactor.
8. **Prompt library.** Maintain reusable prompts for recurring packaging tasks (dependency analysis, migration assessment, recipe review). Version-controlled, reviewed.

---

## 14. Ready-to-paste checklists

### 14.1 Per-PR checklist (refactor)

- [ ] Behavior unchanged (tests green, no new test needed for behavior).
- [ ] Metric improved (cyclomatic, LOC, coverage, or benchmark) — numbers in the PR description.
- [ ] Single refactoring technique per commit (extract, rename, inline).
- [ ] `ruff`, type checker, tests all green.
- [ ] Dependencies unchanged (refactor ≠ adding deps).
- [ ] No public-API break (or: deprecation warning + migration note).

### 14.2 Per-module refactor checklist

- [ ] Module has a single responsibility stated in the docstring.
- [ ] Public API declared in `__all__`.
- [ ] All public names typed; `mypy --strict` clean.
- [ ] No top-level side effects (no I/O, no network, no print).
- [ ] Imports ordered (stdlib / third-party / local); no circular imports.
- [ ] All resources wrapped in `with`.
- [ ] All exceptions custom; `raise ... from e` preserved; no bare `except`.
- [ ] No magic numbers; enums for finite choice sets.
- [ ] No mutable module-level state, or explicitly documented and guarded.
- [ ] Tests: happy path, edge cases, error paths, property-based where applicable.
- [ ] Coverage ≥ 90% on this module.
- [ ] Docstrings on all public names.

### 14.3 Per-release checklist

- [ ] Version bumped (SemVer or CalVer).
- [ ] CHANGELOG updated; `### Security` section reviewed.
- [ ] SECURITY.md supported-versions table updated.
- [ ] Deprecations emitted one MINOR before removal.
- [ ] SBOM generated and attached.
- [ ] Trusted Publishers flow for PyPI upload.
- [ ] Git tag signed.
- [ ] Release notes drafted (GitHub Release).
- [ ] Tests run on the final `sdist` + `wheel` (not just source checkout).

### 14.4 Boy-scout rule (every touch)

Leave the code better than you found it: one rename, one extracted function, one narrowed type, one added test — whenever you touch a file for any reason.

---

## 15. Prioritization matrix — what to do first (BSSN-aligned)

If you cannot do everything at once, do these in order on a new codebase:

| Priority | Item | Time cost | Payoff |
|---|---|---|---|
| 1 | Pre-commit: `ruff format`, `ruff check`, type checker | 30 min | Stops drift immediately |
| 2 | CI: test matrix + `pip-audit` + `osv-scanner` | 1 hour | Catches 70% of issues before merge |
| 3 | Lockfile + `uv sync` in CI | 30 min | Reproducibility baseline |
| 4 | Baseline metrics (coverage, complexity, lint count) | 30 min | Something to improve against |
| 5 | `--strict` type checking | 1–N days (legacy) | Catches a whole bug class |
| 6 | Hypothesis property tests on parsers/transforms | days | Catches what examples miss |
| 7 | Pydantic strict boundary parsing | days | Eliminates validation code scattered inside |
| 8 | Structured logging + audit hooks | days | Makes ops and security tractable |
| 9 | CodeQL + Semgrep in CI | 2 hours | Deep semantic bugs |
| 10 | Mutation testing on security modules | 1 day | Proves tests are actually doing work |

Everything below this line is project-dependent (threat model, LINDDUN, formal verification, fuzzing, no-GIL migration) — take it when the expected loss × probability exceeds ongoing cost.

---

## 16. Meta — how to keep this playbook alive

- **Grow the smell table (§3)** from real incidents in your repos.
- **Grow the checklists (§14)** from real PR reviews.
- **Update the toolchain (§2) quarterly** — the Python ecosystem in 2026 moves fast (uv, ruff, ty, polars all matured within 18 months).
- **Keep the security cross-reference** (§7 ↔ DiD playbook) — do not duplicate; cite.
- **Treat the playbook itself with BSSN** — if a section is never referenced, delete it.

---

## References (canonical)

- Fowler, M. *Refactoring: Improving the Design of Existing Code* (2nd ed.). https://refactoring.com/
- Saltzer & Schroeder 1975 — Protection principles: https://web.mit.edu/Saltzer/www/publications/protection/
- PEP Index (authoritative language reference): https://peps.python.org/
- Real Python — *Refactoring Python Code: Best Practices* (Feb 2026): https://realpython.com/ref/best-practices/refactoring/
- PyPA packaging guide: https://packaging.python.org/
- Astral tooling (uv, ruff, ty): https://astral.sh/
- OWASP Top 10 and ASVS: https://owasp.org/
- NIST SSDF SP 800-218: https://csrc.nist.gov/pubs/sp/800/218/r1/ipd
- CISA Secure by Design: https://www.cisa.gov/securebydesign
- Hypothesis: https://hypothesis.readthedocs.io/
- Keep a Changelog: https://keepachangelog.com/
- Parse, don't validate (A. King): https://lexi-lambda.github.io/blog/2019/11/05/parse-don-t-validate/

---

*End of playbook. Commit as `docs/python-refactoring-playbook.md` in any Python repo.*
