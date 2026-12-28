---
type: Reference
title: Async Concurrency, Parallelism, and FFI Systems
description: Future::poll mechanics, tokio::select! cancellation safety, spawn_blocking, bounded channels, rayon, atomics, zero-copy Bytes, and repr(C) FFI with Miri.
tags: [tqr, coding, rust, async, tokio, rayon, atomics, ffi, miri]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-28T21:00:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-28T21:00:00Z" }
stale_after: "2027-05-28"
ccm_layer: L2
tqr_version: "2026.11.28"
---

# Async Concurrency, Parallelism, and FFI Systems

> **The real friction:** An `async` worker stalls all concurrent connections because someone ran `std::fs::read` or a 40ms compression loop on a Tokio worker thread. Or `tokio::select!` cancels a half-read frame, silently corrupting the stream. Or a C caller passes a null pointer into an `extern "C"` function that panics and unwinds across the ABI boundary.

---

## 1. `Future::poll` & Cooperative Scheduling

Rust futures are **pull-based** state machines: nothing runs until polled, and an `.await` point is a yield back to the executor. A task must never block an async worker thread for more than ~10–100 microseconds without yielding.

```rust
use std::future::Future;
use std::pin::Pin;
use std::task::{Context, Poll};

pub struct YieldOnce {
    yielded: bool,
}

impl Future for YieldOnce {
    type Output = ();

    fn poll(mut self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<Self::Output> {
        if self.yielded {
            Poll::Ready(())
        } else {
            self.yielded = true;
            cx.waker().wake_by_ref(); // Re-schedule immediately after yielding
            Poll::Pending
        }
    }
}
```

### Offloading Blocking Work (`spawn_blocking` vs `rayon`)

| Workload Type | Runtime Choice | Why |
| :--- | :--- | :--- |
| High-concurrency I/O (sockets, timers, RPC) | `tokio` async tasks | Thousands of tasks multiplexed on a few OS threads |
| Synchronous I/O (`std::fs`, SQLite, blocking FFI) | `tokio::task::spawn_blocking` | Isolates blocking syscalls onto a dedicated thread pool |
| CPU-bound data parallelism (hashing, sorting, pixels) | `rayon` (`par_iter`) + `oneshot` | Work-stealing pool sized to physical cores without starving Tokio |

---

## 2. `tokio::select!` Cancellation Safety

When one branch of `tokio::select!` completes, **all other in-flight branch futures are dropped**. If a dropped future held partial state (like `AsyncReadExt::read_buf` mid-frame or a non-atomic multi-step operation), that state is lost.

```rust
use tokio::sync::mpsc;

async fn process_until_drain(
    mut rx: mpsc::Receiver<Vec<u8>>,
    mut stop_rx: tokio::sync::watch::Receiver<bool>,
) {
    loop {
        tokio::select! {
            // `mpsc::Receiver::recv` IS cancellation-safe: no message is lost if cancelled.
            maybe_msg = rx.recv() => {
                match maybe_msg {
                    Some(msg) => { let _len = msg.len(); }
                    None => break,
                }
            }
            _ = stop_rx.changed() => {
                if *stop_rx.borrow() {
                    break;
                }
            }
        }
    }
}
```

> [!WARNING]
> **Non-cancellation-safe operations** (e.g., `tokio::io::AsyncBufReadExt::read_line`, custom multi-`.await` functions): either drive them outside `select!` via `tokio::pin!(&mut fut)` across loop iterations, or ensure the operation is atomic at the protocol level.

---

## 3. Bounded Channels & Backpressure

Unbounded channels (`mpsc::unbounded_channel`) convert slow consumers into silent OOM crashes. Always use **bounded** channels (`mpsc::channel(capacity)`) so producers experience backpressure when consumers fall behind.

- **`mpsc::channel(N)`:** Multi-producer, single-consumer work queues with backpressure.
- **`oneshot::channel()`:** Single-value request/response (ideal for returning `rayon` results to `tokio`).
- **`watch::channel(init)`:** Latest-value broadcast (config reload, drain signals).
- **`broadcast::channel(N)`:** Multi-consumer event bus (drops oldest lagged messages with `RecvError::Lagged`).

