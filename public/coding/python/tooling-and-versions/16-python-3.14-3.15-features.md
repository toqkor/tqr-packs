---
type: Reference
title: Python 3.14 & 3.15 Features (May 2026)
description: Why → Picking the right runtime + feature set is a recurring decision. This doc is the cheat sheet for "should I use X yet?" in 2026.
tags:
- tqr
- coding
- python
- tooling-and-versions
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

# Python 3.14 & 3.15 Features (May 2026)

> **Scope:** Concrete features, PEP references, ecosystem readiness. Decide what to use now vs wait on.

**Why →** Picking the right runtime + feature set is a recurring decision. This doc is the cheat sheet for "should I use X yet?" in 2026.

---

## Python 3.14 — released Oct 7, 2025

**Official sources:**
- What's New: https://docs.python.org/3/whatsnew/3.14.html
- Release page: https://www.python.org/downloads/release/python-3140/
- Release schedule (PEP 745): https://peps.python.org/pep-0745/

### Feature matrix

| PEP | Feature | Verdict for maintainer |
|---|---|---|
| **779** | Free-threaded (no-GIL) **officially supported** (not experimental) | **Test now, deploy ~2027.** Only ~50% of top native-wheel packages ship FT wheels (Feb 2026 milestone, Quansight Labs). Lambda doesn't enable it. |
| **649** | Deferred annotations (lazy evaluation) — drop `from __future__ import annotations` | **Use now.** Faster startup; cleaner Pydantic forward refs. |
| **750** | **t-strings** (template strings) for safe custom string processing | **Use now.** Safer SQL/shell composition in `perseverance-python-buildout`. |
| **734** | Subinterpreters in stdlib (`concurrent.interpreters`) | **Watch.** Alternative to multiprocessing for CPU-bound graph work; ecosystem-thin. |
| **784** | `compression.zstd` in stdlib | **Use now.** Conda already uses zstd — drop third-party dep. |
| **758** | `except`/`except*` may omit parentheses | Cosmetic; fine. |
| **768** | **Zero-overhead external debugger interface** | **Use now.** `pdb -p PID` attaches to running processes — invaluable for debugging long graph builds. |
| **765** | Disallow `return`/`break`/`continue` exiting `finally` block | Correctness fix; affects little code. |
| **741** | Improved C API for configuring Python | Embedders only. |
| **761** | **PGP signatures discontinued; Sigstore is verification method** | **Note for SLSA v1.2 alignment.** Update supply-chain docs. |
| — | Experimental JIT (macOS/Windows binaries) | Opt-in; measure before committing. Not in Lambda. |
| — | Clang-19 tail-calling interpreter | Built-in perf bump. |
| — | Syntax highlighting in PyREPL; color in unittest/argparse/json/calendar CLIs | Nice DevEx. |
| — | Android binaries officially released | Mobile reach. |
| — | Windows Install Manager (Store) replaces traditional installer | Traditional installer kept through 3.14/3.15. |

### Free-threading reality check (May 2026)

Per the official CPython 3.14.5 free-threading HOWTO (updated 2026-05-27):
- "Average overhead 1% on macOS aarch64 to 8% on x86-64 Linux" (pyperformance suite).
- PyObject 16→~32 bytes; pymalloc replaced by mimalloc; GC moved 3-generational → single-generation stop-the-world.
- Net: small single-threaded slowdown, ~15–20% more memory, near-linear scaling on truly parallel work.

Ecosystem (Feb 19, 2026 milestone, Quansight Labs): **183 of top 360 native-wheel packages** ship FT wheels. NumPy 2.4+, pandas, scikit-learn, scipy, Cython 3.1 support FT. Gaps remain in some CFFI / cryptography / aiohttp paths.

Compat tracker: https://py-free-threading.github.io/tracking/

**AWS Lambda managed Python 3.14 does NOT enable free-threading or JIT** — Lambda runs the standard GIL build.

### Recommended runtime by environment

| Environment | Default |
|---|---|
| Local dev | 3.14 (use new features freely) |
| CI | 3.13 + 3.14 matrix |
| AWS Lambda | **3.13** (support through Jun 2029); 3.14 only if you need a 3.14 feature |
| Production server | 3.13 conservative; 3.14 if FT not needed |
| Free-threaded experiments | 3.14 FT build; not yet production |

---

## Python 3.15 — alpha (May 2026)

**Status:** 3.15.0a8 released April 2026; **beta freeze 2026-05-05** (just past); RC1 2026-07-28; final October 2026.

**Sources:**
- Release schedule (PEP 790): https://peps.python.org/pep-0790/
- 3.15.0a8 release notes: https://blog.python.org/2026/04/python-3150a8-3144-31313/
- Real Python news (Dec 2025, Mar 2026): https://realpython.com/python-news-december-2025/, https://realpython.com/python-news-march-2026/

### Confirmed/accepted PEPs for 3.15

