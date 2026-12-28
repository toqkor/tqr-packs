---
name: forge-release-conveyor
type: Skill
description: Single unified Software Factory and Forge v2.3 release conveyor for ANY repository across ~/src/ and ~/src/projects/ (all 19 flagship/src/hub/stealth repos, tqr core ecosystem, public-pack, pack, and 145+ Forge slugs) covering plan, init, prepare-bump, run-gates, commit-release, verify-rc, os-sync, scrub-history, publish-release, batch-publish, batch-status, and batch-run.
version: 2.3.0
skill_kind: workflow
freedom: medium
status: stable
tags:
  - tqr
  - software_factory
  - forge
  - release
  - conveyor
  - oss
  - semver
  - quipu
  - qloom
ccm_layer: software_factory
tqr_version: "2027.01.07"
generated:
  by: agent:conveyor-arch
  at: "2026-12-22T11:30:00Z"
verified: []
stale_after: "2027-06-22"
metadata:
  icon: "🚀"
---

# Skill: Universal Forge Release Conveyor v2.3 (`forge-release-conveyor`)

**BLUF:** End-to-end Software Factory & Forge v2.3 release conveyor for **any repository** across `~/src/` and `~/src/projects/` — covering all 19 flagship OSS, pack, internal (`tqr`, `tqr-engine`, `tqr-core`), stealth-vault (`public-pack`), static-portal (`maintainer.github.io`), and profile-hub (`pack`) targets plus roadmap-backed `public-pack`/`pack` and 145+ Forge repositories. Builds Rust release artifacts and syncs `src/<pkg>/_bin/<crate>` before `pytest`, enforces a **two-tier egress perimeter gate** (fail-closed live worktree/wheel/CI + `head_blob_oids`-guarded `scrub-history` for legacy leaks), emits **pack PR #211/#216-grade 5-part release dossiers**, persists atomic 14-state FSM state in `~/.local/share/tqr/var/state/release_conveyor/<slug>.json`, syncs all 7 TQR OS views, pauses at `review_approval` (`waiting_human`) / `WAITING_HUMAN_TAGS_AND_PUSH` by default, and provides smooth Founder-authorized promotion from Forge staging to GitHub (`ORBIT_RELEASED`) or local private sealing (`LOCAL_SEALED`) via `publish-release` / `batch-publish`.

## Concept Contract

```yaml
routing:
  when:
    - forge-release-conveyor
    - initiate-forge-release
    - software-factory-release
    - release-any-package
    - ad-hoc-release-conveyor
    - roadmap-release-conveyor
    - prepare-bump
    - commit-release
    - verify-rc
    - batch-status
    - batch-run
    - scrub-history
    - publish-release
    - batch-publish
  reads:
    - domains/software_factory/ccm/README.md
    - domains/software_factory/specs/forge-release-conveyor-spec.md
    - domains/software_factory/plans/forge-release-conveyor-v2-and-flagship-wave-plan.md
    - domains/software_factory/runbooks/staging-to-forge-to-github-release-conveyor.md
    - skills/forge-release-conveyor/references/skill_chains_and_fsm.md
  never_load:
    - okf/ccm-playbook.md
  tools: [run_command, read_file, write_file, edit_file, invoke_subagent]
  computations:
    - ~/.local/share/tqr/skills/forge-release-conveyor/scripts/initiate_forge_release.py
  complements:
    - forge-portfolio-conveyor
    - wf-oss-release
    - public-pack
    - wf-harness-governance
    - public-pack
    - modern-frontend
    - agent-ready-cloudflare
    - agent-owasp-compliance
    - package-version-diff-audit
    - sdd-pattern-matrix
    - classic-tdd
    - semver-gate
    - security-gate
    - rostra-debate
    - eloquence-plain-language-ia
  artifact: optional
```

## 1. Universal 9-Archetype Resolution & Drift Detection

