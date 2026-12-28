---
type: Reference
title: Idiomatic Types, Traits, and Error Design
description: Typestate machines, repr(transparent) newtypes, sealed traits, standard conversion traits, static vs dynamic dispatch, zero-cost iterators, and thiserror vs anyhow.
tags: [tqr, coding, rust, types, traits, errors, typestate]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-28T21:00:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-28T21:00:00Z" }
stale_after: "2027-05-28"
ccm_layer: L2
tqr_version: "2026.11.28"
---

# Idiomatic Types, Traits, and Error Design

> **The real friction:** A `Connection` struct has an `is_authenticated: bool` flag, and three months later a new endpoint forgets to check it. Or a library exposes a public trait, a downstream crate implements it, and now adding a single method breaks semver. Rust's type system eliminates whole classes of runtime bugs when you encode invariants into types rather than booleans.

---

## 1. Typestate Pattern (Compile-Time State Machines)

Encode valid state transitions as zero-sized marker types so invalid calls fail to compile.

```rust
use std::marker::PhantomData;

pub struct Unverified;
pub struct Verified;

pub struct Session<State> {
    user_id: u64,
    _state: PhantomData<State>,
}

impl Session<Unverified> {
    pub fn new(user_id: u64) -> Self {
        Self { user_id, _state: PhantomData }
    }

    pub fn verify(self, token_valid: bool) -> Result<Session<Verified>, &'static str> {
        if token_valid {
            Ok(Session { user_id: self.user_id, _state: PhantomData })
        } else {
            Err("invalid token")
        }
    }
}

impl Session<Verified> {
    // Impossible to call on `Session<Unverified>` — rejected at compile time.
    pub fn issue_api_key(&self) -> String {
        format!("key_{}", self.user_id)
    }
}
```

**When NOT to use Typestate:** When state transitions are driven dynamically at runtime (e.g., deserialized from a database row or network frame). In that case, use an `enum SessionState { Unverified(u64), Verified(VerifiedSession) }`.

---

## 2. Newtype Pattern & `#[repr(transparent)]`

Wrap primitive types to prevent parameter-swap bugs (`AccountId` vs `OrderId` both being `u64`). Adding `#[repr(transparent)]` guarantees identical ABI and memory layout to the inner field, enabling safe FFI and zero-cost transmutation.

```rust
#[repr(transparent)]
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
pub struct OrderId(pub u64);

#[repr(transparent)]
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
pub struct AccountId(pub u64);

fn settle_order(_account: AccountId, _order: OrderId) {}
```

---

## 3. Sealed Traits

A sealed trait can be implemented inside your crate, while external crates can **call** its methods and use it as a bound, but **cannot implement** it. This lets you add methods or invariants in minor releases without breaking semver.

```rust
mod sealed {
    pub trait Sealed {}
    impl Sealed for super::JsonCodec {}
    impl Sealed for super::BincodeCodec {}
}

pub trait FrameCodec: sealed::Sealed {
    fn content_type(&self) -> &'static str;
}

pub struct JsonCodec;
pub struct BincodeCodec;

impl FrameCodec for JsonCodec {
    fn content_type(&self) -> &'static str { "application/json" }
}
impl FrameCodec for BincodeCodec {
    fn content_type(&self) -> &'static str { "application/octet-stream" }
}
```

---

## 4. Standard Conversion & Lookup Traits

| Trait | Semantics | Cost | Typical Signature |
| :--- | :--- | :--- | :--- |
| `From<T>` / `Into<U>` | Infallible value-to-value conversion | May allocate | `fn from(v: T) -> Self` (implement `From`, get `Into` free) |
| `TryFrom<T>` / `TryInto<U>` | Fallible conversion with `Error` | May allocate / validate | `fn try_from(v: T) -> Result<Self, Self::Error>` |
| `AsRef<T>` | Cheap reference-to-reference view | Zero-cost | `fn open(p: impl AsRef<Path>)` |
| `Borrow<T>` | Guarantees identical `Hash`/`Eq`/`Ord` | Zero-cost | `HashMap<String, V>::get(&str)` |

```rust
use std::path::Path;

// Accepts `&str`, `String`, `&Path`, `PathBuf` with zero caller boilerplate.
fn read_manifest(path: impl AsRef<Path>) -> std::io::Result<String> {
    std::fs::read_to_string(path.as_ref())
}
```

---

## 5. `impl Trait` (Static Dispatch) vs `dyn Trait` (Dynamic Dispatch)

```rust
trait Hasher {
    fn hash_bytes(&self, data: &[u8]) -> u64;
}

// Static dispatch: monomorphized per concrete type, inlinable, larger binary.
fn checksum_static(hasher: &impl Hasher, payload: &[u8]) -> u64 {
    hasher.hash_bytes(payload)
}

// Dynamic dispatch: single machine-code copy, vtable indirection, heterogeneous collections.
fn checksum_dynamic(hashers: &[&dyn Hasher], payload: &[u8]) -> Vec<u64> {
    hashers.iter().map(|h| h.hash_bytes(payload)).collect()
}
```

| Dimension | `impl Trait` / Generics | `&dyn Trait` / `Box<dyn Trait>` |
| :--- | :--- | :--- |
| **Dispatch** | Static (monomorphized, inlinable) | Dynamic (vtable pointer hop) |
| **Binary Size** | Grows per concrete type | Single compiled function |
| **Heterogeneous Collections** | Not possible (`Vec<impl T>` invalid) | Possible (`Vec<Box<dyn T>>`) |
| **Object-Safety Requirement** | None (`Self: Sized`, generic methods allowed) | No `Self` return by value, no generic methods, `where Self: Sized` on non-object-safe methods |

---

## 6. Zero-Cost Iterators vs `collect()`

Iterators in Rust are lazy state machines. Chaining `.filter()`, `.map()`, `.take()` compiles to a single fused loop with bounds-check elision when slice iterators are used. Avoid intermediate `.collect::<Vec<_>>()` calls unless you need random indexing or multiple passes.

```rust
fn sum_valid_ports(lines: &[&str]) -> u32 {
    lines
        .iter()
        .filter_map(|line| line.trim().parse::<u16>().ok())
        .filter(|&port| port >= 1024)
        .map(u32::from)
        .sum()
}
```

---

## 7. Error Design: `thiserror` (Libraries) vs `anyhow` (Applications)

- **Libraries (`thiserror`):** Callers need to match on failure variants (`Retryable`, `NotFound`, `InvalidInput`). Expose a structured `#[derive(thiserror::Error)]` enum.
- **Binaries / CLIs (`anyhow`):** Callers only log, attach `.context("...")`, and exit. Never leak `anyhow::Error` in a public library crate API.

```rust
use thiserror::Error;

#[derive(Debug, Error)]
pub enum ConfigError {
    #[error("config file missing at {path}")]
    NotFound { path: String },
    #[error("failed to parse port: {0}")]
    InvalidPort(#[from] std::num::ParseIntError),
}
```

> [!TIP]
> Implement `#[non_exhaustive]` on public library error enums if you anticipate adding variants in minor releases without breaking downstream exhaustive `match` arms.
