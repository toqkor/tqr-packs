---
type: Reference
title: "Master AI Software Factory Architecture Blueprint (Design Bureau + Industrial Conveyor)"
description: "Vendor-agnostic master architecture synthesizing softwarefactory.org, Zuul-style gated speculative pipelines, Event Storming, and import-2026-12-28 patterns into tqr_domain_software_factory (Design Bureau, Industrial Conveyor, ForgeDatabase, AndonQuarantineStore, and EventStorming) across modular TQR repositories."
tags: [software_factory, architecture, design-bureau, industrial-conveyor, sff, gated-pipelines, rust, qloom, quipu, orbit]
status: stable
generated: { by: "corp-cto-architect", at: "2026-12-12T23:15:00Z" }
verified:
  - { by: "corp-cto-architect", at: "2026-12-12T23:15:00Z" }
stale_after: "2027-06-12"
x-tqr-domains: ["software_factory", "coding", "okf"]
x-tqr-borrow-policy: "ideas_and_principles_only"
---

# Master AI Software Factory Architecture Blueprint

> **Vendor-Agnostic Mandate:** All orchestration, routing, verification, and scheduling contracts in this blueprint are 100% AI/LLM-agnostic (capability-tier parameterized: `local-edge | fast-worker | frontier-reasoning | cross-family-verifier`).  
> **Privacy & Quarantine Invariant:** Preserved legacy directories remain strictly read-only (`AC-19`); all private packs stay locked (`private_quarantined: true`, `allow_public_release: false`) and excluded from all public release, PyPI, and GitHub publication pipelines.

---

## 1. Dual-Ledger Gap Analysis (`softwarefactory.org` + Gated Pipelines + `import-2026-12-28` vs. Current TQR)

Grounded in the modular `tqr-packs/public/software_factory` pack (`ForgeDatabase`, `AndonQuarantineStore`, `EvidenceBundle`, `DesignBureau`, `ConcurrencyRaceRiskDetector`, and `EventStorming`) and `tqr-core`'s pure-safe `#![forbid(unsafe_code)]` Rust stdio kernel:

| Capability Area | External / Research Benchmark | Current TQR State | Status | Target Module |
| :--- | :--- | :--- | :---: | :--- |
| **Interoperability Envelopes** | SFF `WG-01..WG-10` (`ARIF`, `MR-ADR`, `UTRE`, `SROS`, `OpenLineage`, `Context TTL`) | `build_utre_envelope`, `build_sros_envelope`, `build_openlineage_event` implemented in `forge_crm.py` | **COVERED** | `tqr_domain_software_factory.forge_crm` |
| **Adaptive SDD & Two-Tier Rules** | `awslabs/aidlc-workflows` + `OpenSpec` + `Performance Spec` | `battery-sdd` (`validate_performance_spec`, `audit_epcc_feature_ledger`) + `DesignBureau` wired via `harness-pack/v1.1` | **COVERED** | `tqr_battery_sdd` / `ast_and_formal.py` |
| **Speculative Gate Queues & NNFC** | Zuul Dependent `gate` + Nearest-Non-Failing-Change (NNFC) non-blocking Andon eviction | `AndonQuarantine` + `AndonQuarantineStore` + `verify_conveyor_fsm_statefuzz` enforce fail-closed eviction | **COVERED** | `tqr_domain_software_factory.runtime_helpers` |
| **Cross-Project `Depends-On` DAG** | Multi-repo `Depends-On` composition before merge | `tqr-maintenance` Kahn-toposorted release wave planner + `QLOOM` DAG verification in `tqr-core` | **COVERED** | `tqr.protocols.qloom` / `tqr_maintenance` |
| **Config-Update Self-Gating** | Versioned `config-projects` self-gated before taking effect | `ofs/v1` validator + `ci/run_ci_drift_gate.py` self-gate every manifest update before merge | **COVERED** | `tqr_battery_factory_flows` |
| **Ephemeral Isolation & Durable Logbook** | Ephemeral isolated workers + SQLite WAL logbook (`kill -9` + `WAITING_HUMAN`) | `DurableLogbook` (`runtime_helpers.py`) + `ForgeDatabase` (`forge_crm.py`) + 3-tier isolation classifier (`battery-multi-agent`) | **COVERED** | `tqr_domain_software_factory.runtime_helpers` |
| **AI-Era Code Review & Quality Metrics** | `<=700` LOC slice gate, AST invariants, `undo-the-fix`, DORA `CFR/DRR/DFR` | `tqr_domain_coding.review_gates` (`COD-R001..R008`) + `CodeContextGraph` blast-radius lookup | **COVERED** | `tqr_domain_coding` |
| **Event Storming Domain Modeler** | 5-phase `StormSpace` notation (`USR/CMD/EVT/POL/AGG/CON/EXT/RDM`) + silence/rate-cap governor | `event_storming.py` validates cluster topology, event-sourced replay, and autonomous trigger rate caps | **ADD** | `tqr_domain_software_factory.event_storming` |
| **Daemon & FD Hygiene** | Bounded memory, `contextlib.closing(sqlite3.connect(...))`, `atexit` cleanup | Enforced across `ForgeDatabase`, `DurableLogbook`, and `AndonQuarantineStore` | **COVERED** | `tqr_domain_software_factory` |