| Archetype | Detection Rule | Local-Only | Examples |
| :--- | :--- | :---: | :--- |
| **`public-pack`** | `PRIVATE_VAULT.lock` present or `slug == "public-pack"` | `True` | `public-pack` (`49.0.0 -> v49.0.1`) |
| **`tqr-internal`** | `track == "tqr"` or `slug in LOCAL_ONLY_PRIVATE_SLUGS` | `True` | `tqr`, `tqr-engine`, `tqr-core` |
| **`web-portal-static`** | `index.html` without `pyproject.toml` | `False` | `maintainer.github.io` (`1.0.0 -> v1.0.1`) |
| **`profile-hub`** | `track == "hub"` without `index.html` | `False` | `pack` (`1.0.0 -> v1.0.1`) |
| **`public-pack`** | `track == "pack"` | `False` | `mcp-spendguard` |
| **`rust-python-hybrid`** | (`Cargo.toml` or `rust/Cargo.toml`) + `pyproject.toml` | `False` | `pause-effect`, `qloom`, `quipu`, `git-cortex`, `eloquence-engine`, `rationale-engine`, `roster-engine`, `rostra`, `taxis`, `siglum`, `semver-gate` |
| **`pure-rust`** | `Cargo.toml` without `pyproject.toml` | `False` | Pure Rust crates |
| **`node-typescript`** | `package.json` without `pyproject.toml` | `False` | Node/TS packages |
| **`pure-python`** | Default fallback | `False` | `pulse-spine`, `Ukrainian-Sentiment-Analysis`, `Ukrainian-Stopwords`, `public-pack`, `public-pack` |

Manifest reader inspects `pyproject.toml`, `Cargo.toml`, `rust/Cargo.toml`, `package.json`, `.well-known/mcp/server-card.json`, and `src/*/{__init__,_version}.py`, flagging `manifest_cargo_drift: true` whenever `pyproject_version` differs from `cargo_version` or `rust_cargo_version`.

## 2. Thirteen CLI Subcommands (Full Staging -> Forge -> GitHub Lifecycle)

Use `python3` (`BypassSandbox: true`, no shell chaining):

```bash
# 1. Preview release plan, archetype, skill chain, and manifest_cargo_drift (read-only)
python3 ~/.local/share/tqr/skills/forge-release-conveyor/scripts/initiate_forge_release.py plan --package quipu --bump patch --json

# 2. Seal QUIPU/2.0 + QLOOM/2.0 + rich PR #211/#216-grade spec.md/plan.md packet
python3 ~/.local/share/tqr/skills/forge-release-conveyor/scripts/initiate_forge_release.py init --package quipu --bump patch --submit-forge --json

# 3. Atomically sync version across pyproject/Cargo/dunder/server-card/Cargo.lock, CHANGELOG.md & .git/info/exclude
python3 ~/.local/share/tqr/skills/forge-release-conveyor/scripts/initiate_forge_release.py prepare-bump --package quipu --version v2.1.3 --json

# 4. Run Rust release build + _bin sync + cargo test (before pytest), lint, delta audit, wheel build & two-tier egress gate
python3 ~/.local/share/tqr/skills/forge-release-conveyor/scripts/initiate_forge_release.py run-gates --package quipu --json

# 5. Safely commit tracked release updates (+ CHANGELOG.md, -c commit.gpgsign=false) with fail-closed .factory/perimeter guard
python3 ~/.local/share/tqr/skills/forge-release-conveyor/scripts/initiate_forge_release.py commit-release --package quipu --json

# 6. Run sterile /tmp/verify_<slug>_rc1 wheel install/import/CLI check or static portal SRI check
python3 ~/.local/share/tqr/skills/forge-release-conveyor/scripts/initiate_forge_release.py verify-rc --package quipu --json

# 7. Sync live TQR OS & pause at review_approval (waiting_human) by default (add --auto-approve to auto-approve)
python3 ~/.local/share/tqr/skills/forge-release-conveyor/scripts/initiate_forge_release.py os-sync --package quipu --base-url http://<bind_host>:8001 --json

# 8. Run full sequential pipeline [init -> prepare-bump] -> run-gates -> commit-release -> verify-rc -> os-sync for a CSV batch
python3 ~/.local/share/tqr/skills/forge-release-conveyor/scripts/initiate_forge_release.py batch-run --packages git-cortex --bump minor --base-url http://<bind_host>:8001 --json

# 9. ONE_WAY_DOOR: head_blob_oids-protected git-filter-repo history scrub (Group B legacy leaks, 100% HEAD parity)
python3 ~/.local/share/tqr/skills/forge-release-conveyor/scripts/initiate_forge_release.py scrub-history --package pause-effect --json

# 10. ONE_WAY_DOOR: Smooth Staging -> Forge -> GitHub publish (or LOCAL_SEALED for private local_only repos)
python3 ~/.local/share/tqr/skills/forge-release-conveyor/scripts/initiate_forge_release.py publish-release --package git-cortex --base-url http://<bind_host>:8001 --json

# 11. ONE_WAY_DOOR: Publish a CSV wave sequentially with idempotent tag checks & TLS/429 backoff
python3 ~/.local/share/tqr/skills/forge-release-conveyor/scripts/initiate_forge_release.py batch-publish --packages qloom,quipu,tqr-engine,public-pack --base-url http://<bind_host>:8001 --json

# 12. Inspect fleet status, ORBIT_RELEASED / LOCAL_SEALED counts, egress advisories & ONE_WAY_DOOR manifest
python3 ~/.local/share/tqr/skills/forge-release-conveyor/scripts/initiate_forge_release.py batch-status --json

# 13. List all discovered Forge targets with archetypes
python3 ~/.local/share/tqr/skills/forge-release-conveyor/scripts/initiate_forge_release.py list-targets --track all --json
```

