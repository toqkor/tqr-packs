---
type: Reference
title: Tier 3 — Verification & Debugging
description: 'Why → lab manual, not reference. Same loop: predict → run → explain the gap. Each concept: Idea → Mechanism → Lab (verified output) → Verify → Misconception↔Correct → Packaging hoo.'
tags:
- tqr
- coding
- python
- testing-and-verification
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

# Tier 3 — Verification & Debugging

> Priority: **P0** · Time: **~20h** · Prereqs: **Tier 1** (parallel OK) · Iceberg: **the AI-era job itself.** When you can't _prove_ correctness, you _measure and verify_ it — and treating AI output as an untested PR that must pass verification gates is the durable, AI-resistant skill.
>
> **Objective:** make "is this actually correct?" your signature skill — measure behavior you can't prove, and diagnose by _method_, not intuition.
>
> **Mnemonic:** _Prove, Scan, Diagnose, Contract, Observe_ → **P**roperty tests · **S**tatic analysis · **D**ebugging method · **C**ontracts/invariants · **O**bservability.

---

## How to use this file (read once)

**Why → lab manual, not reference.** Same loop: **predict → run → explain the gap.** Each concept: **Idea → Mechanism → Lab (verified output) → Verify → Misconception↔Correct → Packaging hook → Hook.**

**Environment note on verified outputs.** Captured on a real run (**CPython 3.10, git 2.34, Linux**). Because this write-up ran **offline** (PyPI blocked), the labs for Concepts 1 and 2 are shown **twice**: first as a _runnable, dependency-free stdlib version_ that actually executed here (so you see real output _and_ how the tool works underneath), then as the _production tool_ (`Hypothesis`, `ruff`/`mypy`/`bandit`) you'd install with a real `verify` command. The stdlib versions are not toys — they teach the mechanism the real tools automate.

### The quality gate on a conveyor (sketch it from memory before you start)

```
   part on the belt ──▶ │P│ property tests fire MANY inputs, shrink failures to minimal
                        │S│ static analysis x-rays the AST before it runs
                        │D│ the debugger is the inspector's scientific method
                        │C│ contracts are the spec stamped ON the part
                        │O│ observability is the camera watching it run in prod
                         └──▶ passes only if every gate is green
```

### Why this tier matters (the payoff)

"It ran" is **validation**; "it's correct" is **verification** — and they are not the same claim. An AI hands you code that runs. Your value is the gate that decides whether it's _correct_: a property test that probes the inputs the AI (and you) didn't imagine, a lint rule that catches the `shell=True` it left in, a `git bisect` that names the commit that broke things, a contract that makes the illegal state unreachable. Bugs then surface **in tests and via method**, not in production via luck.

---

## Concept 1 — Property-based testing (P)

**Idea.** Instead of asserting one example, assert a **property** (an invariant) that must hold over _generated_ inputs. The framework (Hypothesis) generates hundreds of cases, and on failure **shrinks** to the minimal reproducer.

**Mechanism.**

1. **Generate.** A _strategy_ (`st.lists(st.integers())`, etc.) produces varied inputs — empty, huge, negative, duplicate, boundary — far beyond what you'd hand-write.
2. **Check the invariant.** You assert something true for _all_ valid inputs: `sorted(sorted(xs)) == sorted(xs)` (idempotence), `decode(encode(x)) == x` (round-trip), `f(x)` is between known bounds. When it fails, you found a real counterexample.
3. **Shrink.** The killer feature: a raw failing input like `[6, 0, 4, 8]` is automatically reduced to the _minimal_ case that still fails (`[1, 0, 0, 1]`), so diagnosis is instant instead of squinting at a 40-element list.

### Lab 1a — Property testing + shrinking, from scratch (stdlib, actually ran)

This hand-rolled version finds a bug an example test would miss, then shrinks it — showing exactly what Hypothesis does under the hood.

```python
# conda-helpers/labs/tier3/property_from_scratch.py
import random

def median_buggy(xs):                     # BUG: no averaging on even-length lists
    s = sorted(xs); return s[len(s)//2]
def true_median(xs):
    s = sorted(xs); n = len(s)
    return s[n//2] if n % 2 else (s[n//2-1] + s[n//2]) / 2
def prop_fails(xs):                       # the property: buggy must equal true median
    return median_buggy(xs) != true_median(xs)

def shrink(xs):                           # minimize while still failing
    changed = True
    while changed:
        changed = False
        for i in range(len(xs)):          # try dropping each element
            cand = xs[:i] + xs[i+1:]
            if len(cand) >= 1 and prop_fails(cand): xs, changed = cand, True; break
        for i in range(len(xs)):          # try decreasing each element
            if xs[i] > 0:
                cand = xs[:]; cand[i] -= 1
                if prop_fails(cand): xs, changed = cand, True; break
    return xs

random.seed(0)
found = next((xs for _ in range(5000)
              if prop_fails(xs := [random.randint(0,9) for _ in range(random.randint(1,6))])), None)
print("raw counterexample:", found)
print("shrunk minimal    :", shrink(found[:]))
```

