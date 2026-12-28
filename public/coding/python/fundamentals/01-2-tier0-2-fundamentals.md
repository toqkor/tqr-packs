---
type: Reference
title: Tier 0.2 — The Package Builder's Fundamentals (Interview-Derived Competency Map)
description: Companion rubric. This tier _teaches_ the skills; package-builder-competencies.md _scores_ them (L0–L4 leveling, criticality tiers, candidate scorecard). Each §here maps to a compe.
tags:
- tqr
- coding
- python
- fundamentals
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

# Tier 0.2 — The Package Builder's Fundamentals (Interview-Derived Competency Map)

> Priority: **P0/P1** · Time: **~16h** · Prereqs: **Tier 0, Tier 0.1** · Iceberg: **the exact skills a package-builder role screens for.**
>
> **Objective:** master the recurring competency set that separates a _developer_ from a _package builder_. This tier is built from patterns across ~30 real package-builder interviews — the same handful of topics decided every "hire / needs mentoring / can't pass the client interview" call. Close these gaps and you both _do_ the job and _pass the interview_ for it.
>
> **Mnemonic:** _Build Correct Libraries, Inspect, Script, Patch, Version, Package_ → **B**uild systems · **C**ompiler flags · **L**ibraries (static/shared) · **I**nspection tools · **S**cripting (bash) · **P**atching (git) · **V**ersioning · **P**ackaging.
>
> **Where this sits.** Tier 0 gave the machine model; Tier 0.1 dissected ELF/linking. This tier is the _applied builder toolkit_ on top of both — the day-to-day commands and judgment the interviews test. It feeds Tier 2 (the moat: builds/ABI/Rust).

**Companion rubric.** This tier _teaches_ the skills; `package-builder-competencies.md` _scores_ them (L0–L4 leveling, criticality tiers, candidate scorecard). Each §here maps to a competency there — the two are kept in sync.

---

## How to use this file

