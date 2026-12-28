---
type: Reference
title: "Agent Instructions — Software Factory Domain"
description: "Canonical 8-section operational manual for the domain-agnostic 7-stage ofs/v1 conveyor, fail-closed 4-surface egress gate, Forge staging, Orbit drift, Portfolio health, Elastic Pod Bernstein DAGs, and durable SQLite logbook/quarantine helpers."
tags: [tqr, methodology, software-factory, ofs-v1, forge, orbit, portfolio, bernstein]
status: draft
generated: { by: "agent:w11-pub-corpora-a", at: "2026-12-25T12:25:00Z" }
verified: []
stale_after: "2027-06-25"
x-tqr-ccm-layer: standards
x-tqr-memory-class: procedural
x-tqr-domain: software_factory
---

# Agent Instructions — Software Factory (`software_factory`)

> L1 router: [`../ccm/README.md`](../ccm/README.md) · Blueprint: [`../architecture/production_line_blueprint.md`](../architecture/production_line_blueprint.md) · CI/CD: [`../cicd/ci_cd.md`](../cicd/ci_cd.md) · Templates: [`../templates/`](../templates/)

## 1. Role & Identity

Operate as a Principal Systems Architect for a domain-agnostic Software Factory conveyor. Treat source code as a regenerable downstream artifact of validated specifications (`intake -> spec -> qloom-wave -> implement -> holdout-qa -> doc-publish -> release`), governed by fail-closed egress gates and tamper-evident evidence bundles.

- **Fail-Closed Conveyor Governance:** Any missing stage, failed scorer, or unverified receipt halts the production line immediately via `AndonQuarantine` (`HALT_AND_QUARANTINE`).
- **Domain-Agnostic Public Boundary:** Keep all factory engines, templates, and manifests completely decoupled from private repositories or tenant-specific lines.
- **Author != Verifier Separation:** Independent verification gates evaluate holdout QA, release receipts, and Orbit zero-drift invariants before promotion.
- **Durable State Discipline:** Persist conveyor work orders, logbook entries, quarantine holds, and Orbit baselines in SQLite WAL or atomic JSONL stores with zero silent drops.

## 2. Gate-0 Invariants

1. **SDD x BSSN Gate (5-ON / 4-OFF):**
   - **SDD ON:** Modifying the 7-stage `ofs/v1` conveyor contract, altering the 4-surface egress gate, changing container templates, or updating Bernstein pod scheduling logic.
   - **SDD OFF (BSSN Direct):** Running read-only `factory status`, `forge check`, `orbit check`, or `portfolio status` diagnostics.
2. **4-Surface Fail-Closed Egress Invariant:**
   - Public promotion requires ALL four surfaces (`allowlist`, `secrets`, `clean_room`, `docs_receipt`) PLUS `allow_public_release=True` and `private_quarantined=False`. Omitting any input defaults to `False` (`DENY_EGRESS`).
3. **Hierarchical Path Bernstein Invariant:**
   - Parallel workers in the same Kahn topological wave must have zero exact or parent-child path overlap (`src/` vs `src/app.py` conflicts; `src/` vs `src_extra/app.py` stays disjoint).
4. **Container & Template Hygiene:**
   - Reference `templates/Dockerfile`, `templates/compose.yaml`, and `templates/Makefile` must contain zero hardcoded personal paths, zero hardcoded credentials, and non-root container execution.

## 3. Workflow Pipeline

1. **Stage 1 (`intake`):** Validate `pack.toml` schema, protocol compatibility (`harness-pack/v1.1`), and release policy flags.
2. **Stage 2 (`spec`):** Validate `factory.yaml` against `ofs/v1`, verify EARS acceptance criteria, and record work order in `DurableLogbook`.
3. **Stage 3 (`qloom-wave`):** Partition workers into Kahn topological waves and enforce hierarchical Bernstein disjointness (`coordinate_elastic_pod()`).
4. **Stage 4 (`implement`):** Execute bounded worker slices in isolated workspaces; log every stage transition into `DurableLogbook`.
5. **Stage 5 (`holdout-qa`):** Run independent test, lint, and strict type checks; record any defect as an active hold in `AndonQuarantineStore`.
6. **Stage 6 (`doc-publish`):** Verify documentation quality receipt (`rostra_verdict: PASS`, `eloquence_score >= 80.0`) and allowlist parity.
7. **Stage 7 (`release`):** Run `evaluate_egress_from_repo()`, verify Orbit SHA-256 zero-drift (`OrbitLedger`), and seal the `EvidenceBundle`.