| PEP | Feature | Status |
|---|---|---|
| **686** | UTF-8 as default file encoding | In a1+ |
| **799** | High-frequency, low-overhead sampling profiler + dedicated profiling package | In a1+ |
| **782** | Efficient C API for bytes object creation | In a1+ |
| **798** | Unpacking in comprehensions with `*` and `**` | Landing pre-beta |
| **810** | **Explicit lazy imports** (accepted Nov 2025) | Landing pre-beta |
| (frozendict) | Built-in `frozendict` type — PEP reached Final Feb 11, 2026 | Implementation pre-beta |
| **815** | Deprecate `RECORD.jws`/`RECORD.p7s` wheel signature formats | Final |
| 743 | `Py_OMIT_LEGACY_API` macro | **Rejected** by SC |
| 679 | (assertion clarification) | **Rejected** by SC, Oct 24, 2025 |

### Most relevant for maintainer

1. **PEP 810 lazy imports** — opt-in module-level lazy imports. Solves startup-time tax of heavy deps (`pandas`, `boto3`). Watch for CPython landing.
2. **PEP 799 profiling API** — high-frequency sampling profiler in stdlib; complement to memray/py-spy.
3. **frozendict** — finally. Hashable dicts, no third-party dep. Used everywhere in cache keys.
4. **PEP 686 UTF-8 default** — fewer `encoding='utf-8'` keyword args; better Windows behavior.

### JIT in 3.15 alpha

"6–7% geometric mean perf improvement on x86-64 Linux vs standard interpreter; 12–13% on AArch64 macOS vs tail-calling interpreter" (blog.python.org 3.15.0a8 post).

Still experimental; opt-in via `--enable-experimental-jit` build flag.

---

## Migration checklist (3.13 → 3.14)

1. ✅ Drop `from __future__ import annotations` (PEP 649 handles it).
2. ✅ Replace `import zstandard` with `from compression import zstd`.
3. ✅ Use t-strings for any composed shell/SQL command.
4. ✅ Update `pdb` workflow to use `pdb -p PID` for attaching.
5. ⏳ Stay on GIL build for production. Smoke-test FT build in CI matrix.
6. ⏳ Update SLSA/supply-chain docs to reference Sigstore (PGP gone).
7. ⏳ Pin `aws-cdk-lib` and `aws-lambda-powertools` versions tested against 3.14.

---

## Anaconda angle

Anaconda blog on 3.14: https://www.anaconda.com/blog/python-3-14-what-data-scientists-developers-need-know

Anaconda ships 3.14 in conda-forge. Free-threaded variant available via the FT label.

**Opportunity for maintainer:** lead on FT-wheel readiness as an Anaconda differentiator. The ecosystem coverage gap (50% of top 360 packages) is precisely a conda packaging problem.

---

## Reading list

- **Python 3.14 What's New:** https://docs.python.org/3/whatsnew/3.14.html
- **Jumping Rivers "What's new for Python in 2025?"** (Oct 2025): https://www.jumpingrivers.com/blog/whats-new-py314/ — notes rise of `uv` as project-management tool.
- **Quansight "Halfway on the path to community support for free-threaded Python"** (Feb 2026): https://labs.quansight.org/blog/free-threaded-python-halfway
- **Anaconda 3.14 release commentary:** https://www.anaconda.com/blog/python-3-14-what-data-scientists-developers-need-know

---

## Tooling (2026 default stack)

| Tool | Default | Why |
|---|---|---|
| Linter/formatter | **`ruff`** | Rust-based, fast |
| Type checker | **`mypy --strict`** + `pyright` in IDE | Both improving Pydantic V2 inference |
| Project mgmt | **`uv`** (Astral, Rust-based) | Replacing pip/poetry in 2025–2026 |
| Test runner | `pytest` | Unchanged |
| Memory profiler | `memray` | Bloomberg, OSS |
| CPU profiler | `py-spy` | Out-of-process |

---

## Closing sections

**Lesson →** "Should I use this feature?" is a two-question test: (1) does ecosystem support it? (2) does my deployment target support it? For 3.14 in 2026, most syntax-level features pass; free-threading fails (2).

**For future →** Re-check ecosystem readiness quarterly. When FT crosses 80% of top packages, revisit production deployment. When 3.15 ships (Oct 2026), update this doc.

**Automate it →** `conda-helpers/ecosystem/ft_readiness.py` — Typer CLI that checks your project's deps against py-free-threading tracker; outputs % FT-ready.

**Watch out for →**
1. Free-threading hype. Officially supported ≠ production-ready.
2. JIT performance claims without measuring your workload.
3. Subinterpreters before the ecosystem catches up.
4. Lambda Python 3.14 expecting FT. **Not available there.**
5. Sigstore migration silently breaking your SLSA chain.

**Post-mortem →** When a 3.14 feature causes prod incident: was it an ecosystem-readiness fail or a deployment-target mismatch? Both have different remediations.

**Utility improvement →** `conda-helpers/ecosystem/{ft_readiness.py, py_version_check.py}` (asserts target Python version in `pyproject.toml` matches deployment runtime).

**Docs →** This doc lives at `~/leadership/docs/reference/16-python-3.14-3.15-features.md`.
