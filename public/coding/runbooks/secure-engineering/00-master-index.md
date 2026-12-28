---
type: Runbook
title: Secure Systems Engineering — Master Index
description: The 2025–2026 incidents that hurt developers were not application bugs. They were toolchain and environment compromises.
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

# Secure Systems Engineering — Master Index

> A gap-filling companion to the **Mastering Secure Python Development** curriculum. Where that curriculum covers application-layer Python security (defensive coding, testing, runtime, API, threat modeling, supply chain, disclosure, AI/agent), this collection covers the **toolchain, operating system, container, and protocol** layers that sit underneath it — the surfaces that 2025–2026 incidents actually hit. Stdlib-and-CLI-first, anti-pattern ↔ safe-pattern pairs everywhere, primary-source references throughout.

---

## Why this collection exists

The 2025–2026 incidents that hurt developers were **not** application bugs. They were toolchain and environment compromises:

- a `sudo` chroot root escalation exploited in the wild (CVE-2025-32463, CISA KEV)
- three `runc` container escapes (CVE-2025-31133 / 52565 / 52881)
- an unauthenticated Docker Desktop Engine API reachable from a container (CVE-2025-9074)
- typosquatted Rust crates stealing wallet keys (`faster_log` / `async_println`)
- self-propagating worms in npm (Shai-Hulud) and VS Code extensions (GlassWorm)
- remote code execution in MCP clients (CVE-2025-6514 `mcp-remote`, CVE-2025-49596 MCP Inspector)
- attackers repointing git tags and GitHub Action tags at malicious commits (CVE-2025-30066 tj-actions, CVE-2025-48384 git)

The unifying lesson: **treat every toolchain surface as untrusted input with a blast radius, and put a sandbox plus a pinned, verifiable reference in front of it.** That is the same discipline the Python curriculum applies to data — extended down to the shell, the OS, the container, the package manager, the crate registry, and the agent protocol.

---

## How to use this collection