## 3. Safety Invariants (`ONE_WAY_DOOR`, Two-Tier Egress, Quarantine & Stealth Vault)

- **CISO Quarantine:** `pack` (`CISO_BLOCKED_SLUGS`), `allow_public_release=False`, and tracked `.factory/` fail closed with `QUARANTINED_BLOCKED` (exit `2`).
- **Two-Tier Egress Perimeter (`not local_only`):**
  - *Tier 1 (Hard Blocking):* `egress_gate_head_and_wheel` audits live worktree, packaging, built wheel (`--artifact-path`), and CI workflows (`--no-check-history`); any leak halts `gates_green`.
  - *Tier 2 (ONE_WAY_DOOR Advisory):* `egress_gate_history_advisory` audits git history (`--check-history --no-check-artifacts`), records `egress_history_clean` + `egress_history_violations_count` in conveyor state, and marks repos with `egress_history_clean == False` under `batch-status` `one_way_door_commands` with `# [REQUIRES FOUNDER ONE_WAY_DOOR HISTORY SCRUB/WAIVER BEFORE SHIP.SH]`.
  - Forge local conveyor staging (`POST /api/v1/forge/repos/{slug}/releases` with `local_conveyor_staging: true` and `create_git_tag: false`) enforces Tier 1 fail-closed while attaching Tier 2 history telemetry; real tag/push/sync-gh remain 100% fail-closed on history too.
- **Stealth Vault (`public-pack`):** Enforces `local_only=True`, builds `cargo build --release` + `cargo test` before `pytest`, verifies `PRIVATE_VAULT.lock` and `.local_capability_token` are untracked, and NEVER reads `.local_capability_token`.
- **Human Approval Gate (`review_approval` / `waiting_human`) & Smooth Forge Publish:** `os-sync` advances `FactoryWorkOrder` through `intake -> design_spec -> wave_plan -> build_execute -> gate_verify -> review_approval` with rich human prose notes, attaches pack PR #211/#216-grade PR dossiers, records OTel GenAI `invoke_workflow`, and **stops at `review_approval` (`waiting_human`)** without pushing or tagging. Once the Founder authorizes publication (`ONE_WAY_DOOR`), `publish-release` / `batch-publish` enforces a final 4-surface egress check, runs idempotent `-c tag.gpgSign=false` tagging + `git ls-remote` tag verification + transient-retry `gh release create`, calls `POST /api/v1/forge/repos/{slug}/releases/{ref}/publish` (`draft=false`, closes linked issues, moves Kanban cards to `done`), and completes `FactoryWorkOrder` (`ORBIT_RELEASED` for public repos; `LOCAL_SEALED` with zero remote push for `local_only=True` `tqr*` / `public-pack`).
- **Terminal Eloquence Invariant:** Every generated skill chain preserves `["rostra-debate", "eloquence-plain-language-ia"] == chain[-3:-1]`.
- **Details:** See [references/skill_chains_and_fsm.md](references/skill_chains_and_fsm.md), `staging-to-forge-to-github-release-conveyor.md`, `forge-release-conveyor-spec.md`, and `forge-release-conveyor-v2-and-flagship-wave-plan.md`.
