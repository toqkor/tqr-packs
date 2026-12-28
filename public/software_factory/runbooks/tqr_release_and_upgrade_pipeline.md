---
type: "Runbook"
title: "TQR 10-Phase Release, Maintenance & Upgrade Conveyor Runbook"
description: "Ordered 10-phase release, maintenance, and upgrade conveyor pipeline for TQR Meta-OS, Rust acceleration kernels, 18-wing Knowledge Palace, MCP/HTTP servers, Antigravity CLI sync, and isolated portable bundle exports."
tags: ["tqr", "release", "upgrade", "maintenance", "software_factory", "conveyor", "runbook"]
status: "active"
generated:
  by: "agent:release-runbooks"
  at: "2026-12-15T21:40:00Z"
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: "runbooks"
x-tqr-memory-class: "procedural"
x-tqr-version: "2027.01.05"
---

# TQR 10-Phase Release, Maintenance & Upgrade Conveyor Runbook

**BLUF:** Every TQR framework release, weekly maintenance cycle, and major capability upgrade executes through a deterministic, fail-closed **10-Phase Release Conveyor** (`Phase 0` through `Phase 9`). Automated phases (`0`–`8` and `9a`–`9c`) verify repository drift, state-machine invariants, Safe Rust binaries, 18-Domain Knowledge Palace topology, `QUIPU`/`QLOOM` Triad seals, two-root static typing, security invariants, L0 token budgets, live loopback HTTP/MCP endpoints, and Antigravity CLI (`agy`) synchronization before halting at a mandatory **`ONE_WAY_DOOR` -> `WAITING_HUMAN`** checkpoint prior to any `git tag`, `git push`, or `gh release create`.

- **Domain Router:** [`../ccm/README.md`](../ccm/README.md)
- **Methodology Contract:** [`../methodologies/agent_instructions_software_factory.md`](../methodologies/agent_instructions_software_factory.md)
- **Conveyor Architecture:** [`../architecture/production_line_blueprint.md`](../architecture/production_line_blueprint.md)
- **Root Operator Companion:** [`../../../docs/RELEASE_AND_UPGRADE_RUNBOOK.md`](../../../docs/RELEASE_AND_UPGRADE_RUNBOOK.md)
- **email_service SDK Sync Companion:** [`../../email_service/runbooks/tqr_release_and_sdk_sync_runbook.md`](../../email_service/runbooks/tqr_release_and_sdk_sync_runbook.md)

---

## 1. Conveyor State Machine & Governance Invariants

This runbook embeds a formal finite-state machine compatible with `harness/lint/plan_fuzz.py` (`2 <= states <= 32`, acyclic progression with explicit `andoff_quarantine` and `waiting_human_signoff` boundaries):

```yaml
states:
  - preflight_drift_check
  - plan_fuzz_verified
  - rust_kernels_built
  - palace_triad_sealed
  - static_security_passed
  - governance_okf_passed
  - package_mcp_server_passed
  - agy_hooks_synced
  - portable_export_verified
  - maintain_audit_ready
  - waiting_human_signoff
  - andon_quarantine
  - released
start: preflight_drift_check
terminals:
  - released
  - andon_quarantine
transitions:
  - { from: preflight_drift_check, to: plan_fuzz_verified }
  - { from: preflight_drift_check, to: andon_quarantine }
  - { from: plan_fuzz_verified, to: rust_kernels_built }
  - { from: plan_fuzz_verified, to: andon_quarantine }
  - { from: rust_kernels_built, to: palace_triad_sealed }
  - { from: rust_kernels_built, to: andon_quarantine }
  - { from: palace_triad_sealed, to: static_security_passed }
  - { from: palace_triad_sealed, to: andon_quarantine }
  - { from: static_security_passed, to: governance_okf_passed }
  - { from: static_security_passed, to: andon_quarantine }
  - { from: governance_okf_passed, to: package_mcp_server_passed }
  - { from: governance_okf_passed, to: andon_quarantine }
  - { from: package_mcp_server_passed, to: agy_hooks_synced }
  - { from: package_mcp_server_passed, to: andon_quarantine }
  - { from: agy_hooks_synced, to: portable_export_verified }
  - { from: agy_hooks_synced, to: maintain_audit_ready }
  - { from: agy_hooks_synced, to: andon_quarantine }
  - { from: portable_export_verified, to: maintain_audit_ready }
  - { from: portable_export_verified, to: andon_quarantine }
  - { from: maintain_audit_ready, to: waiting_human_signoff }
  - { from: maintain_audit_ready, to: andon_quarantine }
  - { from: waiting_human_signoff, to: released }
  - { from: waiting_human_signoff, to: andon_quarantine }
```