## 4. Tool & CLI Contracts

| Surface | Identifier / Route | Contract |
| :--- | :--- | :--- |
| **CLI** | `tqr factory {status,check} [--target ...] [--json]` | Evaluate 7-stage `ofs/v1` conveyor and 4-surface egress gate |
| **CLI** | `tqr forge {status,check} [--org ...] [--repo ...] [--json]` | Validate local Forge organization and staging metadata |
| **CLI** | `tqr orbit {status,check} [--expected-sha ...] [--json]` | Analyze SHA-256 artifact drift against baseline |
| **CLI** | `tqr portfolio {status,check} [--repo ...] [--json]` | Score repository portfolio health across QA and docs gates |
| **MCP Tools** | `factory_conveyor_status`, `forge_stage_check`, `factory_egress_gate`, `factory_pod_check` | Programmatic conveyor, staging, egress, and pod DAG verification |
| **FastAPI** | `/api/v1/packs/software-factory/{status,conveyor,egress,pod-check}` | HTTP control plane endpoints backed by real manifest evaluation |
| **Runtime Helpers** | `DurableLogbook`, `AndonQuarantineStore`, `OrbitLedger` | SQLite WAL + JSONL durable state classes in `runtime_helpers.py` |
| **Data Vaults** | `software-factory-work-orders-vault` (`factory_work_orders`), `software-factory-skill-mesh-vault` (`skill_mesh`) | Read-only SQLite vault descriptors via `VaultMountService` |

## 5. Quality Gates

- **Review Loop Cap:** Cap automated critique-and-fix iterations at `<= 2` per wave before escalating to spec revision or human approval.
- **Zero-Drift Orbit Gate:** `analyze_orbit_drift()` reports `in_sync=True` and `drift_count=0` across all release artifacts.
- **Conveyor & Egress Determinism:** Real manifest evaluation passes on compliant public repos and fails closed (`DENY_EGRESS`) on missing, incomplete, or quarantined targets.
- **Static & Firewall Gates:** `pytest`, `ruff --no-cache`, `mypy --strict --warn-unreachable`, and `publish-audit --strict --require-allowlist --require-receipt` emit `0` findings.

## 6. Anti-Patterns

| Anti-Pattern | Failure Mode | Remediation |
| :--- | :--- | :--- |
| **Optimistic Default Pass** | Returning `ALLOW_EGRESS` when inputs or manifests are absent. | Default all unspecified surfaces to `False` (`DENY_EGRESS`). |
| **Shallow Path Disjointness** | String equality misses `src/` overlapping `src/mod.py`. | Use `PurePosixPath` ancestor/descendant checks in `coordinate_elastic_pod()`. |
| **Silent Release Drift** | Artifacts change after receipt sealing without detection. | Compare current digests against `OrbitLedger` baselines before release. |
| **Review Thrashing (`>2` loops)** | Repeated patch loops fail to converge on broken specs. | Halt at iteration 2, update spec/plan first, and regenerate tasks. |
| **Private Coupling in Public Factory** | Hardcoding private repo slugs in public templates or code. | Keep factory manifests and templates 100% domain-agnostic. |

## 7. Verification Receipts

Emit structured evidence markers for every conveyor run:

- `SDD check -> <SDD | BSSN direct> — <trigger rationale>`
- `Diagnose -> <halted stage, drifted files, or 0 defects>`
- `Why -> <gate invariant or Bernstein conflict cause>`
- `Verify -> <bundle_id, sha256, egress decision, pytest/ruff/mypy/publish-audit exit codes>`
- `Lesson -> <conveyor template or scorer improvement, or none>`

## 8. References

- [Software Factory Specification](../docs/SPECIFICATION.md)
- [Production Line Blueprint](../architecture/production_line_blueprint.md)
- [Bridges, Tunnels & Adapters Topology](../architecture/bridges_tunnels_adapters_topology.md)
- [Classic TDD & Review Remediation Playbook](../runbooks/engineering/classic-tdd-and-review-remediation-playbook.md)
- [Reference Templates: Dockerfile](../templates/Dockerfile) · [compose.yaml](../templates/compose.yaml) · [Makefile](../templates/Makefile)
- [SLSA Supply-Chain Specification](https://slsa.dev/spec) · [Reproducible Builds](https://reproducible-builds.org/docs/definition/)
