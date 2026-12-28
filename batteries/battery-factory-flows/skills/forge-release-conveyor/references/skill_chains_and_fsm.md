---
type: Reference
title: Forge Release Conveyor v2.3 Skill Chains, 14-State FSM & 7-View OS Sync
description: Reference 14-state FSM, tailored per-project skill chains, sterile RC verification protocol, Staging -> Forge -> GitHub promotion, and 7-view TQR OS synchronization map for forge-release-conveyor v2.3.
tags:
  - software_factory
  - forge
  - release
  - fsm
  - skill-chaining
status: stable
domain: software_factory
ccm_layer: reference
tqr_version: "2027.01.07"
generated:
  by: agent:conveyor-arch
  at: "2026-12-22T11:30:00Z"
verified: []
stale_after: "2027-06-22"
---

# Skill Chains, 14-State Release FSM & 7-View OS Sync (v2.3)

## 1. Formal 14-State Release Conveyor FSM

Happy path (`IDLE -> ORBIT_RELEASED | LOCAL_SEALED`):
`IDLE -> INTAKE_RESOLVED -> PACKET_SEALED -> BUMP_PREPARED -> GATES_GREEN -> CRITIQUE_PASSED -> RC_STERILE_VERIFIED -> OS_SYNCED -> WAITING_HUMAN_TAGS_AND_PUSH -> [HISTORY_SCRUBBED] -> (ORBIT_RELEASED | LOCAL_SEALED)`

Fail-closed terminals:
- `QUARANTINED_BLOCKED`: triggered on `CISO_BLOCKED_SLUGS` (`pack`), `allow_public_release=False`, or tracked `.factory/` (CLI exit `2`).
- `ANDON_QUARANTINED` (runtime state `ANDON_HALTED` in per-slug JSON): triggered on failing `pytest`, `ruff`, `cargo test`, `audit_package_delta`, wheel/`py.typed`, `egress-gate`, SRI/vault, or sterile RC checks (CLI exit `1`).

Success terminals (after Founder `ONE_WAY_DOOR` sign-off via `publish-release` / `batch-publish`):
- `ORBIT_RELEASED`: public repo verified clean across all 4 egress surfaces, tagged (`-c tag.gpgSign=false`), pushed, official GitHub Release live (`isDraft=false` with wheel assets), Forge release published (`draft=false`), and `FactoryWorkOrder` completed.
- `LOCAL_SEALED`: private `local_only=True` repo (`tqr`, `tqr-engine`, `tqr-core`, `public-pack`) locally tagged (`-c tag.gpgSign=false`), zero remote push, Forge release promoted, and `FactoryWorkOrder` completed.

Per-slug state is persisted atomically at `~/.local/share/tqr/var/state/release_conveyor/<slug>.json`.

## 2. Per-Project & Per-Archetype Skill Chains

Every chain strictly satisfies `chain[-3:-1] == ["rostra-debate", "eloquence-plain-language-ia"]`:

