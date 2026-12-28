---
type: Reference
title: Python Engineering Deep-Dive Research Pack — 11 Topics, 2026 State
description: 'For: maintainer (Senior Python Dev, Anaconda — conda packaging, cross-platform builds, Rust background, Cloud-Native Conda Package Dependency Graph Service on AWS).'
tags:
- tqr
- coding
- python
- reference-notes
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

# Python Engineering Deep-Dive Research Pack — 11 Topics, 2026 State

**For:** maintainer (Senior Python Dev, Anaconda — conda packaging, cross-platform builds, Rust background, Cloud-Native Conda Package Dependency Graph Service on AWS)
**As of:** May 28, 2026
**Frameworks in scope:** BSSN, SDD, CUPID, Defense-in-Depth, OWASP ASVS 5.0, NIST SP 800-218, SLSA v1.2, CVSS v4, STRIDE/LINDDUN/PASTA.

## TL;DR
- **The Astral stack (uv 0.11.16, Ruff 0.15.x, ty beta) has become the canonical Python toolchain in 2026**; Rye is officially deprecated as of Feb 2025, Poetry remains maintained but loses share, and uv now ships native security features (`uv audit`, attestations).
- **Supply chain has crystallized around three approved specs**: SLSA v1.2 (approved Nov 2025 with new Source Track), PEP 740 attestations (Final on PyPI), and PEP 761 (PGP signatures discontinued in Python 3.14 — Sigstore is now the only signature path).
- **Standards refresh year**: OWASP ASVS 5.0 (May 30, 2025) and OWASP Top 10:2025 (announced at OWASP Global AppSec DC, Nov 2025) both landed, with **Software Supply Chain Failures debuting as A03:2025** — directly relevant for a package-graph service.

---

## 1. Supply-Chain Security 2026

**Canonical URLs**
- SLSA spec v1.2: https://slsa.dev/spec/v1.2/
- PEP 740: https://peps.python.org/pep-0740/
- PEP 761: https://peps.python.org/pep-0761/
- pypi-attestations: https://pypi.github.io/pypi-attestations/
- Trusted Publishers docs: https://docs.pypi.org/trusted-publishers/
- Sigstore: https://www.sigstore.dev/

**Current versions / status**
- **SLSA v1.2** — Approved Specification (announced Nov 2025; RC2 review closed Nov 24, 2025). Backwards compatible with v1.1. Major change: **Source Track** is now defined (covers authoring/reviewing/managing source code), complementing the Build Track. v1.2 is the current Approved Specification.
- **PEP 740** — **Status: Final**. PyPI's implementation went production Nov 14, 2024. Defines `attestation` and `provenance` objects, signed by Trusted Publisher identities via Sigstore (not PGP keys).
- **PEP 761** — **Accepted; PGP signatures discontinued for Python 3.14 release artifacts** (3.14 GA Oct 2025). 3.13 and earlier continue PGP through EOL (3.13 → Oct 2029). Sigstore is now the only signature method for new CPython artifacts.
- **pypi-attestations** Python library — 0.0.30. Provides `Attestation`, `Provenance`, `GitHubPublisher`, `GitLabPublisher`, `GooglePublisher`, `CircleCIPublisher` classes.
- **PyPI Trusted Publishers** — supports GitHub, GitLab, Google Cloud, ActiveState, CircleCI (OIDC-based).
- **gh-action-pypi-publish** — v1.11.0+ auto-generates PEP 740 attestations by default when using Trusted Publishing.
- **Sigstore-python** — current 3.x line; cosign is the canonical signing CLI.
- **syft/grype** (Anchore) — actively maintained; standard SBOM (CycloneDX/SPDX) generation + vulnerability scanning.
- **NIST SP 800-218 (SSDF)** — v1.1 stable; AI-extension SP 800-218A.
- **OpenSSF Scorecard** — v5.x current.
- **CycloneDX vs SPDX**: both ISO standards. CycloneDX 1.6 is dominant in CI tooling; SPDX 3.0 (released 2024) added profiles (security, AI/ML, build).

