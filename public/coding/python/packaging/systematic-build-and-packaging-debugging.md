---
type: Reference
title: Systematic Build & Packaging Debugging
description: Comprehensive scientific debugging reference for PEP 517/621 wheels, conda-build/rattler-build internals, ELF/Mach-O/PE binary diagnostics, solver analysis, and incident triage.
tags: [tqr, coding, python, packaging, conda-forge, rattler-build, pep517, debugging]
status: stable
generated: { by: "agent:upgrader-coding", at: "2026-12-13T10:10:00Z" }
verified: []
stale_after: "2027-06-13"
x-tqr-ccm-layer: L3
x-tqr-memory-class: procedural
x-tqr-version: "2027.01.01"
---

# Systematic Build & Packaging Debugging

Operational engineering guide replacing ad-hoc build troubleshooting with Andreas Zeller's scientific debugging (`ddmin` 1-minimal reduction, cause-effect chains, differential diagnosis) across PEP 517/621 Python wheels, `conda-build`, and `rattler-build` (`conda-forge`).

## 1. 3-Tier Packaging Remediation Hierarchy
Apply fixes in strict priority order—never jump straight to source patches when metadata or build scripts own the defect:
1. **Tier 1 — Dependencies & Metadata:** Fix `build` / `host` / `run` requirements, `pin_compatible` / `pin_subpackage` / `run_exports`, variant pinnings, or `pyproject.toml` (`[build-system]` PEP 517, `[project]` PEP 621).
2. **Tier 2 — Build Scripts & Recipe Logic:** Fix `build.sh` / `bld.bat`, selectors, compiler/linker flags, or `recipe.yaml` / `meta.yaml` build stages.
3. **Tier 3 — Source Patches (Last Resort):** Add or refresh minimal upstream-compatible patches ONLY after proving Tiers 1–2 cannot resolve the defect; link upstream issues/PRs.

## 2. Build System Internals (`conda-build` / `rattler-build` / PEP 517)
Understanding internal lifecycle phases eliminates guesswork when recipes fail between rendering, compilation, binary relocation, and isolated testing:

| Internal Mechanism | Behavior & Diagnostic Significance |
| :--- | :--- |
| **Work Directory Anatomy** | `_build_env/` holds build-machine tools (compilers, CMake, Meson, `pkg-config`, `patchelf`); `_h_env/` holds host-target Python, headers, and link libraries; `work/` holds unpacked source + applied patches; `_test_env/` installs the built artifact cleanly for runtime verification. |
| **Activation Precedence** | Build scripts activate `_h_env` (`PREFIX`) and `_build_env` (`BUILD_PREFIX`) in deterministic order; compiler activation scripts inject `CFLAGS`, `LDFLAGS`, `CMAKE_ARGS`, and sysroot vars. Rogue `PATH` shadowing causes host vs. build tool confusion during cross-compilation. |
| **Immediate vs. Deferred Variables** | **Immediate** variables expand during recipe rendering (Jinja2 `{{ ... }}` or `recipe.yaml` `context:`); **deferred** variables expand only inside `build.sh` / `bld.bat` at shell runtime (`$PREFIX`, `%LIBRARY_PREFIX%`, `$CPU_COUNT`). Mixing scopes yields empty flags or broken hashes. |
| **Jinja2 & Recipe Processing Phases** | `conda-build`: (1) `# [selector]` line filtering -> (2) Jinja2 evaluation -> (3) YAML parse -> (4) `conda_build_config.yaml` variant expansion -> (5) script execution. `rattler-build`: strict YAML parse -> `context:` interpolation -> `if/then/else` selector resolution -> variant matrix build. |
| **Post-Link Script Context** | `post-link.sh` / `.post-link.bat` run inside target install prefixes with minimal environment, zero network guarantees, and non-interactive stdio. Any non-zero exit aborts installation and corrupts transaction state—keep post-link scripts minimal or eliminate them. |
| **Index & Repodata Cache Invalidation** | Stale `repodata.json` or local channel indexes mask newly built subpackages (`conda clean -i`, `conda index <bld-dir>`, or `--no-channel-cache`). Always confirm the solver sees the exact build string you produced. |
| **Package Hash & Build Number** | The build hash (`h<hex>_<num>`) hashes rendered variant keys and pinned `host`/`run` specs; colliding hashes overwrite artifacts unless keys enter `conda_build_config.yaml`. **Build number** breaks ties when version and constraints match—bump on recipe/pin rebuilds, reset to `0` on version bumps. |
| **Build Variants & Subpackages** | Variants multiply recipes across Python/NumPy/compiler matrices (`variants.yaml` / `conda_build_config.yaml`). Multi-output recipes share `work/` or isolate per-output scripts; bind tightly coupled subpackages with `pin_subpackage('<name>', exact=True)` or bounded `max_pin`. |