---

## 2. Design Bureau (Konstruktorske byuro — `tqr.factory.bureau`)

The **Design Bureau** owns declarative production-line definitions, archetype contracts, line simulation, and enterprise staffing before a single conveyor worker executes.

### 2.1 Declarative Production-Line DSL & 6-Archetype Contracts
Each of the `145` repositories maps to one of **6 Product Archetypes** defined in `.qloom` (routing/DAG) + `.quipu` (sealed tables/contracts):

| Archetype | Count | Line Stages & Mandatory Gates | Private / Quarantine Policy |
| :--- | ---: | :--- | :--- |
| `pure-python` | 2 | `ruff -> mypy --strict -> pytest -> semver-gate -> orbit` | Public MIT (`agent-sdlc`, `expel`) |
| `rust-python-hybrid` | 30 | `cargo test -j 2 -> cargo build --release -> #![forbid(unsafe_code)] -> pytest -> semver-gate` | Public MIT (`quipu`, `qloom`, `roster-engine`, `pause-effect`, etc.) |
| `open-core-enterprise` | 31 | `Unit-Economics Gate -> OpenSpec >=3 -> pytest/cargo -> Docker/WSLC QA -> portfolio` | Commercial/selective visibility |
| `ideation_core-prototype` | 69 | `11 Fire Filters -> DurableLogbook -> pytest -> REGISTRY.json` | Quarantined private prototypes stay `private_quarantined: true` (never `--public`, never PyPI/GitHub pages) |
| `heritage` | 10 | `Read-only characterization tests -> L8 AST migration -> Human approve gate` | Legacy preservation; opt-in upgrades |
| `tqr-internal` | 3 | `l0_budget -> agy_audit -> compile_genome --check -> cargo test -j 2 -> targeted pytest -> run_ci_drift_gate` | `tqr-core` public; `tqr-genesis` and `tqr-maintenance` private |

### 2.2 `config-update` Self-Gating & Dry-Run Line Simulator
Before any edit to `.qloom` weaves, `.quipu` line registries, or `okf/standards/{aidlc,sff}/` takes effect:
- `tqr factory bureau validate`: Verifies `quipu verify`, `qloom verify`, OKF v0.3 frontmatter, and `private_quarantined` locks.
- `tqr factory bureau simulate --archetype <name>`: Dry-runs the production line against synthetic `ARIF` work orders, outputting predicted wave count, `approve` vs `continue` gate stops, and estimated token/compute budget.
- `tqr factory bureau diff` / `evolve`: Computes structural delta between current `.quipu`/`.qloom` lines and proposed changes, emitting an `MR-ADR` and requiring a `WAITING_HUMAN` `approve` gate for `ONE_WAY_DOOR` line mutations.