### Non-Negotiable Release Rules

| Rule ID | Invariant | Enforcement Mechanism |
| :--- | :--- | :--- |
| **REL-01** | **`author != verifier`** | New or updated OKF artifacts keep `verified: []` until an independent reviewer attests them. |
| **REL-02** | **Zero `shell=True` & Direct Prefix Binaries** | All subprocesses pass `list[str]` argv (`CWE-78`); CLI invocations avoid shell chaining or multiline `python -c`. |
| **REL-03** | **Loopback-Only Live Smoke** | `tqr server` and `tqr dashboard serve` bind exclusively to `<bind_host>`, `::1`, or `localhost`. |
| **REL-04** | **Targeted `agy` Symlinking** | Synchronize rules and plugins selectively; never bulk-loop `.ai/skills/*` into `~/.agents/skills/` during targeted domain updates. |
| **REL-05** | **`ONE_WAY_DOOR` Human Sign-Off** | Automated agents halt in `WAITING_HUMAN` before `git tag`, `git push`, `gh pr merge`, or `gh release create`. |

---

## 2. 10-Phase Conveyor Summary Matrix

| Phase | Gate Name | Primary Sensor / CLI | Blocking Exit Criterion |
| :---: | :--- | :--- | :--- |
| **0** | **Stage-0 Preflight & Drift Inventory** | `git status --short` · `tqr doctor` · `RgSearchEngine.doctor()` · `mempalace` | Protected paths untouched; external search/media binaries healthy; SQLite memory store consistent. |
| **1** | **Plan-Fuzz & State Machine Verification** | `plan_fuzz.py --runs 500` · `tqr fsm --intent refactoring` | `PLAN_FUZZ:500/500 EXIT:0`; `200` read-only FSM trials pass with zero filament invariant breaks. |
| **2** | **Rust Kernels & Binary Budgets** | `cargo test` · `cargo build --release` (`tqr_forge_rs`, `tqr-core`) | `#![forbid(unsafe_code)]`; `0` external deps in `tqr-forge-rs`; stripped binary `< 1.2 MB`; hooks `<= 8,000` chars. |
| **3** | **Knowledge Palace, 18-Domain Mesh & Triad** | `tqr palace` · `tqr quipu|qloom|triad verify` · `domain_mesh.py` | All 18 wings, 6 halls, `TUNNELS.yaml`, `mesh_contracts.yaml`, and `QUIPU`/`QLOOM` Merkle seals verified. |
| **4** | **Static Analysis, Security-Gate & Two-Root Mypy** | `ruff check` · Two-Root `mypy` · `tqr security-gate --json` | `0` lint/type errors across core and scripts; `passed: true` (`INV-13`, `INV-17`, `CWE-78`, `CWE-400`). |
| **5** | **Governance, OKF/CCM, orthography & L0 Budgets** | `l0_budget.py` · `okf_ccm_lint.py` · `link_checker.py` · `tqr orthography` | L0 `< 2,000` tokens; `rules/*.md + GEMINI.md <= 76,500 B` (each `< 4,000 B`); `0` broken links; `strict-2026` clean. |
| **6** | **Package, MCP (`triad|full`) & Loopback HTTP** | `pytest -q` · `tqr mcp` · `tqr server` (`<bind_host>`) | Test suite green; MCP registry count parity (`tools.py == server.py == catalog.yaml`); HTTP endpoints `200 OK`. |
| **7** | **Antigravity CLI Sync & Instant Hook Index** | `agy_changelog_sync.py` · `agy_audit.py --strict` · `agy plugin validate` · `tqr-hook` | All skills/rules `< 24 KB`; rules budget `<= 20,000` tokens; hook index, `skills_lock`, and `expel_db.py sync` green. |
| **8** | **Optional Portable / Kilo CLI Bundle Export** | `export_portable.py --target kilo-cli` · `pytest -W error` · `/tmp` `./install.sh --dry-run` | `0` PII/brand/Cyrillic leaks; forbidden domains blocked; isolated `/tmp` Kilo CLI dry-run returns `0`. |
| **9** | **`5S Maintain`, Release Audit & `WAITING_HUMAN`** | `python -m tqr.release audit` · `tqr maintain --json` | Tier-1 CalVer + Tier-2 SemVer parity `PASS`; `drift == 0`; execution halts in `WAITING_HUMAN` before tagging. |

