---
type: Reference
title: Package Builder — Competency Framework
description: A consistent, level-based competency set derived from ~30 package-builder interview write-ups. Use it to assess candidates, level current builders, plan onboarding, and self-study.
tags:
- tqr
- coding
- python
- packaging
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

# Package Builder — Competency Framework

*A consistent, level-based competency set derived from ~30 package-builder interview write-ups. Use it to assess candidates, level current builders, plan onboarding, and self-study.

---

## How this framework was built

Every competency, level definition, and criticality weight below comes from the *recurring patterns* in the interview feedback — what interviewers consistently praised, flagged as a gap, or called out as a risk. The criticality tiers are anchored to the verdicts:

- **Core (must-have)** — competencies whose absence produced *"can't pass the client interview"* or *"below the client's expectation."*
- **Important (job-shaping)** — competencies flagged as *risks* that require onboarding/mentorship but didn't alone disqualify.
- **Supporting (nice-to-have)** — competencies interviewers explicitly down-weighted (e.g. one wrote *"would not stress Cygwin/MSYS2… rather a nice-to-have"*), or that were treated as non-blocking (macOS, English level as a technical matter).

## The leveling scale (applies to every competency)

| Level | Name | Meaning |
|---|---|---|
| **L0** | None | No exposure; cannot define the concept. |
| **L1** | Aware | Can define it and say when it's used; no hands-on. |
| **L2** | Working | Uses it on guided/routine tasks; some gaps under pressure. |
| **L3** | Proficient | Uses it independently on real package work; explains trade-offs. |
| **L4** | Expert | Patches/designs it; mentors others; handles edge cases across platforms. |