**Key 2025–2026 changes**
1. **Attestation adoption has gone mainstream**: per PyPI's official 2025 Year in Review (blog.pypi.org, Dec 31, 2025), **"17% of all uploads to PyPI in the last year included an attestation."** That is up from 0% before the Nov 2024 GA launch (Sigstore Blog).
2. **SLSA v1.2 Source Track** finalized Nov 2025 — first time SLSA covers source-side threats (review bypass, branch protection bypass), not just build.
3. **Python 3.14 dropped PGP signing entirely** — downstreams (Gentoo, Debian) must now consume Sigstore bundles.

**Best practice for maintainer's stack (conda + AWS)**
- Use **Trusted Publishers (OIDC) from GitHub Actions** for all PyPI uploads; this gives PEP 740 attestations for free.
- Generate **CycloneDX 1.6 SBOMs** with `syft` at build time; ship them as release artifacts.
- Verify SLSA L3 provenance on incoming dependencies via `slsa-verifier` or `cosign verify-attestation`.
- Use **`uv audit`** (preview feature in uv 0.11.16) for OSV-based dependency scanning in CI.

---

## 2. Modern Python Tooling 2026

**Canonical URLs**
- uv: https://docs.astral.sh/uv/
- Ruff: https://docs.astral.sh/ruff/ (formatter + linter)
- ty: https://docs.astral.sh/ty/
- pytest: https://docs.pytest.org/

**Current versions**
| Tool | Version | Date |
|---|---|---|
| uv | 0.11.16 | May 21, 2026 |
| Ruff | 0.15.14 (linter + formatter) | May 21, 2026 |
| ty (Astral type checker) | Beta | released Dec 16, 2025 |
| pyright | 1.1.409 | Apr 23, 2026 |
| mypy | 2.1.0 | May 11, 2026 |
| pytest-xdist | 3.8.0 | 2025 |
| pytest-asyncio | 1.4.0 | 2025 |
| pytest-cov | 7.1.0 | Mar 21, 2026 |
| Rye | 0.43.0 (final) | Feb 26, 2025 — **DEPRECATED** |
| Poetry | 2.x | actively maintained but losing share |

**Key 2025–2026 changes**
1. **Ruff 0.15 (Oct 2025)** introduced the **2026 style guide** (lambda parameter formatting, PEP 758 unparenthesized except), block suppression comments (`# ruff: disable[N803] / # ruff: enable[N803]`), and Debian 13 / Alpine 3.23 base images.
2. **mypy 2.0 (May 6, 2026)** added **experimental parallel type checking** (`--num-workers N`). Per the official mypy 2.0 changelog (Ivan Levkivskyi), **"for large projects we've seen performance gains of up to 5x when using 8 worker processes."** The 5× ceiling requires 8 workers; single-process mypy is unchanged. mypy 2.1 ships **`librt` runtime for mypyc** filling stdlib/C-API gaps.
3. **Rye officially deprecated Feb 2025**; migration path is uv. Rye's home page now redirects users.
4. **uv 0.11.x** added `uv audit` (OSV-based), direct archive Git dependencies, abi3t tags for free-threaded ABI3, and Astral mirror for `python-build-standalone`.
5. **ty** entered public beta Dec 16, 2025 — Salsa-based incremental type checker, written in Rust. Per Astral's Dec 16, 2025 announcement (quoted verbatim by Simon Willison): **"ty recomputes diagnostics in 4.7ms: 80x faster than Pyright (386ms) and 500x faster than Pyrefly (2.38 seconds)."** Pyrefly (Meta) hit 1.0 in May 2026 as a competing Rust-based checker.

**Best-practice recommendations**
- **Default stack**: `uv` for env/deps, `ruff check && ruff format` for lint/format, `pytest -n auto` for parallel tests, `ty` (beta) or `mypy --num-workers 8` for type checking.
- **CI cache**: `setup-uv@v8.1.0` action (uses uv cache + lockfile). Avoid double-caching pip and uv.
- **Drop pre-commit's "isort"/"black"/"flake8" hooks**; one `ruff` hook now covers all of them.
- For a Rust-backed package-graph service, use cargo-style workspaces in uv with `[tool.uv.workspace]`.

---

## 3. FastAPI + Pydantic V2 Production