**Why → lab manual + rubric.** Part 1 is the interview-derived competency map (what's tested, and the junior→senior signal). Part 2 is the deep-dives: each recurring gap as **Idea → Mechanism → Lab (verified output) → Verify → Misconception↔Correct → Packaging hook → Hook.** Part 3 is a self-assessment checklist you can run against yourself or a candidate.

**Environment note on verified outputs.** Labs ran on a real box — **Linux, gcc/g++ 11.4, GNU Make 4.3, binutils 2.38, git 2.34, on AArch64**. `cmake`/`ninja`/`autoconf` and Windows/macOS toolchains couldn't be installed offline; those are shown correct-by-construction with the exact commands and clearly flagged. On x86-64 the mangled names and sizes differ slightly; the concepts are identical.

---

# Part 1 — What the interviews actually test (the competency map)

Across the interviews, the _same_ topics decided every verdict. Ranked by how often they appeared as a **strength that mattered** or a **gap that blocked**:

|#|Competency|Recurs as…|Junior signal|Senior signal|This doc|
|---|---|---|---|---|---|
|1|**Build systems** (Make/CMake/Ninja/Autotools)|Gap #1 — "can't differentiate CMake vs Make"; "cmake is what we patch most"|Runs an existing `CMakeLists.txt`|`target_include_directories` vs `include_directories`, `find_package`/`find_library`, generators, patches CMake|§1|
|2|**Compilation process & stages**|Very frequent, often "unstructured"|Names the 4 stages|Knows _which artifact each stage produces_ and where failures land|§2 (+Tier 0.1)|
|3|**Compiler flags** (`-I -L -l -fPIC -fPIE -O -g`)|Gap — "can't explain -fPIC/-O", "how -O3 resolves"|Uses an IDE's defaults|Sets flags directly, explains `-fPIC`, `-O2` vs `-O3`, `-Os`|§2|
|4|**Static vs shared libraries; dynamic linking vs loading**|Gap — "can't say how static/dynamic libs work"|"there are .a and .so"|Builds both, explains `ldd`, `dlopen`, symbol resolution|§3|
|5|**Symbol tables, name mangling, `extern "C"`, API/ABI**|Gap — "can't describe a symbol table"; "unfamiliar with ABI"|Heard of symbols|Reads `nm`/`c++filt`, explains mangling, API≠ABI, global symbol table|§4|
|6|**Inspection tools** (`nm objdump ldd readelf size strings strip otool`)|Split — top candidates _reach for them_|None|Debugs a build artifact by inspecting it|§5 (+Tier 0.1)|
|7|**Bash scripting** (`sed grep`, arrays, loops, `> >> < <<`, `set -euo pipefail`)|Gap #2 — "weak bash", "never used arrays", "hasn't heard of sed"|One-liners|Writes maintainable build scripts, `sed`-patches files, safe headers|§6|
|8|**Git for builders** (`format-patch`, `apply`/`am`, rebase, submodules)|Gap — "unfamiliar with git format-patch/apply"|commit/push/merge|Creates and applies patches, interactive rebase, submodules|§7|
|9|**Versioning** (SemVer, CalVer, when to bump, ranges/pins)|Gap — "doesn't know when to bump major/minor"|"there are version numbers"|SemVer rules, dependency range selection, pinning|§8|
|10|**Package building & why managers exist** (recipes, isolation, pins; pybind11)|Gap #3 — "never updated a recipe"; "only pip install"|`pip install`|Reads/patches a recipe, explains isolation/venv/pin, bindings|§9|
|11|**Cross-platform build envs** (MSYS2/Cygwin/MinGW/Wine; POSIX/WinAPI/macOS SDK)|Frequent — "doesn't know MSYS2/Cygwin"; "no macOS"|One OS|Builds across Linux/Win/macOS, knows the compat layers|§10|
|12|**Debugging** (GDB, valgrind, `.pdb`, gdbserver)|Split — seniors fluent, many "need a refresher"|print-debugging|GDB + inspection, debug symbols, stripping trade-off|**§12** + Tier 3|
|13|**CI/CD** (GitHub Actions, Jenkins, GitLab)|Gap — "never wrote a YAML recipe"|uses existing pipelines|authors pipelines|Tier 4 + §9|
|14|**Python & bindings** (pybind11, pytest, pip/poetry)|Split|`pip install`|writes bindings, pytest, understands deps|**§11** + Tier 1|
|15|**Modern C++** (move/forward, smart pointers, string_view, atomics)|Frequent gap — "can't explain `std::forward`"; "`shared_ptr` vs `make_shared`"|move + `unique_ptr`/`shared_ptr`|`std::forward`, `make_shared`, `string_view`, `placement new`, allocators|**§11** + Tier 1|

**The pattern the verdicts reveal.** "Can't pass the client interview" clustered on **items 1, 5, 7, 9, 10** (build systems, ABI/symbols, bash, versioning, packaging). "No risks — senior/lead" candidates were fluent in **all** of 1–11, _especially_ inspection tools (#6) and reading/patching CMake (#1). English level and macOS gaps were _risks_, not disqualifiers, unless paired with weak fundamentals. **A "developer" writes code; a "package builder" makes other people's code build, link, and load correctly across platforms — items 1–11 are that job.**

---

# Part 2 — Deep-dives on the recurring gaps

## §1 — Build systems: Make vs CMake vs Ninja vs Autotools

**Idea.** These are not interchangeable. **Make** runs rules you write by hand. **CMake** and **Autotools** are _generators_ — they produce build files (Makefiles or Ninja files) from a higher-level description and handle cross-platform detection. **Ninja** is a fast, minimal build executor (a Make replacement CMake targets). The interview-favorite question — "CMake vs Make?" — is really "do you understand generator vs executor?"

**Mechanism.**

1. **Make = executor.** You write targets, prerequisites, and recipes; `make` rebuilds a target when a prerequisite is newer. No built-in compiler detection or cross-platform logic — you hardcode it.
2. **CMake = generator.** You write `CMakeLists.txt` (targets, dependencies via `find_package`/`find_library`, options). `cmake` _generates_ Makefiles or `build.ninja` for your platform/compiler, then `cmake --build` runs them. This is why CMake is "what you patch the most" — it's where cross-platform build logic lives.
3. **Ninja = fast executor.** Like Make but designed for speed and generated-file consumption; CMake emits `build.ninja` with `-G Ninja`.
4. **Autotools = older generator.** `./configure` (probes the system) → generates Makefiles. Still common in C libraries you'll package.

### Lab 1a — Make: the executor you write by hand (verified)

```make
# conda-helpers/labs/tier0_2/Makefile
app: app.o lib.o
	gcc app.o lib.o -o app          # link step
%.o: %.c
	gcc -c $< -o $@                 # compile each .c ($< = first prereq, $@ = target)
clean:
	rm -f *.o app
```

```bash
make          # builds only what's out of date
make          # second run: "Nothing to be done" (incremental)
```

**Verified behavior:** first `make` compiles + links; a second `make` with no changes prints `make: 'app' is up to date.` — the core Make idea (timestamp-driven incremental rebuild). Touch `lib.c` and only `lib.o` + the link rerun.

### Lab 1b — CMake: the generator (commands to run with cmake installed)

```cmake
# CMakeLists.txt  (requires cmake, not installable offline here)
cmake_minimum_required(VERSION 3.15)
project(demo C)
find_package(ZLIB REQUIRED)                 # cross-platform dependency detection
add_library(sq STATIC lib.c)
target_include_directories(sq PUBLIC inc)   # PUBLIC: consumers inherit this include dir
add_executable(app app.c)
target_link_libraries(app PRIVATE sq ZLIB::ZLIB)
```

```bash
cmake -S . -B build -G Ninja      # GENERATE build.ninja for this platform
cmake --build build               # run the generated build
```

**The interview-critical distinction (`include_directories` vs `target_include_directories`).** `include_directories()` is _global/directory-scoped_ (adds the path to every target — the old, leaky way). `target_include_directories(tgt PUBLIC|PRIVATE|INTERFACE ...)` is _per-target_ with **usage requirements**: `PRIVATE` = only this target, `INTERFACE` = only consumers, `PUBLIC` = both. Modern CMake is target-based; being able to explain this is a senior signal in the feedback.

|Tool|Role|You write|It produces|Cross-platform?|
|---|---|---|---|---|
|**Make**|executor|Makefile (rules)|runs commands|no (you hardcode)|
|**Ninja**|executor (fast)|usually generated|runs commands|no (generated for you)|
|**CMake**|generator|`CMakeLists.txt`|Makefiles / `build.ninja`|**yes** (`find_package`, toolchains)|
|**Autotools**|generator (older)|`configure.ac`/`Makefile.am`|`configure` → Makefiles|yes|

**Verify → say it in one sentence.** "Make _runs_ a build; CMake _writes_ the build (Makefile or Ninja) for whatever platform/compiler you're on, then runs it." If you can also explain `target_include_directories(... PUBLIC ...)` vs `include_directories(...)`, you've cleared the #1 interview gap.

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"CMake is just a fancier Make."|CMake _generates_ the Make/Ninja build; it's a layer above, handling detection and cross-platform logic.|
|"`include_directories` and `target_include_directories` are the same."|The first is global/leaky; the second is per-target with PUBLIC/PRIVATE/INTERFACE usage requirements (the modern way).|
|"Ninja replaces CMake."|Ninja replaces Make (the executor); CMake generates Ninja files.|

**Packaging hook.** CMake is the file you'll patch most in conda recipes — passing `-DCMAKE_INSTALL_PREFIX=$PREFIX`, fixing a broken `find_package`, forcing a `target_link_libraries` to the conda-provided lib, or adding a `-D` to select a feature. Knowing generator-vs-executor tells you _where_ to intervene (the `CMakeLists.txt`, not the generated Makefile).

**Hook.** _"Make runs the build; CMake writes it. Patch the generator, not the generated."_

---

## §2 — Compiler flags demystified (`-I -L -l -fPIC -fPIE -O -g`)

**Idea.** The flags candidates "can't explain" fall into three groups: **where to find things** (`-I` headers, `-L` lib dirs, `-l` lib names), **how to generate code** (`-fPIC`/`-fPIE` for position independence, `-O0..-O3`/`-Os` optimization, `-g` debug info), and linking. Knowing them is the difference between using an IDE and _driving the build_.

**Mechanism.**

1. **Find flags.** `-Ipath` adds a header search dir (for `#include`). `-Lpath` adds a library search dir; `-lfoo` links `libfoo.so`/`libfoo.a`. Order matters: `-l` after the objects that use it.
2. **`-fPIC` / `-fPIE`.** _Position-Independent Code_ — the compiled code works regardless of where it's loaded in memory (uses relative addressing / the GOT, Tier 0.1). **Shared libraries require `-fPIC`** (they're mapped at arbitrary addresses); `-fPIE` is the executable variant enabling ASLR (the PIE from Tier 0.1 Concept 2).
3. **`-O` levels.** `-O0` none (fast compile, debuggable), `-O1`/`-O2` (the release default) increasing optimization, `-O3` aggressive (may bloat code via inlining/unrolling), `-Os` optimize for size. `-g` adds DWARF debug info (Tier 0.1 `.debug_*` sections).

### Lab 2 — Flags that candidates couldn't explain, verified

```bash
# -I (headers) + -L/-l (libraries): build against a lib in a custom location
gcc usemagic.c -Iinc -L. -lmagic -Wl,-rpath,. -o usemagic   # -I finds magic.h, -L. dir, -lmagic name
./usemagic     # -> 99
```

**Verified:** `-Iinc` located the header, `-L.` the directory, `-lmagic` the library — program printed `99`. Drop `-Iinc` → `fatal error: magic.h: No such file` (a stage-1/2 failure); drop `-lmagic` → `undefined reference to 'magic'` (a stage-4 link failure).

```bash
# -O levels change generated code size (text bytes of the same function)
for O in 0 1 2 3 s; do gcc -O$O -c opt.c -o o$O.o; done
size o*.o | awk 'NR>1{print $1, $6}'
```

**Verified output:**

```
128  o0.o      # -O0: no optimization, largest, most debuggable
88   o1.o      # -O1
92   o2.o      # -O2: release default
224  o3.o      # -O3: aggressive (inlining/unrolling can GROW code)
76   os.o      # -Os: optimize for size (smallest)
```

Note the surprise interviewers probe: **`-O3` is not always smaller or faster than `-O2`** — here it produced the _largest_ code (aggressive unrolling). "`-O3` = best" is the wrong answer; the right one is "`-O2` is the balanced default; `-O3` trades size for potential speed and must be measured."

**Verify → `-fPIC` for shared libs.** Build a `.so` with and without `-fPIC`:

```bash
gcc -shared -fPIC -o good.so lib.c    # correct: position-independent
```

On architectures that reject text relocations, omitting `-fPIC` fails to link the `.so`; where it "works", the result carries text relocations that hurt sharing/security. The rule: **`.so` ⇒ `-fPIC`, always.**

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"`-O3` is always the fastest/best."|It's aggressive and can _bloat_ code (verified: largest here); `-O2` is the balanced default — measure before choosing `-O3`.|
|"`-fPIC` is optional."|Shared libraries require it (they load at arbitrary addresses); executables use `-fPIE` for ASLR.|
|"`-l` order doesn't matter."|Traditional linkers resolve left-to-right; put `-lfoo` _after_ the objects that reference it.|

**Packaging hook.** Recipes constantly inject flags: `CFLAGS`/`CXXFLAGS`/`LDFLAGS` with `-I$PREFIX/include -L$PREFIX/lib`, forcing `-fPIC` for a lib that forgot it, or pinning `-O2` for reproducibility. A build that can't find a conda-provided header/lib is almost always a missing `-I$PREFIX/include` / `-L$PREFIX/lib`.

**Hook.** _"`-I` finds headers, `-L`/`-l` find libraries, `-fPIC` frees code from its address, `-O2` is the sane default."_

---

## §3 — Static vs shared libraries; dynamic linking vs dynamic loading

**Idea.** A **static** library (`.a`) is copied _into_ the executable at link time; a **shared** library (`.so`/`.dll`/`.dylib`) is referenced and loaded at runtime. **Dynamic linking** = the loader resolves the `.so` automatically at startup (via `NEEDED`); **dynamic loading** = the program itself loads a library on demand with `dlopen`. Candidates who "can't say how static/dynamic libs work" fail here.

**Mechanism.**

1. **Static (`.a`).** An archive of `.o` files. `ar rcs libfoo.a *.o`. At link, the linker copies the needed objects in — the executable is self-contained, larger, with no runtime dependency, but a security fix in the lib means relinking everything.
2. **Shared (`.so`).** Built with `-fPIC -shared`. The executable records a dependency (`NEEDED`, Tier 0.1); at startup the dynamic linker maps it (searching `RPATH`→`LD_LIBRARY_PATH`→`RUNPATH`→cache→defaults). Smaller binaries, shared across processes, patch-once — but must be _found_ at load (`ldd`).
3. **Dynamic loading (`dlopen`).** The program calls `dlopen("lib.so")` + `dlsym("symbol")` at _runtime_ — plugins, optional features. This is a _program_ decision, not the loader's.

### Lab 3a — Static vs shared, side by side (verified)

```bash
gcc -c lib.c -o lib.o && ar rcs libsq.a lib.o        # static archive
gcc -shared -fPIC -o libsq.so lib.c                  # shared object
gcc app.c libsq.a -o app_static                      # copies code IN
gcc app.c -L. -lsq -Wl,-rpath,. -o app_shared        # references the .so
ls -l app_static app_shared
ldd app_shared | grep sq
```

**Verified output:**

```
650936  app_static      # self-contained: static libc copied in -> huge
  8904  app_shared      # tiny: code lives in the .so
libsq.so => ./libsq.so  # shared binary DEPENDS on the .so at runtime (ldd shows it)
# both print 49
```

The static binary is **73× larger** (it swallowed libc); the shared one is tiny but `ldd` shows it _needs_ `libsq.so` present at runtime. Delete the `.so` and `app_shared` fails to start with `error while loading shared libraries` — the classic runtime failure (Tier 0.1 Concept 6).

### Lab 3b — Dynamic _loading_ with `dlopen` (verified)

```c
// loader.c — the PROGRAM chooses to load a lib at runtime
void *h = dlopen("./libplugin.so", RTLD_NOW);
int (*fn)(void) = dlsym(h, "plugin_answer");   // resolve a symbol by name
printf("%d\n", fn());                          // -> 42
```

**Verified:** `dlsym plugin_answer() = 42`. No `NEEDED` entry, no link-time `-lplugin` — the program loaded it itself. That's the linking-vs-loading distinction interviewers probe.

||Static `.a`|Shared `.so` (dynamic linking)|Dynamic loading (`dlopen`)|
|---|---|---|---|
|When resolved|link time (copied in)|load time (by `ld.so`)|runtime (by the app)|
|Binary size|large|small|small|
|Runtime dep|none|the `.so` must be found|the app finds it|
|Patch the lib|relink everything|replace the `.so`|replace the `.so`|
|Use case|fully static deploys|the default|plugins/optional features|

**Verify → read the dependency.** `ldd app_shared` lists every `.so` it needs and whether each resolves; a `=> not found` line _is_ your bug. `nm -D libsq.so` shows what the lib exports. These two commands answer "how do static/dynamic libs work?" concretely.

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"Static and dynamic are just a size choice."|They differ in _when_ code is resolved, runtime dependencies, and how security fixes propagate.|
|"Dynamic linking and dynamic loading are the same."|Linking = automatic at load (`NEEDED`); loading = explicit `dlopen` by the program.|
|"A shared lib is always better."|Shared saves space/patches once but adds a _find-it-at-runtime_ failure mode (`ldd`, `RPATH`).|

**Packaging hook.** This is the daily conda job: build shared libs with correct `RPATH` so they resolve inside the env prefix; decide static vs shared per package; diagnose `ImportError: libX.so: cannot open shared object file` (a missing `run` dep or wrong `RPATH`) with `ldd`. `dlopen`-based plugins need the plugin `.so` shipped and findable too.

**Hook.** _"Static copies in; shared is found at load; dlopen is loaded on demand — three different moments."_

---

## §4 — Symbol tables, name mangling, `extern "C"`, and API vs ABI

**Idea.** A **symbol table** maps names (`main`, `printf`, a global) to addresses. C++ **mangles** names to encode types/namespaces into the symbol; `extern "C"` disables that so C and other languages can link. **API** is the source contract; **ABI** is the binary contract (Tier 2). Candidates who "can't describe a symbol table" or "are unfamiliar with ABI" stall here.

**Mechanism.**

1. **Symbol table.** `.symtab` (full, strippable) and `.dynsym` (dynamic, loaded) — Tier 0.1 Concept 5. `nm` reads them; a "global symbol table" is the runtime union across all loaded objects the dynamic linker resolves against.
2. **Name mangling.** C++ encodes the function signature into the symbol (`add(int,int)` → `_Z3addii`) so overloads/namespaces get distinct symbols. `c++filt`/`nm -C` demangle. `extern "C"` forces C linkage (no mangling) — required for stable, cross-language symbols (e.g. a `pybind11`/C API).
3. **API vs ABI.** API = what you compile against (function names, signatures, headers). ABI = the binary contract at load (mangled symbol names, struct layout, calling convention, symbol versions). You can keep the API and break the ABI (Tier 2 Concept 3).

### Lab 4 — Mangling and `extern "C"`, verified

```cpp
int add(int a, int b) { return a+b; }               // C++: mangled
extern "C" int add_c(int a, int b) { return a+b; }  // C linkage: NOT mangled
namespace ns { int f(double){ return 0; } }
```

```bash
g++ -c m.cpp -o m.o
nm m.o     | grep -E 'add|f'      # raw
nm -C m.o  | grep -E 'add|ns::'   # demangled
```

**Verified output:**

```
raw:         _Z3addii     add_c     _ZN2ns1fEd
demangled:   add(int, int)   add_c   ns::f(double)
```

`add` became `_Z3addii` (encodes name + two `int`s); `ns::f(double)` became `_ZN2ns1fEd`. But `add_c` stayed **`add_c`** — `extern "C"` disabled mangling, so C code, `dlsym`, and other-language bindings can find it by its plain name.

**Verify → demangle a real symbol.** `nm -D /usr/lib/*/libstdc++.so.* | c++filt | head` turns cryptic `_ZSt...` symbols into readable C++ signatures. When a link fails with `undefined reference to _ZN3Foo3barEv`, `c++filt _ZN3Foo3barEv` → `Foo::bar()` tells you _exactly_ which function/signature is missing — a mid/senior debugging move.

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"A symbol table is just debug info."|It's how the linker/loader resolves names to addresses; `.dynsym` is required at runtime (only `.symtab` is strippable).|
|"`extern \"C\"` changes behavior."|It only changes _linkage_ (no mangling) so the symbol has a stable, C-compatible name for cross-language linking.|
|"Same API means it links."|Mangled names _are_ the ABI; a signature change, a different compiler's mangling, or a struct-layout change breaks linking/loading even with the same source API.|

**Packaging hook.** `pybind11`/C-extension boundaries rely on `extern "C"` (the module init symbol must be unmangled). When a C++ package fails to link a dependency, `c++filt` on the undefined symbol names the exact function; a `libstdc++`/`CXXABI` mangling or ABI change is the classic cross-compiler break (Tier 2). "What's the global symbol table?" → the runtime-resolved union of all `.dynsym`s the dynamic linker sees.

**Hook.** _"Mangling encodes the signature into the symbol; `extern \"C\"` strips it so the world can link. API is source; the mangled symbol is ABI."_

---

## §5 — The inspection toolbox (a builder's daily commands)

**Idea.** The single strongest signal separating "senior" from "needs mentoring" in the feedback was _reaching for inspection tools by reflex_. When a build breaks, you don't guess — you interrogate the artifact: `file`, `ldd`, `nm`, `objdump`, `readelf`, `size`, `strings`, `strip`, `c++filt` (and `otool` on macOS). (Deep ELF coverage is in Tier 0.1; this is the builder's quick-reference.)

