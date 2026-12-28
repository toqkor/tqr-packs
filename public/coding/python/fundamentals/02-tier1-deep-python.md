---
type: Reference
title: Tier 1 — Deep Python, Below Where AI Operates
description: Why → this is a _lab manual_, not a reference. Retention comes from the loop predict → run → explain the gap, so write your prediction down _before_ running each lab, then reconcil.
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

# Tier 1 — Deep Python, Below Where AI Operates

> Priority: **P0/P1** · Time: **~35h** · Prereqs: **Tier 0** · Iceberg: **AI-augmentable → AI-resistant.** AI writes the surface Python fluently; the value — and the durable skill — is the layer _under_ it, where you explain _why_ code behaves as it does and verify what AI produced.
>
> **Objective:** go one layer beneath the Python an AI can write — the object model, the interpreter, async, and packaging internals — so any resolver error, surprising `==`, or async hang becomes predictable mechanism instead of magic.
>
> **Mnemonic:** _CPython Devs Tackle Async, Packaging, Perf_ → **C**Python internals · **D**ata model · **T**ype system · **A**sync · **P**ackaging · **P**erformance/FFI.

---

## How to use this file (read once)

**Why → this is a _lab manual_, not a reference.** Retention comes from the loop **predict → run → explain the gap**, so write your prediction down _before_ running each lab, then reconcile the surprise. (Applied Methodology #1: Code-Read-Predict-Execute; #7: Project-Based.)

Each concept has the same seven parts: **Idea → Mechanism → Lab (verified output) → Verify → Misconception↔Correct → Packaging hook → Hook.**

All lab outputs below were captured on a real run (**CPython 3.10.12**, Linux). Where a feature is version-sensitive (e.g. `asyncio.TaskGroup`, new in 3.11), it's flagged inline. Your numbers will differ; the _directions and ratios_ are the lesson.

### The iceberg (sketch it from memory before you start)

```
    ~~~~~~~~~~~~~~~~~~~~ waterline: this is all AI writes fluently ~~~~~~~~~~~~~~~~~~~~
        def / class / for / await / import        (surface syntax)
    ────────────────────────────────────────────────────────────────────────────
    │ D  Data model: operators dispatch to dunders; descriptors; __slots__      │
    │ C  CPython: source→bytecode→stack eval loop; refcount + cyclic GC; GIL    │
    │ T  Type system: annotations = static contracts; Protocol = structural     │
    │ A  Async: one thread, one event loop; await yields at I/O points          │
    │ P  Packaging: sys.path → meta_path finders → loaders; wheel vs sdist      │
    │ P  Perf/FFI: profile-then-cut; C calls release the GIL; Cython/PyO3       │
    ────────────────────────────────────────────────────────────────────────────
                        rests on Tier 0 (the eval loop IS the machine model)
```

### Why this tier matters (the payoff)

An AI can emit a working `asyncio` snippet, a `pyproject.toml`, or a class with `__eq__`. What it _cannot_ reliably do is tell you why your resolver picked the wrong wheel, why two "equal" objects aren't `is`-identical, or why your async pipeline runs serially. Those answers live below the waterline. Owning this layer is what lets you **treat AI output as an untested PR** — read its bytecode, check its `sys.path`, profile its hot loop — and sign off (or reject) with reasons.

---

## Concept 1 — CPython internals (C)

**Idea.** Source compiles to **bytecode** run by a **stack-based eval loop**. Objects are freed the instant their **reference count** hits 0; a periodic **cyclic GC** exists _only_ to break reference cycles refcounting can't. The **GIL** serializes bytecode execution (relaxed by the free-threaded 3.13t+ build).

**Mechanism.**

1. **Compile → bytecode.** `compile()` turns source into a `code` object: a flat array of bytecodes plus a constants table. The eval loop (`ceval.c`) is a giant dispatch over those opcodes, pushing/popping a value stack. `LOAD_FAST` pushes a local, `BINARY_ADD` pops two and pushes their sum, `RETURN_VALUE` pops the result.
2. **Reference counting.** Every object carries an `ob_refcnt`. Binding, passing as an argument, and inserting into a container each `+1`; going out of scope, reassignment, and container removal each `-1`. At 0 the object is freed _immediately and deterministically_ — this handles the overwhelming majority of memory management.
3. **Cyclic GC.** Refcounting can't free `a.b = b; b.a = a` (each keeps the other alive at count ≥ 1). A generational collector periodically finds such unreachable cycles and breaks them. It runs occasionally, not on every free — which is why `__del__` timing on cyclic objects is non-deterministic.
4. **The GIL.** One lock guards interpreter state so refcount updates stay correct; only the thread holding it runs bytecode. This is the _reason_ Tier 0's GIL rules exist. The 3.13 **free-threaded** build (`python3.13t`) removes it, trading per-object locking for true thread parallelism — the frontier, not yet the default.

### Lab 1a — Read the bytecode and the refcount

```python
# conda-helpers/labs/tier1/internals.py
import dis, sys
dis.dis(lambda x: x + 1)
obj = []
print("refcount:", sys.getrefcount(obj))   # note: the call itself adds one temporary ref
```

**Verified output:**

```
  2           0 LOAD_FAST                0 (x)
              2 LOAD_CONST               1 (1)
              4 BINARY_ADD
              6 RETURN_VALUE
refcount: 2
```

`x + 1` is literally _load x, load 1, add, return_. `getrefcount(obj)` reports **2**, not 1: one for the `obj` name binding, plus one temporary reference for the argument passed _into_ `getrefcount`. That "+1 for the argument" is a classic gotcha — the count is always at least one higher than you expect.

### Lab 1b — Watch the cyclic GC do its one job

```python
# conda-helpers/labs/tier1/gc_cycle.py
import gc
class Node:
    def __del__(self): print("freed", id(self) % 1000)
a = Node(); b = Node()
a.next = b; b.next = a          # reference cycle: refcount can't free these
del a, b                        # names gone, but objects keep each other alive
print("after del, before collect")
gc.collect()                    # the cyclic collector breaks the cycle
print("after collect")
```

**Expected behavior:** the two `freed …` lines print during `gc.collect()`, _after_ "after del" — proving refcounting alone left them alive and only the cyclic GC reclaimed them.

**Verify → prove the split of responsibilities.** Remove the cycle (`a.next = None; b.next = None` before `del`) and the `freed` lines appear at `del`, _before_ `gc.collect()` — refcounting freed them instantly. That contrast is the whole mental model: **refcount frees the common case now; the GC sweeps only the loops, later.**

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"The GC handles everything."|Refcounting does ~all the work deterministically; the cyclic GC only breaks reference cycles, periodically.|
|"`getrefcount` tells me the true count."|It's always +1 (the temporary argument reference). Compare deltas, not absolutes.|
|"The GIL makes CPython single-threaded."|It serializes _bytecode_; I/O and many C calls release it. Free-threaded 3.13t removes it.|

**Packaging hook.** A C extension that leaks does so because it mismanaged refcounts (`Py_INCREF`/`Py_DECREF` imbalance) or created cycles the GC can't traverse (missing `tp_traverse`). When a package's tests show growing RSS, `gc.collect()` + `gc.garbage` inspection tells you _cycle leak_ vs _refcount leak_ — a Tier 0 OOM symptom diagnosed at Tier 1.

**Hook.** _"Refcount frees the obvious the moment it's unused; the GC sweeps the loops on its own schedule."_

---

## Concept 2 — The data model (D)

**Idea.** Language operators are sugar over **dunder** methods (`a + b` → `a.__add__(b)`); **descriptors** power `property` and methods; `__slots__` removes the per-instance `__dict__`; context managers and generators are _protocols_, not keywords.

**Mechanism.**

1. **Operator dispatch.** `a + b` tries `type(a).__add__(a, b)`; if that returns `NotImplemented`, it tries `type(b).__radd__(b, a)`. `len(x)` → `__len__`, `x[i]` → `__getitem__`, `with x:` → `__enter__`/`__exit__`, `for i in x:` → `__iter__`/`__next__`. Learn the protocol, not a thousand special cases.
2. **Descriptors.** An object with `__get__`/`__set__` placed on a _class_ intercepts attribute access on instances. `property`, `classmethod`, and plain methods are all descriptors — this is _how_ `obj.method` becomes a bound method.
3. **`__slots__`.** Declaring `__slots__ = ("x", "y")` stores those attributes in a fixed C array instead of a per-instance dict. It saves memory _and_ forbids attributes you didn't declare — a correctness and security property, not just a micro-opt.

### Lab 2a — Every operator is a dunder

```python
# conda-helpers/labs/tier1/datamodel.py
class Meters:
    def __init__(self, v): self.v = v
    def __add__(self, o): return Meters(self.v + o.v)   # '+' dispatches here
    def __repr__(self): return f"{self.v}m"
print(Meters(2) + Meters(3))                            # -> 5m
```

**Verified output:** `5m`

### Lab 2b — `__slots__` blocks attribute injection

```python
# conda-helpers/labs/tier1/slots.py
class P:
    __slots__ = ("x",)
    def __init__(self, x): self.x = x
p = P(1)
try:
    p.y = 2                      # not a declared slot
except AttributeError as e:
    print("blocked:", e)
print("P has __dict__?", hasattr(p, "__dict__"))
```

**Verified output:**

```
blocked: 'P' object has no attribute 'y'
P has __dict__? False
```

**Verify → see both effects at once.** The `AttributeError` proves the _correctness/security_ win (no silent `p.tyop = ...` typo, no injecting unexpected state). `hasattr(p, "__dict__") == False` proves the _memory_ win (no per-instance dict; a dict-based instance carries ~104 extra bytes for it). Both come from one declaration.

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"`__slots__` is just a micro-optimization."|It also blocks arbitrary attribute injection — a correctness + security guarantee.|
|"I must implement every operator."|Implement the _protocol_ you need; `functools.total_ordering` fills in comparisons from `__eq__` + one `__lt__`.|
|"`property` is special syntax."|It's an ordinary descriptor; you can write your own with `__get__`/`__set__`.|

**Packaging hook.** Config/record classes in build tooling that use `__slots__` (or `@dataclass(slots=True)`) both shrink memory across thousands of parsed `meta.yaml` records _and_ fail-fast on a mistyped field name instead of silently swallowing it — exactly the Fail-Fast + Defensive-Programming discipline you want in resolver code.

**Hook.** _"Every operator is a dunder in disguise; `__slots__` is a bouncer with a guest list."_

---

## Concept 3 — Type system (T)

**Idea.** Annotations are **static** contracts checked by tools (mypy/pyright); at runtime they do _nothing_ unless a library reads them. `Protocol` is **structural** typing — duck typing the checker understands, no inheritance required.

**Mechanism.**

1. **Static, not runtime.** `def f(x: int) -> str:` stores annotations in `f.__annotations__` but the interpreter never enforces them. mypy/pyright read them ahead of time; Pydantic/attrs/FastAPI read them at runtime to validate. So a wrong type "passes" until a checker or a validating library looks.
2. **`Protocol` (PEP 544).** A class satisfies a `Protocol` by _shape_ — having the right methods — not by subclassing it. This lets the type checker bless real duck typing.
3. **Generics & variance, `NewType`, `Final`.** `list[int]` is a generic; variance controls whether `list[Cat]` is a `list[Animal]` (it isn't — mutable containers are invariant). `NewType("UserId", int)` makes a distinct type at check time with zero runtime cost; `Final` forbids reassignment for the checker.

### Lab 3 — Structural typing with `Protocol`

```python
# conda-helpers/labs/tier1/protocol.py
from typing import Protocol
class Reader(Protocol):
    def read(self) -> str: ...
class File:                       # note: does NOT inherit Reader
    def read(self) -> str: return "data"
def dump(r: Reader) -> str: return r.read()
print(dump(File()))               # accepted: File has the right shape
```

**Verified output:** `data`

**Verify → prove it's the checker, not the runtime.** Add `x: int = "not an int"` to the file and _run_ it — Python executes happily, printing nothing wrong, because annotations don't run. Then run `mypy protocol.py` and it flags the mismatch. That split — silent at runtime, caught statically — _is_ the type system. Remove `read` from `File` and only mypy/pyright complains; the runtime still wouldn't care until `.read()` is actually called.

**mypy vs pyright (pick per project).**

||mypy|pyright|
|---|---|---|
|Origin|reference checker (PSF-adjacent)|Microsoft (powers Pylance)|
|Speed|slower|fast (TypeScript-based)|
|Strictness defaults|conservative|stricter inference|
|Best for|CI gate, broad ecosystem|editor feedback, tight inference|

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"Type hints run at runtime."|They don't — unless a library (Pydantic, attrs) reads `__annotations__`.|
|"`Protocol` needs inheritance."|It matches by shape; a class satisfies it without subclassing.|
|"`list[Cat]` is a `list[Animal]`."|Mutable containers are _invariant_; that assignment is unsound and rejected.|

**Packaging hook.** Type discipline is a _verification_ tool (feeds Tier 3): annotate `conda-helpers` utilities and gate CI on `mypy --strict` so an AI-generated helper can't silently pass the wrong type into a build step. `Protocol` lets you type "anything with a `.read()`/`.solve()`" without forcing a class hierarchy across your utility collection — Interface Segregation without inheritance.

**Hook.** _"Protocol = an interface you never inherit; hints are notes to the checker, not orders to the interpreter."_

---

## Concept 4 — Async internals (A)

**Idea.** One thread, one **event loop**. `await` yields control at an I/O point so other coroutines run; a **`Task`** wraps a coroutine to run concurrently; CPU-bound work never yields, so it **blocks the loop** — use processes for that.

**Mechanism.**

1. **The loop.** `asyncio.run(main())` starts a single-threaded event loop. It runs one coroutine until it `await`s something not ready (a socket, a timer), parks it, and runs another. There is no second thread — concurrency comes from _interleaving at await points_.
2. **Coroutine vs Task.** `await coro` runs it inline (sequentially). `asyncio.create_task(coro)` (or `gather`) schedules it _alongside_ others, so their `await`s overlap. This single distinction decides whether your pipeline is serial or concurrent.
3. **`TaskGroup` (Python 3.11+).** Structured concurrency: `async with asyncio.TaskGroup() as tg: tg.create_task(...)` waits for all children and propagates the first exception, cancelling siblings. On **3.10 and earlier**, use `asyncio.gather(*coros)`. Cancellation propagates via `CancelledError`, which you should re-raise, not swallow.

### Lab 4 — The serial-vs-concurrent trap (portable to 3.10)

```python
# conda-helpers/labs/tier1/async_serial_vs_concurrent.py
import asyncio, time
async def work(n):
    await asyncio.sleep(0.1)      # stand-in for an I/O wait
    return n

async def serial():
    t = time.perf_counter()
    r = [await work(i) for i in range(5)]        # awaits ONE at a time
    return r, time.perf_counter() - t

async def concurrent():
    t = time.perf_counter()
    r = await asyncio.gather(*(work(i) for i in range(5)))   # overlap all
    return r, time.perf_counter() - t

r1, s = asyncio.run(serial())
r2, c = asyncio.run(concurrent())
print(f"serial  {s:.2f}s {r1}")
print(f"gather  {c:.2f}s {r2}")
```

**Verified output:**

```
serial  0.52s [0, 1, 2, 3, 4]
gather  0.10s [0, 1, 2, 3, 4]
```

Same five 0.1 s waits: **0.52 s serial vs 0.10 s concurrent** (~5×). `await work(i)` in a comprehension is the single most common async mistake — it _looks_ async but runs one at a time. `gather`/tasks overlap the waits.

**The 3.11+ modern form (equivalent, structured):**

```python
async def main():                             # requires Python >= 3.11
    async with asyncio.TaskGroup() as tg:
        tasks = [tg.create_task(work(i)) for i in range(5)]
    print([t.result() for t in tasks])
# asyncio.run(main())
```

**Verify → confirm your version gate.** Run `python3 -c "import asyncio; print(hasattr(asyncio,'TaskGroup'))"`. On the 3.10 sandbox this prints **False** — so tooling that must support 3.10 uses `gather`; `TaskGroup` is for 3.11+. This is exactly the cross-version discipline conda packaging demands.

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"async = parallel."|Concurrency on _one_ thread; only I/O waits overlap. CPU work still blocks.|
|"`await` starts a background task."|`await` runs inline and _waits_; use `create_task`/`gather` to overlap.|
|"More coroutines = faster."|Only if they spend time in I/O `await`s; CPU-bound coroutines serialize and starve the loop.|

**Packaging hook.** Maps straight onto your concurrency rules: fetch PyPI/index metadata for many packages with `asyncio` + a **rate-limiting semaphore** (I/O-bound, thousands of connections on one thread), but never run a build/compile inside a coroutine — it blocks the loop; hand CPU work to `ProcessPoolExecutor` via `loop.run_in_executor`. Treat AI-API calls the same way: async with backoff + semaphore.

**Hook.** _"`await` = a polite yield, not a new thread. Awaiting in a loop is standing in line; `gather` is opening every window at once."_

---

## Concept 5 — Packaging internals (P)

**Idea.** `import x` walks `sys.meta_path` **finders** → **loaders** over `sys.path`. A **wheel** is a zip installed as-is; an **sdist** builds via the PEP 517 **backend** declared in `pyproject.toml`. Most `pip install` failures happen in that build step.

**Mechanism.**

1. **The import system.** `import foo` asks each finder in `sys.meta_path` "can you locate `foo`?" The path-based finder searches `sys.path` (cwd, stdlib, site-packages, `.pth` additions) and returns a loader that reads/execs the module and caches it in `sys.modules`. Import shadowing bugs (a local `random.py` masking the stdlib) are just `sys.path` ordering.
2. **Wheel vs sdist.** A wheel (`.whl`) is prebuilt: unzip into site-packages, done — no compiler needed. An sdist (`.tar.gz`) is source: pip invokes the **build backend** (`setuptools`, `hatchling`, `flit`, `maturin`, `scikit-build-core`) named in `pyproject.toml`'s `[build-system].build-backend` to produce a wheel first. Native code, missing headers, and compiler mismatches surface _here_.
3. **The PEPs.** 518 = `pyproject.toml` + `[build-system].requires` (isolated build deps). 517 = the build-backend interface. 621 = standard `[project]` metadata. 660 = editable installs (`pip install -e .`) as a standardized hook rather than a `.pth` hack.

### Lab 5 — Inspect the import path and a build backend

```bash
# Where imports come from (order matters — first match wins)
python3 -c "import sys; print(sys.path[:3])"
```

**Verified output:** `['', '/usr/lib/python310.zip', '/usr/lib/python3.10']`

The leading `''` is the current directory — searched _first_, which is why a stray `random.py` in your cwd shadows the stdlib. Then, to see what a source install would run:

```bash
# The backend that builds an sdist lives here:
python3 -c "import tomllib,sys; print(tomllib.load(open('pyproject.toml','rb'))['build-system'])"
# 3.10 has no tomllib; use: pip install tomli, or read the file directly.
python3 -m pip install -e . -v         # watch it call the backend; inspect the editable hook
```

**Verify → localize an install failure.** When `pip install foo` fails: was it downloading a **wheel** (then it's a runtime/ABI issue — Tier 0 Concept 3) or building an **sdist** (then read the backend's compiler output — missing headers, wrong `CC`, absent `pyproject.toml` requires)? `pip install --only-binary=:all: foo` forces wheels; if that succeeds but the default failed, you've proven the failure was in the _build backend_, not the package.

||Wheel (`.whl`)|sdist (`.tar.gz`)|
|---|---|---|
|Contents|prebuilt, ready to unzip|source + build metadata|
|Needs a compiler|no|often yes|
|Install speed|fast|slow (builds first)|
|Where failures hide|load/ABI time|**the PEP 517 backend**|
|conda parallel|prebuilt `.conda` pkg|recipe `build.sh`|

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"pip just downloads."|For an sdist it _builds_ via the backend — where most failures live.|
|"`import` searches disk directly."|It walks `sys.meta_path` finders → loaders, caching in `sys.modules`.|
|"Editable installs are a hack."|Since PEP 660 they're a standardized backend hook, not just a `.pth` line.|

**Packaging hook.** conda's build/host/run split mirrors PEP 517 isolation: `[build-system].requires` ≈ conda `host`/`build` deps needed only to _build_; `[project].dependencies` ≈ conda `run` deps. When a conda recipe wraps a Python package, reading its `pyproject.toml` backend (`setuptools` vs `maturin` vs `scikit-build-core`) tells you immediately whether you need a Rust/C compiler in `build:` — before the build fails.

**Hook.** _"Wheel = ready-to-eat; sdist = cook-it-yourself. `import` doesn't scan the disk — it asks the finders."_

---

## Concept 6 — Performance & FFI (P)

**Idea.** **Profile before optimizing** (`cProfile`, `py-spy`, `scalene`, `tracemalloc`); the GIL is **released during many C calls**, so native extensions (`cffi`/`ctypes`, Cython, PyO3/Rust) can both speed up _and_ parallelize hot code.

**Mechanism.**

1. **Measure first.** Your intuition about the slow line is usually wrong. `cProfile` gives per-function `tottime` (time _in_ the function, excluding callees) vs `cumtime` (including callees). Optimize the top `tottime` line and nothing else until you re-measure. `py-spy` samples a _running_ process (no code change, great for prod); `scalene` splits CPU vs memory and Python vs native time.
2. **The GIL escape hatch.** A well-written C/Rust extension releases the GIL around heavy compute (`Py_BEGIN_ALLOW_THREADS`, PyO3's `allow_threads`), so multiple Python threads calling it run in _true_ parallel — the Tier 0 GIL limit lifted precisely where it matters.
3. **FFI ladder.** `ctypes` (call a `.so` with no build step) → `cffi` (cleaner, still runtime) → Cython (compile annotated Python to C) → PyO3/maturin (Rust ↔ Python, memory-safe, → Tier 2). Pick the lowest rung that meets the need (BSSN).

### Lab 6 — Profile, then cut only the top line

```bash
# conda-helpers/labs/tier1/slow.py
cat > slow.py << 'PY'
def slow():
    return sum(i*i for i in range(2_000_000))   # the real cost
def fast():
    return len([0]*100)                          # noise
slow(); fast()
PY
python3 -m cProfile -s tottime slow.py | head -8
```

**Verified output:**

```
         2000008 function calls in 0.187 seconds
   Ordered by: internal time
   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
  2000001    0.101    0.000    0.101    0.000 slow.py:2(<genexpr>)
        1    0.086    0.086    0.187    0.187 {built-in method builtins.sum}
        1    0.000    0.000    0.000    0.000 slow.py:3(fast)
```

The profiler names the culprit: the generator expression (2M calls, `tottime` 0.101 s), not `fast()`. The optimization it points to — replace the Python-level genexpr with a vectorized/native sum — is _measured_, not guessed.

**Verify → let the profiler overrule you.** Before running, predict which function dominates. `cProfile` will frequently disagree with your guess; when it does, that's the lesson. Then apply the ladder: rewriting `slow()` with NumPy (or a tiny Cython/Rust kernel that releases the GIL) is the _justified_ next step, and you re-profile to confirm the win rather than assume it.

|Tool|What it measures|Change code?|Best for|
|---|---|---|---|
|`cProfile`|per-function time (`tottime`/`cumtime`)|run under it|first pass, CI|
|`py-spy`|sampled stacks of a live process|**no**|production, hangs|
|`scalene`|CPU + memory, Python vs native|run under it|is it CPU or RAM? native or Python?|
|`tracemalloc`|allocation sources|small setup|memory growth/leaks|

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"I know what's slow."|Profilers routinely disagree; trust the measurement, optimize the top line.|
|"Native code can't parallelize under the GIL."|C/Rust extensions release the GIL during compute → real parallelism.|
|"Optimize everything."|Optimize the measured hot path only (BSSN); the rest is wasted complexity.|

**Packaging hook.** This is your skill-adjacency into Tier 2: when a pure-Python hot path in build tooling dominates a profile, a PyO3/maturin Rust extension gives memory-safe, GIL-releasing speed — and packaging _that_ extension (maturin backend, ABI3 wheels, cross-compiled `.so`s) is core conda-forge work. Profile-driven: only extract to Rust the function `cProfile` actually blames.

**Hook.** _"Measure, then cut — never the reverse. The GIL steps aside when C/Rust does the heavy lifting."_

---

## Deliberate-practice lab — "explain three surprises" (90 min)

**Applied Methodology #1 (Predict-Execute) + Feynman.** Reproduce each surprise, then write _one paragraph_ explaining it _from the mechanism up_.

**(a) Identity of small vs large ints.**

```python
# conda-helpers/labs/tier1/surprise_identity.py
a = 256; b = int("256")     # force runtime creation, not a folded literal
print("256:", a is b)       # True  — CPython caches small ints [-5, 256]
a = 257; b = int("257")
print("257:", a is b)       # False — outside the cache: two distinct objects
print("== always:", 257 == int("257"))   # True — value equality is unaffected
```

**Verified output:** `256: True` / `257: False` / `== always: True`. **Nuance to explain:** writing `257 is 257` on one line prints `True` (and warns `SyntaxWarning: "is" with a literal`) because the _compiler_ folds and interns identical constants in one code object. Use `int("257")` to see the real small-int-cache boundary. **Cause, one sentence:** CPython pre-allocates and shares int objects in `[-5, 256]`, so identity holds there but not beyond; equality (`==`) never depends on identity.

**(b) Mutable default argument.**

```python
def add(x, bucket=[]):        # the [] is created ONCE, at def time
    bucket.append(x); return bucket
print(add(1), add(2), add(3)) # [1] [1, 2] [1, 2, 3]  — shared across calls!
def add_fixed(x, bucket=None):
    if bucket is None: bucket = []
    bucket.append(x); return bucket
print(add_fixed(1), add_fixed(2))  # [1] [1]  — fresh each call
```

**Verified output:** `[1] [1, 2] [1, 2, 3]` then `[1] [1]`. **Cause:** the default object is evaluated once when the function is _defined_ and shared by every call that doesn't pass its own.

**(c) `await`-in-a-loop serial vs concurrent** — reuse Lab 4: `[await work(i) …]` is 0.52 s (serial), `gather` is 0.10 s (concurrent). **Cause:** `await` runs each coroutine to completion before the next; only scheduled tasks overlap their I/O waits.

**Self-check:** state each cause cold in one sentence. If you can't, re-encode that concept.

---

## Flashcard deck (import as `Q; A`, spaced repetition)

```
What frees most Python objects?; Reference counting (refcount hits 0), deterministically; cyclic GC only for cycles.
Why is getrefcount always +1?; The argument passed into it is itself a temporary reference.
a+b dispatches to?; type(a).__add__(a,b), then type(b).__radd__(b,a) if NotImplemented.
What does __slots__ prevent?; A per-instance __dict__ -> blocks arbitrary attribute injection (correctness+security).
Protocol vs ABC?; Structural (duck-typed, no inheritance) vs nominal (explicit subclass).
Do type hints execute at runtime?; No, unless a library (Pydantic/attrs) reads __annotations__.
Why is list[Cat] not a list[Animal]?; Mutable containers are invariant; the assignment is unsound.
await does what?; Runs a coroutine inline and yields at its I/O points on the single loop thread.
Serial vs concurrent await?; [await f(i)] serializes; gather/create_task overlaps the I/O waits.
TaskGroup availability?; Python 3.11+; use asyncio.gather on 3.10 and earlier.
Is asyncio parallel?; No -- concurrent on one thread; CPU-bound work blocks the loop.
Wheel vs sdist?; Prebuilt zip (no compiler) vs source built by the PEP 517 backend.
Why does the '' in sys.path matter?; It's the cwd, searched first -> a local file can shadow the stdlib.
Where do most pip install failures originate?; Building an sdist via the PEP 517 backend.
Optimize order?; Profile first (cProfile tottime / py-spy), then cut only the top line.
tottime vs cumtime?; Time inside the function alone vs including everything it calls.
How can native extensions beat the GIL?; They release it during compute (Py_BEGIN_ALLOW_THREADS / PyO3 allow_threads).
Small-int identity boundary?; CPython caches ints [-5, 256]; 'is' holds there, not beyond; '==' always by value.
Mutable default bug cause?; Default is created once at def time and shared across calls.
```

---

## Self-check questions

1. When does the cyclic GC actually do work?
2. Why is a mutable default argument dangerous?
3. What makes `Protocol` "structural"?
4. Why can `asyncio` still hang on CPU work?
5. Where do most `pip install` failures originate?
6. Your profiler blames a function you were sure was fast. What do you do?

**Answers.**

1. Only to break reference cycles that refcounting can't free; it runs periodically, not on every deallocation.
2. The default object is created once at definition time and shared across every call that doesn't supply its own — mutations persist.
3. It matches by _shape_ (the methods present), not by inheritance; a class satisfies it without subclassing.
4. CPU-bound code never reaches an `await`, so it never yields — the single event-loop thread is blocked. Offload to a process pool.
5. Building an sdist via the PEP 517 backend (missing headers, wrong compiler, absent build requires).
6. Trust the measurement: optimize _that_ top `tottime` line, re-profile to confirm the win, and ignore your prior intuition.

---

## References

_Fluent Python 2e_ (Ramalho) · _CPython Internals_ (Shaw) · _Robust Python_ (Viafore) · _High Performance Python_ (Gorelick & Ozsvald) · packaging.python.org · docs.python.org — `dis`, `gc`, `asyncio`, `importlib`, `typing` · PEPs 517/518/544/621/660 · PyO3 & maturin guides.

## Connections

Rests on **Tier 0** (the eval loop _is_ the machine model; the GIL rules come from there). **Performance/FFI → Tier 2** (PyO3/Rust extensions, ABI3 wheels, cross-compilation). **Type discipline → Tier 3** (types as a lightweight verification tool over AI-generated code). **Packaging internals** are the Python-side mirror of conda's build/host/run split.

---

- **Lesson →** Below-the-waterline Python turns "weird behavior" into predictable mechanism: identity, async serialization, and install failures stop being magic once you can name the small-int cache, the single event loop, and the PEP 517 backend. That naming ability is the durable, AI-resistant skill — it's how you verify, rather than trust, the surface Python an AI writes.
- **For future →** On any resolver/import error, print `sys.path` and check the build backend _before_ guessing; on any async slowness, ask "am I awaiting in a loop instead of gathering?"; on any perf complaint, run `cProfile` before touching code.
- **Automate it →** `conda-helpers/perf/profile_top.py` — run a script under `cProfile` and print only the top-N `tottime` lines (plus optional `py-spy` attach by PID), so "profile first" is one command. Pair with `conda-helpers/packaging/backend_probe.py` — read a package's `pyproject.toml` and report its build backend + whether a C/Rust compiler is needed in conda `build:`.
- **Watch out for →** optimizing before profiling; treating async as parallelism; using `asyncio.TaskGroup` in code that must run on Python 3.10; comparing objects with `is` when you mean `==`; and mutable default arguments.
- **Post-mortem →** For each surprising behavior, log which dunder / GC / import / async fact explained it. Over time the log becomes a "Python surprises" pattern library that turns the next weird bug into an instant lookup.

**Docs →** Store this as `conda-helpers/docs/learning/python-swe/02-tier1-deep-python.md`, with the runnable labs in `conda-helpers/labs/tier1/` (`internals.py`, `gc_cycle.py`, `datamodel.py`, `slots.py`, `protocol.py`, `async_serial_vs_concurrent.py`, `slow.py`, `surprise_identity.py`) so "predict → run → explain" stays one command away.

**Utility improvement →** Add `conda-helpers/packaging/backend_probe.py` (Concept 5, highest leverage): given a source tree or sdist, parse `pyproject.toml`'s `[build-system]` and `[project]`, print the backend (`setuptools`/`hatchling`/`maturin`/`scikit-build-core`), the `build-requires`, and a verdict — `NEEDS: {{ compiler('c') }}` / `NEEDS: {{ compiler('rust') }}` / `pure-python` — so you know a conda recipe's `build:` requirements _before_ the first failed build. Single-purpose, stdlib-plus-`tomli`, callable from any recipe's pre-flight check.

Next: `03-tier2-moat-builds-rust.md`.