**Verified output:**

```
raw counterexample: [6, 0, 4, 8]
shrunk minimal    : [1, 0, 0, 1]
```

The generator found an even-length list where the naive median is wrong; shrinking reduced it to a minimal 4-element case (`true=0.5` vs `buggy=1`). An example test with `[1,2,3]` (odd length) would have **passed forever** and never revealed the bug.

### Lab 1b — The same, with Hypothesis (production)

```python
# conda-helpers/labs/tier3/property_hypothesis.py   (pip install hypothesis)
from hypothesis import given, strategies as st
@given(st.lists(st.integers()))
def test_sort_idempotent(xs):
    assert sorted(sorted(xs)) == sorted(xs)     # a property, not an example
```

**Verify → `pip install hypothesis && pytest -q property_hypothesis.py`** on a networked box. Then point it at `median_buggy` and watch Hypothesis both fail _and_ print the shrunk minimal input automatically — the work Lab 1a did by hand.

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"100% coverage = correct."|Coverage measures _lines executed_, not _behavior constrained_. Every line can run and the logic still be wrong (the odd-length example above hits every line).|
|"Example tests are enough."|They test only inputs you imagined; properties probe the space you didn't — that's where bugs and CVEs hide.|
|"Property tests are slow/flaky."|Seeded and shrunk, they're deterministic to reproduce; the minimal case _is_ the bug report.|

**Packaging hook.** Reproducibility (Tier 2 Concept 2) _is_ a property test for builds: "for all builds of the same source, `hash(artifact)` is constant." A dependency solver has properties too: "the solution set satisfies every constraint," "solving is order-independent." Encoding these as Hypothesis properties over your `conda-helpers` utilities catches resolver edge cases no hand-written example would.

**Hook.** _"Examples test what you thought of; properties test what you didn't — and shrinking hands you the minimal bug report."_

---

## Concept 2 — Static analysis (S)

**Idea.** `ruff`, `mypy --strict`, `bandit`, `semgrep` walk your code's **AST / type graph** and flag problems _before runtime_. Turn conventions into _enforced gates_, not things you must remember — and you can write your own AST rule.

**Mechanism.**

1. **Parse to AST.** The tool parses source into an Abstract Syntax Tree, then walks nodes matching patterns: an unbound name, an `Any` leaking through a signature, `subprocess(..., shell=True)`, a bare `except:`. No execution needed — it reasons about _all_ paths, not the one a test happened to hit.
2. **Type graph (mypy/pyright).** Propagates annotation types through the program to prove call sites agree — catching a `str` passed where an `int` is required, statically (Tier 1 Concept 3).
3. **Gate, not suggestion.** Wired into pre-commit/CI, a violation _fails the build_. A convention you must remember is a bug in waiting; a lint rule is a wall.

### Lab 2a — Write your own AST lint rule (stdlib, actually ran)

This is how `bandit`/`ruff` work underneath — a 15-line rule catching two real bugs.

```python
# conda-helpers/labs/tier3/mini_lint.py
import ast
src = open("target.py").read()
issues = []
for node in ast.walk(ast.parse(src)):
    if isinstance(node, ast.Call):                       # rule A: subprocess shell=True
        for kw in node.keywords:
            if kw.arg == "shell" and isinstance(kw.value, ast.Constant) and kw.value.value is True:
                issues.append((node.lineno, "SHELL_TRUE: subprocess shell=True (injection risk)"))
    if isinstance(node, ast.Assert):                     # rule B: assert as a guard
        issues.append((node.lineno, "ASSERT_GUARD: stripped by python -O; use if/raise"))
for ln, msg in sorted(issues):
    print(f"target.py:{ln}: {msg}")
```

Against a `target.py` containing `subprocess.call(cmd, shell=True)` and `assert user.is_admin`:

**Verified output:**

```
target.py:3: SHELL_TRUE: subprocess shell=True (injection risk)
target.py:5: ASSERT_GUARD: stripped by python -O; use if/raise
```

