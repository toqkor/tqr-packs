---
type: Plan
title: "git-cortex v1.1.0 — Git 2.98 & Git 3.0+ Readiness Execution Plan"
description: "SDD Layer-2 plan for upgrading git-cortex to v1.1.0 with formal plan_fuzz-verified YAML FSM, Python+Rust implementation slices, verification gates, and Forge/Conveyor v2.3 release workflow."
tags:
  - software_factory
  - git-cortex
  - git-3
  - plan
  - sdd
  - fsm
status: draft
domain: software_factory
ccm_layer: plan
tqr_version: "2027.01.07"
generated:
  by: agent:software-factory-executor
  at: "2026-12-22T11:08:00Z"
verified: []
stale_after: "2027-06-22"
---

# Plan: `git-cortex` v1.1.0 (Git 2.98 & Git 3.0+ Readiness, Performance & Fault-Tolerance)

**Spec:** [git-cortex-v1-1-0-git3-readiness-spec.md](../specs/git-cortex-v1-1-0-git3-readiness-spec.md) (`§1.1–§1.8`).

## 1. BSSN Trade-Off Table

| Axis | Rejected Alternative | Chosen BSSN Design | Residual Risk & Mitigation |
| :--- | :--- | :--- | :--- |
| **Object-Format Migration** | Wait for experimental `git` in-place SHA-1->SHA-256 interop | Deterministic lossless `migrate_vault_to_git3(src, dst, object_format="sha256")` replaying drawers/notes & remapping OIDs | Non-destructive to `src_repo`; verified by 100% recall parity test & QUIPU seal. |
| **Bare Repo Hardening** | Rely on user setting `safe.bareRepository=all` | Explicit `--git-dir <git_dir>` in both Python `GitPlumbing` and Rust `git-cortex-rs --hook` | Tested directly under `safe.bareRepository=explicit` env config. |
| **Corrupt Cache Recovery** | Fail closed and force manual CLI rebuild | Automatic unlink + single transparent rebuild from Git plumbing truth (`refs/wings/*`, `refs/notes/*`) | Bounded to 1 retry so persistent filesystem errors still surface cleanly. |
| **Release Pipeline** | Ad-hoc manual tagging & GitHub release | Full Software Factory + Enterprise Council + `forge-release-conveyor` v2.3 (`batch-run --bump minor` -> `publish-release`) | Enforces 4-surface `egress-gate`, sterile RC wheel, and 7-view TQR OS sync. |

## 2. Formal Release & Migration FSM (`plan_fuzz.py` Verified)

```yaml
fsm: git_cortex_v1_1_0_git3_release
start: SPEC_DRAFTED
terminals:
  - ORBIT_RELEASED
  - ANDON_QUARANTINED

states:
  - SPEC_DRAFTED
  - COUNCIL_APPROVED
  - RUST_AND_PYTHON_BUILT
  - GIT3_MATRIX_VERIFIED
  - CONVEYOR_SYNCED
  - ORBIT_RELEASED
  - ANDON_QUARANTINED

transitions:
  - { from: SPEC_DRAFTED,          to: COUNCIL_APPROVED,      on: spec_audit_and_enterprise_council_pass }
  - { from: SPEC_DRAFTED,          to: ANDON_QUARANTINED,     on: spec_audit_block }
  - { from: COUNCIL_APPROVED,      to: RUST_AND_PYTHON_BUILT, on: rust_release_and_python_compat_implemented }
  - { from: RUST_AND_PYTHON_BUILT, to: GIT3_MATRIX_VERIFIED,  on: cargo_mypy_ruff_pytest_git3_pass }
  - { from: RUST_AND_PYTHON_BUILT, to: ANDON_QUARANTINED,     on: build_or_test_regression }
  - { from: GIT3_MATRIX_VERIFIED,  to: CONVEYOR_SYNCED,       on: conveyor_v23_batch_run_and_os_sync_pass }
  - { from: GIT3_MATRIX_VERIFIED,  to: ANDON_QUARANTINED,     on: egress_or_sterile_rc_failure }
  - { from: CONVEYOR_SYNCED,       to: ORBIT_RELEASED,        on: conveyor_v23_publish_release_github_and_forge }
  - { from: CONVEYOR_SYNCED,       to: ANDON_QUARANTINED,     on: github_or_forge_publish_error }
```

## 3. Task Breakdown & Verification Gates

1. **Rust Microkernel (`rust/src/main.rs`):** explicit `--git-dir` on all Git commands, `.git`-file worktree/bare `resolve_git_dir`, `extensions.objectformat` parsing, scoped stdin thread, Rust unit test, `cargo build --release` + `cargo test` + `_bin/git-cortex-rs` sync.
2. **Python Core (`plumbing.py`, `gates.py`, `migrators.py`, `cache.py`, `compat.py`, `cli.py`, `mcp_server.py`, `__init__.py`):** dual SHA-1/SHA-256 object format, `safe.bareRepository=explicit`, GPG hang immunity, ref-lock retry, self-healing SQLite cache, Git 2.98 config & `audit_git3_readiness`, `migrate_ref_storage_to_reftable`, `migrate_vault_to_git3`.
3. **CI, Docs & Tests (`.github/workflows/ci.yml`, `README.md`, `docs/`, `tests/test_git3_compat_and_resilience.py`):** real SHA-256 + reftable + explicit bare + migration + corrupt-cache + GPG-hang tests.
4. **Conveyor v2.3 Release:** `batch-run --packages git-cortex --bump minor` -> `publish-release --package git-cortex` -> live GitHub Release `v1.1.0` + Forge `draft=false` + `wo-rel-git-cortex-v1-1-0` `completed`.
