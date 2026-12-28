---
type: Plan
title: "Forge Release Conveyor v2.0 & 19-Repo Flagship Wave Plan"
description: "SDD Layer-2 plan upgrading forge-release-conveyor to v2.0 across all 19 flagship/src/hub/stealth repos with a formal 11-state plan_fuzz-verified YAML FSM, 9-archetype discovery, 5 lifecycle CLI subcommands, 7-view TQR OS sync, and Bernstein-disjoint waves."
tags:
  - software_factory
  - forge
  - release
  - conveyor
  - plan
  - sdd
  - fsm
  - bernstein
status: draft
domain: software_factory
ccm_layer: plan
tqr_version: "2027.01.07"
generated:
  by: agent:conveyor-arch
  at: "2026-12-22T08:20:00Z"
verified: []
stale_after: "2027-06-22"
---

# Plan: Universal Forge Release Conveyor v2.0 & 19-Repo Flagship Wave Execution

**Spec:** [forge-release-conveyor-spec.md](../specs/forge-release-conveyor-spec.md) (`§1.1–§1.11`).

## 1. Architecture Trade-Offs (BSSN)

| Axis | Rejected Alternative | Chosen BSSN Design | Residual Risk & Mitigation |
| :--- | :--- | :--- | :--- |
| **Repo Coverage** | Hardcoded Python-only CLI | 9-archetype resolver (`ideation_core-stealth-vault`, `tqr-internal`, `web-portal-static`, `profile-hub`, `open-core-enterprise`, `rust-python-hybrid`, `pure-rust`, `node-typescript`, `pure-python`) + `ForgeDatabase` fallback | Stale DB records -> mitigated by checking live filesystem discovery + standalone paths first. |
| **State Tracking** | Ephemeral stdout JSON only | Atomic per-slug JSON state under `~/.local/share/tqr/state/release_conveyor/<slug>.json` | Concurrent writes -> mitigated by `mkstemp` + `fsync` + `os.replace`. |
| **OS Control Plane** | Direct SQLite writes bypassing API | Loopback HTTP `urllib` (`ProxyHandler({})`, retry on 503) across `#view=factory`, `#view=flows`, `#forge/repos`, `#view=workforce`, `#view=telemetry` | Duplicate reruns -> mitigated by idempotent GET checks + graceful 409/422/duplicate handling. |
| **Human Safety** | Auto `git tag` / `git push` | Strict `ONE_WAY_DOOR` halt at `WAITING_HUMAN_TAGS_AND_PUSH` with explicit Founder command manifest | Accidental push of private repos -> `local_only=True` omits remote push commands completely. |

## 2. Formal 14-State Release Conveyor FSM (`plan_fuzz.py` Verified)

```yaml
fsm: forge_release_conveyor_v2_3
start: IDLE
terminals:
  - ORBIT_RELEASED
  - LOCAL_SEALED
  - QUARANTINED_BLOCKED
  - ANDON_QUARANTINED

states:
  - IDLE
  - INTAKE_RESOLVED
  - PACKET_SEALED
  - BUMP_PREPARED
  - GATES_GREEN
  - CRITIQUE_PASSED
  - RC_STERILE_VERIFIED
  - OS_SYNCED
  - WAITING_HUMAN_TAGS_AND_PUSH
  - HISTORY_SCRUBBED
  - ORBIT_RELEASED
  - LOCAL_SEALED
  - QUARANTINED_BLOCKED
  - ANDON_QUARANTINED

transitions:
  - { from: IDLE,                        to: QUARANTINED_BLOCKED,          on: ciso_or_factory_tracked_block }
  - { from: IDLE,                        to: INTAKE_RESOLVED,              on: resolve_target_and_drift }
  - { from: INTAKE_RESOLVED,             to: QUARANTINED_BLOCKED,          on: breaking_1x_or_policy_block }
  - { from: INTAKE_RESOLVED,             to: PACKET_SEALED,                on: quipu_qloom_ears_sealed }
  - { from: PACKET_SEALED,               to: BUMP_PREPARED,                on: manifests_changelog_exclude_updated }
  - { from: BUMP_PREPARED,               to: GATES_GREEN,                  on: pytest_ruff_cargo_delta_build_egress_pass }
  - { from: BUMP_PREPARED,               to: ANDON_QUARANTINED,            on: gate_or_egress_failure }
  - { from: GATES_GREEN,                 to: CRITIQUE_PASSED,              on: rostra_and_eloquence_review_pass }
  - { from: GATES_GREEN,                 to: ANDON_QUARANTINED,            on: review_veto_or_drift_regression }
  - { from: CRITIQUE_PASSED,             to: RC_STERILE_VERIFIED,          on: sterile_venv_or_sri_verified }
  - { from: CRITIQUE_PASSED,             to: ANDON_QUARANTINED,            on: sterile_rc_import_or_cli_failure }
  - { from: RC_STERILE_VERIFIED,         to: OS_SYNCED,                    on: seven_view_tqr_os_synced }
  - { from: RC_STERILE_VERIFIED,         to: ANDON_QUARANTINED,            on: os_sync_unrecoverable_error }
  - { from: OS_SYNCED,                   to: WAITING_HUMAN_TAGS_AND_PUSH,  on: draft_releases_ready_for_founder }
  - { from: WAITING_HUMAN_TAGS_AND_PUSH, to: HISTORY_SCRUBBED,             on: founder_authorized_head_preserving_history_scrub }
  - { from: WAITING_HUMAN_TAGS_AND_PUSH, to: ORBIT_RELEASED,               on: founder_authorized_public_github_release }
  - { from: WAITING_HUMAN_TAGS_AND_PUSH, to: LOCAL_SEALED,                 on: founder_authorized_local_only_seal }
  - { from: HISTORY_SCRUBBED,            to: ORBIT_RELEASED,               on: four_surface_egress_pass_and_github_release }
  - { from: HISTORY_SCRUBBED,            to: ANDON_QUARANTINED,            on: head_hash_mismatch_or_egress_failure }
```

