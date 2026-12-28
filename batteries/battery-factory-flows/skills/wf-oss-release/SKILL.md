---
type: Skill
name: wf-oss-release
title: "Wf Oss Release"
description: "OSS package release workflow routing rust_python_hybrid, open_core_domain, and pure_python_zero_dep tracks through TDD verification, bounded SemVer/tier convergence, dialectical risk gate, and QUIPU witness sealing."
status: draft
tags: [tqr, skill, battery-factory-flows]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Workflow: `oss_package_release`

## Metadata & Executive Owner
- **Workflow ID:** `oss_package_release`.
- **Plugin:** `tqr-wf-oss` (`optional: true`).
- **Domain / Overlap Group:** `coding` / `engineering_delivery`.
- **Executive Owner:** `corp-vp-engineering`.
- **Entry Stage:** `intake` -> **Exit Stage:** `done` (`exit_status: "completed"`).

## Shared vs Independent Bricks

| Category | ID / Stage | Purpose |
| :--- | :--- | :--- |
| **Shared Brick** | `stage0_intake` (`intake`) | Normalizes release metadata and target version (`stage0_validated=True`). |
| **Shared Brick** | `tdd_red_green_loop` (`tdd_release_verify`) | Runs release test suite gate prior to SemVer and tier convergence. |
| **Shared Brick** | `dialectical_risk_gate` (`risk_gate`) | Evaluates release reversibility and registry publish gate (`risk_checked=True`). |
| **Shared Brick** | `quipu_witness_seal` (`witness_seal`) | Seals release artifact attestation with deterministic `witness_seal` (`sealed=True`). |
| **Independent Step** | `route_package_kind` | 3-way branch dispatcher on `package_kind`. |
| **Independent Step** | `prepare_rust_python_hybrid` | Verifies Cargo + PyO3 Maturin build, ABI wheel matrix, and fallback runtime. |
| **Independent Step** | `prepare_open_core_domain` | Audits public OSS vs private license tier boundaries and export manifests. |
| **Independent Step** | `prepare_pure_python_zero_dep` | Validates sdist/wheel build with zero runtime third-party dependencies. |
| **Independent Loop** | `semver_tier_convergence` | Remediates SemVer, changelog, and tier contract failures up to `max_iterations=3`. |

## Invariants, Branches & Bounded Convergence

### Entry & Exit Invariants
- **Entry (`inv_valid_door_type`):** `door_type == None or door_type in ('TWO_WAY_DOOR', 'ONE_WAY_DOOR')` (`on_fail: halt_human_gate`).
- **Exit (`inv_stage0_validated`):** `stage0_validated == True` (`on_fail: fail_invariant`).
- **Exit (`inv_risk_checked`):** `risk_checked == True` (`on_fail: halt_human_gate`).
- **Exit (`inv_witness_sealed`):** `sealed == True` (`on_fail: fail_invariant`).

### `if / elif / else` Branch (`route_package_kind`)
```text
if package_kind == 'rust_python_hybrid'   -> prepare_rust_python_hybrid
elif package_kind == 'open_core_domain' -> prepare_open_core_domain
else                                      -> prepare_pure_python_zero_dep
```
All three tracks pass through `tdd_release_verify` -> `semver_tier_convergence` -> `risk_gate` -> `witness_seal`.

### Bounded `while` Convergence Loop (`semver_tier_convergence`)
- **Exit Predicate:** `semver_or_tier_failures == 0`
- **Bounds:** `max_iterations = 3`, `circuit_breaker_strikes = 3`
- **Step Action:** `remediate_semver_and_tiers` (`while semver_or_tier_failures > 0 and iteration < max_iterations`) until count reaches `0` or breaker trips.

## Execution Interfaces

### 1. TQR CLI (`--dry-run --json`)
```bash
tqr workflow validate oss_package_release --json
tqr workflow run oss_package_release --dry-run --json \
  --args '{"package_name":"tqr","package_kind":"rust_python_hybrid","semver_or_tier_failures":1,"door_type":"TWO_WAY_DOOR"}'
tqr portfolio audit --track oss --json
tqr portfolio sync-profile --track all --offline --json
```
Also integrates with `oss-portfolio-upgrader` v2.0 (`tqr portfolio`) and CISO private-repo quarantine.