Read in order on the first pass; each stage is self-contained enough to be a reference thereafter. Every stage assumes you work on macOS with Linux/WSL familiarity (the author's environment) and calls out platform differences explicitly.

These stages are **complementary** to the Python security curriculum, not a replacement. Where a topic is already covered there (pickle/deserialization, Python crypto APIs, OWASP Top 10, SLSA/sigstore, PEP 740), this collection points back rather than repeating.

---

## Stage map

| # | File | Topic | Primary audience |
|---|------|-------|------------------|
| 1 | `01-shell-scripting-security.md` | Bash/POSIX shell hardening | Anyone writing build/CI scripts |
| 2 | `02-unix-linux-wsl-macos-hardening.md` | OS-level: perms, caps, namespaces, systemd, SSH, WSL2, macOS | Dev-box + server operators |
| 3 | `03-container-and-sandbox-security.md` | Docker/OCI hardening, rootless, gVisor, bubblewrap | Anyone running containers locally |
| 4 | `04-developer-environment-security.md` | conda/mamba/pixi, pre-commit, direnv, git, editors, lockfiles | Every developer |
| 5 | `05-rust-security.md` | Rust supply chain, safe patterns, lints (no unsafe/FFI) | Rust authors |
| 6 | `06-mcp-protocol-security.md` | Model Context Protocol server/client security | MCP users and builders |
| 7 | `07-security-harness-and-defense-in-depth.md` | Always-on gate for human + AI-assistant workflows | Anyone using coding agents |
| 8 | `08-network-tls-zero-trust.md` | TLS 1.3, mTLS, DNS, SSRF egress, zero-trust dev access | Dev-box + service operators |

---

## Map to the Python security curriculum

| This collection | Builds on / complements |
|---|---|
| Stage 1 (shell injection) | Python Stage 1e (injection prevention) — same structural fix, different interpreter |
| Stage 2 (seccomp, namespaces, systemd) | Python Stage 3 (runtime security, `setrlimit`, seccomp basics) |
| Stage 3 (container isolation) | Python Stage 3 (Concept 6, OS-level isolation for untrusted code) |
| Stage 4 (lockfiles, conda, pre-commit) | Python Stage 6 (supply-chain security, pip-audit, SBOM) |
| Stage 5 (Rust supply chain) | Python Stage 6 (SLSA, attestations) — Rust analog |
| Stage 6 (MCP) | Python Stage 8 (AI-era, lethal trifecta, capability-narrowed tools) |
| Stage 7 (harness) | Python Stage 8 + the anonymized security-rules reference |
| Stage 8 (TLS/SSRF/egress) | Python Stage 1f (crypto/TLS) + Stage 4 (SSRF at app layer) |

---

## Canonical source list (bookmark these)

**Shell**
- Google Shell Style Guide — `https://google.github.io/styleguide/shellguide.html`
- ShellCheck wiki — `https://www.shellcheck.net/wiki/`
- BashFAQ/105 (`set -e` pitfalls) — `https://mywiki.wooledge.org/BashFAQ/105`
- BashPitfalls — `https://mywiki.wooledge.org/BashPitfalls`
- POSIX Shell Command Language — `https://pubs.opengroup.org/onlinepubs/9699919799/utilities/V3_chap02.html`

**Unix/Linux/WSL/macOS**
- `man7.org` man pages: `capabilities(7)`, `namespaces(7)`, `seccomp(2)`, `acl(5)`, `systemd.exec(5)`, `systemd-analyze(1)`, `sshd_config(5)`
- Linux kernel docs — `https://docs.kernel.org` (no_new_privs, seccomp_filter, Landlock, LSM)
- Arch Wiki Security — `https://wiki.archlinux.org/title/Security`
- Microsoft WSL config — `https://learn.microsoft.com/windows/wsl/wsl-config`
- OpenSSH release notes — `https://www.openssh.com/releasenotes.html`

**Containers**
- Docker security — `https://docs.docker.com/engine/security/`
- NIST SP 800-190 — `https://csrc.nist.gov/pubs/sp/800/190/final`
- OCI spec — `https://github.com/opencontainers/runtime-spec`
- distroless — `https://github.com/GoogleContainerTools/distroless`
- gVisor — `https://gvisor.dev` · bubblewrap — `https://github.com/containers/bubblewrap`

**Rust**
- RustSec Advisory DB — `https://rustsec.org`
- cargo-deny book — `https://embarkstudios.github.io/cargo-deny/`
- cargo-vet book — `https://mozilla.github.io/cargo-vet/`
- Rust Secure Code WG — `https://github.com/rust-secure-code/wg`
- Clippy lints — `https://rust-lang.github.io/rust-clippy/`

**MCP / Agents**
- MCP Security Best Practices — `https://modelcontextprotocol.io/specification/2026-07-28/basic/security_best_practices`
- MCP Authorization — `https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization`
- Invariant Labs MCP injection experiments — `https://github.com/invariantlabs-ai/mcp-injection-experiments`
- Meta "Agents Rule of Two" — `https://ai.meta.com/blog/practical-ai-agent-security/`
- Simon Willison, "lethal trifecta" — `https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/`
- OWASP Top 10 for Agentic Applications 2026 — `https://genai.owasp.org`
- MITRE ATLAS — `https://atlas.mitre.org`
- CISA Secure by Design — `https://www.cisa.gov/securebydesign`

**Network/TLS**
- Mozilla SSL Config Generator — `https://ssl-config.mozilla.org`
- RFC 8446 (TLS 1.3), RFC 9325 (TLS BCP) — `https://datatracker.ietf.org`
- OWASP TLS & SSRF Cheat Sheets — `https://cheatsheetseries.owasp.org`

---

## How each stage file is structured

Every stage follows the same skeleton (mirroring the Python curriculum), so you always know where to find what:

1. **Header block** — time, prerequisites, learning objective, environment.
2. **Why this stage matters** — real 2025–2026 CVEs/incidents.
3. **Core concepts** — each with definition → why → mechanism → minimal example → anti-pattern ↔ safe-pattern pair → pitfalls.
4. **Anti-pattern ↔ Safe-pattern catalog** — numbered pairs for quick review.
5. **Hands-on lab** — a shippable artifact.
6. **Tools table** — name · purpose · install · catches · misses.
7. **References** — primary sources only.
8. **Connections** — back/forward pointers.
9. **Self-check** — questions with answers.
10. **Lesson → / For future → / Automate it → / Watch out for → / Post-mortem →** closing block.

---

## Lesson → / For future → / Automate it → / Watch out for → / Post-mortem →

- **Lesson →** your application code is only as safe as the shell, OS, container, package manager, and agent protocol that build and run it. The weakest 2025–2026 link was the toolchain, not the app.
- **For future →** treat this collection as a checklist for every new machine, repo, and agent setup: harden the box, pin everything by immutable identity, sandbox untrusted inputs, gate irreversible actions.
- **Automate it →** fold the Stage-1h-style static checks (shellcheck, cargo-deny, gitleaks, zizmor) plus the pins from Stage 4 into one `pre-commit` config and one CI workflow, reused across projects.
- **Watch out for →** reading without applying. Each stage ends in a shippable artifact (a hardened `.shellcheckrc`, a `deny.toml`, a sandbox profile). Reading-only progression leaves the box soft.
- **Post-mortem →** at months 3/6/12, re-score every box with `systemd-analyze security`, re-run `cargo deny` and `trivy`, re-freeze pre-commit and Action pins, and confirm no secrets live on `/mnt/c` or in dotfiles.

---

**Docs →** Store this index at `GENERIC_GUIDES/secure-engineering/00-master-index.md`. Cross-link from your knowledge-base root and from the Python curriculum's `00-master-index.md`.

**Next:** `01-shell-scripting-security.md` — Shell Scripting Security.