---

## 3. Detailed Phase-by-Phase Execution Procedure

### Phase 0 — Stage-0 Preflight & Drift Inventory

Verify working tree cleanliness, protected-path isolation, system binary availability, and external memory-store integrity before running any mutation or build step.

1. **Inspect Git Working Tree & Protected-Path Guard:**
   Confirm no untracked backups (`.bak`, `.sql`, `.old`), secret files (`.env`, private keys), or immutable read-only corpus sources are modified.
2. **Run Framework & Search Engine Doctor Checks:**
   Verify `tqr doctor` and `RgSearchEngine.doctor()` (`rg`, `rga`, `pandoc`, `pdftotext`, `ffmpeg`).
3. **Audit Memory Store Consistency (`mempalace`):**
   Check status and execute a non-destructive SQLite reconciliation dry-run.

```bash
git -C ~/.config/tqr status --short

tqr doctor

python3 -m tqr search doctor --json

mempalace status

mempalace repair --mode from-sqlite --archive-existing --dry-run
```

**Gate-0 Exit Criterion:** `tqr doctor` reports healthy runtime bindings, all five multimodal search binaries (`rg`, `rga`, `pandoc`, `pdftotext`, `ffmpeg`) resolve on `PATH`, and `mempalace repair --dry-run` reports zero unrecoverable corruption.

---

### Phase 1 — Plan-Fuzz & State Machine Verification

Fuzz-verify the release state machine and run read-only `tqr fsm` filament trials to eliminate unreachable states, ghost transitions, or missing human-approval checkpoints.

```bash
python3 ~/src/tqr/harness/lint/plan_fuzz.py \
  --plan ${TQR_PACKS_ROOT}/software_factory/runbooks/tqr_release_and_upgrade_pipeline.md \
  --runs 500

tqr fsm \
  --intent refactoring \
  --read-only \
  --trials 200 \
  --filament \
  --json
```

**Gate-1 Exit Criterion:** `plan_fuzz.py` emits `PLAN_FUZZ:500/500 EXIT:0` and `tqr fsm` completes `200` read-only filament trials with zero invariant violations.

---

### Phase 2 — Rust Kernels & Binary Budgets

Compile and verify both Safe Rust native acceleration crates (`tqr_forge_rs` and `tqr-core`) and enforce binary size and hook payload ceilings.

1. **`rust/tqr_forge_rs/` Verification:**
   - Must preserve `#![forbid(unsafe_code)]` and zero external crate dependencies (`[dependencies]` empty in `Cargo.toml`).
   - Release profile (`opt-level = 3`, `lto = true`, `codegen-units = 1`, `strip = true`) must produce a stripped binary `< 1.2 MB` copied to `tqr-forge-rs`.
