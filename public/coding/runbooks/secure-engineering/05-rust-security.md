---
type: Runbook
title: Stage 5 — Rust Security (Supply Chain & Safe Patterns)
description: Rust gives you memory safety for free — which means your real attack surface moves to the supply chain and to logic on untrusted input. The 2025 Rust incident makes this concrete.
tags:
- tqr
- coding
- security
- secure-engineering
- runbook
status: stable
generated:
  by: process:tqr-import-pipeline
  at: '2026-11-14T21:20:00Z'
verified:
- by: human:maintainer
  at: '2026-11-14T21:20:00Z'
stale_after: '2027-05-14'
ccm_layer: runbooks
tqr_version: 2026.11.13
---

# Stage 5 — Rust Security (Supply Chain & Safe Patterns)

> **Time:** ~6 hours · **Prerequisites:** Stage 4 · **Learning objective:** Secure the parts of Rust that bite even when you never write `unsafe` or FFI — the supply chain (crates.io, `Cargo.lock`, build scripts), panic/overflow/DoS behavior on untrusted input, secrets in memory, safe deserialization, and the lints that keep all of it enforced.
> **Environment:** Rust stable (2024 edition, ≥1.85), `cargo-audit`, `cargo-deny`, optionally `cargo-vet`. **Scope note:** this stage deliberately minimizes `unsafe`/FFI (the author doesn't use them); those are where Rust's own memory-safety CVEs live, so `#![forbid(unsafe_code)]` plus `cargo-geiger`/`cargo-vet` for dependencies is the chosen posture.

---

## Why this stage matters

Rust gives you memory safety for free — which means your real attack surface moves to **the supply chain and to logic on untrusted input**. The 2025 Rust incident makes this concrete:

- **`faster_log` / `async_println` typosquats** (published 2025-05-25). They cloned the popular `fast_log` crate — same README, repo link, working code — and added a payload that scanned `.rs` files for Solana/Ethereum private keys and exfiltrated them to a Cloudflare Worker. They reached ~8,424 downloads before removal on 2025-09-24.

No `unsafe` was involved. The lessons are: copy crate names from docs (not memory), gate dependencies with policy, and treat `build.rs`/proc-macros as code that runs on your machine at `cargo check` time.

---

## Concept 1 — Supply-chain gating: audit, deny, vet

**Definition.** Three complementary tools: `cargo-audit` (known advisories), `cargo-deny` (advisories + licenses + bans + source allowlist), `cargo-vet` (require human audits of every dependency).

```bash
cargo install --locked cargo-audit cargo-deny
cargo audit                       # RustSec advisories in Cargo.lock
cargo deny check                  # advisories + licenses + bans + sources (merge gate)
cargo audit bin ./target/release/app   # scan an auditable binary (see Concept 2)
```

`deny.toml`:
```toml
[advisories]
version = 2
yanked = "deny"
# ignore = ["RUSTSEC-0000-0000"]   # only with a written, dated justification

[bans]
multiple-versions = "warn"
wildcards = "deny"                 # no "*" version requirements

[sources]
unknown-registry = "deny"         # only crates.io unless allowlisted
unknown-git = "deny"

[licenses]
version = 2
allow = ["MIT", "Apache-2.0", "BSD-3-Clause", "ISC", "Unicode-3.0"]
```

**Baseline:** `cargo deny check` as a **blocking** CI gate; `cargo audit` on a daily schedule (new advisories land after merge); `cargo vet` for crates that parse untrusted input or touch secrets.

**cargo-vet** records that each dependency version was audited by you or by a trusted org you import (Mozilla, Google, ISRG, …):
```bash
cargo install --locked cargo-vet
cargo vet init
cargo vet                          # fails if any version is unaudited
cargo vet certify serde 1.0.210    # record your own audit (supports delta audits)
```

---

## Concept 2 — Typosquatting, lockfiles, build scripts

**Typosquatting.** `faster_log` is the cautionary tale. Defenses:
```bash
cargo info fast_log                # Cargo ≥1.82: owners, repo, downloads — confirm identity
cargo tree -d                      # duplicate versions (confusion/bloat)
cargo tree -i some_crate           # why is this crate here?
```
Copy names from official docs; prefer well-known crates; add new deps deliberately, not by autocomplete.

**Lockfiles.** Commit `Cargo.lock` for **both** binaries and libraries (the long-standing "don't commit for libs" advice is obsolete for reproducibility/security). In CI use `--locked` (or `--frozen` offline). Pin the toolchain:
```toml
# rust-toolchain.toml
[toolchain]
channel = "1.90.0"
components = ["clippy", "rustfmt"]
```
```bash
cargo build --locked              # fail if Cargo.lock would change
```

**Build scripts & proc-macros run arbitrary code at compile time** — including during `cargo check` and when rust-analyzer opens a project. Cargo has **no built-in sandbox**. For untrusted projects:
```bash
cargo fetch                                   # download deps (no build)
bwrap --unshare-net --bind "$PWD" /w --chdir /w -- cargo build --offline   # build with no network
```
Use `cargo-deny`'s bans to flag crates with build scripts, and keep `default-features = false` to shrink what gets compiled.

**cargo-auditable** embeds the dependency list into the binary so scanners (Trivy/Grype/Syft/osv-scanner) can read it later:
```bash
cargo install --locked cargo-auditable
cargo auditable build --release
```

---

## Concept 3 — Panics, overflow, and DoS on untrusted input

**Definition.** Safe Rust can still **panic** (DoS) or silently **wrap on overflow** (logic/security bug) when fed hostile input.

```rust
#[derive(Debug, thiserror::Error)]
pub enum ParseError {
    #[error("header too short")] BadHeader,
    #[error("length {0} exceeds cap")] TooLarge(usize),
}

pub fn parse(buf: &[u8], len: usize) -> Result<Msg, ParseError> {
    let hdr = buf.get(..4).ok_or(ParseError::BadHeader)?;     // not buf[..4] (panics)
    let n = u32::try_from(len).map_err(|_| ParseError::TooLarge(len))?;  // not `len as u32`
    let total = n.checked_add(HDR).ok_or(ParseError::TooLarge(len))?;    // not n + HDR
    let mut v = Vec::new();
    v.try_reserve(total as usize).map_err(|_| ParseError::TooLarge(len))?;  // cap allocation
    Ok(Msg { /* ... */ })
}
```

**Rules.**
- In **library** code, never `unwrap`/`expect`/`panic!`/index/`/` on untrusted data — use `?`, `.get()`, `checked_*`. Panics are a DoS vector; a panic across an FFI/thread boundary can be worse.
- Overflow **panics in debug, wraps silently in release**. For security-sensitive binaries set:
  ```toml
  [profile.release]
  overflow-checks = true
  panic = "abort"            # no unwinding; smaller attack surface
  ```
  and say what you mean with `checked_` / `saturating_` / `wrapping_`.
- Cap `Vec::with_capacity(untrusted_len)` — prefer `try_reserve`. Cap input size before parsing.
- Apps (not libs) may use `anyhow::Result` + `.with_context(...)`; libs expose typed `thiserror` enums.

---

## Concept 4 — Secrets, serde, constant time, randomness, TLS

**Secrets in memory.**
```rust
use zeroize::{Zeroize, ZeroizeOnDrop};
#[derive(Zeroize, ZeroizeOnDrop)] struct Key([u8; 32]);   // wiped on drop

use secrecy::{SecretString, ExposeSecret};
let pw: SecretString = read_password()?.into();            // Debug prints "[REDACTED]"
authenticate(pw.expose_secret());                          // explicit reveal at use site
```
`zeroize` can't wipe copies made by moves/reallocation, swap, or core dumps — set `RLIMIT_CORE=0`/`PR_SET_DUMPABLE=0` and never `#[derive(Debug)]` on a secret holder.

**Constant-time comparison** (don't use `==` on MACs/tokens — CWE-208):
```rust
use subtle::ConstantTimeEq;
if mac.ct_eq(&expected).into() { /* ok */ }
```

**serde on untrusted input.**
```rust
#[derive(serde::Deserialize)]
#[serde(deny_unknown_fields)]              // reject smuggled fields (mass-assignment analog)
struct Req { name: String, count: u32 }
```
- Cap input size before `serde_json::from_slice`; keep the default recursion limit (128).
- `serde_yaml` is **unmaintained since 2024** — migrate to `serde_yaml_ng`/`saphyr` or avoid YAML; watch alias-expansion "billion laughs."
- `bincode` 2: use `with_limit`. Prefer tagged enums over `#[serde(untagged)]` (ambiguous, slower, DoS-prone).

**Randomness.**
- `rand` 0.9 (Jan 2025) renamed `thread_rng()` → `rand::rng()`; `rand::random::<[u8;32]>()` is a CSPRNG.
- For OS entropy with minimal deps: `getrandom::fill(&mut buf)` (0.3).
- Never use `SmallRng`, fixed seeds, or `fastrand` for anything secret.

**TLS.** Prefer **rustls** (TLS 1.2/1.3 only, memory-safe; `aws-lc-rs` default provider since 0.23) with `rustls-platform-verifier`, over `native-tls`/OpenSSL. Grep CI for `danger_accept_invalid_certs` / `dangerous()`.

---

## Concept 5 — Lints as enforcement

```toml
# Cargo.toml  (workspace or crate)
[lints.rust]
unsafe_code = "forbid"               # excludes unsafe from YOUR crates (scope choice)

[lints.clippy]
unwrap_used = "deny"
expect_used = "warn"
panic = "deny"
indexing_slicing = "warn"
arithmetic_side_effects = "warn"
as_conversions = "warn"              # prefer TryFrom over `as`
string_slice = "warn"               # byte-index panics on non-char boundaries
dbg_macro = "deny"
```
```bash
cargo clippy --all-targets --all-features -- -D warnings
```

- `#![forbid(unsafe_code)]` (or the `[lints]` form) is your scope decision: no `unsafe`, no FFI, so your crates can't harbor the memory bugs that cause Rust CVEs. Cover **dependencies** with `cargo-geiger` (counts `unsafe`) and `cargo-vet`.
- Rust **2024 edition** (1.85, Feb 2025) made `std::env::set_var` `unsafe` (thread-safety) — pass configuration explicitly rather than mutating the environment.

---

## Anti-pattern ↔ Safe-pattern catalog

### Pair 1 — `unwrap` on untrusted input (DoS)
```rust
let n: u32 = s.parse().unwrap();                 // ANTI: panics on bad input
let n: u32 = s.parse().map_err(ParseError::Int)?; // SAFE
```
### Pair 2 — `as` truncation
```rust
let x = big as u32;                               // ANTI: silent truncation
let x = u32::try_from(big)?;                      // SAFE
```
### Pair 3 — Arithmetic overflow in release
```rust
let total = a + b;                                // ANTI: wraps silently in release
let total = a.checked_add(b).ok_or(Overflow)?;    // SAFE
```
### Pair 4 — `==` on a MAC
```rust
if provided == expected { ok() }                  // ANTI: timing leak
if provided.ct_eq(&expected).into() { ok() }      // SAFE (subtle)
```
### Pair 5 — Wildcard / unpinned deps
```toml
foo = "*"                                         # ANTI: cargo-deny denies this
foo = "1.2"                                        # SAFE + commit Cargo.lock + --locked
```
### Pair 6 — `serde` without `deny_unknown_fields`
```rust
#[derive(Deserialize)] struct R { name: String } // ANTI: extra fields ignored
#[derive(Deserialize)] #[serde(deny_unknown_fields)] struct R { name: String } // SAFE
```
### Pair 7 — Secret derives Debug
```rust
#[derive(Debug)] struct Token(String);            // ANTI: logs the secret
struct Token(SecretString);                        // SAFE: [REDACTED]
```
### Pair 8 — Disabling TLS verification
```rust
ClientBuilder::new().danger_accept_invalid_certs(true)  // ANTI
ClientBuilder::new().use_rustls_tls()                    // SAFE (verify on)
```

---

## Try-it-yourself prompts

```rust
// 1. Predict: debug vs release
fn main() { let x: u8 = 255; let y = x + 1; println!("{y}"); }
// cargo run         -> ?
// cargo run --release -> ?

// 2. Predict which panics
let v = vec![1,2,3];
let a = v[10];            // ?
let b = v.get(10);        // ?
```
```bash
# 3. What does cargo-deny say about a "*" dependency? Add one and run:
cargo deny check bans

# 4. Confirm your crate forbids unsafe:
grep -R 'unsafe_code' Cargo.toml
```
(Answers: 1 → debug panics "attempt to add with overflow"; release wraps to 0 unless `overflow-checks=true`. 2 → `v[10]` panics; `v.get(10)` returns `None`. 3 → denied by the `wildcards = "deny"` rule.)

---

## Hands-on lab — make one crate supply-chain-hard

**Goal.** Take a real binary/library crate from "it compiles" to "gated, pinned, panic-audited."

**Steps.**
1. `cargo deny init`; write `deny.toml` (Concept 1); make `cargo deny check` pass or document each `ignore`.
2. Add the `[lints]` block (Concept 5); fix or justify every `unwrap_used`/`panic` finding in library code.
3. Add `[profile.release] overflow-checks = true, panic = "abort"`.
4. Commit `Cargo.lock` + `rust-toolchain.toml`; switch CI builds to `--locked`.
5. Wrap any secret in `secrecy::SecretString`; add `#[serde(deny_unknown_fields)]` to every untrusted-input struct.
6. For a parser, add a `cargo fuzz` or proptest target that asserts "any input → `Result`, never a panic" (mirrors the Python curriculum's Hypothesis "only known exceptions" property).

**Verify.**
```bash
cargo deny check                        # advisories/licenses/bans/sources pass
cargo clippy --all-targets -- -D warnings
cargo audit                             # no open advisories
cargo build --locked                    # lockfile is authoritative
cargo geiger                            # review any unsafe in the dep tree
```
Artifact: `deny.toml`, the `[lints]` block, `rust-toolchain.toml`, and a CI job running all four checks.

---

## Tools used in this stage

| Tool | Purpose | Install | Catches | Misses |
|---|---|---|---|---|
| cargo-audit | RustSec advisories | `cargo install --locked cargo-audit` | vulnerable/unmaintained/yanked deps | unreported malicious crates |
| cargo-deny | advisories + licenses + bans + sources | `cargo install --locked cargo-deny` | wildcards, unknown registries, bad licenses | what code does |
| cargo-vet | require human audits | `cargo install --locked cargo-vet` | unaudited dependency versions | effort cost |
| cargo-auditable | embed dep list in binary | `cargo install --locked cargo-auditable` | makes binaries scannable | not a scanner |
| cargo-geiger | count `unsafe` in tree | `cargo install cargo-geiger` | unsafe-heavy deps | whether unsafe is sound |
| clippy | security-relevant lints | rustup component | unwrap/panic/`as`/indexing | runtime values |

---

## References

- RustSec Advisory Database — `https://rustsec.org`
- cargo-deny book — `https://embarkstudios.github.io/cargo-deny/`
- cargo-vet book — `https://mozilla.github.io/cargo-vet/`
- cargo-auditable — `https://github.com/rust-secure-code/cargo-auditable`
- Rust Secure Code WG — `https://github.com/rust-secure-code/wg`
- Clippy lint index — `https://rust-lang.github.io/rust-clippy/`
- The Cargo Book (lockfiles, profiles) — `https://doc.rust-lang.org/cargo/`
- ANSSI Secure Rust Guidelines — `https://anssi-fr.github.io/rust-guide/`
- `zeroize` — `https://docs.rs/zeroize`; `secrecy` — `https://docs.rs/secrecy`; `subtle` — `https://docs.rs/subtle`
- rustls — `https://github.com/rustls/rustls`
- Rust 2024 edition notes — `https://doc.rust-lang.org/edition-guide/`
- faster_log/async_println typosquat write-ups (Socket, Sep 2025)

---

## Connections

- **Python curriculum Stage 6** — SLSA/attestations/SBOM; `cargo-auditable` + cosign give Rust binaries the same provenance story.
- **Python curriculum Stage 1d** — safe deserialization; serde `deny_unknown_fields` is the Rust analog of Pydantic `extra="forbid"`.
- **Stage 4** — lockfile/pinning discipline is identical to conda/pre-commit.
- **Stage 3** — `cargo build` of untrusted crates belongs in a sandbox (build scripts run code).

---

## Self-check

1. Why does memory safety shift the Rust attack surface to the supply chain?
2. What does `cargo deny` add over `cargo audit`?
3. Why commit `Cargo.lock` even for a library now?
4. When does integer overflow panic vs wrap, and how do you make it explicit?
5. Why is `unwrap` in library code a security concern?
6. What runs attacker code at `cargo check` time, and how do you contain it?
7. Why use `subtle::ct_eq` instead of `==` for a MAC?
8. What's the scope rationale for `#![forbid(unsafe_code)]` plus `cargo-geiger`?

<details><summary>Answers</summary>

1. The language removes memory bugs, so dependencies and untrusted-input logic become the dominant risks. 2. Licenses, bans (wildcards, duplicates, build scripts), and a source allowlist — not just advisories. 3. Reproducible, auditable builds and consistent `cargo audit`/`--locked` results. 4. Panics in debug, wraps in release; use `checked_`/`saturating_`/`wrapping_` and `overflow-checks=true`. 5. A panic on hostile input is a DoS (and worse across boundaries). 6. `build.rs` and proc-macros; build untrusted crates offline inside bubblewrap/a container. 7. `==` short-circuits and leaks per-byte timing (CWE-208). 8. You don't write `unsafe`/FFI, so forbidding it keeps memory-safety CVEs out of your crates; `cargo-geiger`/`cargo-vet` cover the dependencies you can't forbid.
</details>

---

## Lesson → / For future → / Automate it → / Watch out for → / Post-mortem →

- **Lesson →** safe Rust still panics, wraps, and pulls in untrusted crates. The security work is supply-chain policy plus disciplined handling of untrusted input.
- **For future →** every crate ships with `deny.toml`, a `[lints]` block, committed `Cargo.lock` + `rust-toolchain.toml`, and `secrecy`/`subtle` for anything sensitive.
- **Automate it →** `cargo deny check` + `clippy -D warnings` as blocking CI gates; `cargo audit` on a daily cron; `cargo vet` for parsers/secret-handlers; `cargo auditable build` for release artifacts.
- **Watch out for →** typosquats (copy names from docs), `as` truncation, `unwrap` in libraries, `serde_yaml`, and `danger_accept_invalid_certs`.
- **Post-mortem →** for every Rust advisory you hit, record the crate, the `deny.toml`/lint that should have caught it, and a proptest/fuzz target that encodes the input class.

---

**Docs →** Store at `GENERIC_GUIDES/secure-engineering/05-rust-security.md`.
**Next:** `06-mcp-protocol-security.md` — MCP Protocol Security.
