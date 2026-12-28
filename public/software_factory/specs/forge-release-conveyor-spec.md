---
type: Specification
title: Forge Release Conveyor Universal Initiator & Lifecycle Specification (v2.3)
description: EARS specification for the universal forge-release-conveyor v2.3 skill, CLI toolkit, Forge discovery/contracts, persistent 13-state FSM, Staging -> Forge -> GitHub promotion API, head_blob_oids-protected history scrub, tqr core ecosystem release protocol, and 7-view TQR OS Software Factory sync across all 19 flagship/src/hub/stealth repos and 145+ Forge repositories.
tags:
  - software_factory
  - forge
  - release
  - conveyor
  - sdd
  - ears
  - v2
status: draft
domain: software_factory
ccm_layer: spec
tqr_version: "2027.01.07"
generated:
  by: agent:conveyor-arch
  at: "2026-12-22T10:35:00Z"
verified: []
stale_after: "2027-06-22"
---

# Specification: Universal Forge Release Conveyor v2.3 (`forge-release-conveyor`)

**Purpose:** Provide a single deterministic Software Factory & Forge release conveyor (`forge-release-conveyor` v2.3) capable of taking **any repository** across `~/src/` and `~/src/projects/` (all 19 flagship, OSS, enterprise, internal, stealth-vault, static-portal, and profile-hub repositories, core `tqr` ecosystem packages, plus roadmap-backed `email_delivery_sdk`/`smtp_service` and 145+ discovered Forge repositories) smoothly from `.factory/` staging intake through bump preparation, quality/egress gates, sterile RC verification, 7-view TQR OS & email_service PR #211/#216 Human Review Dossiers, optional Founder-authorized history sanitization, and live GitHub / `LOCAL_SEALED` Orbit promotion.

## EARS Requirements

### §1.1 Universal Forge Package Resolution & 9-Archetype Classification
WHEN a user or agent invokes `forge-release-conveyor` with a package name, alias, or Forge slug (all 19 flagship/src/hub/stealth targets, `email_delivery_sdk`/`smtp_service`, or any repository discovered via `discover_forge_repos()`, `KNOWN_STANDALONE_PATHS`, or `ForgeDatabase().list_repos()` fallback, or matching `[project].name` / `[package].name`), the system shall deterministically resolve the repository record, filesystem path, track, `local_only` flag, and archetype among:
1. `ideation_core-stealth-vault` (`PRIVATE_VAULT.lock` present or `slug == "ideation_os"`, always `local_only=True`, `visibility="private"`).
2. `tqr-internal` (`track == "tqr"` or `slug in LOCAL_ONLY_PRIVATE_SLUGS`, always `local_only=True`, `visibility="private"`).
3. `web-portal-static` (`index.html` present without `pyproject.toml`, e.g. `contributor.github.io`).
4. `profile-hub` (`track == "hub"` without `index.html`, e.g. `contributor`).
5. `open-core-enterprise` (`track == "enterprise"`, e.g. `mcp-spendguard`).
6. `rust-python-hybrid` ((`Cargo.toml` or `rust/Cargo.toml`) and `pyproject.toml` present).
7. `pure-rust` (`Cargo.toml` present without `pyproject.toml`).
8. `node-typescript` (`package.json` present without `pyproject.toml`).
9. `pure-python` (fallback).

### §1.2 CISO Quarantine & Stealth-Vault Privacy Firewall
IF the target slug is in `CISO_BLOCKED_SLUGS` (`editorial_corpus`) or sets `allow_public_release=False` or tracks `.factory/` in git, the system shall abort immediately with `PermissionError` (`QUARANTINED_BLOCKED`, exit code `2`).
WHILE the target slug is in `LOCAL_ONLY_PRIVATE_SLUGS` (`tqr`, `tqr-engine`, `tqr-core`, `ideation_os`, `editorial_corpus-citeguard`, `editorial_corpus-zeigarnik-citation-verifier`) or carries `PRIVATE_VAULT.lock`, the system shall enforce `local_only=True`, `visibility="private"`, zero public egress commands, and never read `.local_capability_token`.

### §1.3 Mode A (`roadmap_conveyor`) & Mode B (`ad_hoc_synthesized`)
WHEN an active roadmap ledger exists (`progress-2027.json` / `roadmap.json`) and no explicit `--version`/`--bump` override is passed, the system shall operate in Mode A (`roadmap_conveyor`).
WHEN no roadmap ledger exists or `--version`/`--bump` is supplied, the system shall operate in Mode B (`ad_hoc_synthesized`): reading `pyproject.toml`, `Cargo.toml`, `rust/Cargo.toml`, `package.json`, `.well-known/mcp/server-card.json`, and `src/*/{__init__,_version}.py`, computing `manifest_cargo_drift` whenever `pyproject_version` differs from `cargo_version`/`rust_cargo_version`, handling untagged repositories (`ideation_os` `49.0.0 -> v49.0.1`, `contributor.github.io` `1.0.0 -> v1.0.1`, `contributor` `1.0.0 -> v1.0.1`) and 0-commit drift/patch bumps, reporting `manifest_cargo_drift` and `dirty`, and synthesizing verified `packet.json`, `packet.quipu` (`QUIPU/2.0`), `packet.qloom` (`QLOOM/2.0`), `spec.md`, and `plan.md`.