2. **`tqr-core` Verification:**
   - Run `cargo test -j 2` and `cargo build --release` to refresh `tqr-core-rs` and `tqr-hook`.
   - Confirm hook output ceiling remains `<= 8,000` characters (`tqr.security.hook_guard`).

```bash
cargo test --manifest-path ~/.config/tqr/rust/tqr_forge_rs/Cargo.toml

cargo build --release --manifest-path ~/.config/tqr/rust/tqr_forge_rs/Cargo.toml

cp ~/.config/tqr/rust/tqr_forge_rs/target/release/tqr-forge-rs tqr-forge-rs

stat -c "%n %s bytes" tqr-forge-rs

cargo test -j 2 --manifest-path ${HOME}/src/projects/oss/tqr-core/rust/Cargo.toml

cargo build --release --manifest-path ${HOME}/src/projects/oss/tqr-core/rust/Cargo.toml
```

**Gate-2 Exit Criterion:** All Rust unit tests pass, `bin/tqr-forge-rs` is `< 1,258,291` bytes (`< 1.2 MB`), and `bin/tqr-core-rs` + `bin/tqr-hook` execute cleanly.

---

### Phase 3 — Knowledge Palace, 18-Domain Mesh & QUIPU/QLOOM Triad Sealing

Validate spatial memory routing across all 18 wings and 6 canonical halls in [`../../../okf/TUNNELS.yaml`](../../../okf/TUNNELS.yaml), verify exported domain boundaries in [`../../mesh_contracts.yaml`](../../mesh_contracts.yaml), and attest `QUIPU`/`QLOOM` cryptographic Triad seals.

```bash
tqr palace status --json

tqr palace wings --json

tqr palace tunnels --json

tqr palace subset --domains coding,software_factory,email_service,quality --json

tqr quipu verify \
  --file ~/src/tqr/okf/registries/palace_tunnel_topology.quipu

tqr qloom verify \
  --file ~/src/tqr/okf/workflows/palace_cross_domain_synthesis.qloom

tqr triad verify \
  --quipu-file ~/src/tqr/okf/registries/palace_tunnel_topology.quipu \
  --qloom-file ~/src/tqr/okf/workflows/palace_cross_domain_synthesis.qloom

tqr triad verify \
  --quipu-file ${TQR_PACKS_ROOT}/software_factory/registries/factory_lines.quipu \
  --qloom-file ${TQR_PACKS_ROOT}/software_factory/workflows/software_factory_pipeline.qloom

python3 ~/src/tqr/harness/lint/domain_mesh.py \
  --root ~/.config/tqr
```

**Gate-3 Exit Criterion:** `tqr palace` resolves all 18 wings without orphan tunnels, `quipu`/`qloom`/`triad verify` report valid cryptographic knots, and `domain_mesh.py` emits `[RECEIPT] status=OK sensor=domain_mesh ... violations=0`.

---

### Phase 4 — Static Analysis, Security-Gate & Two-Root Type Checking

Run `ruff`, two-root `mypy` (separating package-rooted `src/tqr` from standalone domain/skill scripts so module basenames never collide), and the 29-invariant Defense-in-Depth `security-gate`.

```bash
ruff check \
  ~/src/tqr/src/tqr \
  ~/.config/tqr/tests \
  ~/src/tqr/harness

# Root 1: Core package, test suite, and harness sensors
mypy \
  ~/src/tqr/src/tqr \
  ~/.config/tqr/tests \
  ~/src/tqr/harness

# Root 2: Domain conveyor modules and skill scripts (--explicit-package-bases)
mypy --explicit-package-bases \
  ${TQR_PACKS_ROOT}/software_factory/conveyor \
  ~/.local/share/tqr/skills/agy-sync/scripts \
  ~/.local/share/tqr/skills/export-portable/scripts

# Defense-in-Depth Security Gate (INV-13 defusedxml, INV-17 static SQL, CWE-78, CWE-400)
tqr security-gate ~/src/tqr/src/tqr --json
```