### 2.3 `tqr-enterprise` R&D Staffing
Uses `src/tqr/enterprise/org_chart.py` (`compose_enterprise_topology`, `OrgEchelon`, `SquadPodSpec`) + `taxis` + `roster-engine`:
- **Design Bureau Pod:** `corp-cto` (line topology), `corp-pmo-director` (ARIF/ForgeDatabase Kanban), `corp-vp-engineering` (L2/L4/L5 context separation).
- **Compliance & Gate Pod (Strictly `READ_ONLY`):** `corp-clo` (Apache-2.0 / `ideas_and_principles_only`), `corp-ciso` (Gate-0, zero quarantine leaks), `corp-vp-quality` (final veto).

---

## 3. Industrial Conveyor (`tqr_domain_software_factory` + Safe Rust `tqr-core-rs`)

### 3.1 Python vs. Safe Rust Architectural Boundary

| Responsibility | Safe Rust (`tqr-core-rs --serve-stdio`, `#![forbid(unsafe_code)]`) | Python (`tqr_domain_software_factory` + CLI/MCP) |
| :--- | :--- | :--- |
| **Multi-Repo Topological Waves** | Deterministic Kahn topological sort & graph checks | Loads repo manifests (`pack.toml`/`factory.yaml`) via `PackRegistry` & `tqr-maintenance` |
| **`Depends-On` Test Matrix** | Computes transitive downstream impacted nodes | Dispatches isolated `git worktree` / container runners |
| **Bernstein Disjointness** | Proves `W_i ∩ W_j = ∅` over declared `R/W` path sets before wave launch | Enforces pre/post-turn file snapshots & `git diff` honesty |
| **Speculative Queue & NNFC** | Deterministic statefuzz/FSM verification | Executes speculative checkouts, records `UTRE`/`SROS`, updates `AndonQuarantineStore` |
| **CLI / MCP / Persistence** | Pure deterministic graph/hash primitives over stdio JSON-RPC | `tqr factory` CLI, `sf_forge_kanban` MCP tool, SQLite WAL `DurableLogbook`, `ForgeDatabase` |

### 3.2 Unified `tqr factory` CLI & Scheduler
Integrates seamlessly with `tqr-maintenance` and `battery-factory-flows`:
- `tqr factory wave --dry-run`: Computes Bernstein-disjoint waves + `Depends-On` matrix, persists to `DurableLogbook`, and validates isolation tiers.
- `tqr factory gate --speculative`: Evaluates queued PRs/branches speculatively (`A`, `A+B`, `A+B+C`); on failure of `B`, evicts `B` to `AndonQuarantineStore` and resets `C..N` onto `A` (NNFC) without blocking healthy changes.
- `tqr factory quarantine list|release <repo>`: Manages Andon-evicted items and `private_quarantined` locks.

### 3.3 Gated CI & Zero-Leak Production Ledger
Every conveyor run enforces:
1. **Targeted & Fail-Fast Verification:** Run targeted `PYTHONDONTWRITEBYTECODE=1 pytest -p no:cacheprovider --import-mode=importlib <test_file>` and `cargo test -j 2`.
2. **Static & Security Gates:** `ruff check --no-cache`, `mypy --strict --cache-dir=/dev/null`, `semver-gate`, `tqr gate0 --json`, `COD-R001..R008` (`<= 700` non-test LOC slice, AST invariant check, `UndoTheFixVerifier`), and `ci/run_fuzz_gate.py --mode ci --json`.
3. **Immutable Production Ledger:** SQLite WAL (`DurableLogbook` + `ForgeDatabase`) + sealed `QUIPU/2.1` release receipts (`UTRE` + `SROS` + `OpenLineage` events keyed by `spec_id` and `run_id`).
