---
type: Architecture
title: "Unified Software Factory 2027: Adapters, Bridges & Tunnels Topology"
description: "L3 architecture specifying OFS factory.yaml and MetaHarness Adapters, 4 Target Production Line Profiles (email_delivery_sdk, smtp_service, editorial_corpus, projects-fleet), typed Bridges, and okf/TUNNELS.yaml + QUIPU/QLOOM/convergence_engine wiring."
tags: [software_factory, architecture, adapters, bridges, tunnels, ofs, metaharness, quipu, qloom]
status: stable
generated: { by: "agent:sdd-domain-architect", at: "2026-12-17T23:28:00Z" }
verified: []
stale_after: "2027-06-17"
x-tqr-ccm-layer: L3
x-tqr-domain: software_factory
---

# Adapters, Bridges & Tunnels Topology (`tqr.factory` v2027)

**Topological Verdict:** **1 Repo-Native Meta-Factory Core (`tqr.factory`) + 4 Pluggable Production Line Adapters**, connected via typed **Bridges** and **18-Wing Palace Tunnels** (`okf/TUNNELS.yaml`).

---

## 1. Adapters Layer (OFS `factory.yaml`, MetaHarness & 4 Target Line Profiles)

### 1.1 Open Factory Spec (`factory.yaml`) & `MetaHarness` Adapters
- **`OFSAdapter` (`schemaVersion: "0.2.0"`):** Maps MIT-licensed repo-native `factory.yaml` (`extends`, `x-tqr-*` extensions, `stages/*.md`, `workers/*/worker.md`, `skills/**`, `automations/*.md`, `runners/*.yaml`, `scorers/`, `benchmarks/`) into `tqr.factory.bureau.LineBlueprint`. Validated via `tqr factory bureau validate`.
- **`MetaHarnessAdapter`:** Enforces Context-Rot stage isolation (`<128k` context per `L2 | L4 | L5` stage), `MAX_SKILL_BYTES = 24_576`, `MAX_RULES_TOKENS = 20_000`, `MAX_HOOK_CHARS = 8_000`, and `prompt_prism.py` deterministic pre-flight harmonization (`<400 ms`).

### 1.2 Four Target Production Line Profiles

| Profile | Target Scope | Archetype(s) | Illumination & Autonomy | Primary Gates & Quarantine |
| :--- | :--- | :--- | :--- | :--- |
| **`email_delivery_sdk`** | `email_service-apiv3-python` (`v1.12.0` PyPI live `2026-12-21`, `eb30156`, Mon–Tue conveyor) | `pure-python` | **Dim** (`WAITING_HUMAN_MERGE` / `WAITING_HUMAN_TAG`) | `MJ-SUB-1..7` (`<= 700` LOC), `.pyi` + OpenAPI `v3.1` `semver-gate`, `RedactingFilter`/`SecretAuth`, Holdout Oracle, Forge `project-email_service-apiv3-python`, `/api/v1/email_service/status`. |
| **`smtp_service`** | `smtp_service-python` (`v1.12.0` GitHub/PyPI live, `77d15e9`, Wed–Thu staggered conveyor) | `pure-python` / `open-core-enterprise` | **Dim** (`WAITING_HUMAN_TAG`) | `agent-sdlc` 6-phase artifacts, `semver-gate`, webhook HMAC verification, RC-first staging, Holdout Oracle, Forge `project-smtp_service-python`, `/api/v1/smtp_service/status`. |
| **`editorial_corpus`** | `encyclopedia.example.org` editorial, personalia, GA4 & MediaWiki ops | `heritage` / `tqr-internal` | **Light / Dim** (`ONE_WAY_DOOR` on prod deploy) | **Hard Private Quarantine** (`allow_public_release=False`, `_PRIVATE_QUARANTINE_NAMES`, `_PRIVATE_editorial_corpus_RE`), `editorial_corpus-security-gate` (36 invariants), `ukrainian-orthography` 2026, `localhost-first-deployment`, `WikiService` `/{Title}`. |
| **`projects-fleet`** | `~/src/projects/{oss,enterprise,prototypes,heritage}` (`145` repos) | All `6` `ARCHETYPES` (`pure-python`, `rust-python-hybrid`, `open-core-enterprise`, `ideation_core-prototype`, `heritage`, `tqr-internal`) | **Single & Batch** (`Dim` / earned `Dark` on deterministic chores) | **Single:** `ship.sh --track <t> --repo <name>`. **Batch:** `oss-portfolio-upgrader` (`max_wave_width <= 4`, Bernstein $W_i \cap W_j = \emptyset$), 5-tier `pytest`, `#![forbid(unsafe_code)]`, `AndonQuarantineLedger`, `ship_all.sh` private quarantine. |