**Gate-4 Exit Criterion:** `ruff check` and both `mypy` roots exit `0`; `tqr security-gate` returns `"passed": true` with zero violations of `INV-13` (`defusedxml`), `INV-17` (static parameterized SQL), `CWE-78` (zero `shell=True`), or `CWE-400` (explicit HTTP/subprocess timeouts).

---

### Phase 5 — Governance, OKF/CCM, orthography & L0 Rules Budget Gates

Audit L0 startup token budgets, rule byte caps, OKF v0.3 frontmatter conformance, Markdown cross-reference integrity, and Ukrainian Orthography 2026 (`strict-2026`) compliance.

- **Budget Ceilings:**
  - Root router (`AGENTS.md` + `ccm/README.md`): `< 2,000` tokens (`l0_budget.py`).
  - Always-available rules aggregate (`rules/*.md` + `GEMINI.md`): `<= 76,500` bytes total, with every individual `rules/*.md` file `< 4,000` bytes.

```bash
python3 ~/src/tqr/harness/lint/l0_budget.py \
  --root ~/.config/tqr

python3 ~/src/tqr/harness/lint/okf_ccm_lint.py \
  --root ~/.config/tqr

python3 ~/src/tqr/harness/lint/link_checker.py \
  --root ~/.config/tqr

tqr orthography check --profile strict-2026 --json
```

**Gate-5 Exit Criterion:** `l0_budget.py` emits `[RECEIPT] status=OK`, `okf_ccm_lint.py` reports `0 blocking errors`, `link_checker.py` reports `total_broken=0`, and `tqr orthography check` passes `strict-2026`.

---

### Phase 6 — Package, MCP (`--profile triad|full`) & Live Loopback HTTP Server Smoke

Execute the full `pytest` suite, verify MCP tool registry count parity across `src/tqr/mcp/tools.py`, `src/tqr/mcp/server.py`, and `catalog.yaml` under both `--profile triad` and `--profile full`, and smoke-test the live loopback HTTP server on `<bind_host>`.

```bash
# 1. Full unit and integration test suite (when debugging a failure, run ONLY `pytest -q <file>::<test>` first before rerunning full suites)
pytest -q

# 2. MCP tool inventory & profile smoke (--profile triad and --profile full)
tqr mcp tools --json
tqr mcp serve --profile triad </dev/null
tqr mcp serve --profile full </dev/null

# 3. Start loopback-only HTTP server in a background task (binds strictly to <bind_host>)
tqr serve --host <bind_host> --port 8000 --no-log-file

# 4. Probe mandatory loopback endpoints for HTTP 200 OK (explicit 15s timeout)
curl -fsS --max-time 15 http://<bind_host>:8000/health
curl -fsS --max-time 15 http://<bind_host>:8000/api/v1/health
curl -fsS --max-time 15 http://<bind_host>:8000/api/v1/doctor
curl -fsS --max-time 15 http://<bind_host>:8000/api/v1/palace/status
curl -fsS --max-time 15 http://<bind_host>:8000/api/v1/palace/wings
curl -fsS --max-time 15 http://<bind_host>:8000/api/v1/palace/tunnels
curl -fsS --max-time 15 "http://<bind_host>:8000/api/v1/search/rg?q=tqr"
curl -fsS --max-time 15 "http://<bind_host>:8000/api/v1/search/rga?q=tqr"
```

**Gate-6 Exit Criterion:** `pytest -q` exits `0`, MCP tool count matches across `mcp/tools.py == mcp/server.py == catalog.yaml`, and every loopback endpoint returns HTTP `200 OK` before stopping the test server task.

---

### Phase 7 — Antigravity CLI Synchronization & Instant Hook Index

Synchronize TQR customizations with the installed Antigravity CLI (`agy`) release, validate plugin manifests, rebuild the native Rust hook routing index, lock skill digests, and sync ExpeL FTS5 experience cards (architecture reference: [`../../../docs/AGY_HOOKS_ARCHITECTURE.md`](../../../docs/AGY_HOOKS_ARCHITECTURE.md)).