| Target / Archetype | Specialized Middle Skills | Terminal Skill |
| :--- | :--- | :--- |
| `public-pack` | `public-pack -> public-pack -> classic-tdd -> public-pack -> semver-gate -> public-pack` | `public-pack` |
| `public-pack` | `package-version-diff-audit -> classic-tdd -> semver-gate -> security-gate` | `wf-oss-release` |
| `mcp-spendguard` (`public-pack`) | `sdd-pattern-matrix -> package-version-diff-audit -> classic-tdd -> tqr-rust-core -> agent-owasp-compliance -> semver-gate -> security-gate` | `wf-oss-release` |
| `roster-engine` | `sdd-pattern-matrix -> package-version-diff-audit -> classic-tdd -> tqr-rust-core -> roster-orchestrator -> semver-gate -> security-gate` | `wf-oss-release` |
| `siglum` | `sdd-pattern-matrix -> package-version-diff-audit -> classic-tdd -> tqr-rust-core -> open-knowledge-format -> semver-gate -> security-gate` | `wf-oss-release` |
| `pause-effect`, `qloom`, `quipu`, `eloquence-engine`, `rationale-engine`, `taxis` | `sdd-pattern-matrix -> package-version-diff-audit -> classic-tdd -> tqr-rust-core -> <domain-skill> -> semver-gate -> security-gate` | `wf-oss-release` |
| `pulse-spine` | `sdd-pattern-matrix -> package-version-diff-audit -> classic-tdd -> python-release-workflow -> semver-gate -> security-gate` | `wf-oss-release` |
| `Ukrainian-Sentiment-Analysis`, `Ukrainian-Stopwords` | `sdd-pattern-matrix -> package-version-diff-audit -> classic-tdd -> ukrainian-philology-lexicography -> semver-gate -> security-gate` | `wf-oss-release` |
| `tqr-engine` (`tqr-internal`) | `sdd-pattern-matrix -> classic-tdd -> python-defense-in-depth -> semver-gate -> security-gate` | `wf-harness-governance` |
| `public-pack` (`public-pack`) | `public-pack -> classic-tdd -> rust-systems-craft -> security-gate` | `wf-harness-governance` |
| `maintainer.github.io` (`web-portal-static`) | `modern-frontend -> agent-ready-cloudflare -> visual-ui-reviewer -> security-gate` | `forge-portfolio-conveyor` |
| `pack` (`profile-hub`) | `technical-publishing-craft -> security-gate` | `forge-portfolio-conveyor` |

## 3. Sterile RC Verification Protocol (`verify-rc`)

- **Python / Hybrid / pack / Internal:** Creates `/tmp/verify_<slug>_rc1`, installs `/tmp/forge-dist-<slug>/*.whl` via `pip install --no-deps --force-reinstall`, verifies `importlib.metadata.version`, `import <module>` + `__version__`, and console-script `--help` exit `0`, then removes `/tmp/verify_<slug>_rc1` in a `finally` block.
- **Static Portal / Profile Hub:** Validates all JSON under `.well-known/`, verifies SHA-384 SRI hashes in `index.html` against local `assets/*`, confirms zero internal leaks, and checks `README.md`/`llms.txt`/`index.md` non-empty consistency.

## 4. 7-View TQR OS Synchronization Map (`os-sync`)

1. **`#view=factory`:** `POST /api/v1/os/factory/{launch,compile-chain,hire-squad,advance-stage,approve}` with strict SOX separation (`assigned_role_id="corp-tech-lead-engineer"`, `verifier_role_id="corp-vp-qa-reliability"`, `approver_role_id="corp-coo-operations"`).
2. **`#view=flows`:** `GET /api/v1/os/flows/matrix`, `POST /api/v1/os/flows/node-action`, `POST /api/v1/os/flows/reconcile`.
3. **`#forge/repos`:** `POST /api/v1/forge/issues`, `POST /api/v1/forge/pulls`, `POST /api/v1/forge/repos/{slug}/releases` (RC prerelease + final draft with `create_git_tag=False` -> `waiting_human=True`), `POST /api/v1/forge/repos/reconcile-git`.
4. **`#view=workforce` & `#view=telemetry`:** `POST /api/v1/os/workforce/workers/corp-tech-lead-engineer/memory`, `POST /api/v1/os/enterprise/workers/corp-tech-lead-engineer/outcome`, `POST /api/v1/telemetry/genai/record`.

## 5. Founder `ONE_WAY_DOOR` Closeout (`scrub-history` & `publish-release` / `batch-publish`)

1. Run `batch-status --json` to audit `egress_history_clean`, `manifest_cargo_drift`, and `one_way_door_commands`.
2. For any public repo with legacy history leaks (`egress_history_clean == false`), run Founder-authorized `scrub-history --package <slug> --json` (`head_blob_oids`-protected `git-filter-repo`, non-self-matching `REDACTED_*` tokens, 0 violations across 4 surfaces).
3. Run `publish-release --package <slug> --json` (or `batch-publish --packages ... --json`) to promote smoothly from Forge staging (`draft=true`) to GitHub (`ORBIT_RELEASED`, `POST /api/v1/forge/repos/{slug}/releases/{ref}/publish`) or seal `local_only=True` repos (`tqr-engine`, `public-pack`) locally (`LOCAL_SEALED`, zero remote push).