---

## 2. Typed Bridges Layer

| Bridge | Source <-> Target | Primary Responsibility |
| :--- | :--- | :--- |
| **`ForgeFactoryAgentBridge`** | `tqr.factory` <-> Kanban / Git Forge (`forge_bridge.py`) | Maps conveyor runs to Kanban columns (`spec_ready`, `in_progress`, `ai_review`, `founder_review`), enforces `CONWIP` WIP limit (`AC-3`), and attaches `EvidenceBundle` + `cost_per_accepted_change_usd`. |
| **`OrbitFactoryBridge`** | `tqr.factory` <-> `tqr.orbit` | Wires Stage-7 post-deploy `1σ/2σ/3σ` telemetry, automated UAT/smoke checks, and incident-triggered autonomy demotion (`AndonQuarantineLedger` -> `light` tier). |
| **`email_serviceFactoryBridge`** | `tqr.factory` <-> `tqr.email_service_factory` | Drives `newsletter_weekly_pipeline` (Monday PRs, Tuesday RC-first releases, `progress-2027.json` conveyor) under `LineBlueprint` contracts. |
| **`editorial_corpusFactoryBridge`** | `tqr.factory` <-> `editorial_corpus-mcp` / `WikiService` | Enforces `allow_public_release=False` quarantine, 36-invariant `editorial_corpus-security-gate`, and `/{Title}` canonical MediaWiki routing. |
| **`MetaHarnessBridge`** | `tqr.factory` <-> `metaharness` / `agy` hooks | Enforces `<128k` stage isolation, `24KB`/`20K`/`8K` ceilings, `DurableLogbook` externalization, and `author != verifier` role separation. |
| **`PortfolioFactoryBridge`** | `tqr.factory` <-> `domain:enterprise` (`tqr.portfolio`) | Gates Stage-1 venture intake (`>$1,000/mo` MoR ROI, `Det >= 85%`, `Token <= 5%`, `MCDA >= 80`). |

---

## 3. Tunnels & Triad Sealing Layer (`okf/TUNNELS.yaml` + QUIPU / QLOOM / convergence_engine)

Cross-domain knowledge, gates, and experience queues travel over typed bidirectional tunnels in `~/src/tqr/okf/TUNNELS.yaml` (`tqr.palace.tunnels/2.0`) linking `software_factory` with all operational wings:
- **Governance & Verification (`verification_gate` / `algedonic_bypass`):** `quality` (`DORA/ISO`), `evals_governance` (`StateFuzz/HoldoutOracle/Canary`), `commands` (`curated CLI`), `editorial_corpus` (`editorial_corpus-security-gate` + private quarantine).
- **Methodological & Operational (`methodological` / `formal_isomorphism`):** `automation_line` (`QUIPU/QLOOM/convergence_engine`), `coding` (`Architect-Editor`), `enterprise` (`Stage-1 Portfolio`), `ideation` (`Stage-2 ideation_core`), `decision_making` (`Stage-3 MCDA/Rostra`), `email_service` (`Weekly Conveyor`), `artifacts` (`SDD EARS`), `okf` (`Schemas`), `science` (`Popperian Falsification / Pearl do(X) / FSRS`), `eloquence` (`Human-Facing Specs & PRs`).
- **Triad Sealing:** `domains/software_factory/registries/factory_lines.quipu` (`QUIPU/2.0` line manifest) and `domains/software_factory/workflows/software_factory_pipeline.qloom` (`QLOOM/2.0` Bernstein-disjoint `@weave` DAG) are continuously verified via `tqr factory bureau --json`.
