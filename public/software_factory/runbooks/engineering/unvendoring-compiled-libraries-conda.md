---
type: Runbook
title: 'Runbook: Unvendoring & Debugging Compiled Libraries (conda-build)'
description: Deterministic procedure for unvendoring native C/C++ libraries, mapping host/run DSO deps, and proving linkage checks fail loudly.
tags:
- tqr
- coding
- engineering
- conda
- packaging
- unvendoring
- runbook
status: stable
generated:
  by: process:tqr-import-pipeline
  at: '2026-11-14T21:20:00Z'
verified:
- by: human:maintainer
  at: '2026-11-14T21:20:00Z'
stale_after: '2027-05-14'
ccm_layer: runbooks
tqr_version: 2026.11.13
---

# Runbook: Unvendoring & Debugging Compiled Libraries (conda-build)

Applies to: C/C++ libraries, Python extensions, and split (multi-output) recipes.
Worked example: `brotli-split` 1.2.1 (osx-arm64).

---

## 0. Mental model: three tools, two requirement sections

| Tool | When | Reads | Section |
|---|---|---|---|
| Compiler | build | headers (`include/`) | `host:` |
| Linker | build | `libX.dylib` / `libX.so` / `X.lib`, plus `.pc` via pkg-config | `host:` |
| Loader | runtime | `libX.1.dylib` / `libX.so.1` / `X.dll` | `run:` |

Why → The host env is deleted after the build. Only `run:` deps are installed for users, so `run:` must cover what the loader reads.

---

## 1. Workflow at a glance

1. Map which output owns which files (§2)
2. Find upstream's unvendoring switch (§3)
3. Write host and run deps from the map (§4)
4. Check build script hygiene (§5)
5. Build, then triage the log: real errors vs noise (§6)
6. Add linkage tests (§7)
7. Prove the tests can fail (§8)
8. Verify the final state and clean up (§9)

---

## 2. Map file ownership

**After the first build:**
```bash
cd ~/opt/miniconda3/conda-bld/osx-arm64 && for p in *NAME*-VERSION-*_BUILD.conda; do echo "== $p"; cph list "$p" | sed 's/[[:space:]]*$//' | grep -E '^(include/|lib/[^/]+\.(dylib|so[.0-9]*)$|lib/pkgconfig/|bin/)' || echo "   (none)"; done
```
Why → `cph list` prints a trailing space after each path. Without the `sed` step, the `$` anchor never matches (found with `cat -vet`).

**Before the first build:** read the `rm` lines in the install scripts. They decide what each output keeps.

**For free:** each conda-build log line `Needed DSO lib/libX.1.dylib found in <pkg>` names a package that must be in `run:`.

Example (brotli):

| Output | Headers | Libraries | `.pc` | bin |
|---|---|---|---|---|
| `brotli` | ✅ | ❌ | ❌ | ❌ |
| `libbrotli{common,enc,dec}` | ❌ | ✅ | ✅ | ❌ |
| `brotli-bin` | ❌ | ❌ | ❌ | ✅ |

---

## 3. Unvendor: find and set upstream's switch

1. Find the switch in upstream docs or the build system (`setup.py`, `CMakeLists.txt`): an env var, a CLI flag, or a CMake option (`USE_SYSTEM_*`, `--system-*`, `-DUSE_SYSTEM_*=ON`).
2. Set it with the right syntax for each shell:
   ```bash
   # install_python.sh
   USE_SYSTEM_BROTLI=1 $PYTHON -m pip install . -vv --no-deps --no-build-isolation
   ```
   ```bat
   :: install_python.bat; `VAR=1 cmd` is NOT valid in cmd
   set USE_SYSTEM_BROTLI=1
   %PYTHON% -m pip install . -vv --no-deps --no-build-isolation
   if errorlevel 1 exit 1
   ```
3. `--no-binary <pkg>` only matters when pip installs from an index, because a prebuilt wheel never runs the build and ignores the env var. With `pip install .` and no index (conda-build), it is redundant but harmless.

Why → A build-time switch only works if a build actually happens. Vendoring fails silently: the package still imports and works.

---

## 4. Dependencies (split recipe with a Python extension)

```yaml
host:
  - pkgconfig                                       # setup.py finds the libs via pkg-config
  - pip
  - python
  - setuptools
  - {{ pin_subpackage('brotli', exact=True) }}           # headers owner (compiler)
  - {{ pin_subpackage('libbrotlicommon', exact=True) }}  # link-time libs + .pc (linker)
  - {{ pin_subpackage('libbrotlienc', exact=True) }}
  - {{ pin_subpackage('libbrotlidec', exact=True) }}
run:
  - python
  - {{ pin_subpackage('libbrotlienc', exact=True) }}     # DSO owners only (loader)
  - {{ pin_subpackage('libbrotlidec', exact=True) }}
```

