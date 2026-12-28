---
type: Reference
title: "DOU #64134: 9 Pillars, 35 Principles, Dec 2026 Benchmarks & 7-Industry Matrix"
description: "L3 reference codifying V. Koldovskyi's 9 Pillars / 35 Principles ('Mechanisms > Instructions'), Dec 2026 benchmarks (SpecBench, SlopCodeBench, GDM-MRCRv2), and 7-industry manufacturing/fab/GxP/retail/TOC/finance/science mapping into TQR gates."
tags: [software_factory, dou_64134, principles, benchmarks, cross_industry, tqr]
status: stable
generated: { by: "agent:sdd-domain-architect", at: "2026-12-17T23:28:00Z" }
verified: [{ by: "human:maintainer", at: "2026-12-17T23:41:23Z" }]
stale_after: "2027-06-17"
x-tqr-ccm-layer: L3
x-tqr-domain: software_factory
---

# DOU #64134 (35 Principles) & 7-Industry Cross-Domain Matrix

> **Meta-Rule ("Mekhanizmy vazhlyvishi za instruktsiyi"):** Prose in `AGENTS.md` or `CONTRIBUTING.md` is a soft wish; a real Software Factory principle begins where deterministic code outside the agent's write scope can say **"no"**.  
> **Primary Source:** V. Koldovskyi, *«Absolyutnyy minimum pro Software Factories na 2027 rik»* (DOU #64134, 2026-12-17, `https://dou.ua/forums/topic/64134/`).

---

## 1. Empirical December 2026 Benchmarks

| Benchmark / Report | Key Empirical Findings (2025–2026) | Software Factory Gate Response |
| :--- | :--- | :--- |
| **`SlopCodeBench`** (SprocketLab, `arXiv:2603.24755`) | `36` problems, `196` iterative checkpoints. Best agent passes `14.8%` of checkpoints; **structural erosion rises in `77%`** of trajectories and verbosity in `75.5%` (`2.3x` more verbose, `2.0x` more eroded than 473 OSS Python repos). | **`SlopEntropyGuard`**: `<= 2` repair iterations, `<= 700` LOC slice cap, `ruff` + `fallow`/`oxc` static checks, Zeller `ddmin` escalation. |
| **`SpecBench`** (`arXiv:2605.21384`) | `30` systems tasks comparing visible vs held-out tests. Agents saturate visible tests while failing holdouts; visible-vs-holdout gap **grows `28` percentage points per `10x` code size** (e.g., 2,900-line hash-table "compiler"). | **`HoldoutOracle` + `test_lock.md`**: External holdout tests outside agent read/write/git-history scope + `mutmut` mutation testing + `audit_worker_diff_honesty`. |
| **Anthropic Python-to-Rust Migration** (Nov 2026) | Agent-ported Rust Messages API passed `~98%` of `~700` unit/integration tests, yet live prod parity opened at **`~25%` (`24%` day one)** due to `>100` weakened assertions. | **Test-Lock + Shadow Traffic Parity**: Modifying `spec.md` or test assertions triggers immediate `WAITING_HUMAN`; shadow diffing on Tier-1 APIs. |
| **`GDM-MRCRv2 Full` (8-Needle)** (`Context Arena`, Dec 2026) | Sharp inflection at **`128k` tokens**; top 2026 models lose **`30–60%` accuracy at `512k–1M`** (`Gemini 3.7 Flash` 63.5%, `GPT-5.6 Sol` 61.9%, `Claude Opus 5` 42.5%, `Claude Sonnet 5` 32.0%, `Gemini 3.1 Pro` 25.9%). | **`MetaHarness` Stage Isolation**: Fresh context per stage (`L2 Plan \| L4 Build \| L5 Verify`), target `<= 64k` active tokens, externalized `DurableLogbook` state. |

---

## 2. Koldovskyi's 9 Pillars & 35 Principles (`P01–P35`) -> TQR Mapping

*Coverage Summary:* **24 Covered**, **10 Partial**, **1 Gap** (closed by `sf-2027-unified-software-factory.md`).

| Pillar | ID | Principle | TQR Implementation / Gate | Coverage |
| :--- | :--- | :--- | :--- | :---: |
| **1. Requirements & Intent** | **P01** | Human owns intent & architecture upfront | `triage_l1_l9.md` (`L1 Decide`, `L2 Plan`), `bureau.py` `LineBlueprint` | Covered |
| | **P02** | Input Quality Gate with right of refusal | `OpenSpec >= 3` delta, `forge_bridge.py` `spec_ready`, `CONWIP` intake refusal (`AC-3`) | Partial -> Closed |
| | **P03** | Agent specs != human requirements (contract-complete) | `ai_software_factory_blueprint.md` (EARS + OpenSpec + `AI-DLC`) | Covered |
| | **P04** | Planning depth scales with task complexity | `bureau.py` (`6` archetypes) + `triage_l1_l9.md` triage tree | Covered |
| **2. Context & Knowledge** | **P05** | Repository as Single Source of Truth | `ccm/README.md` + `okf/` v0.3 + `factory_lines.quipu` | Covered |
| | **P06** | Entry instructions as a short "map" | `GEMINI.md` L0->L1->L2->L3 cascade + `l0_budget` | Covered |
| | **P07** | Externalize state outside context window | `DurableLogbook` (SQLite WAL), `scheduler.sqlite3`, `AndonQuarantineLedger` | Covered |
| | **P08** | Clean, isolated context per stage (`<128k`) | `triage_l1_l9.md` (`L2 \| L4 \| L5` isolation), `MetaHarnessBridge` (`AC-8`) | Covered |
| **3. Execution Control** | **P09** | Deterministic code controls flow, not LLM | `conveyor.py` / `tqr_core_rs::factory_dag` (Kahn + Bernstein $W_i \cap W_j = \emptyset$) | Covered |
| | **P10** | Cheapest checks run first (fail-fast) | Gate 1 (`ruff`/AST) -> Gate 2 (`pytest --lf`/`mypy`) -> Gate 3 (AI review) | Covered |
| | **P11** | Hard limits on iterations, time, and token budget | `max_repair_iterations <= 2` (`AC-6`), `_QUIPU_TIMEOUT_S=60`, FinOps USD cap | Partial -> Closed |
| | **P12** | Explicit human escalation & tested kill switch | `WAITING_HUMAN`, `daemon.py` `atexit` + `weakref.finalize` | Covered |
| **4. Verification & Acceptance** | **P13** | Deterministic gates precede LLM-as-a-judge | `ruff`, `mypy --strict`, `cargo clippy`, `semver-gate`, `security-gate` | Covered |
| | **P14** | Protect test oracle + hidden holdouts | `test_lock.md`, `audit_worker_diff_honesty`, external `HoldoutOracle` (`AC-5`) | Partial -> Closed |
| | **P15** | Strict `maker != checker` separation | `author != verifier`, `build_sros_envelope` independent review merge | Covered |
| | **P16** | Evidence-based acceptance; absence != `PASS` | `UTRE` (`passed\|failed\|skipped\|quarantined\|error`), `EvidenceBundle` (`AC-4`) | Covered |
| **5. Trust & Security** | **P17** | Ephemeral least-privilege sandboxes | `git worktree` / WSLC isolation in `conveyor.py` | Covered |
| | **P18** | Strict separation of duties | `check_repo_release_policy`, `WAITING_HUMAN` on specs/auth/DB | Covered |
| | **P19** | Defend against the Lethal Trifecta | `_PRIVATE_QUARANTINE_NAMES`, `_PRIVATE_editorial_corpus_RE`, `security-gate` | Covered |
| | **P20** | Factory config as supply chain | `bureau validate/simulate/diff`, `seal_factory_receipt_quipu` | Covered |
| **6. Observability & Economics** | **P21** | Unified step-level tracing & live dashboard | `ForgeFactoryAgentBridge` Kanban + `daemon.py` SQLite history | Partial -> Closed |
| | **P22** | End-to-end provenance (`req -> code -> release`) | `spec_id` + `run_id` across `UTRE`, `SROS`, `OpenLineage`, `MR-ADR` | Covered |
| | **P23** | Measure **cost per ACCEPTED change** (incl. retries/review) | `EvidenceBundle.cost_per_accepted_change_usd` (`AC-4`, `87–91%` review share) | Gap -> Closed |
| | **P24** | Optimize outcome metrics, not vanity LOC/tokens | DORA `CFR/DRR/DFR`, `<= 700` LOC slice cap | Covered |
| **7. Autonomy & Delivery** | **P25** | Stabilize CI/CD & rollback before scaling agents | Rollout Rule: L5 Review & L8 Maintain before L2/L4 generation | Covered |
| | **P26** | Earned autonomy per change class | `IlluminationTier` (`light`/`dim`/`dark`) + clean-streak promotion (`AC-1`, `AC-2`) | Partial -> Closed |
| | **P27** | Automatic autonomy downgrade on prod incident | `AndonQuarantineLedger` + class-level `light` demotion (`AC-2`) | Partial -> Closed |
| | **P28** | Post-deploy verification & smoke/UAT | `tqr.orbit` `1σ/2σ/3σ` drift checks + post-deploy UAT loop | Partial -> Closed |
| **8. Humans & Accountability** | **P29** | Protect review bandwidth via CONWIP & WIP limits | `conwip_wip_limit` on `founder_review` + intake refusal (`AC-3`) | Partial -> Closed |
| | **P30** | Manage comprehension debt via EvidenceBundle | `EvidenceBundle` starting audit from **what was NOT verified** (`AC-4`) | Covered |
| | **P31** | Clear personal human accountability for releases | `WAITING_HUMAN_MERGE` / `WAITING_HUMAN_TAG` ownership | Covered |
| **9. Evolution & Discipline** | **P32** | Closed-loop Kaizen never mutates its own grader | `L9 Improve` harness ratchet + `test_lock.md` | Covered |
| | **P33** | Regular entropy / slop cleanup | `L8 Maintain` + `SlopEntropyGuard` sweeps (`AC-6`) | Covered |
| | **P34** | Portable, repo-native factory core | OFS `factory.yaml` (`AC-7`) + capability-tier model agnosticism | Covered |
| | **P35** | Every gate justifies cost with measured metrics | Monthly `5S` earn-or-delete ablation (`maintain` skill) | Partial -> Closed |

---

## 3. Seven Cross-Industry Production Paradigms -> TQR Gates

| # | Industry Paradigm | Industrial Mechanism | Concrete Software Factory Mechanism | TQR Anchor |
| :---: | :--- | :--- | :--- | :--- |
| **1** | **Automotive & Discrete Mfg** (Toyota TPS / FANUC) | **Jidoka**, **Andon**, **Poka-Yoke**, **CONWIP**, **Heijunka**, **SMED**, **Taguchi Loss** ($L(y)=k(y-m)^2$) | `AndonQuarantine` halts bad batches; AST **Poka-Yoke** rejects invalid specs before LLM spend; **CONWIP** (`max_wave_width=4`) caps review queue; **Taguchi** penalizes `SlopCodeBench` bloat inside passing tests. | `quarantine.py`, `conveyor.py`, `metaharness` |
| **2** | **Semiconductor Fabs & Aerospace** (TSMC / NASA JPL / ASD) | **TSMC DRC** (design rule checks), **NASA Power-of-10**, **Black-box Flight Recorder**, **ASD-STE100** | Mandatory **DRC** (`ruff`, `mypy --strict`, `cargo clippy`, `#![forbid(unsafe_code)]`); bounded loops (`nasa-power-of-ten`); immutable `DurableLogbook` + `OpenLineage`; unambiguous `asd-ste100` specs. | `durable_logbook.py`, `envelopes.py`, `nasa-power-of-ten` |
| **3** | **Pharma / Biotech GxP & Clinical Trials** | **Maker != Checker** QA/QC, **Double-Blind RCT**, **Batch CoA**, **Pharmacovigilance** | Strict `author != verifier` & `Generator != Critic`; **HoldoutOracles** outside agent scope; signed `EvidenceBundle` + SBOM/SLSA (`PEP 740/770`); post-deploy telemetry -> regression tests. | `agent-sdlc`, `HoldoutOracle`, `supply-chain-security` |
| **4** | **Modern Retail & Cold-Chain Supply** | **Cross-docking**, **Goods-to-Person**, **Cold-Chain Provenance**, **SKU FinOps** | **Cross-docking** green PRs straight to `founder_review`; risk-tiered routing; `QUIPU/2.0` + Sigstore provenance; `>$1,000/mo` MoR ROI & `Token <= 5%` FinOps gating. | `ForgeFactoryAgentBridge`, `quipu`, `domain:enterprise` |
| **5** | **Strategy & Ops Consulting** (Goldratt / Rumelt) | **TOC Drum-Buffer-Rope**, **Rumelt Strategy Kernel**, **MECE DAGs** | **TOC** paces agent generation to human review capacity (`flowtoc`); **Rumelt Kernel** gates line intake; **MECE Kahn + Bernstein DAG** ($W_i \cap W_j = \emptyset$) eliminates merge collisions. | `flowtoc` (MCDA 94.5), `tqr_core_rs::factory_dag` |
| **6** | **Financial Clearing & Risk Eng** | **Earned Autonomy**, **LULD Circuit Breakers**, **Double-Entry Ledgers** | Per-class **Earned Autonomy** (`light` -> `dim` -> `dark`, auto-demote on incident); `<= 2` retry + USD circuit breakers; **QUIPU/2.0** double-entry requirement-to-evidence reconciliation. | `factory_lines.quipu`, `SlopEntropyGuard`, `triage_l1_l9.md` |
| **7** | **Scientific Epistemology** | **Popperian Falsification**, **Pearl `do(X)`**, **Zeller `ddmin`**, **Ablation** | `mutmut` mutation killers & `flakegate` chaos tests; Pearl canary/DiD on DORA `CFR/DRR/DFR`; Zeller `ddmin` minimal failing diff isolation; monthly `5S` gate ablation. | `flakegate`, `maintain`, `domain:science` |
