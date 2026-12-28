---
type: Reference
title: 'Tier 2 — Your Moat: Builds, Packaging, Rust'
description: 'Why → lab manual, not reference. Same loop: predict → run → explain the gap. Each concept: Idea → Mechanism → Lab (verified output) → Verify → Misconception↔Correct → Packaging hoo.'
tags:
- tqr
- coding
- python
- rust-interop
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

# Tier 2 — Your Moat: Builds, Packaging, Rust

> Priority: **P1** · Time: **~40h** · Prereqs: **Tier 0, Tier 1** · Iceberg: **AI-resistant moat.** AI can generate a `meta.yaml` or a `build.sh`; it cannot look at `nm -D` output and tell you a compiler bump will break downstream consumers at load. Bounding the build _black box_ — its inputs, constraints, and failure modes — is the scarce, durable skill.
>
> **Objective:** become the rare engineer who understands builds down to the **ABI** and can ship **Rust inside Python wheels** — a scarce, durable combination that lets you fix cross-platform bumps others can only bisect blindly.
>
> **Mnemonic:** _Crabs Rebuild ABI, Rust Powers Bash_ → **C**onda-build/rattler · **R**eproducible builds · **A**BI/binary compat · **R**ust · **P**yO3/maturin · **B**ash/POSIX. (Crab = Ferris, Rust's mascot.)

---

## How to use this file (read once)

**Why → lab manual, not reference.** Same loop: **predict → run → explain the gap.** Each concept: **Idea → Mechanism → Lab (verified output) → Verify → Misconception↔Correct → Packaging hook → Hook.**

**Environment note on verified outputs.** Concepts 1–3 and 6 were captured on a real run (**Linux, gcc 11.4, binutils 2.38, GNU tar, CPython 3.10**). Concepts 4–5 (**Rust / PyO3 / maturin**) require a Rust toolchain that could not be installed in this write-up environment (offline); those labs are **correct-by-construction** and each ships the **exact commands to verify locally** plus the compiler error/output you should see. Run them on a box with `rustup` + `maturin`. Your absolute numbers will differ; the directions are the lesson.

### The kitchen (sketch it from memory before you start)

```
   meta.yaml (recipe) + pinned deps
   ┌──────────── requirements ────────────┐
   │ build: compilers/tools (BUILDER arch) │  "Build cooks"
   │ host:  libs you link against (TARGET) │  "Host is the plate"
   │ run:   libs present at runtime        │  "Run is the meal"
   └───────────────────────────────────────┘
              │ two-phase build in a hermetic clean room
              ▼
   Reproducible build  ── same input → SAME BYTES ──▶ diffoscope explains any drift
              │
              ▼
   ABI: plated food must fit the SAME PLATES everywhere (soname, versioned symbols)
              │
              ├── fast side-burner in Rust (PyO3) — hot loop native, GIL released
              ▼
   build.sh — the shell that runs the stove (set -euo pipefail, quote everything)
```

### Why this tier matters (the payoff)

Anyone can bump a version and rerun CI. When it fails cross-platform, most engineers _bisect blindly_. You won't: you'll read `auditwheel show`, `nm -D`, and a `diffoscope` report and say "this is an ABI break from the `libstdc++` bump" or "this is a timestamp leaking into the archive" — a diagnosis, not a guess. That, plus shipping memory-safe Rust inside wheels, is a combination few hold. It's your moat precisely because it sits on the AI-resistant side of the iceberg.

---

## Concept 1 — conda-build / rattler-build internals (C)

**Idea.** Dependencies split three ways — **build** (runs on the builder), **host** (linked against, target arch), **run** (present at runtime) — because cross-compilation and `$PREFIX` relocation make that split _load-bearing_. Add selectors, variant matrices, a two-phase build, and a test phase.

**Mechanism.**

1. **Why three lists, not one.** When building for a _different_ architecture than the builder (cross-compile), the compiler must run on the **builder** (`build:`) but produce code for the **target**, linking against target libraries (`host:`). At runtime the user needs the target libraries again (`run:`). Collapse build+host into one list and you either try to _run_ target binaries on the builder or _link_ builder libs into a target artifact — both break.
2. **`$PREFIX` relocation.** conda builds in one prefix and installs into another. Absolute paths baked into binaries (`RPATH`, embedded strings) must be _relocated_ at install time. This is why host libs matter: their paths get rewritten so the package finds them inside the user's env.
3. **Selectors & variants.** `# [osx]` / `# [linux]` selectors branch the recipe per platform; the variant matrix (`conda_build_config.yaml`) builds the cross-product of pinned versions (e.g. `python 3.10/3.11/3.12` × `numpy 1.x/2.x`), so one recipe yields many artifacts.
4. **Two phases + test.** Phase 1 renders the recipe (resolves deps, evaluates selectors/jinja); phase 2 runs `build.sh`/`bld.bat` in the isolated prefix; the **test phase** installs the built package fresh and runs `test:` — catching under-linking (a `run:` dep you forgot) that the build box masked.

### Lab 1 — Read the split as a timeline

```yaml
# recipe/meta.yaml (excerpt) — the split IS a timeline of when each dep is needed
requirements:
  build:                       # runs ON the builder (may be a different arch)
    - {{ compiler("c") }}      # gcc/clang that emits TARGET code
    - cmake                    # a tool, never linked into the artifact
  host:                        # what you LINK against, built for the TARGET arch
    - python
    - pip
    - libfoo                   # its headers + .so are linked now
  run:                         # what must be PRESENT at load/runtime
    - python
    - libfoo                   # usually mirrors the host lib's runtime export
```

**Verify → derive the rule mechanically.** For each dependency ask _when_ it's needed: "to run the build command" → `build:`; "my code `#include`s or links it" → `host:`; "the installed package loads it" → `run:`. A compiler is always `build:` (a tool). A C library you link is `host:` **and** `run:`. A pure build tool (`cmake`, `make`) is `build:` only. If unsure, the built artifact's `ldd` (Tier 0 Concept 3) is ground truth for `run:`.

|Question|Answer → list|
|---|---|
|Runs on the build machine? (compiler, cmake, make)|`build:`|
|Do I `#include` / link its `.so`?|`host:`|
|Does the installed package load it?|`run:`|
|Cross-compiling?|keep build (builder arch) and host (target arch) strictly separate|

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"One deps list is enough."|Conflating build/host breaks cross-compilation and `$PREFIX` relocation.|
|"If it built, the deps are right."|The build box may already have a lib; the **test phase** (fresh install) catches the missing `run:`.|
|"Selectors are cosmetic."|They change which deps/commands run per platform; a wrong selector ships a broken artifact silently.|

**Packaging hook.** This _is_ the daily job: a bump fails only on `osx-arm64`? Check whether a dep landed in `build:` that should be `host:` (so it's built for the wrong arch), or a `run:` export is missing so the test phase fails on import. The rattler-build port keeps the same three-way model — the mental model transfers directly.

**Hook.** _"Build cooks, Host is the plate, Run is the meal. Ask _when_ each dep is needed and the list picks itself."_

---

## Concept 2 — Reproducible & hermetic builds (R)

**Idea.** The same input should yield **byte-identical** output. The enemies are non-determinism: timestamps, absolute paths, filesystem ordering, locale, and PRNG seeds. `SOURCE_DATE_EPOCH` pins time; content-addressable hashing detects drift; `diffoscope` _explains_ it.

**Mechanism.**

1. **Where non-determinism hides.** Archive member `mtime`s, `__DATE__`/`__TIME__` macros in C, hash-seed-randomized dict/set iteration order affecting generated file order, `readdir` order, embedded build paths, and locale-dependent sorting. Any of these makes two builds of identical source differ byte-for-byte.
2. **`SOURCE_DATE_EPOCH`.** A build-tools convention: an integer Unix timestamp that compilers, `tar`, and archivers use instead of the wall clock, so timestamps become deterministic. Combined with sorted file order and normalized owner/permissions, output becomes stable.
3. **Content-addressable + diffoscope.** Hash the artifact; identical hash = reproducible. When hashes differ, `diffoscope` recursively unpacks both (archives, ELF, metadata) and shows the _human-readable_ diff — your exact non-determinism list.

### Lab 2 — Make an archive reproducible (the timestamp leak, verified)

```bash
# conda-helpers/labs/tier2/repro_tar.sh
mkdir -p repro && echo hello > repro/f.txt

# Naive: tar embeds each file's mtime -> two builds differ
touch repro/f.txt; tar -cf x1.tar repro
sleep 1; touch repro/f.txt; tar -cf x2.tar repro
sha256sum x1.tar x2.tar | awk '{print $1}'

# Reproducible: pin mtime (SOURCE_DATE_EPOCH pattern), sort, normalize owner
E=1600000000
tar --sort=name --mtime="@$E" --owner=0 --group=0 --numeric-owner -cf r1.tar repro
tar --sort=name --mtime="@$E" --owner=0 --group=0 --numeric-owner -cf r2.tar repro
sha256sum r1.tar r2.tar | awk '{print $1}'
```

**Verified output:**

```
2659620217196525506c0aa3becd28417363d26c3967a299bcec2efe6ccb44f7   # x1
905c7978ddca6544c5f15d88a8992708f6bb6b749ca92e67efdf777e46562e18   # x2  ← DIFFERENT
1351ca3044b4411458ee9429f297de13561bf60423f5a33a4498826a3cf3f478   # r1
1351ca3044b4411458ee9429f297de13561bf60423f5a33a4498826a3cf3f478   # r2  ← IDENTICAL
```

**Identical content, different bytes** — purely because the file's `mtime` leaked into the archive. Pinning `--mtime` + sorting + normalizing owner makes the two builds byte-identical. This is `SOURCE_DATE_EPOCH` in miniature.

**Verify → prove it, don't assume it.** Build any artifact twice and `sha256sum` both. If they differ, run `diffoscope a.conda b.conda` (install via conda/pip on a networked box): the report names the drift — usually timestamps first, then embedded paths, then ordering. Fix the top item, rebuild, re-diff. "It looked the same" is not proof; the hash is.

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"It built the same twice on my box."|Prove it _byte-for-byte_ with a hash; wall-clock timestamps hide inside archives and ELF sections.|
|"Reproducibility is a purity contest."|It's a supply-chain control (Tier 4): byte-identical rebuilds let others _independently verify_ you shipped what the source says.|
|"`SOURCE_DATE_EPOCH` fixes everything."|It fixes time; you still handle path, ordering, and locale non-determinism.|

**Packaging hook.** conda-forge increasingly cares about reproducibility for trust. A recipe that embeds `$SRC_DIR` absolute paths or build timestamps fails independent rebuild verification. The fixes are mechanical: set `SOURCE_DATE_EPOCH`, strip build paths (`-ffile-prefix-map`), sort globs, and set `LC_ALL=C` for stable sorting.

**Hook.** _"Same input, same bytes — or it's not reproducible. The clock is the first thing that leaks."_

---

## Concept 3 — ABI & binary compatibility (A)

**Idea.** **API** is the _source_ contract (function names, signatures you compile against). **ABI** is the _binary_ contract the linker/loader enforces: symbol names + versions, `soname`, struct layouts, calling convention. Change the ABI (not just the API) and already-built consumers crash or compute garbage at load/run.

**Mechanism.**

1. **soname + versioned symbols.** A shared lib declares a `soname` (e.g. `libfoo.so.1`); consumers record "I need `libfoo.so.1`". Symbols can be _versioned_ (`GLIBC_2.34`); the loader must find that exact versioned symbol. Bumping the soname signals "ABI changed — relink"; keeping it while changing layout is the dangerous case.
2. **What breaks the ABI (even with identical API).** Reordering or inserting struct fields, changing a type's size, changing a function's calling convention, C++ changes (adding a virtual method, changing a template, a `libstdc++`/`CXXABI` bump). The _source_ still compiles; the _binary_ layout downstream code assumed is now wrong.
3. **manylinux / macOS min-version.** `manylinux` tags encode the oldest glibc a wheel supports; `auditwheel` verifies/repairs a wheel's external deps against that baseline. On macOS, `MACOSX_DEPLOYMENT_TARGET` pins the minimum OS ABI. These are ABI _floors_ that decide who can load your artifact.

### Lab 3a — See the ABI surface

```bash
# conda-helpers/labs/tier2/abi_inspect.sh
cat > foo.c << 'C'
int foo_add(int a,int b){ return a+b; }
void foo_hi(void){ }
C
gcc -shared -fPIC -Wl,-soname,libfoo.so.1 -o libfoo.so.1.0 foo.c
nm -D --defined-only libfoo.so.1.0 | grep foo      # exported symbols (the ABI surface)
readelf -d libfoo.so.1.0 | grep -i soname          # the soname consumers bind to
objdump -T $(which gcc) | grep -o 'GLIBC_[0-9.]*' | sort -Vu | tail -2   # glibc floor
```

**Verified output:**

```
0000000000000604 T foo_add
0000000000000624 T foo_hi
 0x000000000000000e (SONAME)             Library soname: [libfoo.so.1]
GLIBC_2.33
GLIBC_2.34
```

`nm -D` lists exactly the symbols downstream binaries resolve against — your ABI surface. `readelf -d` shows the soname they'll record. The glibc line is the _floor_: nothing older than `GLIBC_2.34` can load a binary that needs it.

### Lab 3b — An ABI break that recompiles fine but computes garbage (verified)

```c
/* v1: struct {int a; int b;}  — app built against this */
typedef struct { int a; int b; } Pt;
int sum_pt(Pt p){ return p.a + p.b; }        /* app calls sum_pt({2,3}) -> 5 */

/* v2: SAME function signature (API), struct field inserted (ABI break) */
typedef struct { int a; int pad; int b; } Pt;   /* b moved to a new offset */
int sum_pt(Pt p){ return p.a + p.b; }
```

Build the app against v1, then drop in the v2 `.so` **with the same soname, without recompiling the app**:

**Verified output:**

```
built against v1:                                   sum=5
same app, swapped to v2 lib WITHOUT recompiling:    sum=-929564742
```

The app still passes the _old_ 2-int layout; v2 reads `b` from a new offset and returns garbage. **The source compiled cleanly on both sides — the break is purely binary.** In C++ the same class of break comes free from a `libstdc++` bump or an added virtual method.

**Verify → catch it before shipping.** On any dependency or compiler bump, run `nm -D` on the old vs new `.so` and diff the symbol sets; run `auditwheel show wheel.whl` to confirm the manylinux tag and external deps didn't regress. If symbols vanished or the soname stayed while behavior changed, you have an ABI break — relink consumers or bump the soname.

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"It recompiled fine, so it's compatible."|ABI breaks (layout/symbol versions) surface at **load/run** in _downstream_ consumers, not at your compile.|
|"API compatible = ABI compatible."|You can keep every signature and still break the ABI (struct layout, vtable, calling convention).|
|"manylinux is just a label."|It's an enforced glibc floor; `auditwheel` fails a wheel that violates it.|

**Packaging hook.** The canonical cross-platform bump failure: a package builds and passes on the build box but users on older systems hit `version 'GLIBC_2.34' not found` or a downstream lib segfaults after a `libstdc++` bump. `auditwheel show` (wheels) and `nm -D`/`readelf` (conda `.so`s) turn "it works here" into a checkable ABI floor. This is why conda-forge pins compilers and sysroots.

**Hook.** _"API is the contract you read; ABI is the contract the linker enforces — and it doesn't accept excuses at load time."_

---

## Concept 4 — Rust, to fluency (R)

> **Toolchain note.** Labs 4–5 need `rustup` + `cargo` (and `maturin` for Concept 5), which could not be installed offline here. The code is correct-by-construction; each lab lists the exact command and the compiler output you should see. Verify on a box with the Rust toolchain.

**Idea.** The **borrow checker** enforces, _at compile time_, that a value has **one mutable XOR many immutable** references — giving memory safety (no data races, no use-after-free) without a garbage collector. Add ownership/lifetimes, correct `unsafe`, `Send`/`Sync`, traits vs generics.

**Mechanism.**

1. **Ownership & move.** Every value has one owner; assigning or passing it _moves_ ownership (the old binding is invalidated) unless the type is `Copy` or you borrow. When the owner goes out of scope, the value is dropped (RAII) — deterministic cleanup, like a C++ destructor, with no GC.
2. **Borrowing rules.** At any moment: _either_ one `&mut` (exclusive) reference _or_ any number of `&` (shared) references — never both. This single rule statically prevents data races: you cannot alias-and-mutate.
3. **Lifetimes.** Annotations like `'a` tie a returned reference's validity to its inputs so the compiler proves you never return a dangling reference.
4. **`unsafe`, `Send`/`Sync`.** `unsafe` unlocks a _few_ extra powers (deref raw pointers, call FFI, access `union`s) — the borrow checker still runs on everything else, and _you_ now guarantee the invariants it can't. `Send` = safe to move to another thread; `Sync` = safe to share by reference; the compiler tracks both to make concurrency safe by construction.

### Lab 4a — Lifetimes tie output to inputs (compiles)

```rust
// conda-helpers/labs/tier2/lifetimes.rs  — run: rustc lifetimes.rs && ./lifetimes
fn longest<'a>(a: &'a str, b: &'a str) -> &'a str {   // output lives as long as BOTH inputs
    if a.len() > b.len() { a } else { b }
}
fn main() {
    let s = String::from("longer string");
    let out = longest(&s, "short");
    println!("{out}");                                 // -> "longer string"
}
```

**Expected:** compiles and prints `longer string`. **Verify:** `rustc lifetimes.rs && ./lifetimes`.

### Lab 4b — The borrow checker rejecting alias-and-mutate (must NOT compile)

```rust
// conda-helpers/labs/tier2/borrow_fail.rs  — this is SUPPOSED to fail
fn main() {
    let mut v = vec![1, 2, 3];
    let first = &v[0];        // immutable borrow of v
    v.push(4);                // mutable borrow while `first` is alive -> ERROR
    println!("{first}");
}
```

**Expected compiler error (this is the lesson — it fails at compile time):**

```
error[E0502]: cannot borrow `v` as mutable because it is also borrowed as immutable
 --> borrow_fail.rs:4:5
  |
3 |     let first = &v[0];   // immutable borrow occurs here
4 |     v.push(4);           // mutable borrow occurs here
5 |     println!("{first}"); // immutable borrow later used here
```

**Verify → make the failure real, then fix it.** Run `rustc borrow_fail.rs`; confirm `E0502`. Then move `v.push(4)` _before_ `let first = ...` (or drop `first` first) and it compiles. **The bug that would be a use-after-free in C is a compile error in Rust** — that's the whole value proposition, and it's why Rust-in-wheels is a safety upgrade over hand-written C extensions.

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"`unsafe` turns the borrow checker off."|It unlocks a few extra powers; the rest of the rules still apply, and you now hold the invariants.|
|"The borrow checker is just a linter."|It's a soundness proof: reject-at-compile guarantees no data races / use-after-free at runtime.|
|"Fighting the borrow checker means Rust is slow to write."|The friction _is_ the bug being surfaced early; it moves debugging left, out of production.|

**Packaging hook.** Your skill-adjacency (Tier 1 Perf/FFI → here): a memory-safety bug in a C extension is a CVE; the same logic in a Rust extension is a compile error. When you extract a profiled hot path (Tier 1 Concept 6) into Rust, you get speed _and_ a safety guarantee auditors trust — packaging that is core conda-forge work.

**Hook.** _"One mutable or many shared — never both. The compiler debugs your aliasing so production doesn't."_

---

## Concept 5 — PyO3 / maturin (P)

> **Toolchain note.** Needs `maturin` + `cargo` (offline here). Correct-by-construction; verify commands included.

**Idea.** Ship Rust functions/classes _inside_ a Python wheel. `#[pyfunction]`/`#[pymodule]` expose Rust to Python; `maturin` builds and packages per-platform wheels. The GIL is handled explicitly — and you must **release it** to actually parallelize.

**Mechanism.**

1. **The bridge.** PyO3 macros generate the C-ABI glue CPython expects: `#[pyfunction]` wraps a Rust fn as a Python-callable, `#[pymodule]` builds the module object. Rust types convert to/from Python objects at the boundary.
2. **maturin.** A PEP 517 build backend (`build-backend = "maturin"` in `pyproject.toml`). `maturin develop` builds and installs into the current venv for iteration; `maturin build --release` produces optimized wheels; ABI3 wheels (`abi3-py38`) work across Python versions, shrinking the build matrix.
3. **The GIL, explicitly.** A `#[pyfunction]` holds the GIL by default (so no other Python thread runs during it — no speedup for CPU work). Wrap the heavy compute in `Python::allow_threads(|| { ... })` to release the GIL so multiple Python threads calling your Rust run in _true_ parallel — the Tier 0 GIL limit lifted exactly where it pays.

### Lab 5a — A minimal Rust-in-Python module

```rust
// conda-helpers/labs/tier2/fastmath/src/lib.rs   (PyO3 0.21+ Bound API)
use pyo3::prelude::*;

#[pyfunction]
fn add(a: i64, b: i64) -> i64 { a + b }

#[pymodule]
fn fastmath(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(add, m)?)?;
    Ok(())
}
```

```toml
# conda-helpers/labs/tier2/fastmath/pyproject.toml
[build-system]
requires = ["maturin>=1.5,<2"]
build-backend = "maturin"

[project]
name = "fastmath"
requires-python = ">=3.8"
```

**Verify → build and call it:**

```bash
cd fastmath
maturin develop            # builds the Rust and installs into the active venv
python -c "import fastmath; print(fastmath.add(2, 3))"   # expect: 5
```

### Lab 5b — Release the GIL to parallelize (the point most people miss)

```rust
#[pyfunction]
fn heavy_sum(py: Python<'_>, n: u64) -> u64 {
    // Release the GIL so other Python threads run while this crunches:
    py.allow_threads(|| (0..n).sum())
}
```

**Verify → prove parallelism:** call `heavy_sum` from several Python threads (`ThreadPoolExecutor`) and time it _with_ vs _without_ the `allow_threads` wrapper. With the GIL released, wall-clock time drops on multi-core; without it, the calls serialize exactly like pure-Python threads (Tier 0 Concept 6). If you see no speedup, you forgot to release the GIL.

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"Native = automatically parallel."|A `#[pyfunction]` holds the GIL by default; you must call `Python::allow_threads` to parallelize.|
|"One wheel works everywhere."|Wheels are per-platform; use ABI3 (`abi3-py38`) to at least collapse the Python-version axis.|
|"maturin is separate from packaging standards."|It's a PEP 517 backend named in `pyproject.toml` — the Tier 1 Concept 5 machinery applies.|

**Packaging hook.** The full loop lands here: profile (Tier 1) → find the hot path → rewrite in Rust with the GIL released (Tier 2) → package as ABI3 wheels via maturin → the conda recipe needs `{{ compiler('rust') }}` in `build:` and `maturin` in `host:`. Backend-probe (Tier 1 utility) reading `build-backend = "maturin"` is your signal a Rust compiler belongs in the recipe.

**Hook.** _"Rust does the hot loop; Python drives. But the GIL only steps aside if you tell it to."_

---

## Concept 6 — Bash / POSIX shell, properly (B)

**Idea.** `build.sh` fails silently because of two defaults: unquoted expansions word-split, and without `set -euo pipefail` a failure mid-pipeline is ignored so the build "succeeds" wrong. Fix both and add an `ERR` trap.

**Mechanism.**

1. **Word-splitting.** Unquoted `$var` is split on `$IFS` (spaces/tabs/newlines) and glob-expanded. `cp $src $dst` with `src="a b.txt"` becomes `cp a b.txt $dst` — three args, wrong. Quoting (`"$src"`) passes it as one.
2. **`set -e` / `-u` / `-o pipefail`.** `-e` exits on any command failure; `-u` treats an unset variable as an error (catches typos like `$PREFXI`); `pipefail` makes a pipeline fail if _any_ stage fails, not just the last. Default shell hides all three.
3. **`trap ... ERR`.** Runs a handler on error — print the failing line, clean up temp dirs — so a failure is _loud and located_ instead of a silent wrong artifact.

### Lab 6 — Prove the silent-failure defaults (verified)

```bash
# conda-helpers/labs/tier2/bash_safety.sh
echo "--- without pipefail: broken pipeline exits 0 ---"
bash -c 'false | echo "downstream ran"; echo "exit: $?"'
echo "--- with pipefail: early failure propagates ---"
bash -c 'set -o pipefail; false | echo "downstream ran"; echo "exit: $?"'
echo "--- unquoted vs quoted word-splitting ---"
bash -c 'f="a b.txt"; set -- $f;   echo "unquoted args: $#"
         f="a b.txt"; set -- "$f"; echo "quoted args:   $#"'
echo "--- set -u catches an undefined var ---"
bash -c 'set -u; echo before; echo "$UNDEFINED"; echo after' 2>&1; echo "rc=$?"
```

**Verified output:**

```
--- without pipefail: broken pipeline exits 0 ---
downstream ran
exit: 0                       ← the pipeline FAILED but reports success
--- with pipefail: early failure propagates ---
downstream ran
exit: 1                       ← now the failure is visible
--- unquoted vs quoted word-splitting ---
unquoted args: 2              ← "a b.txt" split into 2 args
quoted args:   1              ← quoting keeps it 1
--- set -u catches an undefined var ---
before
bash: line 1: UNDEFINED: unbound variable
rc=127                        ← stops instead of using an empty string
```

**Verify → this is why `build.sh` lies.** The `exit: 0` on a failed pipeline is the single most dangerous shell default: your build ran a broken step, ignored it, and shipped. Add the safe header below and re-run — the same broken step now aborts the build loudly.

```bash
#!/usr/bin/env bash
set -euo pipefail                                   # fail fast; unset = error; pipe errors propagate
trap 'echo "build.sh failed at line $LINENO" >&2' ERR
cp "$SRC_DIR/lib.so" "$PREFIX/lib/"                 # ALWAYS quote expansions
```

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"`exit 0` means it worked."|Without `pipefail`, an early pipe failure is masked by a later success — exit 0 on a broken build.|
|"Quoting is optional style."|Unquoted `$var` word-splits and globs; a path with a space silently breaks.|
|"`set -e` catches everything."|It misses failures inside pipelines (need `pipefail`) and some conditionals; add `-o pipefail` and an `ERR` trap.|

**Packaging hook.** Nearly every "the build passed but the package is broken" incident traces to a `build.sh` without `set -euo pipefail`: a `make` step failed, the script continued, and a half-built artifact got packaged and passed a weak test. Standardizing the safe header across a feedstock family is a one-line, high-leverage fix — put it in your `conda-helpers` recipe template.

**Hook.** _"Unquoted `$var` is a landmine; `set -euo pipefail` is the detector. Exit 0 is not the same as success."_

---

## Deliberate-practice lab — "make one build reproducible + ship Rust" (2h)

**Applied Methodology #7 (Project-Based) + #1 (Predict-Execute).**

1. **Reproducibility (Concepts 2, 6).** Pick a small feedstock. Build it twice; `sha256sum` both artifacts. If they differ, `diffoscope a.conda b.conda`, read the top drift (usually timestamps), fix it (`SOURCE_DATE_EPOCH`, sorted globs, `-ffile-prefix-map`), rebuild, and confirm identical hashes. Wrap your `build.sh` with `set -euo pipefail` + `ERR` trap while you're in there.
2. **ABI check (Concept 3).** On that artifact, run `nm -D --defined-only` on its main `.so` and `auditwheel show` on any wheel it ships. Record the glibc floor. Predict which older platform would fail to load it, then confirm the reasoning.
3. **Rust-in-wheel (Concepts 4, 5).** Write a 5-line `#[pyfunction]`, `maturin develop`, and `import` it from Python. Then add `Python::allow_threads` and time it from a thread pool to feel the GIL release.

**Self-check:** name the build/host/run split cold, one ABI term, and one `set` flag. If you can't, re-encode that concept.

---

## Flashcard deck (import as `Q; A`, spaced repetition)

```
Build vs host vs run deps?; Build runs on the builder; host is linked against (target arch); run is present at runtime.
Why keep build and host separate?; Cross-compiling: compiler runs on builder, links target libs; conflating breaks the link + relocation.
What does the conda test phase catch?; A missing run: dep, by installing the package fresh and importing it (build box masks it).
Tool that explains build non-determinism?; diffoscope -- byte-level, recursive human-readable diff of two artifacts.
Env var for reproducible timestamps?; SOURCE_DATE_EPOCH (Unix time used instead of the wall clock).
What leaked in the naive-tar lab?; Each file's mtime -> two identical-content archives had different SHAs.
API vs ABI?; API = source contract (signatures); ABI = binary contract (symbol versions, struct layout, soname) enforced at load.
How can a recompile still be ABI-incompatible?; Struct layout/vtable/calling-convention changed though every signature stayed the same.
What did the ABI-break lab show?; Same soname, inserted struct field, no app recompile -> sum 5 became garbage.
nm -D vs readelf -d?; nm -D lists exported symbols (ABI surface); readelf -d shows the soname/dynamic section.
auditwheel show does what?; Reports a wheel's manylinux tag + external shared-lib deps (glibc floor).
Rust borrow rule?; One &mut XOR many & at a time -> no aliased mutation -> no data races/use-after-free.
Does unsafe disable the borrow checker?; No -- unlocks a few powers (raw ptr deref, FFI); you uphold the invariants.
Rust E0502 means?; Cannot borrow as mutable while an immutable borrow is still live.
How to parallelize a PyO3 function?; Release the GIL via Python::allow_threads; default holds it.
What is maturin?; A PEP 517 build backend that compiles Rust and packages per-platform (or ABI3) Python wheels.
Safe bash header?; set -euo pipefail + trap ... ERR, and quote every expansion.
Why can build.sh exit 0 yet be broken?; Without pipefail an early pipeline failure is masked by a later success.
Unquoted $var risk?; Word-splitting + globbing; "a b.txt" becomes two arguments.
```

---

## Self-check questions

1. Why does cross-compiling need build vs host deps?
2. How do you _prove_ a build is reproducible?
3. Why can a recompile still be ABI-incompatible?
4. What does the borrow checker guarantee, and how?
5. Why can `build.sh` exit 0 yet be broken?
6. You wrote a Rust `#[pyfunction]` but threads don't speed up. Why?

**Answers.**

1. Build tools target the _builder_ arch (the compiler must run there); host libs target the _output_ arch (you link them into the artifact). Conflating them links the wrong-arch libs or tries to run target binaries on the builder.
2. Build twice and compare hashes; if they differ, `diffoscope` to name the drift, fix it, rebuild until byte-identical. "Looks the same" isn't proof.
3. The ABI (symbol layout/versions, struct layout, vtables) can change even when the API/source is unchanged — verified: same signature, inserted field, garbage result.
4. Memory safety with no GC: at compile time, one mutable XOR many immutable references, so no aliased mutation → no data races or use-after-free.
5. Without `pipefail`, an early pipeline failure is masked by a later stage's success, so the shell reports 0 on a broken build.
6. A PyO3 function holds the GIL by default; wrap the compute in `Python::allow_threads` to release it and get true parallelism.

---

## References

conda-build & rattler-build docs · reproducible-builds.org · `diffoscope` & `auditwheel` docs · _The Rust Programming Language_ (free, doc.rust-lang.org/book) · _Rust for Rustaceans_ (Gjengset) · PyO3 & maturin guides (pyo3.rs, maturin.rs) · Drepper, _How To Write Shared Libraries_ · Greg's Wiki / BashFAQ (mywiki.wooledge.org).

## Connections

Extends **Tier 0** (linking/ABI, the `ldd`/`glibc` floor, the GIL) and **Tier 1** (FFI/PyO3 grew out of Perf/FFI; maturin is a PEP 517 backend). Feeds **Tier 4** (reproducible + verifiable builds are a supply-chain control — SBOM, provenance, independent rebuild). Rust safety → the verification mindset of **Tier 3**.

---

- **Lesson →** The scarce, durable skill is _bounding the build black box_: the build/host/run timeline, byte-level reproducibility, ABI floors, and shipping memory-safe Rust in wheels. You don't need the build tool's internals to be transparent — you need to control its inputs and verify its outputs, which is exactly what AI can't do for you.
- **For future →** On _any_ bump, check the ABI (`auditwheel show`, `nm -D`, glibc floor) _before_ assuming API compatibility; on any "passed but broken," grep `build.sh` for `set -euo pipefail`; on any "works on my box," hash the artifact twice.
- **Automate it →** `conda-helpers/verify/reproducibility_audit.py` — build a recipe N times, hash each artifact, and (when hashes differ) shell out to `diffoscope` and emit a ranked drift report (timestamps / paths / ordering). Add `conda-helpers/verify/abi_floor.py` — run `nm -D` + `auditwheel show` and print the glibc/soname floor with a pass/fail against a target baseline.
- **Watch out for →** "worked twice on my box" ≠ reproducible (prove it byte-for-byte); unquoted bash vars and missing `pipefail`; assuming API compatibility implies ABI compatibility; forgetting `Python::allow_threads` in PyO3.
- **Post-mortem →** For each cross-platform failure, log the one ABI or reproducibility fact (glibc floor, missing soname bump, a leaked timestamp, a `pipefail`-less `build.sh`) that would have caught it pre-merge. The log becomes your feedstock-family checklist.

**Docs →** Store this as `conda-helpers/docs/learning/python-swe/03-tier2-moat-builds-rust.md`, with runnable labs in `conda-helpers/labs/tier2/` (`repro_tar.sh`, `abi_inspect.sh`, `abi_break/` [`pt.h`, `pt_v1.c`, `pt_v2.c`, `main.c`], `bash_safety.sh`, `lifetimes.rs`, `borrow_fail.rs`, `fastmath/`). Mark the Rust labs "requires local toolchain" so the shell/ABI labs stay one command away and the Rust ones are clearly gated.

**Utility improvement →** Add `conda-helpers/verify/abi_floor.py` (Concept 3, highest leverage): given a built artifact or wheel, it runs `nm -D --defined-only` + `readelf -d` (or `auditwheel show` for wheels), extracts the max `GLIBC_`/`CXXABI_` symbol version and the soname list, and prints `FLOOR: glibc 2.34, libstdc++ CXXABI_1.3.13` with a pass/fail against a `--target-baseline`. It turns Concept 3's manual inspection into a reusable pre-merge gate you can call from any recipe's `test:` — the single check that most often would have caught a cross-platform bump before users did.

Next: `04-tier3-verification-debugging.md`.
