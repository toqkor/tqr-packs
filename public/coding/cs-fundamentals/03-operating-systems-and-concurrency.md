---
type: Reference
title: Linux Operating Systems, Kernel Primitives & Concurrency
description: CFS/EEVDF scheduling, syscall traps and vDSO, futexes, VFS/inodes/O_NOFOLLOW, mmap, fork/exec/CoW, UDS, epoll/io_uring, and namespaces/cgroups v2.
tags: [cs, os, linux, concurrency, epoll, io_uring, futex, namespaces, cgroups]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-28T21:00:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-28T21:00:00Z" }
stale_after: "2027-05-28"
ccm_layer: L2
tqr_version: "2026.11.28"
---

# 03. Linux Operating Systems, Kernel Primitives & Concurrency

A server handling 100k connections rarely bottlenecks on CPU arithmetic; it bottlenecks on kernel-user mode switches, lock contention in `futex` wait queues, page-fault storms after `fork()`, or TOCTOU races on symlinks.

---

## 1. CPU Scheduling: CFS vs EEVDF

* **CFS (Completely Fair Scheduler, Linux <6.6):** Tracked `vruntime` (virtual runtime weighted by nice value) in a red-black tree, picking the task with the smallest `vruntime`. Heuristic latency hacks (`wakeup_preemption`) were needed for interactive tasks.
* **EEVDF (Earliest Eligible Virtual Deadline First, Linux 6.6+):** Replaces CFS heuristics with explicit **virtual deadlines** ($vd_i = ve_i + \text{slice}_i / w_i$). Tasks are eligible only when their virtual lag $\ge 0$, giving latency-sensitive workloads smaller slices without sacrificing proportional fairness.

---

## 2. Syscall Traps & vDSO

A `syscall` instruction switches ring 3 $\to$ ring 0, saves registers, runs kernel mitigations (Spectre/Meltdown/SRSO), and returns (~50–200+ ns).
* **vDSO (Virtual Dynamic Shared Object):** The kernel maps a read-only page of kernel-maintained data (e.g., monotonic clock base) into user space so `clock_gettime()`, `gettimeofday()`, and `getcpu()` run in ~5–15 ns with **zero ring transition**.
* **When NOT to Assume vDSO:** Container environments with custom seccomp filters or non-TSC clocksources (e.g., `acpi_pm` fallback) silently revert `clock_gettime()` to a real syscall.

---

## 3. Futexes (Fast Userspace Mutex)

A `pthread_mutex_t` or Go/Rust mutex does **not** enter the kernel on the uncontended path. It uses an atomic CAS (`0 -> 1`) in user space. Only on contention does it call `futex(FUTEX_WAIT)` to sleep in a kernel hash bucket, and `futex(FUTEX_WAKE)` on unlock when waiters exist.

```c
#include <stdatomic.h>
#include <linux/futex.h>
#include <sys/syscall.h>
#include <unistd.h>

// Minimal userspace fast-path + kernel slow-path concept (0=unlocked, 1=locked, 2=contended)
void futex_lock(_Atomic int *state) {
    int expected = 0;
    if (atomic_compare_exchange_strong(state, &expected, 1)) return;
    while (atomic_exchange(state, 2) != 0) {
        syscall(SYS_futex, state, FUTEX_WAIT, 2, NULL, NULL, 0);
    }
}
```

* **When NOT to Use Raw Futexes:** Application code (use `pthread_mutex_t` or `std::mutex` which handle PI-inheritance, robust lists, and spurious wakeups).

---

## 4. VFS, Inodes, File Descriptors & `O_NOFOLLOW`

Linux separates **directory entries (dentries)** (name $\to$ inode), **inodes** (metadata, permissions, block pointers), and **open file descriptions** (cursor offset, flags). An `fd` is a per-process integer pointing to an open file description.
* **Symlink TOCTOU Prevention:** Never `lstat(path)` then `open(path)`—an attacker can swap `path` for a symlink between calls. Pass `O_NOFOLLOW | O_CLOEXEC` to `openat(dir_fd, name, ...)` and validate `fstat(fd)`.