Rules:
1. In `run:`, depend on the **DSO owner**, never on a metapackage. Why → The linkage check maps files to the packages that own them, so transitive deps don't count.
2. List only DSOs the binary actually needs. Why → `-dead_strip_dylibs` drops unused ones, and listing them causes an "overdepending" warning.
3. Use `exact=True` for sibling outputs. Why → They come from the same source and the same build, so an exact pin guarantees the same ABI.
4. Don't rely on run_exports flowing between outputs of the same recipe. In this case they were not applied, so declare the deps explicitly.

---

## 5. Build script hygiene (silent killers)

| ❌ Wrong | ✅ Right | Why |
|---|---|---|
| `cmake "${CMAKE_ARGS}"` | `cmake ${CMAKE_ARGS}` | Quoted, it becomes one argument: the toolchain, sysroot and deployment target are lost |
| `-DCMAKE_C_FLAGS="-O3"` | `-DCMAKE_C_FLAGS="${CFLAGS} -O3"` | Replacing it drops stack protector, prefix maps and `-isystem` |
| `${VAR}` under `set -u` | `${VAR:-}` | Unbound-variable crash, e.g. when cross-compiling |
| `-DCMAKE_INSTALL_LIBDIR=$PREFIX/lib` | `-DCMAKE_INSTALL_LIBDIR=lib` | Absolute libdir produces odd `.pc` files |
| Empty top-level host env | `mkdir -p "$PREFIX/lib"` | Avoids `ld: warning: directory not found for option '-L$PREFIX/lib'` |

---

## 6. Log triage: signal vs noise

Read the log **backward** from the failure, then look for earlier warnings that predicted it.

| Log line | Meaning | Action |
|---|---|---|
| `Library not loaded: @rpath/libX.1.dylib` | Loader can't find the DSO | Add the DSO owner to `run:` |
| `Needed DSO ... not in reqs/run (overlinking)` | Missing run dep, predicts the line above | Add the owner to `run:` |
| `<metapackage> in run but not used` | Metapackage in run | Replace it with the DSO owners |
| `fatal error: 'X/types.h' file not found` | Headers missing from host | Add the headers owner to `host:` |
| `libX in run but not used` (after unvendoring) | ⚠️ **Possible vendoring** | Check with §7 tests |
| `directory not found for option '-L…'` | `$PREFIX/lib` doesn't exist yet | `mkdir -p` (§5) |
| `python in run but not used` | Expected on macOS (`-undefined dynamic_lookup`) | Ignore |
| `duplicate -rpath ignored` | `setup.py` and `LDFLAGS` both add it | Ignore |
| `invalidate the code signature` / `fake signature` | cctools re-signs after install-name changes | Ignore |
| `Performing Test … Failed`, `Test timeout computed` | The error report greps for those words | Ignore |

---

## 7. Linkage tests

Three layers. Each one answers a different question.

| Test | Question | Fails |
|---|---|---|
| Functional (round trip) | Does it work? | Rarely catches packaging bugs |
| **Positive**: references the system lib | Is it linked dynamically? | Closed: fails if the tool breaks |
| **Negative**: doesn't define library symbols | Is any code vendored? | **Open**: a broken tool passes. Produce the output first, then assert on it |

**Python extension:**
```yaml
test:
  imports: [brotli]
  requires: [pip]
  commands:
    - pip check
    - python -c "import brotli; d=b'x'*1000; assert brotli.decompress(brotli.compress(d))==d"
    # Positive: works on all platforms with the stdlib (load commands / DT_NEEDED / PE imports are plain strings)
    - python -c "import _brotli,re,pathlib;b=pathlib.Path(_brotli.__file__).read_bytes();assert all(re.search(n+rb'[.\w]*[.](dylib|so|dll)',b,re.I) for n in (b'brotlienc',b'brotlidec')),'vendored - check USE_SYSTEM_BROTLI'"
    # Negative: produce the symbol list first, so a broken nm fails loudly
    - nm -gU "$(python -c 'import _brotli;print(_brotli.__file__)')" > syms.txt  # [osx]
    - nm -D --defined-only "$(python -c 'import _brotli;print(_brotli.__file__)')" > syms.txt  # [linux]
    - test -z "$(grep -E 'Brotli(Encoder|Decoder)' syms.txt)"  # [unix]
```