## 3. 19-Target Flagship, Src, Hub & Stealth Fleet Matrix

| Wave | Targets | Archetype(s) | Primary Gate Highlights |
| :---: | :--- | :--- | :--- |
| **Wave 1 (Platform)** | `tqr` conveyor v2.0 + telemetry economics + live `:8001` verification | `tqr-internal` | `pytest`, `ruff check`, `plan_fuzz.py`, `#view=framework` + `#view=telemetry` |
| **Wave 2A (Cargo Drift Patch)** | `pause-effect`, `qloom`, `quipu`, `eloquence-engine`, `rationale-engine`, `rostra`, `taxis`, `semver-gate` | `rust-python-hybrid` | Sync `pyproject.toml` <-> `rust/Cargo.toml` + `Cargo.lock`, `cargo test`, `audit_package_delta`, sterile venv RC, `egress-gate` |
| **Wave 2B (Post-Tag & Hybrid)** | `mcp-spendguard`, `roster-engine`, `siglum`, `git-cortex`, `pulse-spine` | `open-core-enterprise`, `rust-python-hybrid`, `pure-python` | OWASP MCP / Roster / OKF chain, `pytest`, `ruff`, `cargo test`, sterile venv RC, `egress-gate` |
| **Wave 2C (NLP, Internal, Stealth & Hub)** | `Ukrainian-Sentiment-Analysis`, `Ukrainian-Stopwords`, `tqr-engine`, `ideation_os`, `contributor.github.io`, `contributor` | `pure-python`, `tqr-internal`, `ideation_core-stealth-vault`, `web-portal-static`, `profile-hub` | Philology NLP tests, `local_only=True` vault untracked check (zero `.local_capability_token` read), `.well-known/` JSON + SHA-384 SRI + zero leak scan |

## 4. Bernstein Disjoint Implementation Slices (`W_i ∩ W_j = ∅`)

| Agent | Disjoint Write Set (`W_i`) | Done-Test (`author != verifier`) |
| :--- | :--- | :--- |
| `conveyor-arch` | `src/tqr/forge/{contracts,discovery}.py`, `skills/forge-release-conveyor/**`, `domains/software_factory/{specs,plans}/forge-release-conveyor*`, `tests/test_forge_release_conveyor.py` | `pytest -q tests/test_forge_release_conveyor.py`, `ruff check`, `plan_fuzz.py` (`EXIT:0`) |
| `telemetry-os` | `src/tqr/server/{telemetry_economics,telemetry_routes}.py`, `src/tqr/server/static/views/telemetry.js`, `tests/test_telemetry_release_conveyor.py` | `pytest -q tests/test_telemetry_release_conveyor.py`, `ruff check`, live `:8001` HTTP 200 |
| `platform-verifier` | `∅` (strictly READ-ONLY) | Independent verification of tests, lint, `plan_fuzz`, CLI smoke checks (`ideation_os`, `contributor.github.io`, `quipu`, `editorial_corpus` exit 2), and live `:8001` baseline telemetry |

## 5. Verification & Closeout Gate

1. `pytest -q ~/.config/tqr/tests/test_forge_release_conveyor.py` passes 100%.
2. `ruff check` passes with 0 findings on all edited Python files.
3. `plan_fuzz.py --plan ${TQR_PACKS_ROOT}/software_factory/plans/forge-release-conveyor-v2-and-flagship-wave-plan.md` emits `PLAN_FUZZ:100/100 EXIT:0`.
4. All automated operations halt at `WAITING_HUMAN_TAGS_AND_PUSH`; Founder reviews `batch-status --json` `one_way_door_commands` before executing any `git tag`, `git push`, `gh release create`, or PyPI upload.