**Canonical URLs**
- FastAPI: https://fastapi.tiangolo.com/
- Pydantic: https://docs.pydantic.dev/
- Litestar: https://litestar.dev/

**Current versions (mid-2026)**
- **FastAPI 0.136.3** (Apr 2026). Pydantic v1 support officially deprecated; mixed v1+v2 supported temporarily via `pydantic.v1`.
- **Pydantic 2.13.3** (uses pydantic-core Rust).
- **Starlette 1.0** range supported.
- **Litestar 2.21.x** (LTS 2.x line; 2.20.0 released Feb 8, 2026).
- **msgspec 0.21.1** (Apr 12, 2026), **orjson 3.11.9**.

**Key 2025–2026 changes**
1. **FastAPI dropped Python 3.8** and is preparing to drop Pydantic v1; `pydantic.v1` shim has deprecation warnings.
2. **Pydantic-core (Rust) delivers 3–50× validation speedup**; standard practice in 2026 is `model_validate` / `model_dump` (V2 API) — `.dict()` and `.parse_obj()` are legacy.
3. **Litestar's msgspec-based serialization** is faster than FastAPI in benchmarks. Per the msgspec README (github.com/jcrist/msgspec): **"encoding/decoding a message with msgspec can be ~10-80x faster than alternative libraries."** The exact gap depends on payload shape.