**Mechanism (what each answers).**

|Command|Question it answers|Verified example|
|---|---|---|
|`file x`|What kind of file/arch?|`ELF 64-bit LSB pie executable, AArch64`|
|`ldd x`|Which shared libs does it need, and do they resolve?|`libsq.so => ./libsq.so` / `=> not found`|
|`nm x` / `nm -D x`|Symbols / dynamic symbols; `U` = undefined|`U helper` → `T helper` after link|
|`nm -C` / `c++filt`|Demangle C++ symbols|`_Z3addii` → `add(int, int)`|
|`objdump -d x`|Disassemble|machine code + asm|
|`readelf -d x`|Dynamic section: `NEEDED`, `RPATH`|shared-lib deps|
|`size x`|text/data/bss sizes|`.bss` big, ~0 file cost|
|`strings -d x`|Printable strings (data)|embedded version strings|
|`strip x`|Remove `.symtab` (shrink)|9088 → 6072 bytes (Tier 0.1)|
|`otool -L x` (macOS)|macOS equivalent of `ldd`|dylib deps|

### Lab 5 — A three-command build diagnosis (verified)

```bash
file app_shared                 # 1. what is it?
ldd  app_shared | grep sq       # 2. what does it need at runtime?
nm -D libsq.so | grep square    # 3. does the lib export the symbol?
```

