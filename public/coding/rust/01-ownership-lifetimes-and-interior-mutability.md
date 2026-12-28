---
type: Reference
title: Ownership, Lifetimes, and Interior Mutability
description: Systems-level guide to Rust move semantics, aliasing XOR mutability, NLL, HRTBs, PhantomData/drop check, Pin/Unpin, interior mutability, and Cow.
tags: [tqr, coding, rust, ownership, lifetimes, pin, interior-mutability]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-28T21:00:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-28T21:00:00Z" }
stale_after: "2027-05-28"
ccm_layer: L2
tqr_version: "2026.11.28"
---

# Ownership, Lifetimes, and Interior Mutability

> **The real friction:** You design a cache or parser that holds a reference into its own buffer, wrap shared state in `RefCell` to silence the compiler, and ship—only to hit a `BorrowMutError` panic in production, or watch `Pin` compiler errors block an `async` state machine. The borrow checker is not an obstacle; it is a proof engine for **aliasing XOR mutability**.

---

## 1. Move Semantics & Aliasing XOR Mutability

Every value in Rust has a single owner. Moving a non-`Copy` value transfers ownership via a shallow bitwise `memcpy` and statically invalidates the source binding. At any program point, a memory location may have **either** any number of shared references (`&T`) **or** at most one exclusive mutable reference (`&mut T`), never both simultaneously.

```rust
struct FrameBuffer {
    bytes: Vec<u8>,
    cursor: usize,
}

impl FrameBuffer {
    fn new(capacity: usize) -> Self {
        Self { bytes: Vec::with_capacity(capacity), cursor: 0 }
    }

    // Disjoint field borrows work because the compiler tracks field-level paths.
    fn write_and_read_cursor(&mut self, payload: &[u8]) -> usize {
        let cursor_ref = &self.cursor;          // shared borrow of `self.cursor`
        self.bytes.extend_from_slice(payload);  // mutable borrow of `self.bytes`
        *cursor_ref + self.bytes.len()
    }
}
```

### Non-Lexical Lifetimes (NLL)

Lifetimes are not lexical scopes (`{ ... }`); they are sets of control-flow points from creation to **last use**.

```rust
fn update_route(routes: &mut std::collections::HashMap<String, u16>, key: &str) {
    if let Some(port) = routes.get(key) {
        let current = *port;
        // `port` is last used above; NLL ends the `&routes` borrow here.
        if current == 0 {
            routes.insert(key.to_string(), 8080);
        }
    }
}
```

> [!NOTE]
> Polonius-class edge cases still exist when returning a reference from one branch of a `match`/`if` while mutating in another (e.g., `HashMap::get_mut` followed by `insert`). In those cases, use the `entry` API (`routes.entry(key).or_insert(8080)`) rather than fighting NLL.

---

## 2. Higher-Rank Trait Bounds (`for<'a>`)

When a generic function accepts a closure or trait object that must work for **any** lifetime chosen by the callee—not a single lifetime chosen by the caller—you need a Higher-Rank Trait Bound (`for<'a>`).

```rust
trait PacketInspector {
    fn inspect<'a>(&self, packet: &'a [u8]) -> &'a [u8];
}

// `for<'a>` means `f` must accept a slice with ANY lifetime `'a` created inside `process_batch`.
fn process_batch<F>(packets: &[Vec<u8>], mut on_slice: F)
where
    F: for<'a> FnMut(&'a [u8]) -> usize,
{
    for pkt in packets {
        let _header_len = on_slice(pkt.as_slice());
    }
}

fn main() {
    let batch = vec![vec![0x01, 0x02, 0x03], vec![0x04, 0x05]];
    process_batch(&batch, |slice| slice.len());
}
```

Without `for<'a>`, a single lifetime parameter `'b` on `process_batch<'b, F>` would force the borrowed slice to outlive the entire `process_batch` call, making local temporaries impossible to pass to `on_slice`.

---

## 3. `PhantomData<T>` and Drop Check (`dropck`)

Zero-sized `PhantomData<T>` tells the compiler three things for types that hold raw pointers or unused type parameters: **variance**, **Send/Sync auto-traits**, and **drop check** ownership.

```rust
use std::marker::PhantomData;
use std::ptr::NonNull;

/// Owns a heap-allocated `T` via raw pointer; dropck assumes `T` may be accessed in `Drop`.
pub struct OwnedPtr<T> {
    ptr: NonNull<T>,
    _marker: PhantomData<T>, // Declares logical ownership of `T` for dropck + variance
}

impl<T> OwnedPtr<T> {
    pub fn new(value: T) -> Self {
        let boxed = Box::new(value);
        // SAFETY: `Box::into_raw` returns a non-null, aligned pointer.
        let ptr = unsafe { NonNull::new_unchecked(Box::into_raw(boxed)) };
        Self { ptr, _marker: PhantomData }
    }
}

impl<T> Drop for OwnedPtr<T> {
    fn drop(&mut self) {
        // SAFETY: `self.ptr` was allocated via `Box::new` and has not been freed.
        unsafe { drop(Box::from_raw(self.ptr.as_ptr())); }
    }
}
```