Both are _correctness/security_ findings, caught with zero runtime — exactly the class linters exist for.

### Lab 2b — The production gate

```bash
# conda-helpers/labs/tier3/verify.sh  — a gate, not a suggestion
ruff check .            && \
mypy --strict pkg/      && \
bandit -r pkg/          && \
pytest -q               # property tests included
```

**Verify → `pip install ruff mypy bandit && bash verify.sh`** on a networked box; wire the same line into `.pre-commit-config.yaml` so it runs on every commit. A red result blocks the merge.

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"Linters are about style."|They catch real correctness/security bugs: unbound names, `Any` leaks, `shell=True`, mutable defaults, bare `except`.|
|"I'll just remember the convention."|Human memory is the unreliable gate; encode it as a rule that fails CI.|
|"`mypy` passing means it's correct."|It proves _type_ consistency, not logic; pair it with property tests.|

**Packaging hook.** `bandit` flagging `shell=True` in a `build.sh` wrapper or a recipe's Python is a supply-chain finding (feeds Tier 4). `mypy --strict` on `conda-helpers` utilities stops an AI-generated helper from silently passing a wrong type into a build step. Make `ruff + mypy --strict + bandit` a pre-commit gate across the utility repo and every contribution — human or AI — clears the same bar.

**Hook.** _"A convention you must remember is a bug in waiting; a lint rule is a gate that never forgets."_

---

## Concept 3 — Debugging methodology (D)

**Idea.** Debugging is the **scientific method**: form one falsifiable hypothesis, change _one_ variable, observe — not "add prints until it works." `git bisect` binary-searches the breaking commit; `pdb`/`gdb`/`lldb` inspect state; `strace`/`dtruss` show syscalls; tracebacks are read bottom-up.

**Mechanism.**

1. **Hypothesis → test → repeat.** State a specific, falsifiable claim ("the regression is in the date-parsing branch"). Devise the smallest test that would _disprove_ it. Change one thing. Observe. This converges; guessing does not.
2. **`git bisect`.** When a test flipped good→bad somewhere across many commits, bisect binary-searches history: mark one bad and one good commit, and it checks out the midpoint repeatedly. `git bisect run <cmd>` automates it — the command's exit code (0 = good, non-zero = bad) drives the search to the exact culprit in `log₂(n)` steps.
3. **Lower-level tools.** `pdb` for Python state, `gdb`/`lldb` for C/Rust extensions and segfaults, `strace`/`dtruss` for "which syscall failed" (the missing file, the blocked socket from Tier 0 Concept 4).

### Lab 3 — Automated `git bisect run` (actually ran)

A repo where commit **c3** flips `a + b` to `a - b`; the test asserts `add(2,3) == 5`. Bisect finds it with no manual stepping:

```bash
# conda-helpers/labs/tier3/bisect_demo.sh  (test_calc.py asserts add(2,3)==5)
GOOD=<c1-sha>; BAD=<c5-sha>
git bisect start "$BAD" "$GOOD"
git bisect run python3 -B test_calc.py      # exit 0 = good, non-zero = bad
git bisect reset
```

**Verified output (trimmed):**

```
Bisecting: 1 revision left to test after this (roughly 1 step)
[3f1d888] c3: BUG typo - vs +
running 'python3' '-B' 'test_calc.py'
  ... AssertionError            ← this commit is BAD
Bisecting: 0 revisions left to test after this (roughly 0 steps)
[49ca96a] c2: good
running 'python3' '-B' 'test_calc.py'
  ok                            ← this commit is GOOD
3f1d8881... is the first bad commit
    c3: BUG typo - vs +
```

Five commits, **two** test runs, exact culprit — `log₂(n)`, not linear scanning.

**A real gotcha this lab exposed (worth its own lesson).** The `-B` flag is _not_ cosmetic. Without it, an earlier run left `__pycache__/calc.cpython-310.pyc`, and after `git checkout` Python loaded the **stale bytecode**, so a genuinely buggy commit tested as "good" and bisect blamed the wrong commit. **`python3 -B` (or `PYTHONDONTWRITEBYTECODE=1`) removes the cache as a confounding variable** — the scientific-method rule "change one variable" applied to your own toolchain. A bisect that gives a nonsensical culprit almost always has a stale-state confounder like this.