**Hiring bars (from the feedback's own verdicts):**
- **Junior package builder:** Core competencies at **L2**, Important at **L1**.
- **Middle package builder:** Core at **L3**, Important at **L2**, Supporting at **L1**.
- **Senior package builder:** Core at **L4**, Important at **L3**, Supporting at **L2**.
- **"Can't pass the client interview"** = one or more **Core** competencies below **L2**.

---

## Competency domains at a glance

| # | Domain | Competencies | Criticality |
|---|---|---|---|
| A | **Build Systems & Configuration** | Build systems (Make/CMake/Ninja/Autotools); Compiler invocation & flags | Core |
| B | **Compilation & Linking Model** | Compilation stages & artifacts; Static/shared libraries & linking/loading; Symbols, mangling, API/ABI | Core |
| C | **Artifact Inspection & Debugging** | Inspection tools (nm/objdump/ldd/readelf/otool); Debugging (GDB/valgrind/debug symbols) | Core / Important |
| D | **Scripting & Automation** | Bash scripting; CI/CD authoring (GHA/Jenkins/GitLab) | Core / Important |
| E | **Source & Version Management** | Git for builders (patches, rebase, submodules); Versioning (SemVer/CalVer) & dependency ranges | Core |
| F | **Packaging Practice** | Package building & recipes; Package-manager rationale (isolation/pin/resolve); Language bindings (pybind11) | Core |
| G | **Platforms & Environments** | Cross-platform (Linux/Windows/macOS); Windows POSIX layers (MSYS2/Cygwin/MinGW/Wine); POSIX/WinAPI/macOS SDK | Important / Supporting |
| H | **Systems Foundations** | OS/process/virtual memory; Networking basics; Concurrency (threads/atomics) | Important |
| I | **Language & Testing** | Modern C++ (move/forward, smart pointers, etc.); Python & pytest | Important |
| J | **Professional** | Communication & English; Initiative & stakeholder handling; Interest/fit for packaging | Important |

---

# The competencies (definition · levels · how to observe · interview probe)

Each entry: **why it matters**, the **L2 / L3 / L4** bar (the decision boundaries), an **observable indicator**, and the **interview probe** the feedback shows was actually used.

## Domain A — Build Systems & Configuration `[Core]`

### A1. Build systems (Make / CMake / Ninja / Autotools)
*The single most-cited competency; "CMake files are what we patch and play with the most."*
- **L2:** Runs an existing CMake/Make build; knows `find_package`, basic variables/defines.
- **L3:** Explains generator (CMake) vs executor (Make/Ninja); uses `target_*` commands; configures a build.
- **L4:** Patches complex `CMakeLists.txt`, fixes broken `find_package`, explains `target_include_directories` PUBLIC/PRIVATE/INTERFACE vs `include_directories`.
- **Observe:** Can they *modify* a CMake build to point at a prefix-provided lib, not just run it?
- **Probe:** "Difference between CMake and Make? Between `include_directories` and `target_include_directories`?"

### A2. Compiler invocation & flags (`-I -L -l -fPIC -fPIE -O -g`)
*Frequent gap: "can't explain -fPIC/-O", "gcc/msvc only via Visual Studio."*
- **L2:** Calls `gcc`/`clang` directly; uses `-I/-L/-l`, `-O2`, `-g`.
- **L3:** Explains `-fPIC` (and why `.so` needs it), `-O0..-O3/-Os` trade-offs, `-fPIE`.
- **L4:** Sets platform-specific flags; explains why `-O3` isn't always best; reproducibility-safe flags.
- **Observe:** Do they reach for direct compiler calls, or only IDE builds?
- **Probe:** "What does `-fPIC` do? `-O2` vs `-O3`? What are `-L` and `-l`?"

## Domain B — Compilation & Linking Model `[Core]`

### B1. Compilation stages & artifacts
*Very frequent, often "unstructured."*
- **L2:** Names preprocess → compile → assemble → link.
- **L3:** Knows the artifact each stage yields and where a given error originates.
- **L4:** Explains where a `GLIBC_ not found` (runtime) vs `undefined reference` (link) vs missing-header (compile) failure lands and why.
- **Observe:** Can they place an error at the correct stage without running it?
- **Probe:** "Walk the stages. At which stage is the symbol table finalized? Where does each error type occur?"

### B2. Static/shared libraries; dynamic linking vs loading
*Frequent blocker: "can't say how static/dynamic libraries work."*
- **L2:** Knows `.a` vs `.so`; that shared libs load at runtime.
- **L3:** Builds both; explains `ldd`, RPATH, size/patching trade-offs.
- **L4:** Distinguishes dynamic *linking* (`NEEDED`) from dynamic *loading* (`dlopen`); resolves symbol-resolution issues.
- **Observe:** Given a `cannot open shared object file`, do they know it's a `run`-dep/RPATH issue?
- **Probe:** "Static vs shared library? How are symbols resolved? What's `dlopen`?"

### B3. Symbols, name mangling, `extern "C"`, API vs ABI
*Frequent gap: "can't describe a symbol table"; "unfamiliar with ABI."*
- **L2:** Knows symbols name code/data; heard of mangling.
- **L3:** Reads `nm`/`c++filt`; explains mangling, `extern "C"`, and API≠ABI.
- **L4:** Explains the global symbol table, symbol versioning, and ABI-break causes (struct layout, `CXXABI`).
- **Observe:** Can they demangle a real `_Z...` symbol and say what an ABI break is?
- **Probe:** "What's a symbol table? What is name mangling? API vs ABI? What's the global symbol table?"

## Domain C — Artifact Inspection & Debugging

### C1. Inspection tools (nm/objdump/ldd/readelf/size/strings/strip/otool) `[Core]`
*The clearest senior signal — top candidates "reach for inspection tools" reflexively.*
- **L2:** Uses `nm`/`ldd` when told to.
- **L3:** Reflexively diagnoses a build artifact with `file`/`ldd`/`nm`/`readelf`.
- **L4:** Combines them to localize any load/link failure; knows macOS `otool -L`/`install_name_tool`.
- **Observe:** Faced with "it won't run," do they *inspect* or *guess*?
- **Probe:** "A binary won't start — what commands do you run, in what order?"

### C2. Debugging (GDB / valgrind / debug symbols / `.pdb` / gdbserver) `[Important]`
*Split: seniors fluent; many need "a practical refresher."*
- **L2:** Basic GDB run/breakpoint; aware of debug symbols.
- **L3:** Inspects state, backtraces; understands stripping trade-offs and `.pdb`.
- **L4:** GDB server/remote, valgrind, correlates stripped builds with separate debug info.
- **Observe:** Can they set a breakpoint and inspect a variable live?
- **Probe:** "Debug a crash with GDB. What are debug symbols and what does stripping cost?"

## Domain D — Scripting & Automation

### D1. Bash scripting `[Core]`
*Frequent gap: "weak bash", "never used arrays", "hasn't heard of `sed`", "can't explain `set -e`."*
- **L2:** One-liners; `grep`, pipes, basic redirection.
- **L3:** `sed`-patches files, uses arrays/loops, knows `> >> < <<`, writes readable scripts.
- **L4:** Robust scripts with `set -euo pipefail` + traps; explains every construct.
- **Observe:** Can they `sed`-patch a version pin and loop over an array of platforms?
- **Probe:** "Explain `sed`, `cat`. Difference between `>` and `>>`, `<` and `<<`? What does `set -e` do? Use an array."

### D2. CI/CD authoring (GitHub Actions / Jenkins / GitLab) `[Important]`
*Frequent gap: "never wrote a YAML recipe", "uses existing pipelines only."*
- **L2:** Runs/uses existing pipelines.
- **L3:** Edits pipelines; understands stages/artifacts/caching.
- **L4:** Authors multi-platform build/test/release pipelines from scratch.
- **Observe:** Have they *written* a pipeline YAML, or only consumed one?
- **Probe:** "Have you created a GitHub Actions / Jenkins pipeline? Walk me through one."

## Domain E — Source & Version Management `[Core]`

### E1. Git for builders (format-patch / apply / am, rebase, submodules)
*Frequent gap: "unfamiliar with `git format-patch`/`git apply`."*
- **L2:** Commit/branch/merge; basic conflict resolution.
- **L3:** `format-patch`/`apply`/`am`, interactive rebase, submodules.
- **L4:** Refreshes broken patches against new upstream (`--reject` → fix → re-`format-patch`); merge strategies.
- **Observe:** Can they capture a commit as a patch and reapply it after a revert?
- **Probe:** "How do you carry a fix across an upstream bump? `git apply` vs `git am`?"

### E2. Versioning (SemVer / CalVer) & dependency ranges
*Named gap: "doesn't know when to bump major/minor."*
- **L2:** Knows SemVer digits exist.
- **L3:** States the bump rule (breaking/feature/fix) and CalVer; reads ranges.
- **L4:** Chooses ABI-safe dependency ranges/pins and justifies the upper cap.
- **Observe:** Can they pick `>=1.4,<2.0` and explain *why* the cap is there?
- **Probe:** "When do you bump MAJOR vs MINOR? How do you choose a dependency's version range?"

## Domain F — Packaging Practice `[Core]`

### F1. Package building & recipes
*Top blocker: "never updated a recipe", "only `pip install`."*
- **L2:** Understands a recipe declares build + deps.
- **L3:** Updates a recipe (version+hash, build args, deps); refreshes patches.
- **L4:** Authors recipes for complex/native packages; handles build/host/run split and selectors.
- **Observe:** Can they point at *where* in a recipe they'd bump, set a range, and refresh a patch?
- **Probe:** "Walk through updating a package recipe. What's the build/host/run split for?"

### F2. Package-manager rationale (isolation / pinning / resolution)
- **L2:** Knows envs isolate; pins exist.
- **L3:** Explains isolation, reproducibility, and dependency resolution as the three reasons.
- **L4:** Reasons about solver behavior and constraint conflicts.
- **Probe:** "Why do package managers exist? Why not just `pip install` globally?"

### F3. Language bindings (pybind11 / C↔Python interop) `[Important]`
*Split; "we build a lot of such packages… need to patch these."*
- **L2:** Knows bindings expose C++ to Python.
- **L3:** Uses/reads pybind11; understands the `extern "C"` init symbol.
- **L4:** Patches bindings; finds correct dependency version ranges from binding constraints.
- **Probe:** "How does a pybind11 module expose C++ to Python? Why `extern \"C\"`?"

## Domain G — Platforms & Environments

### G1. Cross-platform building (Linux / Windows / macOS) `[Important]`
- **L2:** One primary OS; aware others differ.
- **L3:** Builds on ≥2 platforms; knows path/ABI/line-ending differences.
- **L4:** Fluent across all three incl. macOS (`otool`/`install_name_tool`, min-version pinning).
- **Probe:** "How does a build differ on Windows/macOS vs Linux?"

### G2. Windows POSIX layers (MSYS2 / Cygwin / MinGW / Wine) `[Supporting]`
*Explicitly down-weighted: "would not stress Cygwin/MSYS2… nice-to-have."*
- **L1:** Can distinguish MinGW (native) vs Cygwin (POSIX shim) vs MSYS2 (shell+tools) vs Wine.
- **L3:** Builds ported software through them.
- **Probe:** "What's the difference between MinGW, Cygwin, and MSYS2?"

### G3. System APIs (POSIX / WinAPI / macOS SDK) `[Important]`
- **L2:** Uses one API set (POSIX or WinAPI).
- **L3:** Explains `fork`/`exec`, `pthread` vs `std::thread`, sockets, signals; native API on ≥2 platforms.
- **L4:** Copy-on-write, signal semantics, cross-API portability.
- **Probe:** "Difference between `fork` and `exec`? `pthread_create` vs `std::thread`?"

## Domain H — Systems Foundations `[Important]`

### H1. OS / process / virtual memory
*Feedback flagged "junior level in OS, Network, VMemory" and "can't discuss static/dynamic libs from a memory-process angle."*
- **L2:** Processes vs threads; heap/stack.
- **L3:** Virtual memory, address spaces, how libraries map into a process.
- **L4:** `/proc`, `lsof`, memory maps, inodes/symlinks, page-level reasoning.
- **Probe:** "How does a shared library end up in a process's memory? What's in `/proc/<pid>/maps`?"

### H2. Networking basics `[Supporting]`
- **L1:** DNS/TCP/TLS/HTTP layering at a high level.
- **L2:** Diagnoses a failed fetch by layer.
- **Probe:** "A download hangs — where could it fail besides the server?"

### H3. Concurrency (threads / atomics) `[Important]`
- **L2:** Threads vs processes; race awareness.
- **L3:** Explains atomics, data races, the GIL for Python bindings.
- **Probe:** "What are atomics? What's a data race?"

## Domain I — Language & Testing `[Important]`

### I1. Modern C++ (move/forward, smart pointers, string_view, etc.)
*Mixed: many explain `std::move` but not `std::forward`; `shared_ptr` vs `make_shared` recurs.*
- **L2:** Move semantics, `unique_ptr`/`shared_ptr`, lambdas.
- **L3:** `std::forward`/perfect forwarding, `shared_ptr` vs `make_shared`, `string_view`.
- **L4:** Allocators, `placement new`, `pragma pack`, standards-version awareness.
- **Probe:** "Explain `std::forward`. `shared_ptr` vs `make_shared`? What's `string_view` for?"

### I2. Python & pytest
*Split: many "never wrote pytests" despite Python use.*
- **L2:** Writes scripts; uses `pip`, understands packages/deps.
- **L3:** Writes `pytest` tests; understands venvs, poetry/pip.
- **Probe:** "Have you written pytest tests? How do you structure a test suite?"

## Domain J — Professional `[Important]`

### J1. Communication & English
*Recurring risk: "A2-B1 English → can't pass the client interview" (technical skill notwithstanding).*
- **Bar:** B2+ for client-facing roles (interviewers treated A2-B1 as a client-interview risk, not a technical failure).
- **Probe:** conducted implicitly throughout the interview.

### J2. Initiative & stakeholder handling
*Praised: "good in dealing with random external requests of different priority"; flagged: "careful in taking initiative — expects a decision from stakeholders."*
- **L3:** Prioritizes competing requests; keeps parties supported.
- **L4:** Proposes solutions proactively rather than waiting for direction.

### J3. Interest / fit for packaging
*Named risk: "not interested enough in package building… may want to switch position."*
- **Bar:** Genuine interest in build/packaging work (vs. wanting a developer role) — flagged as a retention risk when absent.

---

## Criticality summary (what actually decides the verdict)

| Tier | Competencies | Feedback verdict when missing |
|---|---|---|
| **Core** | A1, A2, B1, B2, B3, C1, D1, E1, E2, F1, F2 | *"Can't pass the client interview" / "below client expectation"* |
| **Important** | C2, D2, F3, G1, G3, H1, H3, I1, I2, J1, J2, J3 | *A risk requiring onboarding/mentorship* |
| **Supporting** | G2, H2 | *Nice-to-have; explicitly down-weighted* |

**The decisive cluster.** Candidates rated *"can't pass the client interview"* were consistently weak across **A1 (build systems), B2/B3 (libraries/symbols/ABI), D1 (bash), E2 (versioning), and F1 (recipes)** simultaneously. Candidates rated *"no risks — senior/lead"* were **L3–L4 across all Core plus C1 (inspection) and E1 (patches)**. Seniority in years did *not* predict the verdict — a 4-year candidate fluent in the Core cleared the bar; a 15-year developer who couldn't explain a symbol table did not.

---

## Candidate scorecard (copy per candidate)

Rate each competency **L0–L4**; compare to the role bar.

```
Candidate: ____________________   Role target: [ ] Junior  [ ] Middle  [ ] Senior

DOMAIN A  Build Systems & Config
  A1 Build systems (Make/CMake/Ninja)      L__   (bar: Jr L2 / Mid L3 / Sr L4)
  A2 Compiler invocation & flags           L__   (bar: Jr L2 / Mid L3 / Sr L4)
DOMAIN B  Compilation & Linking
  B1 Compilation stages & artifacts        L__
  B2 Static/shared libs; link vs load      L__
  B3 Symbols, mangling, API/ABI            L__
DOMAIN C  Inspection & Debugging
  C1 Inspection tools (nm/ldd/readelf)     L__   [Core]
  C2 Debugging (GDB/valgrind/symbols)      L__   [Important]
DOMAIN D  Scripting & Automation
  D1 Bash scripting                        L__   [Core]
  D2 CI/CD authoring                       L__   [Important]
DOMAIN E  Source & Version Mgmt
  E1 Git patches/rebase/submodules         L__
  E2 Versioning & dependency ranges        L__
DOMAIN F  Packaging Practice
  F1 Package building & recipes            L__
  F2 Package-manager rationale             L__
  F3 Language bindings (pybind11)          L__   [Important]
DOMAIN G  Platforms & Environments
  G1 Cross-platform building               L__   [Important]
  G2 MSYS2/Cygwin/MinGW/Wine               L__   [Supporting]
  G3 POSIX/WinAPI/macOS SDK                L__   [Important]
DOMAIN H  Systems Foundations
  H1 OS/process/virtual memory             L__   [Important]
  H2 Networking basics                     L__   [Supporting]
  H3 Concurrency / atomics                 L__   [Important]
DOMAIN I  Language & Testing
  I1 Modern C++ (move/forward/ptrs)        L__   [Important]
  I2 Python & pytest                       L__   [Important]
DOMAIN J  Professional
  J1 Communication & English (B2+?)        L__   [Important, client-facing]
  J2 Initiative & stakeholder handling     L__
  J3 Interest/fit for packaging            L__

VERDICT:
  [ ] Meets bar   [ ] Meets with onboarding (name gaps: ______)   [ ] Below bar
  Core below L2? ____  → if yes, likely "can't pass client interview"
```

---