**Verified output:**

```
ELF 64-bit LSB pie executable, ARM aarch64          # file
libsq.so => ./libsq.so (0x...)                       # ldd: dependency resolves
0000000000000... T square                            # nm -D: symbol exported
```

Three commands answer "will this run, and if not, why?": wrong arch (`file`), missing/unresolved `.so` (`ldd`), or a symbol the lib doesn't actually export (`nm -D`). This reflex _is_ the senior signal.

**Verify → practice the reflex.** Break each layer: rename `libsq.so` → `ldd` shows `not found`; strip the export → `nm -D` no longer lists it. Being able to localize a failure to file/dependency/symbol in three commands is exactly what "reaches for inspection tools" meant in the strong reviews.

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"I'll read the error and guess."|Interrogate the artifact: `file`/`ldd`/`nm` give ground truth in seconds.|
|"`ldd` and `nm` are advanced/rare."|They're the _daily_ builder tools; fluency here is the clearest senior signal in the feedback.|
|"macOS has no equivalents."|`otool -L` (deps), `nm`, `install_name_tool` (RPATH) are the macOS counterparts.|

**Packaging hook.** Every "works on the build box, breaks for users" ticket is solved with these: `ldd` the built `.so` inside the work dir to find the missing `run` dep; `nm -D`/`c++filt` to find the unresolved symbol; `readelf -d` to check `RPATH`. This toolbox is your `conda-helpers/verify/elf_report.py` (Tier 0.1) done by hand.

**Hook.** _"Don't guess — interrogate. `file`, `ldd`, `nm` answer 'will it run, and why not?' in three commands."_

---

## §6 — Bash for builders

**Idea.** `build.sh` scripts and recipe patches live in bash. The recurring gaps — "can't explain `sed`", "never used arrays", "doesn't know `<` vs `<<`", "can't explain `set -e`" — are exactly the bash a builder uses daily: text-editing files (`sed`/`grep`), iterating platforms (arrays/loops), redirection, and safe headers.

**Mechanism.**

1. **`sed`/`grep`/`cat`.** `sed 's/old/new/'` stream-edits (patch a version pin, a path). `grep -rn pattern dir` recursively finds a symbol/string. `cat` concatenates/streams.
2. **Arrays + loops.** `arr=(a b c); for x in "${arr[@]}"; do …; done` — iterate platforms/targets. **Always quote `"${arr[@]}"`** (Tier 0 word-splitting).
3. **Redirection.** `>` overwrite, `>>` append; `<` read a file as stdin, `<<` heredoc (inline multi-line input). `|` pipe stdout→stdin.
4. **Safe header.** `set -euo pipefail` + quoting (Tier 2 §6): fail fast, unset = error, pipe errors propagate.

### Lab 6 — The bash a builder actually writes (verified)

```bash
# sed: patch a dependency pin in place
echo 'requires numpy==1.24.0' | sed 's/numpy==1\.24\.0/numpy==1.26.0/'
# arrays + loop over build platforms
plats=(linux-64 osx-arm64 win-64); for p in "${plats[@]}"; do echo "build $p"; done
# > vs >> ; < reads a file
echo one > r.txt; echo two >> r.txt; echo "lines: $(wc -l < r.txt)"
# grep -r finds a symbol across a source tree
grep -rn target_fn src
```

**Verified output:**

```
requires numpy==1.26.0            # sed patched the pin
build linux-64 / build osx-arm64 / build win-64   # array loop
lines: 2                          # > then >> then < redirection
src/a.c:1:void target_fn(){}      # grep -r located it
```

Every one of these is a task the interviews flagged as a gap — and each is a two-second builder idiom.

**Verify → the `<` vs `<<` distinction candidates miss.** `cmd < file` feeds a _file_ as stdin; `cmd << EOF … EOF` feeds an _inline heredoc_. And `set -euo pipefail` at the top of `build.sh` turns a silent broken pipeline into a loud failure (Tier 2 §6, verified: exit 0 vs 1). If you can `sed`-patch a file, loop over an array, and explain the four redirections, you've cleared the #2 interview gap.

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"`sed` is arcane."|`sed 's/a/b/'` is the everyday tool for patching pins, paths, and versions in recipes.|
|"`>` and `>>` are interchangeable."|`>` truncates, `>>` appends; using `>` in a loop silently discards all but the last write.|
|"Bash needs no error handling."|Without `set -euo pipefail`, a failed step is ignored and a broken artifact ships.|

**Packaging hook.** conda `build.sh` and recipe fixups are bash: `sed`-patch a hardcoded path to `$PREFIX`, loop over targets, `grep -r` for a symbol to decide a dependency range. A safe header (`set -euo pipefail` + quoting) is the single highest-leverage line in any recipe.

**Hook.** _"`sed` patches, arrays iterate, `set -euo pipefail` guards — that's 90% of recipe bash."_

---

## §7 — Git for builders (`format-patch`, `apply`, `am`)

**Idea.** Package builders _carry patches_ against upstream source across version bumps. The recurring gap — "unfamiliar with `git format-patch`/`git apply`" — is exactly the workflow: capture a change as a patch file, reapply it after an upstream update. Plus submodules and interactive rebase.

**Mechanism.**

1. **`git format-patch`.** Turns commits into `.patch` files (with commit message + diff). `git format-patch -1` = the last commit as a patch — the format conda recipes store under `recipe/patches/`.
2. **`git apply` vs `git am`.** `git apply patch` applies the diff to the working tree (no commit). `git am patch` applies it _and_ recreates the commit (message + author) — how you replay a patch series onto new upstream.
3. **`--stat` / `-p1`.** `git apply --stat patch` previews what it touches; `-pN` strips N leading path components (recipes often need `-p1`).

### Lab 7 — Capture a patch, revert, reapply (verified)

```bash
git format-patch -1 -o patches       # last commit -> patches/0001-*.patch
git reset --hard HEAD~1              # simulate: upstream WITHOUT our change
git apply --stat patches/*.patch    # preview what it changes
git am patches/*.patch              # reapply (recreates the commit)
```

**Verified output:**

```
created: 0001-feature-edit-add-line.patch
-- file reverted to base --          # after reset: line2, no edit
 f.txt | 3 ++-  1 file changed, 2 insertions(+), 1 deletion(-)   # apply --stat preview
-- after git am, feature reapplied --  # line2 EDITED + line3 restored
```

