---
type: Reference
title: Tier 0 — Fundamentals That Never Rot
description: 'Why → this is a _lab manual_, not a reference. Every concept follows one loop: predict → run → explain the gap. Reading it passively teaches almost nothing; the retention comes fro.'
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

# Tier 0 — Fundamentals That Never Rot

> Priority: **P0** · Time: **~40h** · Prereqs: **none** · Iceberg: **durable base** (AI-resistant; this is the verification layer under everything AI generates).
>
> **Objective:** build a _mechanical_ mental model of the machine so you can reason from first principles and verify any higher-level claim — including code an AI hands you.
>
> **Mnemonic:** _My Old Compiler Never Drops Chunks_ → **M**achine · **O**S · **C**ompilers/linkers · **N**etworking · **D**ata structures · **C**oncurrency.

---

## How to use this file (read once)

**Why → this is a _lab manual_, not a reference.** Every concept follows one loop: **predict → run → explain the gap**. Reading it passively teaches almost nothing; the retention comes from writing your prediction down _before_ you run the lab, then reconciling the surprise. (Applied Methodology #1: Code-Read-Predict-Execute.)

Each concept has the same seven parts, so you always know where to look:

1. **Idea** — the one-sentence claim.
2. **Mechanism** — how it actually works, one layer down.
3. **Lab** — a runnable snippet with a _verified_ expected output. Predict first.
4. **Verify** — how to confirm the result on _your_ machine.
5. **Misconception ↔ Correct** — the wrong model most people carry, and the fix.
6. **Packaging hook** — where this bites you in conda-build specifically.
7. **Hook / mnemonic** — the sticky phrase for recall.

All lab outputs below were captured on a real run (Linux aarch64, CPython 3.10, gcc 11). **Your numbers will differ — the _ratios_ and _directions_ are the lesson, not the absolute times.**

### The 6-concept map (sketch this from memory before you start)

```
        SOURCE                                          OUTPUT
          │                                               ▲
          ▼                                               │
   ┌─────────────┐   objects+symbols   ┌──────────────┐   │  write() syscall
   │  COMPILER   │────────────────────▶│    LINKER    │   │
   └─────────────┘                     └──────┬───────┘   │
                                              │ .so / RPATH
                                              ▼
   ┌───────────────────────────────────────────────────────────────┐
   │  MACHINE: stack (LIFO frames) · heap (warehouse) · cache lines  │
   │  ─────────────────────────────────────────────────────────────  │
   │  OS: processes (houses) · threads (roommates) · scheduler · fds │
   │  ─────────────────────────────────────────────────────────────  │
   │  CONCURRency: interleaving → races; PARALLELism → cores         │
   └───────────────────────────────────────────────────────────────┘
                                              │ socket (an fd)
                                              ▼
                                     NETWORKING: DNS → TCP → TLS → HTTP
```

One factory: source enters (Compiler) → stored in bins (Machine/memory) → workers scheduled by a foreman (OS + Concurrency) → goods ship over roads (Networking) → arranged on shelves (Data structures).

### Why this tier matters (the payoff)

Every build failure, race condition, and mystery slowdown resolves to something on this page — and **none of it rots**. A `libstdc++` version mismatch in 2015 fails for the same reason it does today. Once conda-build, the linker, and the network stop being black boxes, you stop _guessing_ at fixes and start _predicting_ them. That prediction ability is exactly the durable, AI-resistant skill: an AI can generate a `build.sh`, but only you can look at `ldd` output and know _why_ it will fail to load on the target.

---

## Concept 1 — How a program runs (Machine)

**Idea.** A running program is bytes in a virtual address space: a **stack** (automatic, LIFO call frames), a **heap** (explicit dynamic allocation), and a CPU that reads memory in 64-byte **cache lines**, so _sequential_ access is far cheaper than _random_ access even when the algorithm is identical.

**Mechanism (one layer down).**

1. **Virtual memory.** The CPU never sees physical RAM directly. Each process gets a flat _virtual_ address space (e.g. `0x0` … `0x7fff…`). The OS + MMU translate virtual pages (typically 4 KiB) to physical frames via page tables, filling the TLB (a cache of translations). A page fault means "this virtual page isn't resident yet" — the OS maps it, possibly from disk. This is why a process can `mmap` a file larger than RAM.
2. **Stack vs heap.** The stack grows _down_ from high addresses; each function call pushes a frame (return address, saved registers, locals) and popping is automatic on return — O(1), no bookkeeping. The heap is a separate region you allocate from explicitly (`malloc`/CPython's `obmalloc`); freeing is your job (or the GC's). Stack overflow = too-deep recursion; heap fragmentation = many small allocs/frees leaving unusable gaps.
3. **Cache hierarchy.** L1 (~1 ns) → L2 → L3 → DRAM (~100 ns): a ~100× cliff. The CPU fetches a whole 64-byte line on every miss. Walk memory sequentially and each miss "pre-pays" for the next 15 ints; jump around and every access can miss. This is _locality_, and it dominates real-world performance far more than big-O for hot loops.

### Lab 1a — Feel the cache (pure Python)

**Predict:** how much slower is column-major than row-major traversal of a 2-D list?

```python
# conda-helpers/labs/tier0/cache_python.py  — run: python3 cache_python.py
import time
N = 1200
m = [[0]*N for _ in range(N)]

t = time.perf_counter()
for i in range(N):
    for j in range(N): m[i][j] += 1          # row-major: inner index moves fastest
rows = time.perf_counter() - t

t = time.perf_counter()
for j in range(N):
    for i in range(N): m[i][j] += 1          # column-major: jumps N elements each step
cols = time.perf_counter() - t
print(f"rows {rows:.3f}s  cols {cols:.3f}s  ratio {cols/rows:.2f}x")
```

**Verified output:** `rows 0.055s cols 0.067s ratio 1.22x`

**The surprise — and the deeper lesson.** Only **1.2×**? In pure Python a `list` of `list`s is an array of _pointers_ to boxed `int` objects scattered across the heap, and the CPython interpreter overhead (bytecode dispatch, refcount updates) swamps the memory-access difference. **Python hides the cache.** To _see_ the effect you must remove the interpreter from the hot loop.

### Lab 1b — Feel the cache (C, where it's real)

```c
/* conda-helpers/labs/tier0/cache.c  — build: gcc -O2 cache.c -o cache && ./cache */
#include <stdio.h>
#include <time.h>
#define N 4096
static int m[N][N];
static double now(void){ struct timespec t; clock_gettime(CLOCK_MONOTONIC,&t);
                         return t.tv_sec + t.tv_nsec/1e9; }
int main(void){
    double a = now();
    for(int i=0;i<N;i++) for(int j=0;j<N;j++) m[i][j]++;   /* sequential  */
    double rows = now()-a;
    a = now();
    for(int j=0;j<N;j++) for(int i=0;i<N;i++) m[i][j]++;   /* strided     */
    double cols = now()-a;
    printf("rows %.3fs  cols %.3fs  ratio %.1fx\n", rows, cols, cols/rows);
    return 0;
}
```

**Verified output:** `rows 0.019s cols 0.200s ratio 10.3x` (at `-O2`; `6.9x` at `-O0`).

**Verify → run both.** Confirm pure Python is ~1–1.5× and C is ~7–11×. If C shows ~1×, your `N` is too small to overflow L2 — raise it. This single pair of runs _proves_ that "same big-O, 10× apart" is real and lives below the language.

||Pure Python (Lab 1a)|C `-O2` (Lab 1b)|
|---|---|---|
|Row-major vs column-major|~1.2×|~10×|
|Why|interpreter overhead dominates|raw loads; cache misses dominate|
|Takeaway|Python _masks_ locality|locality is a first-order cost in native code|

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"Memory is uniform-speed RAM."|There's a ~100× L1→DRAM cliff; access _pattern_ decides which you pay.|
|"Same big-O ⇒ same speed."|Constant factors from locality routinely differ 10×.|
|"Python is slow, so cache doesn't matter to me."|It matters the moment you drop into NumPy/C extensions — exactly where conda packages spend time.|

**Packaging hook.** When a NumPy-linked package benchmarks 3× slower on one platform, the cause is often the BLAS it linked against (`openblas` vs `mkl` vs a generic reference BLAS) and _its_ cache/SIMD tuning — not your recipe's Python. Knowing the cache exists tells you to check `numpy.show_config()` and the linked BLAS before touching `build.sh`.

**Hook.** _"Stack = plates you stack and pop; Heap = a warehouse you rent. Cache = the CPU reads a whole shelf even when you wanted one box."_

---

## Concept 2 — Operating systems (OS)

**Idea.** A **process** owns an address space; **threads** inside it share that space (hence data races). The **scheduler** time-slices threads onto cores; every switch saves/restores registers. In Unix, _everything is a file descriptor_ — files, sockets, pipes are all small integers into a per-process table.

**Mechanism.**

1. **Process = isolation boundary.** Its own virtual address space, fd table, and signal handlers. `fork()` clones the calling process (copy-on-write pages); `exec()` replaces the image with a new program. The shell runs a command by `fork` + `exec` (this is the entire "how does `python hello.py` start" story).
2. **Thread = scheduling unit sharing memory.** Cheaper to create than a process, but a bug in one thread can corrupt shared state for all. A **context switch** (save registers → pick next runnable thread → restore) costs ~1–10 µs and trashes cache locality — a hidden reason "more threads" can go _slower_.
3. **File descriptors.** `0/1/2` = stdin/stdout/stderr. `open`, `socket`, `pipe` return the next free integer. This uniformity is why you can `select`/`poll`/`epoll` over files _and_ sockets with one API — the backbone of async I/O (Concept 6).
4. **Signals.** Asynchronous notifications (`SIGINT` from Ctrl-C, `SIGKILL`, `SIGSEGV`). A conda-build that dies with "Killed" and no traceback was almost always `SIGKILL` from the OOM killer — a _memory_ problem, not a Python one.

### Lab 2 — Inspect a live process

```python
# conda-helpers/labs/tier0/os_introspect.py
import os
print("pid", os.getpid(), "| cores visible", os.cpu_count())
```

**Verified output:** `pid 5 | cores visible 4`

Then, in a shell (Linux), watch its memory split into resident (physical) vs virtual:

```bash
ps -o pid,rss,vsz,comm -p $(pgrep -n python3)   # RSS = physical KiB, VSZ = virtual KiB
cat /proc/$(pgrep -n python3)/limits | grep -i 'open files'   # your fd ceiling
```

**Verify.** `VSZ` is always ≥ `RSS`: virtual space is reserved lazily, physical frames are backed on first touch. If a build's `RSS` climbs toward total RAM and then the process dies "Killed", that's the OOM killer — cap parallelism (`CPU_COUNT`, `-j`) rather than chasing a phantom Python bug.

**Misconception ↔ Correct.**

| Misconception                      | Correct                                                                                             |
| ---------------------------------- | --------------------------------------------------------------------------------------------------- |
| "More threads ⇒ faster."           | For CPU-bound Python the GIL serializes them (Concept 6); switches add cache/scheduler cost.        |
| "`Killed` is a Python crash."      | Usually `SIGKILL` from the OOM killer — a resource limit, seen in `dmesg`, not a traceback.         |
| "`cpu_count()` = cores I may use." | In a container/CI it's often the _host_ count, not your cgroup quota — over-parallelizing thrashes. |

**Packaging hook.** conda-build parallelism (`make -j`, `CPU_COUNT`, `cargo`'s job count) should track your cgroup CPU/memory _quota_, not `os.cpu_count()`. On CI, reading `/sys/fs/cgroup/.../cpu.max` (or `sched_getaffinity`) is the correct source. Over-subscription is a top cause of flaky OOM-killed builds.

**Hook.** _"Process = house; Thread = roommate. Roommates share the fridge (memory) — that's why they fight (races)."_

---

## Concept 3 — Compilers, linkers, loaders

**Idea.** Source → tokens → AST → IR → machine code produces object files full of _unresolved symbols_ (IOUs). The **linker** resolves them: **static** linking copies the code in; **dynamic** linking leaves an IOU resolved at _load_ time via `RPATH`/`RUNPATH`. **This is where most conda build _and load_ failures live.**

**Mechanism.**

1. **Compile.** Each `.c`/`.cpp` becomes a `.o` with a symbol table: _defined_ symbols (functions it provides) and _undefined_ symbols (functions it calls but doesn't define — `printf`, `PyList_New`).
2. **Link.** The linker matches every undefined symbol to a definition. Static (`.a`): copy the machine code into the binary — self-contained, larger, no runtime dependency. Dynamic (`.so`/`.dylib`): record "needs `libfoo.so.1`" and resolve at load. The dynamic linker (`ld.so`) searches, in order: `RPATH` → `LD_LIBRARY_PATH` → `RUNPATH` → default cache (`ldconfig`). conda relocates `RPATH` at install time so packages find libs inside the env prefix.
3. **ABI (Application Binary Interface).** The binary-level contract: struct layouts, symbol names/mangling, calling convention, and _versioned_ symbols (`GLIBC_2.34`, `libstdc++`'s `CXXABI_*`). "Compiles" ≠ "runs": a binary built against `glibc 2.34` fails to _load_ on a host with `glibc 2.28` because the versioned symbol simply isn't there.

### Lab 3 — Read a binary's real dependencies

```bash
# Linux
ldd $(which python3)
# macOS (equivalent)
otool -L $(which python3)
```

**Verified output (Linux aarch64):**

```
linux-vdso.so.1
libm.so.6   => /lib/aarch64-linux-gnu/libm.so.6
libexpat.so.1 => /lib/aarch64-linux-gnu/libexpat.so.1
libz.so.1   => /lib/aarch64-linux-gnu/libz.so.1
libc.so.6   => /lib/aarch64-linux-gnu/libc.so.6
/lib/ld-linux-aarch64.so.1
```

**Verify → this list _is_ your runtime contract.** Every line is a `.so` that must exist, be found, and export the right versioned symbols on the _target_ machine. A `=> not found` line is your bug, pre-diagnosed. To see the glibc floor a binary demands:

```bash
objdump -T $(which python3) | grep -o 'GLIBC_[0-9.]*' | sort -Vu | tail -3
```

If the highest is `GLIBC_2.34`, the package cannot load on anything older — this is exactly why conda-forge pins a `{{ compiler('c') }}` + a `sysroot`/`glibc` floor.

**Static vs dynamic — the decision.**

||Static (`.a`)|Dynamic (`.so`/`.dylib`)|
|---|---|---|
|Binary size|larger (code copied in)|smaller|
|Runtime dep|none|must find lib at load|
|Security patch to lib|rebuild everything|replace one `.so`|
|conda default|rare|**standard** (relocatable `RPATH`)|
|Fails when|link time (missing `.a`)|**load time** (missing/mismatched `.so`)|

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"It compiled, so it runs anywhere."|A missing/mismatched `.so` or too-new `glibc` fails at **load**, not compile.|
|"Runtime deps = my `run:` list."|The truth is in `ldd`/`otool -L`; a lib linked but not in `run:` = works on the build box, breaks for users (under-linking).|
|"More `run:` deps is safer."|_Over_-linking pulls libs you don't use into every install — bloat and CVE surface. Match `run:` to actual `ldd` needs.|

**Packaging hook.** The recipe rule this generates: build/host/run split follows the timeline — `build:` = tools that run on the _build_ machine (compilers), `host:` = libs you _link against_ (headers + `.so`), `run:` = libs present at _load_ (usually the `host` libs' run exports). When a build passes but users hit `ImportError: libX.so.1: cannot open shared object file`, run `ldd` on the built `.so` inside the work dir: the missing line names the `host`/`run` dependency you omitted.

**Hook.** _"The compiler writes IOUs (undefined symbols); the linker pays them — statically with cash, dynamically with a promise (`RPATH`) it keeps at load time."_

---

## Concept 4 — Networking

**Idea.** A network request is a stack of handshakes: **DNS** resolves a name to an IP, **TCP** opens a reliable ordered byte stream via a 3-way handshake, **TLS** layers key exchange + certificate checks on top, then **HTTP** rides inside. A "hung download" can fail at _any_ of those layers — rarely just "the server."

**Mechanism.**

1. **DNS first.** `pypi.org` → IP via a recursive resolver (cached at OS/router). A slow or failing resolver looks exactly like a slow server. This is layer zero and the most-forgotten failure point.
2. **TCP handshake.** SYN → SYN-ACK → ACK establishes sequence numbers; thereafter TCP guarantees _ordered, reliable_ delivery by ACKing bytes and retransmitting losses. **Congestion control** (slow-start, cwnd) ramps throughput up and backs off on loss — why the first second of a transfer is slow, and why a lossy link crawls.
3. **TLS handshake.** Negotiates cipher, exchanges keys, validates the server certificate chain (expiry, hostname, trusted CA). TLS 1.3 cut this to ~1 round trip. A build that fails with `CERTIFICATE_VERIFY_FAILED` is a _cert-store_ problem (missing `ca-certificates`), not a code bug — a classic conda pitfall in minimal images.
4. **HTTP/1.1 vs 2 vs 3.** 1.1 = one request per connection at a time (head-of-line blocking). HTTP/2 multiplexes streams over one TCP connection. HTTP/3 runs over QUIC/UDP to dodge TCP-level head-of-line blocking. For packaging you mostly care that a stalled index fetch has _many_ possible layers.

### Lab 4 — Watch the layers (network required)

```bash
# 1. DNS only
python3 -c "import socket; print(socket.gethostbyname('pypi.org'))"
# 2. TCP + TLS + HTTP, verbosely — read the handshake lines
curl -v https://pypi.org 2>&1 | grep -Ei 'trying|connected|tls|http/|subject|expire' | head
```

**Note on the sandbox.** In a network-restricted environment the DNS line fails with `[Errno -3] Temporary failure in name resolution` — which is itself the lesson: **layer-zero (DNS) failed, and every higher layer would inherit it.** Run these on a networked machine to see resolution → connect → TLS → HTTP in order.

**Verify → localize the failure by layer.** If Lab 4 step 1 fails, it's DNS — every download will "hang" and no HTTP fix helps. If step 1 works but `curl` stalls at `Connected`, it's TLS/cert. If TLS completes but the transfer is glacial, it's congestion/throughput. Diagnosing _which layer_ first turns "the mirror is down" guesswork into a directed fix.

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"A hung download is the server's fault."|Could be DNS, a TCP retransmit storm, an expired cert, or a missing client-side timeout.|
|"TLS errors mean the site is compromised."|Usually a missing/old CA bundle on _your_ side — install/point to `ca-certificates`.|
|"HTTP/2 is always faster."|Over one lossy TCP connection, HTTP/2's single stream suffers TCP head-of-line blocking; HTTP/3 fixes that, not HTTP/2.|

**Packaging hook.** Flaky conda/pip fetches in CI are usually DNS or TLS, not the index. Two durable fixes: (1) ensure `ca-certificates` is present and `SSL_CERT_FILE`/`REQUESTS_CA_BUNDLE` point at it; (2) always set client timeouts + retries so a stalled TCP connection _fails fast_ instead of hanging the whole build. "No client timeout" is the single most common cause of a build that hangs forever on a network blip.

**Hook.** _"SYN, SYN-ACK, ACK = knock, knock-back, come in. DNS is finding the house first — check that before you blame the door."_

---

## Concept 5 — Data structures, algorithms, complexity

**Idea.** Big-O in _time and space_ is a judgment tool, not an interview trick: a hash map (`dict`/`set`) gives ~O(1) membership vs a list's O(n) scan; `list.append` is _amortized_ O(1) via geometric growth; and cache-friendliness (Concept 1) can beat a "better" big-O on small n.

**Mechanism.**

1. **Hashing.** `dict`/`set` compute `hash(key)` → bucket index → O(1) average lookup (O(n) worst case under adversarial collisions). A `list`'s `in` walks every element: O(n).
2. **Amortized append.** CPython over-allocates a `list`'s backing array by a growth factor, so most appends are O(1) and the occasional resize (copy all n) averages out to O(1). Watch the capacity jumps below.
3. **Space matters too.** A `set` of 100k ints costs far more memory than the `list` — the O(1) lookup is bought with space. On >1M items, a `deque`, generator, or `array` may beat both. (This is the SAF/BSSN trade: pick the structure that fits _this_ n and access pattern, not the theoretically fanciest.)

### Lab 5a — Membership: list vs set

```python
# conda-helpers/labs/tier0/membership.py
import timeit
big = list(range(100_000)); s = set(big)
print("list", timeit.timeit(lambda: 99_999 in big, number=100))
print("set ", timeit.timeit(lambda: 99_999 in s,   number=100))
```

**Verified output:**

```
list 0.02526
set  0.000004
```

That's a **~6700×** difference for the _same_ task. The list scans ~100k elements each call; the set hashes once.

### Lab 5b — See amortized growth

```python
# conda-helpers/labs/tier0/amortized.py
import sys
for n in [0, 1, 2, 4, 8, 16, 17]:
    print(n, sys.getsizeof([0]*n))
```

**Verified output:** `0→56 1→64 2→72 4→88 8→120 16→184 17→192` bytes. The struct header is fixed; capacity grows in jumps, so a stream of appends rarely reallocates — that's the amortized O(1) made visible.

**Verify → prove it yourself.** Change `99_999 in big` to `0 in big` (best case, front of list). The list time _collapses_ because it finds the element immediately — proving `in` on a list is position-dependent O(n), while the set is flat regardless.

|Operation|`list`|`set`/`dict`|`deque`|
|---|---|---|---|
|Membership `x in c`|O(n)|**O(1)** avg|O(n)|
|Index `c[i]`|O(1)|—|O(1) ends, O(n) middle|
|Append end|amortized O(1)|O(1) add|O(1)|
|Pop front|**O(n)**|—|**O(1)**|
|Memory / element|low|higher|low|

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"`in` is cheap."|O(n) on a `list`, O(1) on `set`/`dict`. Repeated membership on a list is a classic accidental O(n²).|
|"Always use the O(1) structure."|For tiny n or one-shot lookups, a list's locality + zero hashing can win; measure.|
|"`list.append` sometimes O(n) ⇒ appends are slow."|_Amortized_ O(1); the rare resize is paid off across all the cheap appends.|

**Packaging hook.** Dependency resolution and "is this package already processed?" checks over thousands of feedstocks are the real-world version of Lab 5a. Building a `visited` **set** of package names (not a list) turns an O(n²) sweep across a feedstock family into O(n). The same instinct — reach for a set/dict on repeated membership — is what keeps mass-version-bump tooling fast.

**Hook.** _"Need membership? Reach for a set. Appending a lot? The list already over-bought the shelf."_

---

## Concept 6 — Concurrency theory

**Idea.** **Concurrency** is _dealing with_ many things (interleaving on possibly one core); **parallelism** is _doing_ many at once (multiple cores). Shared mutable state + interleaving = **races**; circular lock-waiting = **deadlock**. In CPython the **GIL** lets only one thread execute bytecode at a time — so threads help I/O-bound work but _not_ CPU-bound work, and the GIL narrows but does **not** eliminate races.

**Mechanism.**

1. **Interleaving vs simultaneity.** With one core, the scheduler slices time so tasks _appear_ concurrent. With many cores, they truly run in parallel. A program can be concurrent without being parallel (async on one core) and parallel without shared-state races (separate processes).
2. **The GIL.** CPython protects its internal state with one global lock; a thread holds it to run bytecode and releases it every `sys.getswitchinterval()` (default 5 ms) _and_ during blocking I/O. So: I/O-bound threads overlap nicely (they release the GIL while waiting); CPU-bound threads take turns and don't speed up. `multiprocessing` (separate interpreters, separate GILs) is the escape hatch for CPU work.
3. **Races.** The GIL makes a _single_ bytecode atomic, but your `counter += 1` is _three_ bytecodes (LOAD, ADD, STORE). A thread switch between LOAD and STORE loses the update. The window is narrow, so the race is _intermittent_ — the worst kind of bug.
4. **Deadlock.** Thread A holds lock 1 waiting for lock 2; thread B holds lock 2 waiting for lock 1. Prevent by always acquiring locks in a fixed global order.

### Lab 6a — Prove threads don't speed up CPU-bound Python

```python
# conda-helpers/labs/tier0/gil_cpu.py
import time, threading
def work():
    x = 0
    for _ in range(5_000_000): x += 1
t = time.perf_counter(); work(); work(); serial = time.perf_counter() - t
t = time.perf_counter()
ts = [threading.Thread(target=work) for _ in range(2)]
[x.start() for x in ts]; [x.join() for x in ts]
threaded = time.perf_counter() - t
print(f"serial {serial:.3f}s  threaded {threaded:.3f}s  speedup {serial/threaded:.2f}x")
```

**Verified output:** `serial 0.136s threaded 0.129s speedup 1.06x` — **no speedup.** The GIL serialized the two CPU-bound threads. Swap `threading.Thread` for `multiprocessing.Process` and the speedup approaches ~2× on 2+ cores, because each process has its own GIL.

### Lab 6b — Make the race visible, then fix it

The int race is _intermittent_ on modern CPython because the read→write window is tiny. To see it reliably, widen the window with `time.sleep(0)`, which forces a GIL handoff exactly between read and write:

```python
# conda-helpers/labs/tier0/race.py
import threading, time

c = [0]
def bump():
    for _ in range(500):
        t = c[0]        # read
        time.sleep(0)   # yield the GIL -> another thread runs INSIDE the window
        c[0] = t + 1    # write, based on a now-stale t
ts = [threading.Thread(target=bump) for _ in range(8)]
[x.start() for x in ts]; [x.join() for x in ts]
print("unsynchronized:", c[0], "expected", 8*500, "-> lost:", 8*500 - c[0])

c = [0]; lock = threading.Lock()
def bump_locked():
    for _ in range(500):
        with lock:                       # whole read-modify-write is now atomic
            t = c[0]; time.sleep(0); c[0] = t + 1
ts = [threading.Thread(target=bump_locked) for _ in range(8)]
[x.start() for x in ts]; [x.join() for x in ts]
print("with Lock:      ", c[0], "expected", 8*500)
```

**Verified output:**

```
unsynchronized: 762 expected 4000 -> lost: 3238
with Lock:       4000 expected 4000
```

**Verify → the honest lesson.** Without `time.sleep(0)`, this same code often prints the _correct_ 4000 — the race hides. That intermittency _is_ the point: **a passing run does not prove thread-safety.** The `Lock` makes the read-modify-write atomic and the result becomes deterministic. Remove the lock and re-run several times to feel the non-determinism.

|Task type|Right tool|Why|
|---|---|---|
|CPU-bound (compile, hash, crunch)|`ProcessPoolExecutor` / `multiprocessing`|separate GILs → real parallelism|
|I/O-bound, few conns (files, subprocess)|`ThreadPoolExecutor` (5–10)|threads release the GIL while blocked|
|I/O-bound, many conns (HTTP to PyPI)|`asyncio` + `httpx`/`aiohttp`|one thread, thousands of in-flight awaits|
|Order-dependent (patches, dep solving)|**sequential**|correctness > speed; don't parallelize|

**Misconception ↔ Correct.**

|Misconception|Correct|
|---|---|
|"The GIL means no races."|It protects _single_ bytecodes, not your multi-step logic. `+=` still races.|
|"Concurrency = parallelism."|Concurrency is interleaving (one juggler); parallelism is simultaneity (two jugglers).|
|"It passed once, so it's thread-safe."|Races are intermittent; a green run proves nothing. Reason about the interleaving or lock it.|
|"Threads always help."|Only for I/O-bound work in CPython; CPU-bound needs processes.|

**Packaging hook.** This maps directly onto your concurrency-selection rules: parse many `meta.yaml` files with a `ThreadPoolExecutor` (I/O-bound), compile/extract with a `ProcessPoolExecutor` (CPU-bound, dodges the GIL), fetch PyPI metadata with `asyncio` + a rate-limiting semaphore, and keep patch application + dependency solving **sequential** (order-dependent). Getting this wrong is either slow (threads on CPU work) or corrupt (parallel order-dependent steps).

**Hook.** _"Concurrency = one juggler switching fast; parallelism = two jugglers. The GIL hands the one juggler's baton over every few milliseconds — and drops your update if it hands off mid-throw."_

---

## Deliberate-practice lab — "trace a `python hello.py`" (90 min)

**Applied Methodology #7 (Project-Based) + #1 (Predict-Execute).** Goal: write **one page** tracing what happens from shell to output, touching all six concepts. Predict each step, then confirm with the command.

1. **Shell (OS §2):** the shell `fork()`s a child, which `exec()`s `python3`. Confirm the fork/exec pair with `strace -f -e trace=execve python3 hello.py 2>&1 | head`.
2. **Loader (Compilers §3):** `ld.so` maps the interpreter + its `.so`s into the address space. Confirm the list with `ldd $(which python3)`.
3. **Interpreter (feeds Tier 1):** CPython reads the file, compiles to bytecode (`python3 -c "import dis,marshal; dis.dis(compile(open('hello.py').read(),'hello.py','exec'))"`), runs the eval loop.
4. **Output (OS §2):** `print` becomes a `write(1, ...)` syscall. Confirm with `strace -e trace=write python3 hello.py 2>&1 | grep hello`.
5. **Memory (Machine §1):** sketch the stack (call frames for `main`→`print`) and heap (the interpreter's objects, the string). Note the fd table: `0/1/2`.
6. **Network (Networking §4):** _only_ if `hello.py` opens a socket — otherwise there is none. Note its absence deliberately; not every program touches every layer.

**Self-check (cold recall — no notes):** name **one syscall**, **one linker term**, and **one cache fact** you used above. If you can't, re-encode that concept before moving on. (Applied Methodology: Retrieval Practice + Feynman.)

---

## Flashcard deck (import as `Q; A`, spaced repetition)

```
Stack vs heap?; Stack = LIFO call frames/locals (auto free); heap = explicit dynamic allocation.
Why is sequential array access fast?; CPU loads 64-byte cache lines; locality -> fewer misses.
Why does the pure-Python cache demo show only ~1.2x?; Interpreter overhead + pointer-boxed ints mask locality; C shows ~10x.
Process vs thread?; Process owns an address space; threads share one (-> data races).
What is a context switch and its hidden cost?; Save/restore registers to swap threads; ~us cost + trashed cache locality.
Why does a conda build die "Killed" with no traceback?; SIGKILL from the OOM killer; a memory limit, seen in dmesg.
fork vs exec?; fork clones the process (COW); exec replaces its image with a new program.
Static vs dynamic linking?; Static copies code in (link-time fail); dynamic resolves .so at load via RPATH (load-time fail).
What does ldd / otool -L show?; The shared-library runtime contract a binary must satisfy on the target.
Why can code compile but fail to load?; Missing/mismatched .so or too-new glibc versioned symbol, resolved at load.
Under- vs over-linking?; Under = linked lib missing from run: (breaks for users); over = unused libs bloat + CVE surface.
DNS/TCP/TLS/HTTP order?; Resolve name -> 3-way TCP handshake -> TLS key+cert -> HTTP inside.
TCP handshake steps?; SYN, SYN-ACK, ACK.
A hung download that isn't the server?; DNS failure, TCP retransmit/congestion, expired cert, or no client timeout.
Membership on list vs set cost?; List O(n) scan; set/dict O(1) hash (verified ~6700x here).
Why is list.append amortized O(1)?; Geometric over-allocation; rare O(n) resize averaged across cheap appends.
Concurrency vs parallelism?; Interleaving (deal with many) vs simultaneous execution (do many).
Does the GIL prevent all races?; No -- only single bytecodes; multi-step logic (+=) still races intermittently.
Threads help which workloads in CPython?; I/O-bound (GIL released while blocked); NOT CPU-bound (use processes).
Why did the race demo need time.sleep(0)?; To force a GIL handoff inside the read->write window so lost updates appear.
```

---

## Self-check questions

1. Why can code compile but fail to _load_?
2. When do threads **not** speed up Python, and what do you use instead?
3. What is a cache line, and why did the pure-Python demo hide its effect?
4. Give one cause of a "hung" HTTP request that is **not** the server.
5. Why prefer a `set` for repeated membership tests, and when might a `list` still win?
6. Your `+=` counter printed the correct total across threads. Does that prove it's thread-safe? Why/why not?

**Answers.**

1. A missing/mismatched shared lib or a too-new `glibc` versioned symbol is resolved at **load** time, not compile time.
2. CPU-bound work — the GIL serializes threads; use `multiprocessing`/`ProcessPoolExecutor` for separate GILs.
3. A 64-byte block fetched together; sequential access reuses it. Pure Python's interpreter overhead and pointer-boxed ints swamp the difference — you must drop to C/NumPy to see ~10×.
4. DNS resolution failure, TCP retransmit/congestion, an expired/untrusted cert, or a missing client-side timeout.
5. `set` membership is O(1) hashing vs O(n) scan; for tiny n or one-shot lookups a `list`'s locality and zero hashing overhead can win — measure.
6. **No.** Races are intermittent; the GIL just made the losing interleaving rare this run. A green run proves nothing — reason about the interleaving or hold a `Lock`.

---

## References

CS:APP (Bryant & O'Hallaron) · OSTEP — ostep.org · _Crafting Interpreters_ — craftinginterpreters.com · Kurose & Ross, _Computer Networking_ · `man 2 syscalls` · CPython dev guide (GIL) — docs.python.org/3/glossary.html#term-GIL · Ulrich Drepper, _What Every Programmer Should Know About Memory_.

## Connections

Feeds **Tier 1** (CPython internals — bytecode, eval loop, refcounting, async — sit on this machine model) and **Tier 2** (linking/ABI is packaging's core; `glibc`/`CXXABI` floors drive `{{ compiler() }}` and `sysroot` pins). Concurrency here → async internals in Tier 1; the GIL escape hatches → your conda concurrency-selection rules.

---

- **Lesson →** The layer _under_ Python explains most "impossible" bugs. Owning the machine/OS/linker/network model turns you from someone who _tries fixes_ into someone who _predicts them_ — and that verification ability is exactly the durable, AI-resistant skill: an AI can emit a `build.sh`, but only you can read `ldd` output and know why it won't load on the target.
- **For future →** Next time a build fails at _import_, run `ldd`/`otool -L` on the built `.so` **before** guessing; next time it hangs on a download, test DNS **before** blaming the mirror; next time threads don't speed things up, check whether the work is CPU-bound.
- **Automate it →** `conda-helpers/verify/ldd_audit.py` — dump and diff a wheel's/package's shared-lib deps and `glibc` floor across platforms, flagging under-linking (linked but absent from `run:`) and over-linking (present but unused). Add `conda-helpers/verify/oom_guard.py` to cap `-j`/`CPU_COUNT` from the cgroup quota instead of `os.cpu_count()`.
- **Watch out for →** Treating big-O as the whole story (measure cache/locality on hot paths); trusting a single green run of concurrent code (races are intermittent); using `os.cpu_count()` for build parallelism in a container (it's the host's count, not your quota).
- **Post-mortem →** For each load-time failure, log the one linker/ABI fact (`glibc` version, missing `.so`, wrong `RPATH`) that would have _predicted_ it. After a month, the log becomes a pattern library that turns future failures into instant diagnoses.

**Docs →** Store this as `conda-helpers/docs/learning/python-swe/01-tier0-fundamentals.md`. Keep the runnable labs beside it in `conda-helpers/labs/tier0/` (`cache_python.py`, `cache.c`, `os_introspect.py`, `membership.py`, `amortized.py`, `gil_cpu.py`, `race.py`) so "predict → run → explain" stays one command away.

**Utility improvement →** Add `conda-helpers/verify/ldd_audit.py` (Concept 3, highest leverage): given a built artifact, it walks `ldd`/`otool -L`, extracts the max `GLIBC_`/`CXXABI_` symbol version via `objdump -T`, and diffs the result against the recipe's `run:` list — printing `UNDER-LINKED: <lib> (in ldd, missing from run:)` and `GLIBC floor: 2.34 (target must be >=)`. It turns Concept 3's manual `ldd` reading into a reusable, single-purpose, minimal-dependency check you can call from any recipe's `test` phase.

Next: `02-tier1-deep-python.md`.