## 3. Scientific, Delta & Solver Debugging Workflow
1. **Reverse Log Troubleshooting:** Start at the final failing line and trace cause-effect chains backward across phases (`_test_env` <- packaging/relocation <- `work/` compile <- `_h_env`/`_build_env` solve).
2. **Differential Diagnosis:** Emit `>= 3` probability-ranked causes (`Hypothesis ->`) before editing any file to prevent anchoring on the first symptom.
3. **1-Minimal Reproduction (`ddmin`):** Strip optional features, matrix variants, extra channels, and non-essential flags until removing any remaining item makes the bug disappear.
4. **Version & Channel Bisection:** Run `git bisect` across recipe commits or compare historical channel snapshots (`conda search -c conda-forge --info "<pkg>==<ver>"`) to isolate breaking upstream or pin changes.
5. **Selector, Variant, Pinning & `-vv` Solver Analysis:**
   - Render recipes before building to verify evaluated selectors, `pin_compatible` bounds, and variant matrices.
   - Run solver diagnostics with `-vv` to expose exact `UnsatisfiableError` constraint chains, `run_exports` injections, and strict channel priority drops.
6. **Build Script Decomposition:** Trace live variable state with `set -euxo pipefail` + `env | sort` in `build.sh`, or `@echo on` + `set` in `bld.bat`; validate configure, compile, and install steps independently.

```bash
# Render & verbose (-vv) solver analysis across rattler-build, conda-build & PEP 517
rattler-build build --recipe recipe.yaml --render-only
rattler-build build --recipe recipe.yaml -vv
conda-build --render recipe/ && conda-build -vv recipe/
conda search -c conda-forge --info "<pkg>==<ver>"
python -m build --wheel --outdir dist/ && python -m build --wheel --no-isolation --outdir dist/
```

## 4. Error Pattern Taxonomy (`Pattern ->`)

| `Pattern ->` Class | Characteristic Log Signature | Root-Cause Isolation & Platform Delta |
| :--- | :--- | :--- |
| **Dependency Resolution** | `UnsatisfiableError`, `LibMambaUnsatisfiableError`, incompatible `pin_compatible` | Run `-vv` solver trace; verify `build`/`host`/`run` split, `run_exports`, strict channel priority |
| **Compilation** | `fatal error: *.h: No such file`, C++17/20 ABI error, unrecognized compiler flag | Diff `_build_env` vs `_h_env` activation; verify `CMAKE_ARGS`, `$_BUILD_SYSROOT`, MSVC toolset |
| **Dynamic Linking** | `cannot open shared object`, `GLIBCXX_*`, `dyld: Library not loaded`, missing DLL | Inspect ELF/Mach-O/PE linkage tables (Section 5); verify `$ORIGIN`, `@loader_path`, DLL search path |
| **PEP 517 / 621 Metadata** | Backend hook failure, invalid `[build-system]` or `[project]` table | Validate `pyproject.toml`; compare `python -m build` (isolated) vs `--no-isolation --wheel` |
| **Selector Logic** | Wrong branch active on OS/arch/Python (`# [win]`, `if: osx and arm64`) | Run `--render` / `--render-only`; verify exact target platform/arch selector boolean logic |
| **Build Variant Matrix** | Unexpected hash collision, missing variant axis, duplicate outputs | Inspect `conda_build_config.yaml` / `variants.yaml` `zip_keys` and `pin_subpackage` bounds |
| **Test Isolation & Silent Failures** | Build exits 0; import/CLI fails in `_test_env` or overlinks hidden host libs | Run `ldd -u` / `otool -L` overlinking check; diff `env \| sort`; enforce `test.imports` + `test.commands` in clean container |

## 5. Cross-Platform Binary & Toolchain Diagnostics

### Linux (ELF)
- **RPATH vs. RUNPATH Precedence:** `DT_RPATH` is searched **before** `LD_LIBRARY_PATH` and propagates transitively to indirect dependencies; `DT_RUNPATH` is searched **after** `LD_LIBRARY_PATH` and applies **only** to direct `DT_NEEDED` entries. Prefer `$ORIGIN/../lib` relocation.
- **glibc Floor, Sysroot & Container Parity:** Confirm target glibc compatibility (`ldd --version`), inspect cross-compile sysroot (`$_BUILD_SYSROOT`), trace live loader resolution (`LD_DEBUG=libs,symbols`), and verify inside a minimal target container matching the manylinux/conda-forge AlmaLinux base image.

```bash
ldd "<bin>" && ldd -u "<bin>"
ldd --version
readelf -d "<bin>" | grep -E 'NEEDED|RPATH|RUNPATH'
objdump -p "<bin>" && objdump -T "<bin>" | grep "<symbol>"
patchelf --print-rpath "<bin>" && patchelf --set-rpath '$ORIGIN/../lib' "<bin>"
LD_DEBUG=libs,symbols "<bin>"
```