The patch survived a full revert and reapplied cleanly — exactly the "carry a fix across an upstream bump" workflow. This is the git skill the interviews name explicitly.

**Verify → the builder loop.** After an upstream version bump, `git am recipe/patches/*.patch`; if it fails, `git apply --reject` leaves `.rej` files showing the conflicting hunks to fix by hand, then `git format-patch` the corrected result to _refresh_ the patch. That "refresh the patch against new upstream" cycle is core package maintenance (your preference hierarchy: update deps → fix build.sh → refresh patches).

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"Patches are just diffs."|`format-patch`/`am` preserve commit message + author and replay as commits — not a bare `diff`.|
|"`git apply` and `git am` are the same."|`apply` changes the working tree only; `am` also creates the commit.|
|"Patches always apply cleanly."|After upstream changes they may `.rej`; you fix the hunks and _refresh_ the patch.|

**Packaging hook.** This _is_ the "add or refresh patches" step in your own workflow. conda-build applies `recipe/patches/*.patch` during the source stage; when a bump breaks them, you `git apply --reject`, fix, and re-`format-patch`. Fluency here is the difference between a 5-minute bump and an afternoon.

**Hook.** _"`format-patch` captures it, `am` replays it — that's how a fix rides across upstream bumps."_

---

## §8 — Versioning: SemVer, CalVer, and dependency ranges

**Idea.** "Doesn't know when to bump major/minor" was a named gap. **SemVer** (`MAJOR.MINOR.PATCH`) encodes _compatibility_: MAJOR = breaking, MINOR = compatible feature, PATCH = fix. **CalVer** (`YYYY.MM`) encodes _time_. Choosing dependency **ranges/pins** from these is core to reproducible builds.

**Mechanism.**

