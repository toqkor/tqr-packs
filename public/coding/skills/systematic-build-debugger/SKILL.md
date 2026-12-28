---
type: Skill
name: systematic-build-debugger
title: "Systematic Build Debugger"
description: "Diagnose and remediate Python PEP 517/621, conda-build, and rattler-build packaging, solver, and binary linking failures via Zeller delta debugging and strict 3-tier patch-last gating."
status: stable
tags: [tqr, skill, coding]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: ["human:maintainer"]
stale_after: "2027-06-28"
---

# Skill: Systematic Build Debugger

## Do NOT trigger when:
- Editing pure-Python application code where `pyproject.toml`, wheels, recipes, and native linkage are healthy.
- Drafting multi-day feature specs or architectural plans (route to `bssn-sdd-architect`).
- Investigating database, API, or frontend runtime bugs unrelated to package builds, solvers, or binary relocation.

## TQR Concept Contract
```yaml
routing:
  when: [python-packaging-failure, conda-build-failure, rattler-build-failure, rpath-abi-linking-error, solver-unsatisfiable]
  reads:
    - ../../python/packaging/systematic-build-and-packaging-debugging.md
    - ../../methodologies/agent_instructions_coding.md
    - ../../rules/coding-governance.md
  never_load:
    - tests/fixtures/
  tools: [read_file, edit_file, run_command]
  computations: ["tqr coding --json", "pytest -p no:cacheprovider -q"]
  artifact: coding-packaging-triage
  eval_cases: [gp-02, gp-06]
```

## Mandatory Pre-Read
- `systematic-build-and-packaging-debugging.md`
- [agent_instructions_coding.md](../../methodologies/agent_instructions_coding.md)

## Build Phase Map & Reverse Triage
Read logs backward from the final failing line to pinpoint the exact failing phase before touching any file:

| Phase | Directory / Context | Primary Defect Signals |
| :--- | :--- | :--- |
| **1. Render & Solve** | `recipe.yaml` / `meta.yaml`, `variants.yaml` | Selector mismatch, Jinja2 vs deferred var error, `UnsatisfiableError` |
| **2. Build Tools** | `_build_env/` (`BUILD_PREFIX`) | Missing compiler/CMake/Meson/pkg-config, host-vs-build `PATH` shadowing |
| **3. Host & Compile** | `_h_env/` (`PREFIX`) + `work/` | Missing headers, ABI/C++ standard drift, `$_BUILD_SYSROOT`, MSVC CRT mismatch |
| **4. Relocation & Pkg** | Post-build binary rewrite + `post-link` | Bad RPATH/RUNPATH, `@rpath`/`@loader_path`, broken `codesign`, overlinking |
| **5. Isolated Test** | `_test_env/` | Missing `run`/`test.requires`, implicit host leakage, silent build failure |

## Runnable Diagnostic Commands (Binary, Build & `-vv` Solver)
Run only the commands matching the failing phase and OS:

```bash
# 1. Render & verbose (-vv) solver inspection (conda-build / rattler-build)
rattler-build build --recipe recipe.yaml --render-only
rattler-build build --recipe recipe.yaml -vv
conda search -c conda-forge --info "<pkg>==<ver>"
conda-build --render recipe/ && conda-build -vv recipe/

# 2. PEP 517 / 621 isolated vs non-isolated wheel build
python -m build --wheel --outdir dist/
python -m build --wheel --no-isolation --outdir dist/

# 3. Linux ELF linkage, RPATH vs RUNPATH, glibc floor & live loader trace
ldd -u "<bin>"
ldd --version
readelf -d "<bin>" | grep -E 'NEEDED|RPATH|RUNPATH'
objdump -p "<bin>" | grep -E 'NEEDED|RPATH|RUNPATH'
patchelf --print-rpath "<bin>"
LD_DEBUG=libs,symbols "<bin>"

# 4. macOS Mach-O linkage, @loader_path, universal slices & signature check
otool -L "<bin>"
otool -l "<bin>" | grep -A2 LC_RPATH
lipo -info "<bin>"
codesign -v --deep --strict "<bin>"

# 5. Windows PE / DLL inspection (cmd / PowerShell)
dumpbin /dependents "<bin>"
where "<dll_name>.dll"
```

## Strict 3-Tier Patch-Last Remediation Gate
Apply fixes in strict ascending order; **HARD GATE before Tier 3**:
1. **Tier 1 — Dependencies & Metadata:** Fix `build`/`host`/`run` deps, `pin_compatible`/`pin_subpackage`, variant pinnings, or `pyproject.toml` `[build-system]`/`[project]`.
2. **Tier 2 — Build Scripts & Recipe Logic:** Fix `build.sh`/`bld.bat` (debug with `set -euxo pipefail` / `@echo on` + `env | sort`), selectors, `CMAKE_ARGS`, or `build.binary_relocation`.
3. **Tier 3 — Source Patches (LAST RESORT ONLY):** Permitted ONLY after emitting written proof in `Diagnose ->` that Tiers 1 and 2 cannot resolve the defect. Keep patches minimal, upstream-compatible, and linked to an upstream issue.

## Workflow & Verification Output Contract
1. Classify failure & phase: emit `Diagnose -> <phase + root cause>` and `Pattern -> <solver | compile | linking | metadata | selector | variant | test-isolation>`.
2. Differential diagnosis: emit `Hypothesis -> <1..3 probability-ranked causes>` before editing; shrink to a 1-minimal reproduction (`ddmin`) or `git bisect` on regressions.
3. Execute clean isolated rebuild + runtime import/CLI test in `_test_env` or fresh venv (never host Python).
4. Close with `Verify -> <exact rebuild + binary/test commands and observed pass>` and optional `Lesson -> <durable takeaway>`.