---

## 4. Atomics & Memory Ordering

Atomics provide lock-free synchronization for counters, flags, and state machines.

| Ordering | Guarantee | Use Case |
| :--- | :--- | :--- |
| `Relaxed` | Atomicity only; no cross-thread ordering | Metrics counters (`fetch_add(1, Ordering::Relaxed)`) |
| `Acquire` / `Release` | Synchronizes-with pair; writes before `Release` are visible after `Acquire` | Publishing initialized data via a ready flag |
| `AcqRel` | Combined `Acquire` + `Release` for read-modify-write | Reference-count decrements (`Arc::drop`) |
| `SeqCst` | Total global modification order across all threads | Dekker-style mutual exclusion; avoid unless proven needed |

```rust
use std::sync::atomic::{AtomicBool, Ordering};

static READY: AtomicBool = AtomicBool::new(false);

fn publish_ready() {
    READY.store(true, Ordering::Release);
}

fn is_ready() -> bool {
    READY.load(Ordering::Acquire)
}
```

---

## 5. Zero-Copy Parsing (`&[u8]` & `bytes::Bytes`)

Avoid allocating a `Vec<u8>` per network packet. Parse directly from borrowed slices `&[u8]` when lifetime-bound, or use `bytes::Bytes` (atomic reference-counted slice view) when frames must cross task boundaries without copying.

```rust
fn parse_length_prefixed(buf: &[u8]) -> Option<(&[u8], &[u8])> {
    let (len_bytes, rest) = buf.split_at_checked(2)?;
    let len = u16::from_be_bytes([len_bytes[0], len_bytes[1]]) as usize;
    let (payload, trailing) = rest.split_at_checked(len)?;
    Some((payload, trailing))
}
```

---

## 6. `#[repr(C)]` FFI, `catch_unwind`, `// SAFETY:`, and Miri

Unwinding a Rust panic across an `extern "C"` boundary is **Immediate Undefined Behavior**. Every `extern "C"` entry point must:
1. Use `#[repr(C)]` for all structs crossing the boundary.
2. Validate raw pointers (`is_null()`, alignment) before dereferencing.
3. Wrap the Rust body in `std::panic::catch_unwind` and return an integer error code.
4. Document every `unsafe` block with a `// SAFETY:` comment explaining the upheld invariants.

```rust
use std::panic::{self, AssertUnwindSafe};

#[repr(C)]
pub struct BufferSlice {
    pub ptr: *const u8,
    pub len: usize,
}

/// Returns the byte sum mod 256, or -1 on null pointer / panic.
///
/// # Safety
/// `slice.ptr` must be valid for reads of `slice.len` bytes for the duration of this call.
#[no_mangle]
pub unsafe extern "C" fn sum_buffer_bytes(slice: BufferSlice) -> i32 {
    let result = panic::catch_unwind(AssertUnwindSafe(|| {
        if slice.ptr.is_null() {
            return -1;
        }
        // SAFETY: Caller guarantees `slice.ptr` is non-null and valid for `slice.len` bytes.
        let bytes = unsafe { std::slice::from_raw_parts(slice.ptr, slice.len) };
        let sum: u8 = bytes.iter().fold(0u8, |acc, &b| acc.wrapping_add(b));
        i32::from(sum)
    }));
    result.unwrap_or(-1)
}
```

### Verification with Miri

Run **Miri** on every crate containing `unsafe` or raw-pointer FFI to catch out-of-bounds reads, unaligned accesses, and Stacked Borrows / Tree Borrows aliasing violations:

```bash
cargo +nightly miri test
```

> [!IMPORTANT]
> Miri executes Rust MIR in an interpreter and cannot step into external C libraries, so isolate `unsafe` pointer arithmetic into pure-Rust unit-testable functions and run `cargo +nightly miri test` in CI.