### 2. Antigravity `run_workflow` Script
- **Script Path:** `workflows/oss_package_release/agy_runner.py`
- **Entrypoint:** `async def run_oss_package_release(workflow_args: dict[str, Any]) -> dict[str, Any]` (invoked via `asyncio.run(main())` reading global `args`).
- **Execution Flow:**
  1. `phase("stage0_intake")` + `if/elif/else` package prep (`_BUILD_SCHEMA`, `model="flash"`).
  2. `phase("parallel_package_checks")` via `await parallel(artifacts, ...)` running smoke import & TDD checks (`_CHECK_SCHEMA`).
  3. `phase("semver_tier_convergence")` bounded `while semver_or_tier_failures > 0 and iteration < 3` loop.
  4. `phase("dialectical_risk_gate")` and `phase("quipu_witness_seal")` returning release summary dict.

## domain Prototypes Arsenal Bindings

Bound Track-3 domain prototypes (`#1..#63`) for this workflow:

| # | Prototype | Stage(s) | CLI Invocation |
| :-: | :--- | :--- | :--- |
| 2 | `flake-chaos-gate` | `tdd_release_verify` | `flake-chaos-gate audit tests --json` |
| 3 | `conda-polyglot-lock` | `prepare_rust_python_hybrid, prepare_open_core_domain, prepare_pure_python_zero_dep` | `conda-polyglot-lock audit . --json` |
| 6 | `shoshin-pr-gate` | `semver_tier_convergence` | `shoshin-pr-gate review . --json` |
| 13 | `rustport-ffi-architect` | `prepare_rust_python_hybrid` | `rustport-ffi-architect analyze src/ --json` |
| 14 | `lex-blame-citations` | `semver_tier_convergence` | `lex-blame-citations verify-citations article.md --json` |
| 17 | `cicero-flamegraph-advisor` | `prepare_rust_python_hybrid` | `cicero-flamegraph-advisor analyze profile.folded --json` |
| 27 | `pypod-scriptforge-autopilot` | `package_scaffold, launch_pack` | `pypod-scriptforge-autopilot audit . --json` |
| 29 | `codeorphan-deadcode-apoptosis` | `pre_release_clean` | `codeorphan-deadcode-apoptosis scan src --json` |
| 30 | `pytest-blackbox-memento-ci` | `ci_gate` | `pytest-blackbox-memento-ci verify-docs README.md --json` |
| 31 | `pyrisk-evopip-kantian-audit` | `supply_chain_gate` | `pyrisk-evopip-kantian-audit audit pyproject.toml --json` |
| 32 | `hyle-historia-commit-rhetor` | `changelog_synthesis` | `hyle-historia-commit-rhetor analyze src --json` |
| 59 | `veteran-api-mdd-archeology` | `api_compat_gate` | `veteran-api-mdd-archeology verify-bijection . --json` |

## Commercial `domain/` Gateways (Wave 8)

- `cra-csaf-openvex-linter` (`open_core_domain`): EU CRA CSAF, OpenVEX, SBOM, and EUVD gate.
- `pci-643-script-sentinel` (`open_core_domain`): PCI DSS 6.4.3 and 11.6.1 script integrity gate.
- `wbcsd-pact-v3-pcf-gate` (`open_core_domain`): WBCSD PACT v3.0.0 ProductFootprint mass-balance gate.

## Commercial `domain/` Gateways (Wave 8)

- `cra-csaf-openvex-linter` (`open_core_domain`): EU CRA CSAF, OpenVEX, SBOM, and EUVD gate.
- `pci-643-script-sentinel` (`open_core_domain`): PCI DSS 6.4.3 and 11.6.1 script integrity gate.
- `wbcsd-pact-v3-pcf-gate` (`open_core_domain`): WBCSD PACT v3.0.0 ProductFootprint mass-balance gate.