### §1.4 Per-Project & Per-Archetype Skill Chain Synthesis
The system shall emit a deterministic ordered skill chain tailored to the target project and archetype, ALWAYS preserving `["rostra-debate", "eloquence-plain-language-ia"] == chain[-3:-1]` immediately before the terminal release skill (`wf-oss-release`, `email_delivery_sdk-release`, `wf-harness-governance`, or `forge-portfolio-conveyor`).

### §1.5 Persistent Atomic Conveyor State
WHEN any mutating lifecycle subcommand (`init`, `prepare-bump`, `run-gates`, `verify-rc`, `os-sync`) executes (without `--dry-run`), the system shall atomically persist per-slug FSM state and verification receipts under `~/.local/share/tqr/state/release_conveyor/<slug>.json` (overridable via `TQR_RELEASE_CONVEYOR_STATE_DIR` for isolated testing).

### §1.6 Atomic Manifest & Changelog Preparation (`prepare-bump`)
WHEN `prepare-bump` is invoked, the system shall atomically update versions across existing `pyproject.toml`, `Cargo.toml`, `rust/Cargo.toml`, `package.json`, `src/*/{__init__,_version}.py`, and `.well-known/mcp/server-card.json`, refresh `Cargo.lock` / `rust/Cargo.lock` via `cargo check --offline` (non-fatal if offline cache missing, syncing root crate version entry if needed), prepend `## [X.Y.Z] - YYYY-MM-DD` to `CHANGELOG.md` if missing, ensure `.factory/` and `.factory` appear in `<repo>/.git/info/exclude` (never `.gitignore`), and persist `fsm_state: "BUMP_PREPARED"`.

### §1.7 Archetype Quality, Packaging & Egress Gates (`run-gates`)
WHEN `run-gates` is invoked, the system shall execute archetype-appropriate deterministic checks (`shell=False`, `timeout=180`):
- **Python / Hybrid / enterprise / Internal:** `pytest -q`, `ruff check`, `cargo test` (if `Cargo.toml` or `rust/Cargo.toml` exists), `audit_package_delta.py --base <latest_tag> --target WORKTREE` (if `latest_tag` exists), `python -m build --outdir /tmp/forge-dist-<slug>` (cleaning newly created stray `*.egg-info`/`build` dirs) + `py.typed` wheel verification when typing is declared.
- **Public repos (`not local_only`):** `tqr factory egress-gate --repo-dir <path> --track <track> --check-history` and `git ls-files .factory` empty.
- **`ideation_core-stealth-vault`:** `git ls-files PRIVATE_VAULT.lock .local_capability_token` empty, `pytest -q`, `cargo test --manifest-path rust/Cargo.toml`.
- **`web-portal-static` / `profile-hub`:** JSON validation under `.well-known/`, SHA-384 SRI verification of local `assets/*` referenced by `index.html`, and zero tracked leaks of `tqr-engine`/`ideation_os`/`editorial_corpus_bot`.
The system shall persist `gates_green: true`, `fsm_state: "GATES_GREEN"` (exit `0`) or `gates_green: false`, `fsm_state: "ANDON_HALTED"` (exit `1`).

### §1.8 Sterile RC Artifact & Static Portal Verification (`verify-rc`)
WHEN `verify-rc` is invoked:
- For Python/Hybrid/enterprise/Internal packages, the system shall create `/tmp/verify_<slug>_rc1`, install `/tmp/forge-dist-<slug>/*.whl` with `pip install --no-deps --force-reinstall`, verify distribution version, module import/`__version__`, and CLI `--help` exit `0` (cleanly handling external deps omitted under `--no-deps`), unconditionally remove `/tmp/verify_<slug>_rc1`, and persist `fsm_state: "RC_STERILE_VERIFIED"`, `sterile_rc_verified: true`.
- For `web-portal-static` / `profile-hub`, the system shall verify `.well-known/` JSON, `index.html` SHA-384 SRI, and `README.md`/`llms.txt`/`index.md` consistency, and persist `RC_STERILE_VERIFIED`.