---

## 5. `mmap` (Memory-Mapped I/O & Anonymous Memory)

`mmap()` maps file pages or zero-filled anonymous pages directly into the process virtual address space via page tables, bypassing `read()`/`write()` kernel-to-user copies.
* **Page Faults:** Accessing an unmapped page triggers a minor fault (page in page cache) or major fault (disk read).
* **When NOT to Use `mmap`:** Error-sensitive storage engines on corruptible media (`SIGBUS` crashes the process on I/O error instead of returning `-EIO`), or small sequential reads where `read()` + userspace buffer avoids TLB shootdowns on `munmap()`.

---

## 6. `fork`, `exec`, and Copy-on-Write (CoW)

`fork()` duplicates the parent's page tables (not physical pages), marking writable pages **read-only** with CoW. Any write by parent or child triggers a page fault and copies that 4 KiB page.
* **The `fork()` Trap in Large Processes:** A 64 GiB database or Python/JVM worker calling `fork()` must copy tens of megabytes of page-table entries and risks `ENOMEM` under strict `vm.overcommit_memory=2`.
* **Fix:** Use `posix_spawn()` or `vfork()`/`clone(CLONE_VM | CLONE_VFORK)` when spawning subprocesses from large processes.

---

## 7. IPC & Unix Domain Sockets (UDS)

| Mechanism | Throughput / Latency | Semantics | Use Case |
| :--- | :--- | :--- | :--- |
| **Pipe / FIFO** | High, unidirectional byte stream | Kernel ring buffer (64 KiB default) | Parent-child streaming |
| **Unix Domain Socket (`AF_UNIX`)** | ~2–5x faster than TCP loopback | Bidirectional, `SOCK_STREAM` or `SOCK_DGRAM`, passes FDs via `SCM_RIGHTS` | Sidecar/daemon IPC |
| **POSIX Shared Memory (`shm_open`)** | Zero-copy DRAM speed | Unstructured bytes; needs futex/semaphore | High-frequency ring buffers |

---

## 8. `epoll` vs `io_uring`

* **`epoll`:** Readiness-based (`EPOLLIN`/`EPOLLOUT`). Edge-triggered (`EPOLLET`) avoids repeated notifications but requires draining `EAGAIN` on every wakeup. Disk regular files are *always* ready in `epoll` (blocking in `read()`).
* **`io_uring`:** Completion-based via two shared lock-free ring buffers (Submission Queue `SQ` and Completion Queue `CQ`). Supports true async buffered/direct disk I/O, batched syscalls (`io_uring_enter`), and registered buffers/FDs.

| Dimension | `epoll` | `io_uring` |
| :--- | :--- | :--- |
| **Model** | Readiness (still calls `read`/`write` syscalls) | Completion (kernel executes ops asynchronously) |
| **Disk File I/O** | Blocking (needs thread pool) | Truly asynchronous |
| **Attack Surface** | Mature, minimal | Complex; disabled/restricted in some hardened container seccomp profiles |

* **When NOT to Use `io_uring`:** Standard network services with <50k RPS where `epoll` is simpler, or locked-down container sandboxes that block `io_uring_setup`.

---

## 9. Linux Namespaces & cgroups v2

Containers are not VMs; they are processes isolated by two kernel primitives:
* **Namespaces (Visibility):** `pid` (process tree), `net` (interfaces/routing), `mnt` (mount points), `uts` (hostname), `ipc`, `user` (UID/GID mapping), `cgroup`.
* **cgroups v2 (Resource Limits):** Unified single-hierarchy tree (`/sys/fs/cgroup/`) enforcing `cpu.max`, `memory.max` / `memory.high` (throttling before OOM kill), `io.max`, and `pids.max` (prevents fork bombs).