| `PhantomData` Pattern | Variance over `T` | Drop Check (`dropck`) | Use Case |
| :--- | :--- | :--- | :--- |
| `PhantomData<T>` | Covariant | Owns `T` (`T` must strictly outlive `Self`) | Custom smart pointers (`Box`-like) |
| `PhantomData<&'a T>` | Covariant | Borrows `T` for `'a` | Raw-pointer iterators / slices |
| `PhantomData<fn(T)>` | Contravariant | Does not own `T` | Callback/sink markers |
| `PhantomData<*mut T>` | Invariant | Does not own `T` | Mutable raw-pointer handles |

---

## 4. `Pin<P>` and `Unpin`

Moving a struct changes its memory address. Self-referential structs (such as compiler-generated `async fn` state machines holding a reference to a local variable across an `.await`) become dangling if moved after polling starts. `Pin<P>` wraps a pointer `P` and forbids obtaining `&mut T` unless `T: Unpin`.

```rust
use std::marker::PhantomPinned;
use std::pin::Pin;

struct SelfRefBuffer {
    data: String,
    slice_ptr: *const str,
    _pin: PhantomPinned, // Opts out of `Unpin`
}

impl SelfRefBuffer {
    fn new(text: &str) -> Pin<Box<Self>> {
        let mut boxed = Box::pin(Self {
            data: text.to_owned(),
            slice_ptr: std::ptr::null(),
            _pin: PhantomPinned,
        });
        let raw_str: *const str = boxed.data.as_str();
        // SAFETY: `boxed` is already heap-pinned and will not move; we only update `slice_ptr`.
        unsafe {
            let mut_ref = Pin::as_mut(&mut boxed);
            Pin::get_unchecked_mut(mut_ref).slice_ptr = raw_str;
        }
        boxed
    }

    fn as_slice(self: Pin<&Self>) -> &str {
        // SAFETY: `slice_ptr` points into `self.data`, which cannot move while pinned.
        unsafe { &*self.slice_ptr }
    }
}
```

**When NOT to use `Pin` manually:** Application code rarely needs `PhantomPinned`. Use `Box::pin` or `tokio::pin!` when polling `Future`s directly; avoid hand-rolling self-referential structs when an index (`usize` offset into `Vec<u8>`) achieves the same result safely.

---

## 5. Interior Mutability: Choosing the Right Primitive

Interior mutability moves the aliasing check from compile time to runtime (single-threaded) or hardware synchronization (multi-threaded).

```rust
use std::cell::{Cell, RefCell};
use std::sync::{Mutex, OnceLock};

// 1. `Cell<T>`: Copy types, zero runtime borrow tracking, single-threaded.
struct RequestCounter {
    count: Cell<u64>,
}
impl RequestCounter {
    fn increment(&self) {
        self.count.set(self.count.get() + 1);
    }
}

// 2. `OnceLock<T>`: Thread-safe lazy one-time initialization (replaces `lazy_static!`).
static SERVICE_PORT: OnceLock<u16> = OnceLock::new();
fn service_port() -> u16 {
    *SERVICE_PORT.get_or_init(|| 8443)
}
```

| Primitive | Thread-Safe | Runtime Cost | Failure Mode | Best For |
| :--- | :--- | :--- | :--- | :--- |
| `Cell<T>` | No (`!Sync`) | Zero (bitwise copy) | None (cannot borrow `&T`) | Counters, flags, `Copy` state in single-thread structs |
| `RefCell<T>` | No (`!Sync`) | Borrow counter increment | **Panics** on overlapping `borrow_mut` | Graph/tree builders, mock objects in unit tests |
| `OnceLock<T>` | Yes (`Sync`) | Atomic state check | Blocks concurrent first-init | Global config, compiled regexes |
| `Mutex<T>` | Yes (`Sync`) | OS futex / lock | **Deadlock** or lock poisoning | Shared mutable state across threads (short critical sections) |
| `RwLock<T>` | Yes (`Sync`) | Reader/writer count | Writer starvation under heavy reads | Read-heavy shared caches |

**When NOT to use `RefCell`:** Never reach for `Rc<RefCell<T>>` as a default way to bypass the borrow checker in domain models. Prefer passing `&mut State` explicitly or using arena indices (`Vec<Node>` + `usize` handles).

---

## 6. `Cow<'a, T>` — Clone-on-Write

`Cow<'a, str>` or `Cow<'a, [u8]>` avoids heap allocation on the common path when input rarely needs mutation.

```rust
use std::borrow::Cow;

fn normalize_header<'a>(raw: &'a str) -> Cow<'a, str> {
    if raw.bytes().all(|b| !b.is_ascii_uppercase()) {
        Cow::Borrowed(raw) // Zero allocation when already lowercase
    } else {
        Cow::Owned(raw.to_ascii_lowercase())
    }
}
```

**When NOT to use `Cow`:** If >50% of calls mutate the value, or if `T` is small (`Copy` or <= 24 bytes), returning `String` or `T` directly is simpler and avoids branch misprediction on `Cow::Borrowed` vs `Cow::Owned`.