> [!IMPORTANT]
> **Targeted Symlink Policy:** Always symlink targeted rules (`rules/*.md -> ~/.gemini/config/plugins/tqr/rules/`) and modular domain plugins (`plugins/tqr-* -> ~/.gemini/config/plugins/`). Never run an unfiltered bulk loop copying or symlinking experimental or archived `.ai/skills/*` entries into `~/.agents/skills/` outside governed manifests.

```bash
# 1. Inspect upstream Antigravity CLI changelog delta
python3 \
  ~/.local/share/tqr/skills/agy-sync/scripts/agy_changelog_sync.py

# 2. Targeted plugin symlink refresh (example: email_delivery_pack & root hooks.json)
ln -sfn ~/.config/tqr/plugins/email_delivery_pack ${HOME}/.gemini/config/plugins/email_delivery_pack
ln -sf ~/.config/tqr/hooks.json ${HOME}/.gemini/config/plugins/tqr/hooks.json

# 3. Strict 24KB cap, 20K-token rules budget, and hook schema conformance audit
python3 \
  ~/.local/share/tqr/skills/agy-sync/scripts/agy_audit.py --strict

# 4. Validate Antigravity plugin manifests
agy plugin validate ${HOME}/.gemini/config/plugins/tqr
agy plugin validate ~/.config/tqr/plugins/email_delivery_pack

# 5. Rebuild instant Rust hook index, verify skills_lock digests, and sync ExpeL FTS5 DB
tqr-hook build-index

python3 -m tqr.security.skills_lock sync --json

python3 \
  ~/.local/share/tqr/vaults/kaizen/expel_db.py sync
```

**Gate-7 Exit Criterion:** `agy_audit.py --strict` and `agy plugin validate` exit `0`, `tqr-hook build-index` refreshes the JIT routing table cleanly, `tqr.security.skills_lock` confirms tamper-free skill hashes, and `expel_db.py sync` updates `~/.local/share/tqr/vaults/kaizen/experiences.db`.

---

### Phase 8 — Optional Portable / Kilo CLI Bundle Export (Isolated)

When publishing an external, English-only `agent-pack` distribution for Kilo CLI or third-party coding agents, build the anonymized archive, run the zero-warning portable test suite, and verify the installer inside an isolated `/tmp` directory. Forbidden internal domains (`capital_allocation`, `email_service`, `editorial_corpus`, `leadership`, `ideation`) are hard-blocked by `assert_not_forbidden()` and `sanitizer_firewall.audit_archive_zero_leakage()`.

```bash
# 1. Generate anonymized portable bundle targeting Kilo CLI
python3 \
  ~/.local/share/tqr/skills/export-portable/scripts/export_portable.py \
  --target kilo-cli \
  --domains coding,software_factory,quality,decision_making,directives

# 2. Run portable bundle zero-leakage & schema regression tests
pytest -q -W error \
  ~/.config/tqr/tests/test_portable_agent_pack.py

# 3. Unpack in isolated /tmp staging directory and execute dry-run Kilo CLI install
mkdir -p /tmp/tqr-portable-smoke
tar -xzf ~/.config/tqr/artifacts/exports/portable/agent-pack-latest.tar.gz -C /tmp/tqr-portable-smoke
/tmp/tqr-portable-smoke/agent-pack/install.sh \
  --scope user \
  --target kilo-cli \
  --dry-run \
  --report-json
rm -rf /tmp/tqr-portable-smoke
```

**Gate-8 Exit Criterion:** `export_portable.py` passes `audit_archive_zero_leakage()`, `test_portable_agent_pack.py` passes under `-W error`, and the isolated `/tmp` `./install.sh --dry-run --report-json` exits `0` without mutating host dotfiles.

---

### Phase 9 — `5S Maintain`, Release Audit & `ONE_WAY_DOOR` Human Sign-Off