**Verify → make the method explicit.** Before touching code on any regression, write down: (1) the one-line hypothesis, (2) the single test that would falsify it, (3) the one variable you're changing. If you can't fill those in, you're guessing. For "it broke sometime this week," reach for `git bisect run` first — it's the fastest tool when a test flipped across many commits.

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"Add prints until it works."|That's guessing; one falsifiable hypothesis + one changed variable is the method.|
|"Bisect is manual and slow."|`git bisect run <cmd>` is automatic and `log₂(n)`; five commits took two runs.|
|"The wrong culprit means bisect failed."|Usually a confounder (stale `.pyc`, cached deps, dirty env); remove it and re-run.|

**Packaging hook.** "This feedstock built last month and fails today" is a `git bisect run` over the recipe/pin history with the build-or-test command as the predicate — it names the pin or recipe change that broke it in a few steps instead of a blind rebuild sweep. The stale-cache lesson maps directly: clear conda's build cache / work dir between bisect steps so you're not testing yesterday's artifact.

**Hook.** _"Bisect the history, not your patience — and strip the caches so you're changing one variable, not two."_

---

## Concept 4 — Contracts & invariants (C)

**Idea.** Assertions are **specifications**: preconditions, postconditions, and invariants (Design-by-Contract) make illegal states unreachable and failures **loud and local**. But `assert` is a _development_ tool — `python -O` strips it — so it must **never** be your security or runtime guard.

**Mechanism.**

1. **The three parts.** _Precondition_: what must be true on entry (`amount > 0`). _Postcondition_: what the function guarantees on exit (`new_balance >= 0`). _Invariant_: what stays true throughout (a sorted list stays sorted). Writing them turns intent into checkable code (Fail-Fast + Design-by-Contract).
2. **Loud and local.** A contract fails at the _first_ violation, next to the cause — not three layers away as corrupted output. That collapses debugging time.
3. **The `-O` trap.** `assert` compiles to nothing under `python -O`/`PYTHONOPTIMIZE`. So `assert user.is_admin` becomes _no check at all_ in an optimized deploy — a silent security hole. Contracts (dev-time spec) use `assert`; guards (must always run) use `if ... raise`.

### Lab 4 — Prove `assert` vanishes under `-O` (verified)

```python
# conda-helpers/labs/tier3/contract_trap.py
def withdraw(balance, amount):
    assert amount > 0, "precondition"
    new = balance - amount
    assert new >= 0, "postcondition"      # guards against overdraft
    return new
print(withdraw(100, 150))                 # 150 > 100 -> should be blocked
```

**Verified output:**

```
$ python3 contract_trap.py
Traceback (most recent call last): ... AssertionError: postcondition     ← check fired

$ python3 -O contract_trap.py
-50                                        ← asserts STRIPPED: overdraft went through
```

Same code, two interpreters: with asserts the overdraft is blocked; under `-O` the check _disappears_ and the function returns a **negative balance**. If that `assert` were `assert user.is_admin`, `-O` would silently grant access.

**The correct guard (always runs):**

```python
def withdraw(balance, amount):
    if amount <= 0:              raise ValueError("amount must be positive")
    if balance - amount < 0:     raise ValueError("insufficient funds")   # NOT stripped by -O
    return balance - amount
```

**Verify → run both interpreters.** `python3 file.py` vs `python3 -O file.py`. If the behavior differs, you have logic hidden in an `assert` that a production `-O` deploy will drop. Contracts (spec, dev-time) stay `assert`; anything protecting money, access, or data integrity becomes `if/raise`.