**Production patterns (decision-ready)**
- **Dependency injection**: prefer `Annotated[Type, Depends(...)]` over the older `= Depends(...)` (mypy-clean, picked up by `ty`).
- **Lifespan events**: use `@asynccontextmanager` lifespan (`on_event` is being removed in next Starlette).
- **BackgroundTasks vs queues**: BackgroundTasks is fire-and-forget in the same process — use it only for tiny side effects (cache invalidation, logging). For anything retryable or longer than 1s, push to a queue (Celery, ARQ, RQ, or AWS SQS for maintainer's stack).
- **Async DB**: `SQLAlchemy 2.0 async` + `asyncpg` driver — `create_async_engine("postgresql+asyncpg://...")` with `pool_size=10, max_overflow=20, pool_pre_ping=True, pool_recycle=1800`.
- **OpenAPI**: FastAPI 0.115+ emits OpenAPI 3.1 by default — matches Pydantic V2 JSON Schema 2020-12.
- **Performance**: pin `orjson` as response class for high-throughput JSON, or migrate hot endpoints to Litestar.

**FastAPI vs Litestar decision table**
| Criterion | FastAPI | Litestar |
|---|---|---|
| Validation engine | Pydantic v2 (Rust) | msgspec (C) |
| Speed | Fast | Faster on JSON-heavy paths (10–80× msgspec vs alternatives) |
| Ecosystem maturity | Massive | Smaller but mature |
| Built-in features | Minimal (Starlette + Pydantic) | Sessions, caching, OTel, SQLAlchemy plugin, HTMX, DTOs |
| Type-system flexibility | Pydantic models | dataclasses, TypedDict, msgspec, Pydantic v1/v2, attrs |
| LTS policy | Continuous releases | Strict semver + LTS |
| **Best fit** | Public APIs, standard CRUD, ecosystem-heavy | Internal high-throughput services, type-diversity, batteries-included |

---

## 4. Rust-Python Interop

**Canonical URLs**
- PyO3: https://pyo3.rs/
- maturin: https://www.maturin.rs/
- Free-threading guide: https://py-free-threading.github.io/

**Current versions**
- **PyO3 0.28.3** (Apr 2, 2026). Renames many `gil_*` symbols to reflect that the GIL is no longer universal (`Python::attach` instead of `Python::with_gil`).
- **maturin** current 1.7+. abi3 wheels supported via `[tool.maturin] features = ["pyo3/abi3-py39"]`.
- **PyO3 0.28+ defaults to assuming modules are free-threading-safe** (opt-out with `#[pymodule(gil_used = true)]`). Versions 0.23–0.27 used the opposite default.

**Key 2025–2026 changes**
1. **PyO3 0.28 solidifies Python 3.14 and 3.14t (free-threaded) support**. Many `PyObject` aliases deprecated in favor of `Py<T>` / `Bound<'py, T>` smart pointers.
2. **Notable Rust+Python projects shipping in production**: pydantic-core (Pydantic v2), Ruff, uv, ty, polars, deltalake-python, datafusion-python, cryptography (partial), connector-x.
3. **abi3 wheels** are the recommended distribution: one wheel covers Python 3.x ≥ minimum; CPython 3.14 added `abi3t` tag variant for free-threaded.

**Best practices for Anaconda / conda packaging**
- Use **abi3 wheels** in PyPI distribution; conda-forge can re-wrap into per-version conda packages.
- For free-threaded builds, declare `#[pymodule(gil_used = false)]` and audit all `unsafe` blocks for thread safety.
- Use `pyo3-async-runtimes` (was `pyo3-asyncio`) for tokio integration.
- For the Conda Package Dependency Graph Service, consider PyO3 for hot path (graph traversal / SAT solving) and pure Python for orchestration.

---

## 5. Testing Pyramid for Python

**Canonical URLs**
- Hypothesis: https://hypothesis.readthedocs.io/
- schemathesis: https://schemathesis.readthedocs.io/
- pact-python: https://pact-foundation.github.io/pact-python/
- testcontainers-python: https://testcontainers-python.readthedocs.io/
- mutmut: https://mutmut.readthedocs.io/

**Current versions**
| Tool | Version | Notable |
|---|---|---|
| Hypothesis | 6.153.5 | property-based |
| schemathesis | 4.18.5 | OpenAPI/GraphQL contract |
| pact-python | 3.4.0 (May 4, 2026) | consumer-driven contracts |
| testcontainers-python | 4.14.2 (4.15.0-rc2) | container fixtures |
| mutmut | 3.5.0 (Feb 22, 2026) | mutation testing |
| cosmic-ray | 8.4.6 | mutation testing |
| pytest-bdd | 8.1.0 (Dec 6, 2025) | BDD-Gherkin |
| behave | 1.3.3 (Sep 4, 2025) | BDD-Gherkin |

**Key 2025–2026 changes**
1. **schemathesis 4.0** is a complete rewrite with new "coverage phase" generating edge cases (empty strings, large arrays, deep enums) and TOML-based configuration.
2. **pact-python 3.0 (Oct 2025)** is a ground-up rewrite on the Rust FFI core (replacing Ruby standalone). Defaults to Pact spec v4; full type hints.
3. **pytest-bdd 8.x switched to the official Cucumber `gherkin-official` parser** — stricter spec, multiline steps require triple quotes.
4. **behave 1.3 (Aug–Sep 2025)** finally caught up: Tag-Expressions v2, Cucumber-Expressions, Python 3.14 support.
5. **mutmut 3.x** added `mutate_only_covered_lines` (skip lines coverage.py didn't reach) and mypy/pyrefly-based invalid-mutant filtering.

**Recommended testing pyramid (decision table)**
| Layer | Tool | Why |
|---|---|---|
| Unit | pytest + Hypothesis | property-based catches edge cases auto-shrinker can't |
| Component | pytest + testcontainers (Postgres, Redis) | real DB without mocks |
| Contract | schemathesis (OpenAPI-driven) + pact-python (CDC) | API regression-proofing |
| Mutation | mutmut (fast) or cosmic-ray (thorough) | confirm test quality |
| BDD (if required by org) | pytest-bdd | pytest-native |
| E2E | pytest + Playwright/Selenium | last resort, expensive |

For maintainer's package-graph service: schemathesis is a high-leverage layer because the dependency graph API is OpenAPI-driven.

---

## 6. Performance Optimization 2026

**Canonical URLs**
- py-spy: https://github.com/benfred/py-spy
- Scalene: https://github.com/plasma-umass/scalene
- Polars: https://pola.rs/
- Numba: https://numba.pydata.org/
- Cython: https://cython.org/

**Current versions**
- **NumPy 2.4.6** (May 18, 2026). 2.4.0 (Dec 2025) improved free-threaded support, user dtypes, x86-64-v2 microarchitecture baseline.
- **pandas 2.2.x** stable; PyArrow backend mature; Copy-on-Write default in 2.2.
- **Polars 1.34+** stable; Rust-Arrow; lazy evaluation; multithreaded.
- **Cython 3.2.3** (Dec 14, 2025) — adds `cython.pymutex`, `cython.critical_section`, better no-GIL compat.
- **Numba 0.65.1** (Apr 24, 2026) — free-threaded Python support, NumPy 2.4 support, Python 3.14.
- **Scalene 2.5** — CPU + memory + GPU + async profiling; AI-suggested optimizations.
- **py-spy 0.4** — async frame unwinding, sampling profiler with low overhead.

**Key 2025–2026 changes**
1. **NumPy 2.x** is now the stable baseline (1.26 line ended early 2024); ABI-breaking changes; all major libs (pandas, scipy, scikit-learn) support 2.x.
2. **Polars vs pandas converged at the Arrow layer** but diverge on engine: Polars stays 3–10× faster on >1M-row workloads due to multithreaded query optimizer; pandas dominates only for <1M rows with Python-ecosystem integration.
3. **Free-threading (PEP 703) reached "supported" status in Python 3.14** (was experimental in 3.13). NumPy, Cython, Numba, msgspec, orjson all ship `cp314t` wheels.
4. **Scalene now has AI optimization suggestions** (GPT-4 / local Ollama integration) and async-await attribution.
5. **mypyc** ships with mypy 2.x; `librt` (since mypy 1.20) fills stdlib gaps; mypyc wheels now published for `win_arm64` and `cp314t`.

**Decision table — which performance hammer to use**
| Workload | Recommended tool |
|---|---|
| Numerical / array ops | NumPy 2.x + Numba 0.65 (JIT) |
| DataFrame / SQL-like analytics | Polars 1.x |
| Hot Python loop, no NumPy | Cython 3.2 or mypyc |
| Hot path needs OS-level FFI or threads-without-GIL | PyO3 + Rust extension |
| CPU+memory profiling | Scalene |
| Production sampling, low overhead | py-spy |

---

## 7. Security Playbook 2026

**Canonical URLs**
- OWASP ASVS 5.0: https://github.com/OWASP/ASVS (& https://asvs.dev/)
- OWASP Top 10:2025: https://owasp.org/Top10/2025/
- Bandit: https://bandit.readthedocs.io/
- Semgrep: https://semgrep.dev/
- pip-audit: https://github.com/pypa/pip-audit
- gitleaks: https://github.com/gitleaks/gitleaks

**Current versions**
- **OWASP ASVS 5.0.0** — released live at Global AppSec EU Barcelona May 30, 2025. ~350 requirements across 17 chapters (up from 286 in 14 chapters in v4.0.3). New chapters: Web Frontend Security, Self-Contained Tokens.
- **OWASP Top 10:2025** — Release Candidate announced at OWASP Global AppSec DC Nov 2025; structurally final. Top 3: A01 Broken Access Control (with SSRF merged in), A02 Security Misconfiguration (up from #5 in 2021), **A03 Software Supply Chain Failures (NEW — replaces "Vulnerable & Outdated Components")**. **A10 Mishandling of Exceptional Conditions** is also new. Built from ~175k CVE → CWE mappings.
- **OWASP AISVS** — early stages, no release date (companion AI standard).
- **NIST SP 800-218 SSDF 1.1** + **800-218A** (AI extension).
- **CVSS v4.0** is the current scoring standard.

**Key 2025–2026 changes**
1. **ASVS 5.0** restructured levels (L1 is lower-friction entry), added post-quantum considerations, NIST SP 800-63 password alignment.
2. **OWASP Top 10:2025 elevated supply chain risk to A03** — directly aligned with what PEP 740, SLSA v1.2, and SBOM tooling solve.
3. **Semgrep updated all 4,000+ rules to OWASP 2025 mappings**.

**Python security toolchain (recommended for 2026)**
- **SAST**: Semgrep (free OSS rules + Semgrep Pro) is the default; Bandit is still in CI as a Python-specific complement.
- **Dependency scanning**: `pip-audit` (PyPA, OSV-backed) primary; `safety` secondary. Both should be wired into CI.
- **Secrets scanning**: `gitleaks` in CI + pre-commit; `trufflehog` for deep history scans.
- **Threat modeling**: STRIDE for design phase; LINDDUN for privacy; PASTA for risk-driven.
- **CI gates**: ASVS L2 should be the bar for the package-graph service (per maintainer's stack).

---

## 8. Database Patterns Python

**Canonical URLs**
- SQLAlchemy 2.0: https://docs.sqlalchemy.org/en/20/
- SQLModel: https://sqlmodel.tiangolo.com/
- Alembic: https://alembic.sqlalchemy.org/
- asyncpg: https://github.com/MagicStack/asyncpg
- pgvector-python: https://github.com/pgvector/pgvector-python

**Current versions**
- **SQLAlchemy 2.0.50** (May 24, 2026); 2.1 in development.
- **asyncpg 0.31.0** (Nov 24, 2025) — supports PostgreSQL 9.5–18, Python 3.10–3.14t.
- **psycopg 3.x** stable.
- **SQLModel 0.0.38** (Apr 2, 2026); dropped Python 3.9; merged `sqlmodel-slim` back into `sqlmodel`.
- **pgvector-python 0.4.2** (Dec 5, 2025) — adds SQLModel integration, HalfVectorField, BitField, SparseVectorField.
- **Alembic 1.14.x** — async migrations stable.

**Key 2025–2026 changes**
1. **asyncpg is the canonical async driver**. Per the MagicStack asyncpg README: **"In our testing asyncpg is, on average, 5x faster than psycopg3. The above results are a geometric mean of benchmarks obtained with PostgreSQL client driver benchmarking toolbench in June 2023."** The gap has narrowed in psycopg3.2 but the rank order holds.
2. **pgvector-python 0.4** ships first-class support for SQLAlchemy, SQLModel, Django, Psycopg, asyncpg, pg8000, Peewee — making vector search a one-import pattern.
3. **SQLAlchemy 2.0 async patterns** crystallized: one `AsyncEngine` per process, short-lived `AsyncSession` per request, `async_sessionmaker(engine, expire_on_commit=False)`.

**Production patterns**
```python
# Canonical async setup (SQLAlchemy 2.0 + asyncpg)
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

engine = create_async_engine(
    "postgresql+asyncpg://app:pwd@db/app",
    pool_size=10, max_overflow=20,
    pool_timeout=30, pool_recycle=1800,
    pool_pre_ping=True,
)
SessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
```

- **Connection pooling**: SQLAlchemy's `QueuePool` is fine for single-app; add **PgBouncer in transaction mode** (or AWS RDS Proxy) in front of RDS/Aurora when you have many small Lambda/ECS workers.
- **LISTEN/NOTIFY**: use raw asyncpg (`conn.add_listener()`) — not currently exposed by SQLAlchemy async.
- **Migrations**: Alembic async templates; for zero-downtime, follow the "expand-migrate-contract" pattern.
- **pgvector**: HNSW index for most cases (`vector_cosine_ops` for cosine, `vector_l2_ops` for euclidean); IVFFlat only when memory-constrained.

---

## 9. CI/CD for Python

**Canonical URLs**
- setup-python: https://github.com/actions/setup-python
- setup-uv: https://github.com/astral-sh/setup-uv
- cibuildwheel: https://cibuildwheel.pypa.io/
- python-semantic-release: https://github.com/python-semantic-release/python-semantic-release
- towncrier: https://github.com/twisted/towncrier
- hatch: https://hatch.pypa.io/

**Current versions**
- **astral-sh/setup-uv** v8.1.0 (current); recommended over `setup-python` if you're using uv.
- **cibuildwheel** — current 3.x line; supports CPython 3.8–3.14, free-threaded `3.14t`, iOS/Android/Pyodide/WASM, Linux ARM64 native runners (`ubuntu-24.04-arm`).
- **python-semantic-release 10.5.3** (Nov 11, 2025).
- **towncrier 25.8.0** (Aug 30, 2025) — switched to CalVer; orphan news fragments; default Markdown templates.
- **hatch 1.16.5 / hatchling 1.29.0** (Feb 2026). PEP 735 dependency groups, PEP 770 SBOM-in-wheel.

**Key 2025–2026 changes**
1. **GitHub Actions ARM64 Linux runners (`ubuntu-24.04-arm`) went GA** — cibuildwheel now natively builds aarch64 Linux wheels (no QEMU emulation needed in most cases).
2. **Trusted Publishers + PEP 740 attestations are now the default GitHub→PyPI pattern**: `pypa/[email protected]+` auto-signs.
3. **uv as a build frontend** is supported in cibuildwheel — much faster than pip-based builds.
4. **hatchling 1.29** added PEP 770 SBOM-in-wheel support (CycloneDX bundled inside .whl).

**Canonical release workflow (GitHub Actions, 2026)**
```yaml
permissions:
  id-token: write    # for PyPI Trusted Publishers
  attestations: write
jobs:
  wheels:
    strategy:
      matrix:
        os: [ubuntu-latest, ubuntu-24.04-arm, macos-latest, windows-latest]
    runs-on: ${{ matrix.os }}
    steps:
      - uses: actions/checkout@v4
      - uses: pypa/cibuildwheel@v3
        env:
          CIBW_BUILD_FRONTEND: "uv"
  publish:
    needs: wheels
    environment: pypi
    steps:
      - uses: pypa/[email protected]   # auto-attests via PEP 740
```

---

## 10. Local-First Software + CRDTs

**Canonical URLs**
- Automerge: https://automerge.org/
- Yjs: https://yjs.dev/
- Local-First Software (Ink & Switch): https://www.inkandswitch.com/local-first/
- Martin Kleppmann's site: https://martin.kleppmann.com/

**Current versions / state**
- **Automerge 3** released — ~10× reduction in memory usage vs Automerge 2 (Dec 2022). Core in Rust, JS via WASM, official C FFI bindings.
- **Python bindings for Automerge**: still unofficial — the Automerge team has stated Python is on the roadmap but not shipped officially. R bindings (`automerge-r`) shipped Apr 2024. Workaround: use the C FFI bindings via `cffi`.
- **Yjs / y-py**: y-py was the Python binding for Yjs (Rust-port `yrs`); maintenance has been intermittent. Pycrdt (Jupyter team's fork) is the more active Python CRDT library in 2025–2026.
- **Eg-walker** (Kleppmann's collaborative text editing algo) won EuroSys 2025 Gilles Muller Best Artifact Award.

**Key 2025–2026 changes**
1. **Automerge 3** memory optimizations make CRDTs viable for >1M-op documents.
2. **Pycrdt** has overtaken y-py as the de facto Python Yjs binding (used by Jupyter Real-Time Collaboration).
3. **Local-first software is mainstream for collaborative editors** (Bluesky AT Protocol; Eg-walker EuroSys 2025).

**For maintainer's package-graph service**: a true CRDT use case is unlikely (graph state is authoritative server-side); but if you build offline-capable inspection UIs (e.g., conda env diff viewer) consider Automerge via C-FFI or wait for official Python bindings.

---

## 11. Formal Verification with AI Assistance

**Canonical URLs**
- Martin Kleppmann's Dec 2025 post: https://martin.kleppmann.com/2025/12/08/ai-formal-verification.html
- Dafny: https://dafny.org/
- Lean 4: https://lean-lang.org/
- F*: https://www.fstar-lang.org/
- icontract: https://github.com/Parquery/icontract
- deal: https://github.com/life4/deal
- crosshair: https://github.com/pschanely/CrossHair

**Current state**
- **Martin Kleppmann (Dec 8, 2025)**: "Prediction: AI will make formal verification go mainstream" — argues that LLMs make formal-verification languages (Dafny, F*, Lean, Verus, Nagini) practical for everyday code, and that AI-generated code *needs* verification because humans can't review it all.
- **JetBrains Research (March 2025)**: "Can LLMs Enable Verification in Mainstream Programming?" — Claude 3.5 Sonnet showed promising results for Dafny, Verus, Nagini.
- **"Vericoding"** (Sept 2025 paper) coined for using LLMs to generate formally verified code; benchmark results for multiple languages.
- **AlphaProof / Harmonic Aristotle / DeepSeek-Prover-V2 / Logical Intelligence** — startups producing Lean-proof-generating LLMs.

**Python ecosystem options**
- **Hypothesis** (6.153.5) — closest to "lightweight verification" in Python; property-based; can run via `pytest`.
- **icontract** — Design-by-Contract (preconditions / postconditions / invariants); type-check via `@require` / `@ensure`.
- **deal** (life4/deal) — Contracts + automatic test generation via Hypothesis; static linter.
- **CrossHair** — Symbolic execution analyzer for Python; uses Z3 to find counterexamples to contracts.
- **pycontracts** — legacy, less active.

**Key 2025–2026 changes**
1. **AlphaProof RL pipeline (DeepMind, Nov 2025)** trained on 80M synthesized Lean statements from 1M natural-language ones — a step toward LLM-generated Lean proofs at scale.
2. **Kleppmann's Dec 2025 post** sparked broad ecosystem discussion (HN, simonwillison.net, Lobsters).
3. **CrossHair has gained traction** as the Python "lightweight formal verification" tool of choice (symbolic execution + contracts), distinct from Hypothesis's random property-based.

**Recommendation for maintainer**
- Today: **Hypothesis + icontract or deal** is the pragmatic combo for invariant-checking on graph algorithms (dependency resolution, conflict detection are property-heavy).
- Watch for **CrossHair** maturation and Dafny/Lean tooling that lets you write a 30-line spec for the SAT-solver core and let an LLM produce a proof.

---

## Recommendations (staged, concrete, decision-ready)

**Phase 1 (next 4 weeks) — quick wins**
1. Move all package-graph service repos to `uv 0.11.16 + ruff 0.15.x + ty (beta)` toolchain. Remove poetry/pip-tools/black/isort/flake8 hooks.
2. Turn on **PyPI Trusted Publishers + PEP 740 attestations** for every internal package release; remove API tokens.
3. Add `pip-audit` and `gitleaks` to CI as required gates.
4. Generate **CycloneDX 1.6 SBOMs** with `syft` and attach to GitHub Releases.

**Phase 2 (next quarter) — durable architecture**
5. Adopt SLSA v1.2 Build Track Level 3 for the package-graph service (reusable GitHub Actions workflows + `slsa-github-generator`).
6. Migrate FastAPI codebase to Pydantic V2 idioms (`model_validate`, `model_dump`, `ConfigDict`); benchmark hot paths against Litestar — switch only if you measure >30% improvement and your team prefers the API.
7. Move DB layer to **SQLAlchemy 2.0 async + asyncpg + Alembic** with PgBouncer in transaction mode (or AWS RDS Proxy).
8. Wire schemathesis into CI for OpenAPI-driven contract regression.

**Phase 3 (6–12 months) — leverage Rust + verification**
9. Identify the 2–3 hottest CPU paths in the graph service (use Scalene). Rewrite in Rust + PyO3 + maturin with `abi3` wheels.
10. Pilot Hypothesis stateful + icontract or deal contracts on the SAT-solver core. Track CrossHair maturity; if formal proofs become feasible, port invariants to Dafny or Lean.

**Benchmarks that would change the recommendations**
- If `ty` (Astral) does not stabilize at 1.0 by end-2026 → fall back to mypy 2.x with `--num-workers 8` (5× ceiling, per official changelog).
- If Litestar's ecosystem (especially OpenAPI tooling) doesn't catch up to FastAPI → stay on FastAPI.
- If Automerge ships official Python bindings → revisit local-first UI patterns.

## Caveats
- "OWASP Top 10:2025" was Release Candidate at Nov 2025 with finalization expected in early 2026; specific category numbering may shift slightly.
- Several version numbers above (e.g., FastAPI 0.136.3, mypy 2.1.0) reflect PyPI listings as of mid-2026; release notes were not always available for verification — when in doubt, check the project changelog at release time.
- `ty` is in **beta**, not 1.0; production use is a calculated bet on Astral's roadmap. Run mypy or pyright as a safety net for now.
- Performance claims for ty (80× vs Pyright, 500× vs Pyrefly) come from Astral's own announcement — they reflect a specific PyTorch incremental-edit benchmark and should be re-validated on your own codebase before betting on them.
- Several "2026 best practice" articles cited in research (dasroot.net, copyprogramming.com) were SEO content — directional only.
- The free-threaded Python (PEP 703) ecosystem is still maturing; many libraries support `cp314t` wheels but performance under no-GIL varies widely.