Execute Dual-Tier version parity verification ([`../../../src/tqr/release.py`](../../../src/tqr/release.py)), run 5S repository drift checks, align version strings across manifests, prepare the Conventional Commit, and **halt in `WAITING_HUMAN`**.

#### Dual-Tier Version Synchronization Surface

| Tier | Format | Governed Files |
| :--- | :--- | :--- |
| **Tier-1 (TQR Meta-OS)** | CalVer (`YYYY.MM.DD` / `vYYYY.MM.NN`) | `pyproject.toml`, `src/tqr/config.py` (`__version__`), `AGENTS.md`, `MANIFEST.md`, `CHANGELOG.md`, `README.md`, `catalog.yaml` (`release` + `runtime.version`), `install.sh`, `~/.gemini/config/plugins/tqr/plugin.json` |
| **Tier-2 (Engine & OSS Kernels)** | SemVer (`X.Y.Z`) | `~/src/tqr-engine/pyproject.toml`, `~/src/projects/oss/tqr-core/pyproject.toml`, `~/src/projects/oss/tqr-core/rust/Cargo.toml`, `~/src/projects/oss/quipu/pyproject.toml` |

```bash
# 1. Preview CalVer bump across Tier-1 manifests (dry-run first)
python3 -m tqr.release bump \
  --tier meta \
  --to 2027.01.04 \
  --dry-run

# 2. Verify Dual-Tier version parity and optional SemVer ABI gate
python3 -m tqr.release audit \
  --semver-gate \
  --json

# 3. Run 5S repository maintenance, L2 drift contracts, and Orbit subpackage check
tqr maintain --json
tqr orbit status --json
```

> [!CAUTION]
> **MANDATORY `ONE_WAY_DOOR` -> `WAITING_HUMAN` PAUSE:**
> Once `python -m tqr.release audit` returns `"ok": true` and `tqr maintain --json` returns `"status": "PASS"`, the agent **MUST STOP** in state `WAITING_HUMAN` and emit the release readiness dossier. Agents **MUST NEVER** execute `git tag`, `git push`, `gh pr merge`, or `gh release create`.

#### Maintainer-Only Sign-Off Commands (Executed Exclusively by Human Maintainer)

```bash
# Human Maintainer ONLY — after reviewing Phase 0..9 receipts:
git -C ~/.config/tqr commit -S -m "chore(release): v2027.01.04"
git -C ~/.config/tqr tag -s v2027.01.04 -m "TQR v2027.01.04"
git -C ~/.config/tqr push origin main --follow-tags
gh release create v2027.01.04 --verify-tag --generate-notes
```

---

## 4. Failure Triage & Andon Quarantine Recovery

| Failed Phase | Symptom / Blocker | Deterministic Remediation |
| :---: | :--- | :--- |
| **Phase 2** | `tqr-forge-rs` binary `>= 1.2 MB` or external crate added | Remove external crate from `rust/tqr_forge_rs/Cargo.toml`; verify `strip = true` and `lto = true`. |
| **Phase 3** | `ERR-MESH-BROKEN-EXPORT` or `triad verify` mismatch | Fix missing path in `domains/mesh_contracts.yaml` or re-seal `.quipu`/`.qloom` digest knots. |
| **Phase 4** | `mypy` duplicate module error across `scripts/` | Keep package modules in Root-1 `mypy` and pass `--explicit-package-bases` on Root-2 script directories. |
| **Phase 5** | `ERR-L0-001` or rule file `>= 4,000 B` | Move detailed reference tables from `AGENTS.md` / `rules/*.md` into `L2/L3` domain files (`ccm/`). |
| **Phase 6** | Port `8000` occupied during loopback smoke | Omit `--strict-port` so `tqr.server.cli.find_free_loopback_port()` binds the next free `<bind_host>` port, or pass `--port 8010`. |
| **Phase 9** | `tqr.release audit` reports `MISMATCH` | Align `src/tqr/config.py`, `CHANGELOG.md`, `README.md`, and run `python -m tqr.release bump --tier meta --to <VER>`. |