|Use `assert` (contract)|Use `if ... raise` (guard)|
|---|---|
|Document dev-time invariants|Security checks (auth, permissions)|
|Catch programmer errors|Validate untrusted input|
|Postconditions in tests|Runtime conditions that must always hold|
|Stripped by `-O` (acceptable)|Must survive `-O`|

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"`assert` is a runtime guard."|`-O` strips it; use `if/raise` for anything that must always run.|
|"Contracts are just comments."|They're _executable_ spec — they fail loudly at the violation, unlike a comment.|
|"More asserts = slower prod."|In prod under `-O` they cost nothing (they're gone) — which is exactly why they can't guard.|

**Packaging hook.** Encode recipe/build invariants as contracts in `conda-helpers`: "the resolved dep set is non-empty," "every `run:` dep appears in the built `ldd`," "the artifact hash is stable across two builds" (Tier 2). Model-checking awareness (TLA+) is the next rung: for a tricky resolver algorithm, a tiny TLA+ spec proves properties exhaustively that tests only sample.

**Hook.** _"An invariant is a truth the code refuses to violate — but `assert` keeps that promise only until `-O` breaks it."_

---

## Concept 5 — Observability (O)

**Idea.** You can't attach a debugger to production, so you **emit structured events** — logs, metrics, and distributed traces (OpenTelemetry) — that let you reconstruct behavior _after the fact_. Structured logs are for **queries**, not human prose.

**Mechanism.**

1. **Structured logging.** Emit each event as key-value/JSON (`{"event":"build_done","pkg":"foo","ms":812}`), so you can later query "all builds where `ms > 30000`" — impossible with free text like `"finished building foo, took a while"`.
2. **Metrics.** Aggregate numbers over time (counters, gauges, histograms): build duration p95, failure rate per platform. Cheap to emit, essential for spotting trends before they page you.
3. **Distributed tracing.** A request/build gets a trace ID; each stage is a _span_ with parent/child links, so you can see _where_ the time or failure went across processes — the cross-process version of a stack trace.

### Lab 5 — Structured vs prose logging (verified)

```python
# conda-helpers/labs/tier3/structured_log.py
import logging, json, sys
log = logging.getLogger("app"); log.setLevel(logging.INFO)
log.addHandler(logging.StreamHandler(sys.stdout))
log.info(json.dumps({"event": "build_done", "pkg": "foo", "ms": 812,   "ok": True}))
log.info(json.dumps({"event": "build_done", "pkg": "bar", "ms": 41203, "ok": False}))
```

**Verified output:**

```
{"event": "build_done", "pkg": "foo", "ms": 812, "ok": true}
{"event": "build_done", "pkg": "bar", "ms": 41203, "ok": false}
```

**Verify → prove it's queryable.** Pipe these to `jq`: `python3 structured_log.py | jq -c 'select(.ms > 30000)'` returns exactly the slow `bar` build. The same information as prose (`"bar took 41 seconds and failed"`) is invisible to a query at scale — that's the entire difference between "logged" and "observable."

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"Logs are for humans to read."|At scale they're for machines to _query_; structure (JSON/keys) makes them searchable, free text is noise.|
|"More logging = more observability."|Volume without structure hurts; a few well-keyed events beat a flood of prose.|
|"Tracing is only for microservices."|A multi-stage build pipeline is a distributed system; spans show where the time/failure went.|

**Packaging hook.** Emit structured events from build tooling (`{"event":"solve","pkg":...,"ms":...,"n_candidates":...}`) and you can later answer "which feedstocks have the slowest solves this week?" or "did the p95 build time regress after the compiler pin bump?" — data-driven maintenance instead of anecdote. Feeds the quarterly AI-adaptation review: measure where your time actually goes.

**Hook.** _"You can't debug prod you can't see — and you can't query prose."_

---

## Deliberate-practice lab — "turn a bug into a test" (90 min)

**Applied Methodology #1 (Predict-Execute) + Build-Break-Fix.**

1. Take one real bug from your repo. Reproduce it.
2. Write a **property** (Hypothesis, or the stdlib pattern from Lab 1a) that _fails_ on it — express the invariant it violates, not just the one input.
3. Fix the code until the property passes.
4. `git bisect run` your property/test to confirm the introducing commit (remember `-B`/clean caches so a stale artifact doesn't mislead the bisect).
5. Add the gate to pre-commit: `ruff + mypy --strict + bandit + pytest`.

**Self-check:** state the property, the one method-step you used, and _why `assert` wasn't the fix_ (because it'd vanish under `-O`).

---

## Flashcard deck (import as `Q; A`, spaced repetition)

```
Property vs example test?; Property asserts an invariant over generated inputs; an example tests one hand-picked case.
What does shrinking give you?; The minimal failing input -> an instant, readable bug report.
What does coverage NOT measure?; Whether behavior is constrained/correct -- only which lines executed.
Static analysis works on?; The AST / type graph, before runtime (ruff/mypy/bandit/semgrep).
How does a linter find bugs without running code?; It walks the AST matching patterns across all paths, not just the tested one.
git bisect does?; Binary-searches commits (log2 n) to find the one that introduced a failure.
git bisect run drives on?; The command's exit code: 0 = good, non-zero (not 125) = bad.
Why did the bisect blame the wrong commit?; Stale __pycache__ .pyc after checkout; use python -B / clear caches.
Scientific debugging loop?; Hypothesis -> change ONE variable -> observe -> repeat.
Why not assert for security checks?; python -O strips asserts; the check silently disappears. Use if/raise.
What did the -O lab show?; withdraw(100,150) raised normally but returned -50 under -O (overdraft).
Design-by-Contract parts?; Precondition, postcondition, invariant.
assert vs if/raise?; assert = dev-time contract (stripped by -O); if/raise = guard that always runs.
Structured logs are for?; Machine queries (JSON/keys), not human prose.
Validation vs verification?; "It ran" vs "it's correct" -- say which one you actually have.
```

---

## Self-check questions

1. Why does a passing example suite still ship CVEs?
2. What does Hypothesis "shrinking" give you?
3. When is `git bisect` the fastest tool — and what confounder must you remove first?
4. Why is `assert user.is_admin` unsafe as a guard?
5. What makes a log "observable"?
6. Your bisect named a commit you're sure is innocent. First thing to check?

**Answers.**

1. Examples test only the inputs you imagined; the untested input space is exactly where bugs and CVEs live. Property tests probe that space.
2. The minimal failing input, so diagnosis is immediate instead of squinting at a large raw counterexample.
3. When a test flipped good→bad across many commits; first remove stale state (`python -B`, clean build/dep caches) so you're not testing a cached artifact.
4. `python -O`/`PYTHONOPTIMIZE` strips `assert`, silently deleting the check — verified by the `-O` lab returning `-50`. Use `if ... raise`.
5. Structured, queryable fields (JSON/keys) plus traces — not free-text prose that no query can filter.
6. A confounder: stale `.pyc`, cached dependencies, or a dirty working tree making a bad commit look good. Clear it and re-run.

---

## References

Hypothesis docs (hypothesis.readthedocs.io) · _The Debugging Book_ (debuggingbook.org) · Beck, _Test-Driven Development_ · ruff / mypy / bandit / semgrep docs · OpenTelemetry-Python · Hillel Wayne, _Learn TLA+_ (learntla.com) · Python docs: `ast`, `assert`, `logging`, `pdb`.

## Connections

Uses **Tier 1** types as a verification tool (`mypy --strict`). Underlies **Tier 4** (property tests + static analysis are security gates; `bandit` is supply-chain). Wraps back to **Tier 2**: a reproducibility check _is_ a property test for builds, and `git bisect` over recipe/pin history localizes cross-platform regressions.

---

- **Lesson →** Validation ("it ran") is not verification ("it's correct") — always say which one you actually have. In the AI era the correctness gate _is_ the job: property tests, static analysis, method-driven debugging, and contracts are how you sign off on code (yours or an AI's) with reasons instead of hope.
- **For future →** Every bug you fix ends as (1) a property test that reproduces it, (2) a lint rule or a `bisect` note naming its class, and (3) a pre-commit gate so it can't return. A fixed bug with no test is a bug waiting to reappear.
- **Automate it →** `conda-helpers/verify/gate.sh` (or a `just verify` target) = `ruff check . && mypy --strict pkg/ && bandit -r pkg/ && pytest -q` (property suite included), wired into `.pre-commit-config.yaml`. Add `conda-helpers/verify/mini_lint.py` (the AST rule from Lab 2a) for project-specific patterns the off-the-shelf tools don't cover.
- **Watch out for →** coverage theater (100% lines, 0 properties); print-driven guessing instead of one-hypothesis/one-variable; `assert` used as a runtime/security guard; and stale caches (`.pyc`, build dirs) confounding a bisect.
- **Post-mortem →** Per incident, answer two questions and _file both_: which **property** would have caught it, and which **lint rule** (or contract) would have blocked it? Adding those two artifacts is what turns an incident into a permanent regression guard.

**Docs →** Store this as `conda-helpers/docs/learning/python-swe/04-tier3-verification-debugging.md`, with runnable labs in `conda-helpers/labs/tier3/` (`property_from_scratch.py`, `property_hypothesis.py`, `mini_lint.py`, `target.py`, `verify.sh`, `bisect_demo.sh`, `contract_trap.py`, `structured_log.py`). The stdlib labs (property-from-scratch, mini-lint) run with zero installs; the production ones (`hypothesis`, `ruff`/`mypy`/`bandit`) list their `pip install` in a comment.

**Utility improvement →** Add `conda-helpers/verify/mini_lint.py` (Concept 2, highest leverage): a small, dependency-free AST linter for _your_ recurring anti-patterns — `subprocess(shell=True)`, `assert` used as a guard, bare `except:`, `eval`/`exec` on non-constant input — that runs in pre-commit even where `ruff`/`bandit` aren't installed (e.g. a minimal build image). Single-file, stdlib-only, extend it one `ast` node-check at a time as new anti-patterns surface in review.

Next: `05-tier4-security-supply-chain.md`.
