---
type: Runbook
title: "Staging -> Forge -> GitHub Release Conveyor & TQR Core Ecosystem Protocol (v2.3)"
description: "Canonical operational runbook for moving any package smoothly from .factory/ local staging through Forge draft & PR #211/#216 human review dossiers to public GitHub Releases (ORBIT_RELEASED) or local private sealing (LOCAL_SEALED), including the tqr core ecosystem protocol and telemetry feedback loop."
tags: [tqr, software_factory, forge, release, conveyor, staging, github, telemetry, runbook]
status: stable
domain: software_factory
ccm_layer: runbook
tqr_version: "2027.01.07"
generated: { by: "agent:antigravity", at: "2026-12-22T11:30:00Z" }
verified: []
stale_after: "2027-06-22"
---

# Staging → Forge → GitHub Release Conveyor & TQR Core Protocol (`v2.3`)

**Purpose:** Provide one smooth, repeatable, fail-closed conveyor from local `.factory/` staging through Forge (`draft=true` + email_service PR #211/#216-grade human review dossiers) to live GitHub Releases (`ORBIT_RELEASED`) or local-only private sealing (`LOCAL_SEALED`).

**Canonical CLI:** `python3 ~/.local/share/tqr/skills/forge-release-conveyor/scripts/initiate_forge_release.py` (always direct prefix-matchable invocation with `BypassSandbox: true`; never chain with `&&`, `;`, `|`, or `python -c`).

---

## 1. End-to-End 14-State Conveyor Pipeline

```text
IDLE -> INTAKE_RESOLVED -> PACKET_SEALED -> BUMP_PREPARED -> GATES_GREEN
     -> CRITIQUE_PASSED -> RC_STERILE_VERIFIED -> OS_SYNCED
     -> WAITING_HUMAN_TAGS_AND_PUSH
        ├─ [Group B legacy history leak, Founder-authorized] -> HISTORY_SCRUBBED
        ├─ [Public repo: tag + push + gh release + Forge publish + Factory approve] -> ORBIT_RELEASED
        └─ [Private local_only repo: local tag + Forge publish + Factory approve]   -> LOCAL_SEALED

Fail-Closed Terminals: QUARANTINED_BLOCKED (exit 2) | ANDON_QUARANTINED (exit 1)
```

### Phase A — Plan, Bump, Gate, Commit, Sterile RC & Forge Staging (`batch-run`)

Run for a single package or comma-separated wave:

```bash
python3 ~/.local/share/tqr/skills/forge-release-conveyor/scripts/initiate_forge_release.py batch-run --packages git-cortex --bump minor --base-url http://<bind_host>:8001 --json
```

What `batch-run` guarantees automatically:
1. **Archetype & Quarantine Check:** Classifies into one of 9 archetypes; blocks `editorial_corpus` (`QUARANTINED_BLOCKED`) and verifies `git ls-files .factory` is empty.
2. **Manifest + Cargo Parity (`prepare-bump`):** Atomically syncs `pyproject.toml`, `Cargo.toml`, `rust/Cargo.toml`, `Cargo.lock`, `package.json`, `.well-known/mcp/server-card.json`, `src/*/{__init__,_version}.py`, and `CHANGELOG.md`, and appends `.factory/` to `.git/info/exclude` (never `.gitignore`).
3. **Rust Build + `_bin/` Sync Before `pytest` (`run-gates`):** For `rust-python-hybrid` and `ideation_core-stealth-vault`, builds `cargo build --release` + `cargo test`, copies the fresh binary into `src/<pkg>/_bin/<crate>`, then runs `pytest -W error`, `ruff check`, `audit_package_delta`, wheel build, and **Two-Tier Egress Perimeter**:
   - *Tier 1 (Hard Blocking):* Live worktree, wheel contents, and CI workflows (`--no-check-history`).
   - *Tier 2 (Advisory / Publish Gate):* Full git history (`--check-history --no-check-artifacts`), recorded in `var/state/release_conveyor/<slug>.json`.
4. **Non-Interactive Commit (`commit-release`):** Stages tracked edits (+ `CHANGELOG.md` and any pre-staged new files) and commits with `-c commit.gpgsign=false`.
5. **Sterile RC Verification (`verify-rc`):** Installs the freshly built `.whl` into `/tmp/verify_<slug>_rc1` (`pip install --no-deps`), checks metadata version, `import`, and CLI `--help`, then cleans `/tmp/verify_<slug>_rc1`.
6. **7-View TQR OS Sync & 5-Part Review Dossier (`os-sync`):** Updates `#view=factory` (pausing at `review_approval` / `waiting_human` with email_service PR #211/#216-grade human dossier: enterprise/Product rationale, Spec/Plan, Changed Files, Gate Evidence, Door Type), `#view=flows`, `#forge/repos` (RC prerelease + final draft), `#view=enterprise-hub`, `#view=workforce`, `#view=telemetry`, and `#view=framework`.

---

### Phase B — Group B Legacy Git-History Sanitization (Only When `egress_history_clean == false` & Founder Approves `ONE_WAY_DOOR`)

If `batch-status --json` reports `egress_history_clean: false` on a public repo:

```bash
python3 ~/.local/share/tqr/skills/forge-release-conveyor/scripts/initiate_forge_release.py scrub-history --package <slug> --json
```

Invariants enforced by `scrub-history`:
- Snapshots `git ls-tree -r HEAD` blob OIDs (`head_blob_oids`) and SHA-256 checksums before rewriting; preserves 100% of `HEAD` source/test blobs intact (only stripping forbidden legacy docs like `docs/*_UK.md` and scrubbing historical blobs).
- Uses non-self-matching redaction tokens (`REDACTED_API_KEY`, `REDACTED_AWS_KEY`, `REDACTED_GH_TOKEN`, `Bearer example_token`) so `egress_perimeter.py` re-verifies **0 violations** across all 4 surfaces.
- Records `scrub_required_force_push: true` in conveyor state so `publish-release` safely pushes the sanitized branch with `--force-with-lease` / `--force` once authorized.

---

### Phase C — Smooth Promotion From Forge Staging to GitHub (`publish-release` / `batch-publish`, `ONE_WAY_DOOR`)

After Founder sign-off on the `#view=factory` 5-Part Review Dossier (or explicit Founder publication directive):

```bash
# Single package (e.g. git-cortex v1.1.0 showcase release)
python3 ~/.local/share/tqr/skills/forge-release-conveyor/scripts/initiate_forge_release.py publish-release --package git-cortex --base-url http://<bind_host>:8001 --json

# Or full wave
python3 ~/.local/share/tqr/skills/forge-release-conveyor/scripts/initiate_forge_release.py batch-publish --packages qloom,quipu,git-cortex --base-url http://<bind_host>:8001 --json
```

What `publish-release` executes atomically:
1. **Fail-Closed 4-Surface Egress Re-Check** (public repos): aborts if any live, artifact, CI, or git-history violation remains.
2. **Idempotent Non-Interactive Tagging (`-c tag.gpgSign=false`):** Reuses existing local `vX.Y.Zrc1` / `vX.Y.Z` tags if `<tag>^{} == HEAD`; never hangs on SSH/GPG pinentry.
3. **Resilient Remote Push & GitHub Release (Public Repos Only):** Checks `git ls-remote --tags origin` before pushing tags, retries transient network errors (`error connecting`, `eof`, `tls`, `429`, `502`, `503`), and creates/updates the official GitHub Release (`--latest`, uploading built `.whl`/`.tar.gz` assets from `/tmp/forge-dist-<slug>/`).
4. **Forge Release Publish & Factory Seal:** Calls `POST /api/v1/forge/repos/{slug}/releases/{tag}/publish` (flips `draft=false`, stores `published_at`, `github_release_url`, `git_tag_sha`, closes linked Forge issues, moves linked Kanban cards to `done`) and completes `FactoryWorkOrder` (`ORBIT_RELEASED` for public repos, `LOCAL_SEALED` for private local-only repos).

---

## 2. `tqr` Core Ecosystem Release Protocol (`tqr`, `tqr-engine`, `tqr-core`, `ideation_os`)

Core platform and stealth-vault packages follow strict isolation rules:

| Repository | Track / Archetype | `LOCAL_ONLY_PRIVATE_SLUGS` | Remote Push Allowed? | Extra Invariants |
| :--- | :--- | :---: | :---: | :--- |
| `tqr` (`~/.config/tqr`) | `tqr` / `tqr-internal` | Yes | Private only (manual) | Additive Forge DB columns MUST be listed in BOTH `_ADDITIVE_COLUMNS` AND `_ADDITIVE_ALTER_SQL`; run `pytest`, `ruff`, `node --check` on JS views, `tqr domain validate`, and `systemctl --user restart tqr-server.service` + `GET /health` == 200. |
| `tqr-engine` (`${HOME}/src/tqr-engine`) | `tqr` / `tqr-internal` | Yes | **No (`LOCAL_SEALED`)** | Conveyor creates local annotated tags `vX.Y.Zrc1` + `vX.Y.Z` (`-c tag.gpgSign=false`), updates Forge/Factory to `LOCAL_SEALED`, zero `git push` or `gh release`. |
| `tqr-core` | `tqr` / `tqr-internal` | Yes | **No (`LOCAL_SEALED`)** | `cargo build --release` + `cargo test` parity before wheel/C-ABI checks; local tags only. |
| `ideation_os` (`${HOME}/src/ideation_os`) | `stealth` / `ideation_core-stealth-vault` | Yes | **No (`LOCAL_SEALED`, 0 remotes)** | Confirm `PRIVATE_VAULT.lock` and `.local_capability_token` are untracked; NEVER read `.local_capability_token`; run `cargo build --release` + `cargo test` before `pytest`. |
| `editorial_corpus` (`${HOME}/src/editorial_corpus`) | `quarantined` | CISO Blocked | **HARD BLOCKED** | Hard exit `2` (`QUARANTINED_BLOCKED`) across all conveyor commands. |

---

## 3. Telemetry Feedback Loop (`#view=telemetry` & Self-Healing)

After every wave or standalone release, synchronize live telemetry and inspect SLO gates:

1. **Trigger Reconcilers:**
   - `POST http://<bind_host>:8001/api/v1/enterprise/hub/pulse/sync`
   - `POST http://<bind_host>:8001/api/v1/forge/reconcile`
   - `POST http://<bind_host>:8001/api/v1/os/telemetry/self-heal`
2. **Audit `release_conveyor` KPIs (`GET /api/v1/telemetry/snapshot`):**
   - `manifest_cargo_drift_count == 0`
   - `dirty_repos_count == 0`
   - `egress_history_advisory_count == 0` (after Group B scrubbing)
   - `orbit_released_count` matches total shipped public packages; `local_sealed_count` matches private local-only packages; `published_final_releases_count == orbit_released_count + local_sealed_count`.
3. **Quota-Aware Adaptive Routing:** When `#view=telemetry` reports `gemini_frontier < 15%`, route all read-only codebase/transcript recon and independent `code-skeptic` audits to `Model="flash_lite"` and execute release operations through single prefix-matchable `batch-run` / `batch-publish` commands.

---

## 4. Worked Example: `git-cortex v1.1.0` (Git 2.98 & Git 3.0+ Showcase Release)

1. Author EARS Spec (`domains/software_factory/specs/git-cortex-v1-1-0-git3-readiness-spec.md`) and Plan (`domains/software_factory/plans/git-cortex-v1-1-0-git3-readiness-plan.md`), audit via `POST /api/v1/os/factory/spec-audit` and `plan_fuzz.py` (`100/100`), and convene Enterprise Council (`council_of_experts`).
2. Implement code + Rust hook changes, run `cargo test` + `cargo build --release`, sync `_bin/git-cortex-rs`, pass `mypy --strict`, `ruff check`, and `pytest -W error`, and stage any newly created tracked files (`git add src/git_cortex/compat.py tests/test_git3_compat_and_resilience.py`).
3. Run `initiate_forge_release.py batch-run --packages git-cortex --bump minor --json` -> builds `v1.1.0`, verifies sterile RC, emits PR #211/#216 Review Dossier `wo-rel-git-cortex-v1-1-0`.
4. Run `initiate_forge_release.py publish-release --package git-cortex --json` -> pushes `main` + `v1.1.0rc1` + `v1.1.0`, publishes `https://github.com/contributor/git-cortex/releases/tag/v1.1.0` with wheel asset, flips Forge `draft=false`, completes `wo-rel-git-cortex-v1-1-0` (`ORBIT_RELEASED`).