### macOS (Mach-O)
- **Path Tokens:** `@executable_path` resolves relative to the main executable; `@loader_path` resolves relative to the loading `.dylib`/`.so` (preferred for relocatable Python extensions); `@rpath` searches the active `LC_RPATH` chain.
- **Frameworks, Universal Binaries & Signing:** Verify `.framework` linkage paths (`-framework <Name>` vs prefix libs), inspect universal fat slices (`lipo -info` / `lipo -create`), align `MACOSX_DEPLOYMENT_TARGET` with available SDK symbols, and re-verify signatures after any `install_name_tool` edit (`codesign -v --deep --strict`).

```bash
otool -L "<bin>"
otool -l "<bin>" | grep -A2 LC_RPATH
lipo -info "<bin>"
codesign -v --deep --strict "<bin>"
```

### Windows (PE / MSVC)
- **DLL Search Order & Inspection:** Windows resolves DLLs via KnownDLLs -> executable dir -> `System32` -> `PATH`; Python 3.8+ requires explicit `os.add_dll_directory(...)` for custom native library directories. Inspect with `dumpbin`, `Dependencies` (modern replacement for `depends.exe`), and `where`.
- **MSVC, Batch Escaping & `MAX_PATH`:** Align MSVC toolset / CRT ABI (`vs2019`/`vs2022`). Guard `bld.bat` against special-character escaping (`^` for line continuation and `&|<>`, `%%i` in batch `for` loops), CRLF vs. LF script breakage, and `MAX_PATH` (`>260` characters—shorten build roots or enable `LongPathsEnabled`).

```bat
dumpbin /dependents "<bin>"
dumpbin /exports "<lib>.dll"
where "<lib>.dll"
```

### Relocation Control & Subpackage Pinning (`rattler-build` `recipe.yaml`)
When specialized binaries break under automated prefix/RPATH rewriting, restrict or disable relocation explicitly; bind multi-output subpackages and ABI-sensitive runtime deps with `pin_subpackage` and `pin_compatible`:

```yaml
build:
  number: 0
  binary_relocation:
    - "bin/*"
    - "lib/*.so*"

outputs:
  - package:
      name: libexample
    build:
      run_exports:
        - ${{ pin_subpackage('libexample', upper_bound='x.x') }}
  - package:
      name: py-example
    requirements:
      host:
        - ${{ pin_subpackage('libexample', exact=True) }}
        - python
      run:
        - ${{ pin_subpackage('libexample', exact=True) }}
        - ${{ pin_compatible('numpy') }}
```

### Environment Diff & Post-Link Hygiene
- Capture deterministic snapshots across passing vs. failing builds (`env | sort > /tmp/env.txt` in `build.sh`; `set > %TEMP%\env.txt` in `bld.bat`) before mutating recipes.
- Avoid `post-link.sh` / `.post-link.bat` whenever declarative package metadata or entry points suffice; if mandatory, guard against missing optional tools, write diagnostics to `$PREFIX/.messages.txt`, and never rely on network access or interactive TTYs.

## 6. Critical Incident Triage Flow (Time-Boxed)
For urgent CI or release-blocking packaging failures, execute in strict order under an explicit time-box:
1. **Classify Immediately:** Emit `Pattern -> <category + failing build phase + terminal signature>`.
2. **Rank Causes:** Emit `Hypothesis -> <1..3 probability-ranked root causes>`.
3. **Contain First (If Prod/CI Blocked):** Propose a narrow, auditable temporary workaround (e.g., exact version pin or targeted skip) linked to an expiration issue.
4. **Land Permanent Fix:** Resolve cleanly via the 3-Tier Remediation Hierarchy (deps/pins -> scripts -> patches last).
5. **Lock Regression & Prevent:** Add minimal import/CLI regression tests to `_test_env`, verify in clean isolation (`Verify ->`), and record `Lesson ->` / pattern entry for future triage.

## 7. Canonical Primary Sources
- [Python Packaging User Guide — `pyproject.toml` Specification](https://packaging.python.org/en/latest/specifications/pyproject-toml/)
- [PEP 517 — Build System Interface](https://peps.python.org/pep-0517/) · [PEP 621 — Project Metadata](https://peps.python.org/pep-0621/)
- [conda-forge Maintainer Docs — Pinned Dependencies](https://conda-forge.org/docs/maintainer/pinning_deps.html) · [Knowledge Base](https://conda-forge.org/docs/maintainer/knowledge_base.html)
- [conda-build Docs — Defining Metadata](https://docs.conda.io/projects/conda-build/en/stable/resources/define-metadata.html) · [Environment Variables](https://docs.conda.io/projects/conda-build/en/stable/resources/environment-variables.html)
- [rattler-build Docs — Recipe File Reference](https://rattler.build/latest/configuration/recipe-file/) · [Advanced Build Options](https://rattler.build/latest/configuration/advanced-options/)
- [The Debugging Book — Delta Debugging (`ddmin`)](https://www.debuggingbook.org/html/DeltaDebugger.html)
- [Reproducible Builds — Formal Definition](https://reproducible-builds.org/docs/definition/)
