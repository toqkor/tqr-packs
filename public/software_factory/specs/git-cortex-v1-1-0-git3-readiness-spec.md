---
type: Specification
title: "git-cortex v1.1.0 — Git 2.98 & Git 3.0+ (SHA-256, Reftable, Explicit Bare) Readiness & Resilience Specification"
description: "SDD Layer-1 EARS specification for upgrading git-cortex to v1.1.0 with full Git 2.98 optimizations, Git 3.0 BreakingChanges readiness (SHA-256 64-hex OIDs, reftable-native refs, safe.bareRepository=explicit across Python and Rust), lossless SHA-1 -> SHA-256 vault migration, GPG signing hang immunity, and self-healing SQLite cache."
tags:
  - software_factory
  - git-cortex
  - git-3
  - sha256
  - reftable
  - sdd
  - ears
status: draft
domain: software_factory
ccm_layer: spec
tqr_version: "2027.01.07"
generated:
  by: agent:software-factory-executor
  at: "2026-12-22T11:08:00Z"
verified: []
stale_after: "2027-06-22"
---

# Specification: `git-cortex` v1.1.0 — Git 2.98 & Git 3.0+ Readiness, Performance & Fault-Tolerance

**SDD check -> SDD (5-ON Trigger #2, #3, #4: architectural Git 3.0+ compatibility upgrade across Python plumbing, Pure Safe Rust hook microkernel, CLI, MCP server, and CI matrix).**

**Primary Sources:**
- [GitHub Blog: Highlights from Git 2.98](https://blog.github.com/open-source/git/highlights-from-git-2-98/)
- [Git Official Documentation: BreakingChanges (Git 3.0)](https://git-scm.com/docs/BreakingChanges)

## 1. Intent & Scope

### 1.1 In-Scope
1. Dual SHA-1 (40-hex) and SHA-256 (64-hex) object-format detection, initialization (`--object-format=sha256`), drawer blob hashing, `INDEX.aaak` generation, code mining, and empty-tree reset checks across `plumbing.py`, `gates.py`, `migrators.py`, `mcp_server.py`, and `rust/src/main.rs`.
2. Full Git 3.0 `safe.bareRepository = explicit` compliance across Python `GitPlumbing` and the native Rust `git-cortex-rs --hook` binary, plus worktree `.git`-file resolution in Rust.
3. Git 2.98 optimizations and capability awareness (`transfer.connectivityCheck=auto`, `fetch.writeCommitGraph=true`, `ls-remote --show-object-format`, `hook.<event>.enabled=false` audit).
4. Dedicated `git_cortex.compat` module exposing `detect_git_version`, `audit_git3_readiness`, `migrate_ref_storage_to_reftable` (`git refs migrate --ref-format=reftable` + `git refs verify`), and lossless `migrate_vault_to_git3` (`sha1 -> sha256 + reftable` with OID remapping across wings, tunnels, FSRS, bitemporal, epigenetics, Zeigarnik, pheromones, attractors, and Captain's Logbooks).
5. Operational resilience: universal `-c commit.gpgsign=false -c tag.gpgSign=false` on internal Cortex Git plumbing commands, bounded ref-lock retry on transient contention, reftable fast-path tip reads, and automatic self-healing rebuild of corrupted `cortex_cache.sqlite3`.
6. CI Git 3.0 readiness gate in `.github/workflows/ci.yml` and public documentation updates (`README.md`, `docs/SPECIFICATION.md`, `docs/USAGE_AND_EXAMPLES.md`).

### 1.2 Out-of-Scope
- Dropping SHA-1 repository support (both SHA-1 and SHA-256 remain first-class).
- Adding external third-party runtime dependencies (`dependencies = []` remains strictly zero-dependency stdlib + Pure Safe Rust).

## 2. EARS Acceptance Criteria (`§1.1–§1.8`)

### §1.1 Dual Object-Format (`sha1` & `sha256`) Plumbing Parity
WHEN `GitPlumbing` operates on a repository initialized with `--object-format=sha256` (or `init_cortex_repo(object_format="sha256")`), the system shall detect `object_format == "sha256"`, compute 64-character SHA-256 Git blob OIDs in `_prepare_drawer_payload`, `INDEX.aaak`, `Blob-SHA` trailers, code mining (`_mine_code_file`), and synthetic anomaly OIDs, and return valid verbatim drawer contents via `cat_file_batch` and `query_hybrid_walk`.

### §1.2 Git 3.0 `safe.bareRepository = explicit` Compliance (Python + Rust)
WHILE `safe.bareRepository=explicit` is active on a bare `git-cortex` repository, BOTH `GitPlumbing` (`run_git`, `_run_git_bytes`) AND the native Rust `reference-transaction` hook (`git-cortex-rs --hook`) shall pass explicit `--git-dir <git_dir>` on every Git subprocess invocation and execute Gate-0 PII checks, drawer commits, focus switches, and cache rebuilds with zero `cannot use bare repository` errors.

### §1.3 Dual SHA-1 / SHA-256 Empty-Tree Reset Gate
WHEN `detect_palace_ghosting` inspects an empty-room reset commit in either a SHA-1 (`4b825dc642cb6eb9a060e54bf8d69288fbee4904`) or SHA-256 (`6ef19b41225c5369f1c104d45d8d85efa9b057b53b14b4b9b939dd74decc5321`) repository, the gate shall recognize both empty-tree OIDs identically.

### §1.4 Git 2.98 Performance & Hook Governance Awareness
WHEN `init_cortex_repo` initializes a vault, the system shall configure `transfer.connectivityCheck=auto` and `fetch.writeCommitGraph=true` alongside `index.sparse=true` and `core.splitIndex=false`, AND `audit_git3_readiness` shall flag Git 3.0 deprecated artifacts (`.git/info/grafts`, `.git/branches`, `.git/remotes`, `core.preferSymlinkRefs=true`, `core.commentString=auto`) and Git 2.98 `hook.reference-transaction.enabled=false` hook disablement.

### §1.5 In-Place Reftable Migration & Lossless SHA-1 -> SHA-256 Vault Migration
WHEN `migrate_ref_storage_to_reftable` runs on a `files`-backed vault, the system shall execute `git refs migrate --ref-format=reftable` and `git refs verify` under `maintenance_flock()`.
WHEN `migrate_vault_to_git3(src_repo, dst_repo, object_format="sha256")` runs, the system shall initialize `dst_repo` with `sha256` + `reftable`, replay drawers, attractors, logbooks, and Wunderkammer records, remap OID-keyed notes (`tunnels`, `fsrs`, `bitemporal`, `epigenetics`, `zeigarnik`, `pheromones`) to the new SHA-256 OIDs, rebuild the SQLite cache, and return a QUIPU-sealed receipt with 100% recall parity.

### §1.6 Non-Interactive Signing Hang Immunity & Contention Resilience
WHILE global `commit.gpgsign=true` or `tag.gpgSign=true` is configured with an unavailable signing program, internal `GitPlumbing` mutations shall pass `-c commit.gpgsign=false -c tag.gpgSign=false` and complete without hanging; transient ref-lock contention on `_cas_update_ref` / `append_note_line` shall retry up to 3 times with bounded backoff.

### §1.7 Self-Healing Ephemeral SQLite Cache
IF `cortex_cache.sqlite3` is malformed or corrupted (`sqlite3.DatabaseError`), THEN `query_hybrid_walk` / cache readers shall unlink the corrupt cache and sidecars, rebuild automatically from Git plumbing truth, and serve the query cleanly.

### §1.8 Zero-Regression Strict Typing, Linting, Rust Parity & Egress Hygiene
The upgraded package shall pass `cargo test`, `mypy --strict src/git_cortex`, `ruff check src tests examples`, `pytest -W error -m "not fuzz_long"`, sterile wheel verification, and 4-surface `tqr factory egress-gate --check-history --check-artifacts` with `0` violations.