1. **SemVer bump rule.** Break the API/ABI → **MAJOR**. Add backward-compatible functionality → **MINOR**. Backward-compatible bug fix → **PATCH**. This is exactly the ABI-compatibility judgment from Tier 2 Concept 3, expressed as a version.
2. **CalVer.** `2026.09` (year.month) — used where release _date_ matters more than compatibility (e.g. Ubuntu, some data packages).
3. **Ranges & pins.** A dependency range `>=1.4,<2.0` says "any compatible 1.x" (trusting SemVer's MAJOR rule); an exact pin `==1.4.2` maximizes reproducibility. Builders choose ranges that are wide enough to co-solve but narrow enough to stay ABI-safe.

### Lab 8 — SemVer range satisfaction (verified)

```python
def parse(v): return tuple(int(x) for x in v.split("."))
def satisfies(ver, lo, hi): return parse(lo) <= parse(ver) < parse(hi)  # [lo, hi)
for ver, lo, hi in [("1.4.2","1.4.0","2.0.0"), ("2.0.0","1.4.0","2.0.0"), ("1.3.9","1.4.0","2.0.0")]:
    print(f"{ver} in [{lo},{hi})? {satisfies(ver,lo,hi)}")
```

**Verified output:**

```
1.4.2 in [1.4.0,2.0.0)? True     # compatible 1.x -> allowed
2.0.0 in [1.4.0,2.0.0)? False    # MAJOR bump -> excluded (potential ABI break)
1.3.9 in [1.4.0,2.0.0)? False    # below the feature floor we need
```

The range `[1.4.0, 2.0.0)` accepts compatible 1.x releases and _excludes_ `2.0.0` — encoding "trust MINOR/PATCH, distrust MAJOR." That's the SemVer judgment interviewers probe with "when do you bump major?"

**Verify → state the rule cold.** "Breaking → MAJOR, feature → MINOR, fix → PATCH; a `>=1.4,<2.0` range trusts SemVer to keep 1.x ABI-compatible." If you can also say when you'd _tighten_ to an exact pin (reproducibility, a known-bad minor) you've cleared the versioning gap.

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"Version numbers are arbitrary labels."|SemVer encodes _compatibility_; the MAJOR digit is an ABI/API-break promise (Tier 2).|
|"Always pin exactly."|Exact pins maximize reproducibility but block co-solving; ranges trust SemVer — choose per risk.|
|"Any version bump is safe to accept."|A MAJOR bump may break the ABI; that's why ranges cap below the next MAJOR.|

**Packaging hook.** Choosing a conda dependency's `run` constraint (`numpy >=1.24,<2.0`) _is_ this decision — wide enough to co-install, capped below the next ABI break. When upstream bumps MAJOR, you expect breakage and test the ABI (`nm -D`, `auditwheel`, Tier 2). SemVer is the version-space shadow of ABI compatibility.

**Hook.** _"MAJOR breaks, MINOR adds, PATCH fixes — the version number is an ABI promise."_

---

## §9 — Package building & why managers exist (recipes, isolation, bindings)

**Idea.** "Never updated a recipe" / "only `pip install`" was a top blocker. A package manager exists to solve **isolation** (don't pollute the system), **reproducibility** (pin exact versions), and **dependency resolution** (co-install compatible versions). A _recipe_ (conda `meta.yaml`, Conan `conanfile`) declares how to build + what's needed; **bindings** (pybind11) expose C++ to Python.

**Mechanism.**

1. **Why managers.** Without one you get "works on my machine": conflicting global versions, no reproducibility, manual dependency hunting. Managers give **environments** (isolation via `venv`/conda envs), **version pinning** (lockfiles), and a **solver** (find a mutually-compatible set).
2. **Recipes.** Declarative build + metadata: source, build script, and the build/host/run dependency split (Tier 2 Concept 1). Updating a recipe = bump version + hash, fix `build.sh`/CMake args, refresh patches (§7).
3. **Bindings.** `pybind11` wraps C++ as a Python module (the module-init symbol is `extern "C"`, §4). Packaging one needs the C++ compiler (`build`), Python + pybind11 (`host`), and the runtime libs (`run`).

### Lab 9 — Why a manager: isolation + pinning made concrete

```python
# conda-helpers/labs/tier0_2/why_managers.py  — the three problems a manager solves
problems = {
    "isolation":       "project A needs libX 1.x, project B needs 2.x -> separate envs, no conflict",
    "reproducibility": "a lockfile pins exact versions -> same build next year / on CI",
    "resolution":      "solver finds a set where every constraint is satisfiable at once",
}
for k, v in problems.items(): print(f"{k:15} -> {v}")
```

**Expected output:** the three reasons stated plainly. The interview answer to "why do we need package managers?" is exactly these three words: **isolation, reproducibility, resolution** (plus a solver to enforce them).

**Verify → read one real recipe.** Open any conda-forge `recipe/meta.yaml`: identify the `{% set version %}`, the `source` + `sha256`, the `build/host/run` split, and `recipe/patches/`. Being able to point at "this is where I'd bump the version, this is where the ABI-safe range lives, this is the patch I'd refresh" is what "can update a recipe" means — and it directly uses §1 (CMake args), §7 (patches), and §8 (ranges).

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"`pip install` is package building."|That's _consuming_; building means authoring the recipe — source, build, deps, patches — that produces the package.|
|"Managers just download files."|They isolate (envs), pin (lockfiles), and _solve_ for a compatible set — the hard part is resolution (Tier 5 membership/constraints).|
|"Bindings are automatic."|`pybind11` needs the compiler + Python headers at build and correct `extern \"C\"` init; packaging it uses the full build/host/run split.|

**Packaging hook.** This is the job. Your stated workflow — update/add deps → fix `build.sh` → refresh patches — is the recipe-update loop. Isolation/reproducibility/resolution are _why_ conda exists; the build/host/run split (Tier 2) is _how_ a recipe encodes it; SemVer ranges (§8) are _what_ keeps it solvable and ABI-safe.

**Hook.** _"A package manager buys isolation, reproducibility, and resolution — a recipe is how you earn them."_

---

## §10 — Cross-platform build environments (offline/reference concept)

> **Toolchain note.** Windows (MSYS2/Cygwin/MinGW) and macOS (SDK/`otool`) toolchains can't run on this Linux box; this concept is a reference/comparison. One interviewer's honest note: **Cygwin/MSYS2 is "nice-to-have," rarely in real recipes** — know what they _are_, don't over-invest.

**Idea.** "Cross-platform support" means building the _same_ source on Linux, Windows, and macOS, each with its own compiler, system API, and quirks. The recurring gaps — MSYS2/Cygwin unfamiliar, no macOS — are about knowing the _environments_, not memorizing every command.

**Mechanism (what each is).**

|Environment|What it is|When it matters|
|---|---|---|
|**MinGW**|GCC toolchain producing _native_ Windows binaries (no POSIX layer)|Build Windows binaries with a GCC-style flow|
|**MSYS2**|Unix-like shell + package manager (`pacman`) + MinGW toolchains on Windows|A bash/make environment on Windows to build ported software|
|**Cygwin**|POSIX _compatibility layer_ (`cygwin1.dll`) so POSIX code runs on Windows|Run Linux-ish apps on Windows via the POSIX shim|
|**Wine**|Runs _Windows_ binaries on Linux|Test/build Windows targets from Linux|
|**POSIX**|The Unix system API (`fork`/`exec`, `pthread`, sockets, signals)|Linux/macOS system programming|
|**WinAPI**|Windows' native API|Windows system programming|
|**macOS SDK + `otool`**|Apple's headers/libs; `otool -L` = macOS `ldd`; `install_name_tool` = RPATH editing|macOS builds, dylib deps, min-version pinning|

**Verify → place each on the map.** MinGW = _native_ Windows GCC (no shim); Cygwin = POSIX _shim_ (`cygwin1.dll`); MSYS2 = Unix _shell+tools_ to drive MinGW; Wine = Windows binaries _on Linux_. On macOS, `otool -L` replaces `ldd` and `install_name_tool` replaces `RPATH` editing. Being able to _distinguish MinGW vs Cygwin vs MSYS2_ is the interview signal — you don't need daily fluency.

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"MSYS2, Cygwin, MinGW are the same."|MinGW = native Windows binaries; Cygwin = POSIX shim; MSYS2 = Unix shell + tools driving MinGW.|
|"macOS is just Linux with a different name."|Mach-O not ELF, `otool`/`install_name_tool` not `ldd`/`patchelf`, min-version (`MACOSX_DEPLOYMENT_TARGET`) pinning, code signing.|
|"Cross-platform = recompile."|Different compilers, system APIs (POSIX vs WinAPI), path/line-ending/ABI differences — the recipe must account for each.|

**Packaging hook.** conda targets `linux-64`, `osx-64/arm64`, `win-64` from one recipe using **selectors** (Tier 2 Concept 1) — `# [win]`, `# [osx]` — to branch per platform. macOS needs `otool -L`/`install_name_tool` where Linux uses `ldd`/`patchelf`. Knowing the environments tells you _why_ a selector branch exists. Per the feedback, macOS/MSYS2 gaps are _risks_, not disqualifiers — prioritize the ELF/Linux core first.

**Hook.** _"MinGW builds native, Cygwin shims POSIX, MSYS2 drives the shell, Wine runs Windows on Linux — know the map, not every road."_

---

## §11 — Modern C++ for builders (the language items interviews probe)

**Idea.** A package builder _patches_ C++, so the recurring language questions — `std::move` vs `std::forward`, `shared_ptr` vs `make_shared`, `string_view`, `placement new`, `pragma pack`, allocators, atomics — are competency signals, not trivia. You don't need library-author depth; you need to read and safely edit these when a build or binding breaks.

**Mechanism.**

1. **`std::move` vs `std::forward`.** `std::move(x)` _unconditionally_ casts to an rvalue (say "you may steal from x"). `std::forward<T>(x)` is _conditional_ — in a template `T&&` (forwarding reference) it preserves the caller's value category, so an rvalue stays movable and an lvalue stays a copy. That "perfect forwarding" is exactly the `std::forward` question candidates missed.
2. **`shared_ptr` vs `make_shared`.** `shared_ptr<T>(new T)` does **two** allocations (the object, then a separate control block). `make_shared<T>()` fuses them into **one** allocation — faster, one cache line, exception-safe. The trade-off: `make_shared` keeps the object's memory alive as long as any `weak_ptr` exists (control block + object are one block).
3. **`string_view`.** A non-owning `{pointer, length}` over existing characters — pass substrings with **no copy/allocation**. Great for parsing; dangerous if it outlives the buffer it views.
4. **Also probed:** `placement new` (construct an object in pre-allocated storage — `new (buf) T{}`), `pragma pack` (control struct padding/alignment — an ABI concern, Tier 2), custom **allocators** (policy for where/how containers get memory), and **atomics** (lock-free operations with a memory-ordering contract).

### Lab 11 — move/forward, shared_ptr/make_shared, string_view (verified, C++17)

```cpp
// conda-helpers/labs/tier0_2/cpp_for_builders.cpp  — build: g++ -std=c++17 -O0 ...
struct Tracer { Tracer(){} Tracer(const Tracer&){ std::puts("  COPY"); }
                Tracer(Tracer&&) noexcept { std::puts("  MOVE"); } };
void sink(Tracer){}
template<class T> void relay(T&& t){ sink(std::forward<T>(t)); }   // preserves category
// (operator new counter elided; make_shared fuses object + control block)
int main(){
    { Tracer a; sink(std::move(a)); }        // std::move -> MOVE
    { relay(Tracer{}); }                     // forward(rvalue) -> MOVE
    { Tracer b; relay(b); }                  // forward(lvalue) -> COPY
    // shared_ptr<int>(new int) : 2 allocs   |   make_shared<int>() : 1 alloc
    std::string owner = "conda-forge-package";
    std::string_view sv(owner.c_str()+6, 5); // 'forge' — no copy
}
```

**Verified output:**

```
std::move (forces MOVE ctor):            MOVE
std::forward on rvalue (preserves MOVE): MOVE
std::forward on lvalue (preserves COPY): COPY
shared_ptr(new): 2 allocs | make_shared: 1 alloc
string_view (no copy): 'forge'
```

`std::move` always moves; `std::forward` moved the rvalue but **copied** the lvalue (the whole point — it _forwards_ the caller's category). `make_shared` did **one** allocation where `shared_ptr(new)` did **two**. `string_view` referenced `'forge'` inside the existing string with zero allocation.

### Lab 11b — pybind11 binding (F3; correct-by-construction, needs pybind11 offline)

```cpp
// conda-helpers/labs/tier0_2/bind.cpp   (pip install pybind11)
#include <pybind11/pybind11.h>
int add(int a, int b){ return a + b; }
PYBIND11_MODULE(fastadd, m) {          // expands to an extern "C" PyInit_fastadd (§4!)
    m.def("add", &add, "add two ints");
}
```

```bash
c++ -O2 -shared -std=c++17 -fPIC $(python3 -m pybind11 --includes) \
    bind.cpp -o fastadd$(python3-config --extension-suffix)
python3 -c "import fastadd; print(fastadd.add(2,3))"   # -> 5
```

**Verify → connect it back.** `PYBIND11_MODULE` generates the `extern "C"` `PyInit_` symbol (§4 — that's _why_ bindings need C linkage); the build needs `-fPIC -shared` (§2) and the Python headers via `-I` (§2). `nm -D fastadd*.so | grep PyInit` shows the unmangled init symbol Python's loader looks for. Packaging this needs the compiler in `build`, pybind11 + Python in `host` (§9). Every prior section shows up in one binding.

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"`std::move` moves the object."|It only _casts_ to rvalue; a move happens iff a move ctor/assignment runs. `std::forward` casts _conditionally_, preserving the caller's category.|
|"`shared_ptr(new T)` and `make_shared<T>()` are equivalent."|`make_shared` does one fused allocation (faster, exception-safe); `shared_ptr(new)` does two and can leak on a throw mid-expression.|
|"`string_view` is a lightweight string."|It _owns nothing_ — dangles if the underlying buffer is freed/reallocated.|

**Packaging hook.** You'll patch these when fixing a C++ package or its bindings: a version bump that changed a signature (perfect-forwarding wrappers), a `string_view` dangling after an upstream refactor, or a `pragma pack` mismatch that's really an ABI break (Tier 2). Being able to _read_ the code well enough to find the right dependency version range is the "average experience calling C++ from Python" the feedback wanted.

**Hook.** _"`move` casts unconditionally, `forward` casts conditionally; `make_shared` fuses the allocation; `string_view` owns nothing."_

---

## §12 — Debugging the build artifact (GDB, debug symbols, stripping)

**Idea.** Package debugging is often _not_ about your logic — it's "why does this prebuilt binary crash/mislink?" That means GDB on a binary, understanding **debug symbols** (DWARF `.debug_*` / `.pdb`), and the **stripping** trade-off. (Tier 3 covers debugging _methodology_ — bisect, property tests; this is the artifact-level toolkit the interviews probe under "GDB / debug symbols / stripping.")

**Mechanism.**

1. **Debug symbols.** `-g` embeds DWARF `.debug_*` sections (Tier 0.1) mapping addresses ↔ source lines/variables. On Windows the equivalent is a separate `.pdb` file. Without them, a backtrace is bare addresses; with them, it's named frames + line numbers.
2. **GDB essentials.** `gdb ./prog` → `break main` / `run` / `bt` (backtrace) / `print var` / `info registers` / `starti` (stop at the very first instruction, i.e. `_start`, Tier 0.1). `gdbserver` for remote/embedded targets. `addr2line -e prog <addr>` maps a crash address to a source line without a live session.
3. **Stripping trade-off.** `strip` removes `.symtab`/`.debug_*` → smaller binary, but no symbolized traces. The professional pattern: build with `-g`, split debug info into a separate `.debug` file (`objcopy --only-keep-debug` + `--add-gnu-debuglink`), ship the stripped binary + a `-dbg` package. The **build-id** (Tier 0.1) links the two.

### Lab 12 — Debug symbols appear and strip removes them (verified)

```bash
# conda-helpers/labs/tier0_2/debug_symbols.sh
g++ -g -O0 cpp.cpp -o cpp_g
readelf -SW cpp_g | grep -c '\.debug'      # DWARF debug sections present
size cpp_g
strip cpp_g
readelf -SW cpp_g | grep -c '\.debug'      # gone after strip
```

**Verified output:**

```
.debug_* sections with -g:  7        # DWARF debug info embedded
with -g size:               18178
after strip .debug count:   0        # stripped: smaller, but unsymbolized
```

`-g` added **7** `.debug_*` sections; `strip` removed all of them (and `.symtab`, §5/Tier 0.1) — smaller artifact, but now a crash gives bare addresses. That's the trade you manage with split debug files.

**GDB session (commands to run where gdb is installed — offline here):**

```bash
gdb ./cpp_g
(gdb) break main        # or: starti  (stop at _start, the real entry — Tier 0.1)
(gdb) run
(gdb) bt                # backtrace: named frames iff debug symbols present
(gdb) print owner       # inspect a variable
(gdb) info registers    # CPU state
# no live session? map an address to a line:
addr2line -e cpp_g 0x<addr>
```

**Verify → prove the symbol dependency.** Run `bt` on the `-g` build (named frames + line numbers) vs the stripped build (bare `0x...` addresses). That difference _is_ the value of debug symbols — and why conda ships stripped binaries with separate debug packages keyed by build-id. If you can explain "stripping shrinks the binary but you need the split `.debug`/`.pdb` to symbolize a crash," you've cleared the debugging gap.

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"Stripping breaks the program."|It removes debug/link info (never loaded); the program runs identically but crashes are unsymbolized.|
|"Debug symbols live inside every binary."|Only with `-g`; on Windows they're a separate `.pdb`. Release builds usually split them out.|
|"GDB needs source to be useful."|Even without source, `bt`/`info registers`/`disassemble` + `addr2line` + the build-id locate the fault.|

**Packaging hook.** conda strips binaries and ships debug info separately; a user's crash trace is symbolized by matching the build-id (Tier 0.1) to the `-dbg` package. When a prebuilt dependency segfaults, `gdb` + `bt` + `addr2line` (or the debug package) localizes it; valgrind catches the memory error behind it. This is the "solving build and runtime issues" the strong candidates demonstrated.

**Hook.** _"`-g` writes the map, `strip` tears it out — keep the split copy or a crash is just addresses."_

---

# Part 3 — Interview-prep self-assessment (run this on yourself)

Score each: **can't explain / can explain / can demonstrate**. Anything below "can demonstrate" is your study list. (Maps to the sections above; these are the actual questions the feedback shows candidates were asked.)

1. **Build systems** — Explain CMake vs Make in one sentence. Explain `target_include_directories(PUBLIC/PRIVATE/INTERFACE)` vs `include_directories()`. What does Ninja replace? (§1)
2. **Compilation** — Name the 4 stages and the artifact each produces. Where does a `GLIBC_ not found` error occur? (§2, Tier 0.1)
3. **Flags** — What does `-fPIC` do and why do `.so`s need it? `-O2` vs `-O3` vs `-Os`? What do `-I`/`-L`/`-l` do? (§2)
4. **Libraries** — Static vs shared: size, runtime dependency, patching. Dynamic linking vs dynamic loading (`dlopen`)? (§3)
5. **Symbols** — What is a symbol table? What is name mangling and why? What does `extern "C"` do? API vs ABI? What's the "global symbol table"? (§4)
6. **Inspection** — Diagnose "won't run" with `file`/`ldd`/`nm` in three commands. Demangle a symbol with `c++filt`. (§5, Tier 0.1)
7. **Bash** — `sed`-patch a version pin. Loop over an array of platforms. `>` vs `>>`, `<` vs `<<`. What does `set -euo pipefail` do? (§6)
8. **Git** — `format-patch` a commit, revert, `git am` it back. What's the difference between `apply` and `am`? How do you _refresh_ a broken patch? (§7)
9. **Versioning** — When do you bump MAJOR/MINOR/PATCH? Pick a dependency range and justify the upper cap. (§8)
10. **Packaging** — Why do package managers exist (three reasons)? Walk through updating a recipe. How does a pybind11 module get packaged? (§9)
11. **Cross-platform** — Distinguish MinGW / Cygwin / MSYS2 / Wine. What replaces `ldd`/`RPATH` on macOS? (§10)
12. **Debugging** — Set a breakpoint and inspect state in GDB; what are debug symbols and what does stripping cost? (§12)
13. **Modern C++** — `std::move` vs `std::forward`? `shared_ptr` vs `make_shared` (how many allocations)? What is `string_view` for and when does it dangle? (§11)
14. **Bindings** — How does a `pybind11` module expose C++ to Python, and why is the init symbol `extern "C"`? (§11)

**Scoring guide (from the feedback's own verdicts):** demonstrate 1–6 + 8–9 → clears the core "package builder" bar. Add 7, 10, 12–13 → "no risks, senior." Gaps only in 11 (macOS/MSYS2) → a _risk_, not a blocker. Weak on 1, 4, 5, 9, 10 together → "can't pass the client interview." For L0–L4 scoring per competency, use the scorecard in `package-builder-competencies.md`.

---

## Flashcard deck (import as `Q; A`, spaced repetition)

```
CMake vs Make in one sentence?; Make RUNS a build; CMake GENERATES the build (Makefile/Ninja) for your platform, then runs it.
include_directories vs target_include_directories?; Global/leaky vs per-target with PUBLIC/PRIVATE/INTERFACE usage requirements (modern).
What does Ninja replace?; The executor (Make); CMake can generate build.ninja.
The 4 compilation stages?; Preprocess -> compile(asm) -> assemble(.o) -> link(exe).
What does -fPIC do / who needs it?; Position-independent code; shared libraries (.so) require it.
-O2 vs -O3?; -O2 balanced release default; -O3 aggressive, may BLOAT code -> measure (verified: -O3 was largest).
-I vs -L vs -l?; -I header search dir; -L library search dir; -l library name to link.
Static vs shared library?; .a copied in at link (big, no runtime dep) vs .so found at load (small, needs the .so).
Dynamic linking vs dynamic loading?; ld.so resolves .so at startup (NEEDED) vs app calls dlopen at runtime.
What is name mangling?; C++ encodes signature/namespace into the symbol (_Z3addii = add(int,int)); c++filt demangles.
What does extern "C" do?; Disables mangling so the symbol keeps a plain C-compatible name for cross-language linking.
API vs ABI?; Source contract (signatures) vs binary contract (mangled symbols, layout, calling convention, versions).
Three commands to diagnose "won't run"?; file (arch), ldd (deps resolve?), nm -D (symbol exported?).
sed one-liner use?; Stream-edit a file/pin: sed 's/old/new/'.
> vs >> vs < vs <<?; overwrite / append / file-as-stdin / heredoc.
git format-patch vs apply vs am?; make .patch files / apply diff to worktree / apply AND recreate the commit.
How to refresh a broken patch?; git apply --reject, fix .rej hunks, git format-patch the corrected commit.
SemVer bump rule?; Breaking->MAJOR, feature->MINOR, fix->PATCH; a >=1.4,<2.0 range trusts 1.x compatibility.
Why do package managers exist?; Isolation (envs), reproducibility (pins/lockfiles), resolution (a compatible set).
MinGW vs Cygwin vs MSYS2?; Native Windows GCC vs POSIX shim (cygwin1.dll) vs Unix shell+tools driving MinGW.
macOS equivalents of ldd/RPATH?; otool -L / install_name_tool.
std::move vs std::forward?; move casts to rvalue UNCONDITIONALLY; forward casts CONDITIONALLY, preserving the caller's value category.
shared_ptr(new) vs make_shared allocations?; Two (object + control block) vs one fused allocation (verified: 2 vs 1).
What is string_view?; A non-owning {ptr,len} over existing chars -- no copy; dangles if the buffer is freed.
Why does a pybind11 module need extern "C"?; The PyInit_ symbol must be unmangled so Python's loader can find it.
What does -g add / strip remove?; DWARF .debug_* sections (verified: 7 with -g, 0 after strip); strip loses symbolized backtraces.
Symbolize a crash without a live gdb?; addr2line -e prog <addr>, matched to the -dbg package via build-id.
```

---

## Self-check questions

1. A candidate says "CMake is a build system like Make." What's the precise correction?
2. Why must a shared library be compiled with `-fPIC`, and why might `-O3` be the _wrong_ default?
3. Give the three-command reflex to diagnose a binary that won't run, and what each rules in/out.
4. What does `extern "C"` change, and why does a `pybind11` module need it?
5. A version bump goes `1.4.2 → 2.0.0`. What does that promise, and how should your dependency range react?
6. Upstream released a new version and your recipe's patch no longer applies. Walk the fix.

**Answers.**

1. Make is an _executor_ (runs rules you write); CMake is a _generator_ that produces the Makefile/Ninja build for your platform (`find_package`, toolchains) and then runs it — it's a layer above Make.
2. `.so`s load at arbitrary addresses, so their code must be position-independent (`-fPIC`); `-O3` can _bloat_ code via aggressive inlining/unrolling (verified: it produced the largest object here) — `-O2` is the measured-safe default.
3. `file` (right architecture/type?), `ldd` (do all needed `.so`s resolve?), `nm -D` (does the lib actually export the symbol?) — arch vs missing-dependency vs missing-symbol.
4. It disables C++ name mangling so the symbol keeps a plain, stable name; a `pybind11` module's init symbol must be unmangled (`extern "C"`) for Python's loader to find it.
5. A MAJOR bump promises a _breaking_ (API/ABI) change; your range should cap below it (`>=1.4,<2.0`) and you should test the ABI before adopting `2.x` (Tier 2).
6. `git am` fails → `git apply --reject` to get `.rej` hunks → fix them against the new source → commit → `git format-patch` to refresh the stored patch (your workflow: deps → build.sh → refresh patches).

---

## References

CMake docs (target_* commands, generators) · GNU Make manual · Ninja manual · GCC command-options (`-f`, `-O`, `-I/-L/-l`) docs · binutils (`nm`, `objdump`, `readelf`, `c++filt`) · `man dlopen` · Pro Git — _format-patch_/_am_ · Semantic Versioning (semver.org) · CalVer (calver.org) · conda-build & Conan docs · pybind11 docs · Tier 0.1 (ELF/linking), Tier 2 (ABI/moat), Tier 3 (debugging/GDB) of this curriculum.

## Connections

Applies **Tier 0** (the machine model), **Tier 0.1** (ELF/symbols/linking are the substrate of §3–§5), and feeds **Tier 2** (this is the applied builder toolkit under the ABI/reproducibility moat). Debugging (§5/GDB) → **Tier 3**; CI/CD authoring → **Tier 4**; dependency ranges/resolution → **Tier 5** (constraints) and **Tier 2** (build/host/run).

---

- **Lesson →** The gap between "C++ developer" and "package builder" is a specific, learnable toolkit: build systems, flags, libraries, symbols, inspection tools, bash, patches, versioning, and packaging. The interviews prove it's not about years of experience — a 4-year candidate fluent in these cleared the bar while a 15-year developer who couldn't explain a symbol table did not. **These fundamentals, not seniority, decide the verdict.**
- **For future →** Turn the Part 3 checklist into a personal scorecard; for every "can explain but not demonstrate," build the tiny lab (they're all here) until you can _show_ it. Re-run before any package-builder interview.
- **Automate it →** `conda-helpers/verify/builder_selfcheck.py` — a script that runs the §1–§9 labs (make build, mangling via `nm`/`c++filt`, static-vs-shared sizes, `ldd`/`nm -D` diagnosis, `sed` patch, `git format-patch`/`am` roundtrip, SemVer range check) and prints a pass/fail scorecard — the interview rubric as a runnable self-test.
- **Watch out for →** Answering "CMake vs Make" as "one's newer"; calling `-O3` the best default; confusing static/dynamic _linking_ with dynamic _loading_; using `assert`-style hand-waving instead of _demonstrating_ with `nm`/`ldd`; and over-investing in MSYS2/Cygwin (a nice-to-have, per the feedback) before mastering the ELF/Linux core.
- **Post-mortem →** After any interview or failed build, log which of the 12 competencies was the gap and which lab closes it. Over a few cycles this becomes a personalized study plan — and a mentoring rubric for onboarding others into package building.

**Docs →** Store this as `conda-helpers/docs/learning/python-swe/01-2-tier0-2-fundamentals.md` (the applied-builder companion after `01-1-tier0-1-fundamentals.md`). Runnable labs in `conda-helpers/labs/tier0_2/` (`Makefile`, `flags.sh`, `libs.sh`+`dlopen.c`, `mangling.cpp`, `inspect.sh`, `bash_idioms.sh`, `git_patch.sh`, `semver.py`, `why_managers.py`, `cpp_for_builders.cpp`, `debug_symbols.sh`); CMake/Ninja, `pybind11` (`bind.cpp`), GDB, and Windows/macOS labs are gated behind those toolchains.

**Utility improvement →** Build `conda-helpers/verify/builder_selfcheck.py` (whole-tier, highest leverage): it executes each §-lab and emits a scorecard mapping to the Part 3 competencies (`build-systems: PASS`, `mangling: PASS`, `patch-roundtrip: PASS`, …), with a `--interview` mode that prints the question + the expected demonstrable answer for each. It turns this tier into a repeatable readiness gate — for yourself and for anyone you onboard into the package-builder role.

Return to `00-master-index.md`, or continue to `02-tier1-deep-python.md`.