### §1.9 Live 7-View TQR OS Synchronization (`os-sync`)
WHEN `os-sync` is invoked against `http://<bind_host>:8001` (using `urllib.request.ProxyHandler({})`, `timeout=30`, retry on transient 503/busy), the system shall idempotently synchronize:
- `#view=factory`: `launch`, `compile-chain`, `hire-squad` (`assigned_role_id="corp-tech-lead-engineer"`, `verifier_role_id="corp-vp-qa-reliability"`), `advance-stage` (`actor_role_id="corp-vp-qa-reliability"`), `approve` (`approver_role_id="corp-coo-operations"`).
- `#view=flows`: `GET /matrix`, `POST /node-action`, `POST /reconcile`.
- `#forge/repos`: `POST /issues`, `POST /pulls`, `POST /repos/{slug}/releases` (RC prerelease + final draft with `create_git_tag=False` -> `waiting_human=True`), `POST /repos/reconcile-git`.
- `#view=workforce` & `#view=telemetry`: worker scoped memory, worker outcome, and `POST /api/v1/telemetry/genai/record`.
Idempotent HTTP `409`/`422`/duplicate-tag `400` responses shall be recorded cleanly without aborting the sync, persisting `os_synced: true`.

### §1.10 Fleet Batch Status & Founder `ONE_WAY_DOOR` Handoff (`batch-status`)
WHEN `batch-status` is invoked, the system shall scan all 19 flagship/src/hub/stealth targets and `~/.local/share/tqr/state/release_conveyor/*.json` and emit a fleet summary including FSM states, versions, `manifest_cargo_drift`, `dirty`, `sterile_rc_verified`, `os_synced`, and non-executed `one_way_door_commands` for Founder tag/push approval.

### §1.11 Formal 14-State Release Conveyor FSM
The conveyor shall conform to the 14-state FSM validated by `plan_fuzz.py`:
`IDLE -> INTAKE_RESOLVED -> PACKET_SEALED -> BUMP_PREPARED -> GATES_GREEN -> CRITIQUE_PASSED -> RC_STERILE_VERIFIED -> OS_SYNCED -> WAITING_HUMAN_TAGS_AND_PUSH -> [HISTORY_SCRUBBED] -> ORBIT_RELEASED | LOCAL_SEALED`, with fail-closed terminals `QUARANTINED_BLOCKED` and `ANDON_QUARANTINED`.

### §1.12 Forge Draft-to-Published Promotion API
WHEN `POST /api/v1/forge/repos/{slug}/releases/{release_ref}/publish` or `PATCH /api/v1/forge/repos/{slug}/releases/{release_ref}` transitions `draft` to `false`, the Forge router shall enforce 4-surface public egress (`check_history=True, check_artifacts=True`) on non-`local_only` repositories, persist `draft=0`, `published_at`, `github_release_url`, and `git_tag_sha`, emit a `release_published` event/notification, and close linked release issues and Kanban cards (`column="done"`).

### §1.13 `head_blob_oids`-Protected History Sanitization (`scrub-history`)
WHEN `initiate_forge_release.py scrub-history --package <slug>` runs on an authorized public repository with legacy `git_history` violations, the conveyor shall snapshot 100% of `HEAD` tracked file SHA-256 digests and `HEAD^{tree}` blob OIDs, remove non-`HEAD` forbidden historical paths (`--invert-paths`), scrub only non-`HEAD` historical blob secrets/brand/email leaks (`blob.original_id not in HEAD_OIDS`), rewrite non-allowlisted historical commit author/committer emails to `contributor@users.noreply.github.com`, prune unreachable objects, restore `origin` remote URL without fetching un-scrubbed remote refs, assert 100% `HEAD` file SHA-256 identity, and verify `0` violations on 4-surface `egress-gate`.

### §1.14 Seamless Staging -> Forge -> GitHub Promotion (`publish-release` & `batch-publish`)
WHEN `initiate_forge_release.py publish-release --package <slug>` (or `batch-publish`) runs after Founder sign-off, the conveyor shall create non-GPG-hanging annotated tags (`-c tag.gpgSign=false`), enforce 4-surface `egress-gate --check-history --check-artifacts` on public repositories, push the active default branch (`main`/`master`) and tags to `origin` (`--force` only when `--force-with-lease-history` is explicitly set for scrubbed repositories), create or update the official GitHub Release via `gh release create` (`cwd=repo_path`) with PR #211/#216 release notes and audited wheel assets, seal local tags without remote push for `local_only=True` repositories, promote the Forge release (`draft=false`), complete the Factory WorkOrder (`wo-rel-*` -> `status="completed"`), and persist `ORBIT_RELEASED` or `LOCAL_SEALED`.

### §1.15 `tqr` Core Ecosystem Release Protocol
WHILE releasing core `tqr` ecosystem packages (`tqr`, `tqr-engine`, `tqr-core`, `ideation_os`), the conveyor shall enforce `local_only=True`, zero public PyPI/GitHub egress, sterile RC/import verification, `LOCAL_SEALED` local annotated tags, and live `tqr-server.service` 7-view health parity.