**C/C++ library or binary (no Python):**
```yaml
    - otool -L $PREFIX/bin/brotli | grep -q libbrotlienc                # [osx]
    - readelf -d $PREFIX/bin/brotli | grep -q 'NEEDED.*libbrotlienc'    # [linux]
    - test ! -f $PREFIX/lib/libbrotlienc-static.a                        # [unix]  CFEP-18
```

Why each choice:
1. Find files with the interpreter (`MOD.__file__`), not with path globs. Why → It handles `python3.14t` and layout changes.
2. Avoid `: ` and `%` in one-liners. Why → They break YAML parsing and cmd variable expansion.
3. On Linux, `nm` or `readelf` may be missing from minimal images. Add your channel's binutils package to `test: requires` if needed.

### `set -e` gotchas (conda-build runs tests with `set -ex`)

| Pattern | Problem | Use instead |
|---|---|---|
| `! cmd \| grep -q X` | `!` is exempt from `set -e`, so it never fails | `test -z "$(…)"` on a produced file |
| `test -z "$(tool \| grep X)"` | A tool failure inside `$()` is hidden, so it passes | `tool > out.txt` on its own line, then `test -z "$(grep X out.txt)"` |

---

## 8. Prove the tests can fail (mutation)

A test that has never failed proves nothing.

1. **Build mutation:** remove the unvendoring switch and rebuild. Expect the positive check to fail and `libX ... not used` warnings to appear.
2. **Test mutation:** this is fast and needs no rebuild. Change the negative pattern to `PyInit`, which is always defined, then run:
   ```bash
   conda build --test ~/opt/miniconda3/conda-bld/osx-arm64/<pkg>.conda
   ```
   Expect a failure. Restore the pattern afterward.
3. **Visibility check:** run `nm -gU` on the vendored package in `conda-bld/broken/`. If it shows 0 library symbols, upstream hides them: drop the negative check and rely on the positive one.

---

## 9. Final verification and cleanup

1. Warnings: `grep -cE "overlinking|libX.*not used" build.log` should print `0`. Only the python warning is acceptable.
2. Metadata: `cph x pkg.conda --dest /tmp/p && jq .depends /tmp/p/info/index.json` should list the DSO owners and no metapackage.
3. Check the map against the requirements:
   - every header owner is in `host:`,
   - every "Needed DSO ... found in X" package is in `run:`.
4. Stale artifacts: the same build number can carry **different hashes**, because changing deps changes the hash. A broken build and a good build can also share the **same filename**. Remove stale files and re-index:
   ```bash
   rm conda-bld/osx-arm64/<stale>.conda && conda index ~/opt/miniconda3/conda-bld   # needs conda-index
   ```
5. Build on every platform. Windows `.bat` fixes stay unverified until they have actually run on Windows.

---

## 10. Platform cheat sheet

| Task | macOS | Linux | Windows |
|---|---|---|---|
| Linked libs | `otool -L f` | `readelf -d f \| grep NEEDED` / `ldd f` | `dumpbin /dependents f` |
| RPATH | `otool -l f \| grep -A2 LC_RPATH` | `readelf -d f \| grep -E 'RPATH\|RUNPATH'` | n/a (DLL search order) |
| Defined symbols | `nm -gU f` | `nm -D --defined-only f` | `dumpbin /exports f` |
| Link-time file | `libX.dylib` | `libX.so` | `X.lib` |
| Runtime file | `libX.1.dylib` | `libX.so.1` | `X.dll` |

---

## 11. Mistakes we made (so you don't have to)

1. **Metapackage in `run:`.** Overlinking plus overdepending. Fix: depend on the DSO owners.
2. **Libraries only in `host:`.** Headers not found. Fix: also add the headers owner to host.
3. **Changed `host:` and `run:` without an ownership map.** Fixed one phase and broke the other. Fix: map first (§2).
4. **Anchored regex on `cph list` output.** Missed all dylibs. Fix: strip whitespace, and check output with `cat -vet`.
5. **Trusted a test that had never failed.** Fix: run a mutation (§8).
6. **`test -z "$(…)"` and `!` checks.** Silent passes. Fix: produce, then assert (§7).
7. **Diagnostic tool disagreed with known facts.** Suspect the tool first.

---

**Tags:** unvendoring, linkage, overlinking, overdepending, split-recipe, multi-output, host-vs-run, rpath, nm, otool, set-e, mutation-testing, brotli
Docs → Save this as docs/runbooks/unvendoring-compiled-libraries.md, and link to it from docs/multi-output/missing-run-deps-sibling-outputs.md and docs/python-extensions/unvendoring-native-libs.md so those pages don’t repeat its content.




Claude is AI and can make mistakes. Please double-check responses.
Claude finished the response
