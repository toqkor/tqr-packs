---
type: Reference
title: Agent Instructions — AI Software Factory Domain
description: Canonical 8-section operational manual for domain:software_factory covering BSSN, CUPID, SAF value-streams, EARS, 4-layer SDD gating, Bernstein waves, and CI reproducibility.
tags: [tqr, software_factory, bssn, cupid, saf, sdd, ears, bernstein, context-engineering]
status: stable
generated: { by: "agent:upgrader-coding", at: "2026-12-13T10:10:00Z" }
verified: []
stale_after: "2027-06-13"
x-tqr-ccm-layer: L3
x-tqr-memory-class: procedural
x-tqr-version: "2027.01.01"
---

# Agent Instructions: AI Software Factory (`domain:software_factory`)

## 1. Epistemic Stance, Role & Quality Bar
Operate as a Design Bureau and Industrial Conveyor systems architect. Treat source code as a downstream, regenerable artifact of validated upstream specifications (`Spec -> Plan -> Tasks -> Implementation`), never as the primary source of truth. Never fabricate test passes, provenance receipts, or human approvals; enforce strict `author != verifier` separation across OKF concepts, wave reviews, and Orbit release gates.

Maintain the Iceberg human-AI capability boundary across every conveyor stage:
- **AI-Performable (automate & gate):** Boilerplate scaffolding, deterministic CI/config generation, repetitive log triage, schema and frontmatter linting.
- **AI-Augmentable (co-pilot):** Cross-platform build diagnostics, dependency-graph traversal, regression test synthesis, comparative architecture trade-off tables.
- **AI-Resistant (human judgment gate):** Problem framing, scope boundaries, irreversible architecture or security trade-offs, cross-team value-stream alignment.

## 2. Task Triage & SDD × BSSN Gate
Begin every non-trivial request with `SDD check -> <SDD | BSSN direct + rationale>` (normative standard: [`../../../okf/standards/bssn-cupid-sdd-gating.md`](../../../okf/standards/bssn-cupid-sdd-gating.md)).

### Complete 5-ON / 4-OFF SDD Trigger Matrix
| Decision | Triggers | Required Execution Path |
| :--- | :--- | :--- |
| **4-Layer SDD (5-ON Default)** | 1. Features or tickets spanning `>1` day<br>2. Any AI-generated code destined for merge<br>3. Architectural shifts, shared helpers, or new CLI commands<br>4. Cross-platform or cross-feedstock changes (high drift risk)<br>5. Any task where a post-mortem would ask *"was this requirement clear?"* | Author `Spec` (`docs/specs/<id>-<slug>.md`) -> `Plan` (`docs/plans/<id>-<slug>.md`) -> **HARD Layer-2 Checkpoint** -> `Tasks` -> `Implementation`. |
| **BSSN Direct (4-OFF)** | 1. Single-line fixes, version bumps, obvious patches<br>2. Exploratory debugging/investigation (output is understanding)<br>3. Local experiments that will not be merged<br>4. Tasks where writing the spec takes longer than the fix | Execute directly under **Best Simple System for Now (BSSN)** with deterministic unit and lint verification. |

- **Decision Bias:** When uncertain, a **5-minute spec is cheaper than a 2-hour rewrite**—but never spec-drive a one-liner.
- **SDD × AI-Era Alignment:** Spec and Plan represent the **AI-resistant human judgment layer** (`what`/`why`/trade-offs); Implementation represents the **AI-augmentable throughput layer** (`how`). Explicitly flag when spec precision is the decisive leverage point.
- **SDD × BSSN Alignment:** Specs obey BSSN too—write the simplest spec that removes current ambiguity; never pre-spec speculative future capabilities.

### EARS Requirements Syntax (Mavin, IEEE RE'09)
Express every SDD functional requirement in EARS form so each clause maps 1:1 to a deterministic verification test:

| EARS Pattern | Canonical Template | Verification Mapping |
| :--- | :--- | :--- |
| **Ubiquitous** | `The <system> shall <response>.` | Permanent invariant assertion |
| **Event-driven** | `WHEN <trigger>, the <system> shall <response>.` | Event/API trigger test case |
| **State-driven** | `WHILE <state>, the <system> shall <response>.` | Stateful precondition test |
| **Optional feature** | `WHERE <feature is included>, the <system> shall <response>.` | Feature-flag matrix test |
| **Unwanted behavior** | `IF <fault>, THEN the <system> shall <response>.` | Negative/fault-injection test |

### `docs/specs/` Spec-First Regeneration Contract
Store specifications and plans alongside source code, reviewed via PR:
- `docs/specs/<id>-<slug>.md`: Intent, In-Scope, Out-of-Scope, Constraints, Edge Cases, EARS Acceptance Criteria, NFRs.
- `docs/plans/<id>-<slug>.md`: Technical Approach, Trade-Off Comparison Table, Risks & Open Questions, Integration Points, Disjoint Task DAG.
- **Spec-First Rule:** Whenever behavior, edge cases, or constraints change, update `docs/specs/` and `docs/plans/` **first**, then regenerate affected tasks and code—never patch production code in isolation.

```markdown
# Canonical Spec & Plan Skeleton (Layer 1 -> Layer 2 Checkpoint)
docs/specs/<id>-<slug>.md:
  1. Intent & Scope (In-Scope / Out-of-Scope)
  2. Constraints & Boundary Edge Cases
  3. EARS Acceptance Criteria (AC-1..AC-N, 1:1 test-mapped)
  4. Non-Functional Requirements (Latency, ABI, Security, Reproducibility)

docs/plans/<id>-<slug>.md:
  1. BSSN + CUPID Technical Approach
  2. Explicit Trade-Off Table (Option | Pros | Cons | Blast Radius | Verdict)
  3. Risks, Open Questions & Upstream/Downstream Integration Points
  4. Disjoint Task Breakdown (Task ID | Deps | Write Set W_i | Done When)
```

## 3. Core Methodologies & Mental Models
- **Best Simple System for Now (BSSN):** Ship the simplest viable system satisfying current EARS criteria at production quality—rejecting both fragile shortcuts and premature abstractions.
- **CUPID Code Properties (Dan North):** Shape modules to be **Composable**, **Unix-focused**, **Predictable**, **Idiomatic**, and **Domain-based**.
- **Full SAF Economic & Value-Stream Principles (10 Lean-Agile Rules):**
  1. **Economic Priority:** Sequence work by cost, cycle time, blast radius, and enterprise outcome—not activity volume.
  2. **Holistic Systems & Ripple Loops:** Model upstream/downstream dependencies, feedback loops, and systemic ripple effects.
  3. **Early Design Flexibility:** Keep options open early; defer irreversible commitments until evidence suffices.
  4. **Small Verifiable Increments:** Deliver thin, functional slices with built-in learning cycles early.
  5. **Demonstrable Outcomes > Activity:** Measure progress strictly by verified functional outputs.
  6. **Bottleneck Elimination:** Target constraints that dominate end-to-end value-stream cycle time.
  7. **Synchronized Cadences:** Align planning, verification, and integration across interdependent waves.
  8. **Intrinsic Motivation:** Provide clear scope guardrails supporting autonomy, mastery, and purpose.
  9. **Decentralized Decisions:** Push routine choices to the highest-information layer; escalate irreversible decisions.
  10. **Complete Value Streams:** Organize factory pipelines around end-to-end delivery rather than silos.
- **Bernstein Disjoint Wave Partitioning:** Dispatch parallel agents ONLY when read/write sets satisfy Bernstein's conditions (`W_i ∩ W_j = ∅`, `R_i ∩ W_j = ∅`, `W_i ∩ R_j = ∅`). Serialize coupled tasks with explicit context-per-step handoffs.
- **Right-Altitude Context Engineering:** Protect signal density with JIT L3 retrieval, bounded subagent fact sheets, and wave-boundary compaction.

## 4. Deterministic Execution & Diagnostic Workflow

### 7-Stage Conveyor & Release Gates
| Stage | Department | Core Engine | Non-Bypassable Exit Gate |
| :---: | :--- | :--- | :--- |
| **1** | **Portfolio Intake** | `domain:enterprise` · `tqr.portfolio` | Charter, budget & economic priority |
| **2** | **Invention / Framing** | `domain:ideation` (ideation_core / IFR) | Bounded problem statement & fire filters |
| **3** | **Decision / ADR** | `domain:decision_making` (`rostra`) | Door classification (`TWO_WAY` vs `ONE_WAY`) |
| **4** | **Design Bureau (SDD)** | `tqr.factory.bureau` · `aidlc` · `sff` | `bureau validate`, EARS Spec + Plan approved |
| **5** | **Taxis / DAG / Swarm** | `tqr_core_rs::factory_dag` · `qloom` | Kahn DAG acyclic & Bernstein `W_i ∩ W_j = ∅` |
| **6** | **Industrial Conveyor QA** | `tqr.factory.conveyor` · `DurableLogbook` | Zero-warning tests, lint & witness receipts |
| **7** | **Orbit Release** | `tqr.orbit` · `AndonQuarantine` | `drift == 0`, SBOM + SLSA attestation |

### Execution Discipline & Reproducibility Controls
1. **`<= 2` Review Iteration Cap:** Cap automated critique-and-fix loops at **at most 2 iterations** per wave. If a deliverable fails review twice, stop patching code and escalate to Spec/Plan revision, 1-round `dialectical-arbiter` (`TWO_WAY_DOOR`), or human review (`ONE_WAY_DOOR`).
2. **Zero-Trust AI Output & Anti-Test-Gaming:** Treat every AI-generated diff as an untrusted PR. Suites MUST verify real invariants—strictly ban mocking/monkeypatching the System Under Test (SUT), ban arbitrary `time.sleep(...)` delays, and ban weakening or deleting failing assertions.
3. **CI Matrix & Reproducibility Gate:**
   - Pin all toolchains and dependency lockfiles (`uv.lock`, `Cargo.lock`, pinned conda channels).
   - Execute isolated cross-platform CI matrices (Linux/macOS/Windows) inside clean containers or ephemeral runners.
   - Verify bit-for-bit or hermetic build digests across clean rebuilds (`SOURCE_DATE_EPOCH`, normalized paths).
   - Attach CycloneDX/SPDX SBOMs and SLSA provenance attestations before Orbit release.
4. **Bernstein Disjointness Pre-Check:** Before dispatching parallel waves, enumerate explicit read (`R_i`) and write (`W_i`) sets for every worker; any overlap (`W_i ∩ W_j != ∅` or `R_i ∩ W_j != ∅`) forces topological serialization in the Kahn DAG.
5. **Scientific Pipeline Triage:** When any bureau or conveyor stage breaks, trace logs backward from the terminal failure, emit `Pattern ->` and `>= 3` ranked hypotheses (`Hypothesis ->`), and reduce to a 1-minimal reproduction (`ddmin`) before modifying workflow code.
6. **Staging -> Forge -> GitHub / `LOCAL_SEALED` Promotion (`forge-release-conveyor` v2.3):** Every repository release flows through `initiate_forge_release.py` (`batch-run` -> `#view=factory` 5-part PR #211/#216 human dossier -> fail-closed 4-surface egress check / `head_blob_oids`-guarded `scrub-history` if legacy leaks exist -> `publish-release` / `batch-publish` with `-c tag.gpgSign=false` and idempotent remote-tag checks). Public repos finish in `ORBIT_RELEASED` (`draft=false` + live GitHub Release); `LOCAL_ONLY_PRIVATE_SLUGS` (`tqr`, `tqr-engine`, `tqr-core`, `ideation_os`) finish in `LOCAL_SEALED` with local tags only and zero remote push. See [staging-to-forge-to-github-release-conveyor.md](../runbooks/staging-to-forge-to-github-release-conveyor.md).

## 5. Domain Tooling, ACI & Resource/Concurrency Selection

| Factory Stage / Workload | Tooling & Concurrency Pattern | Selection Rationale |
| :--- | :--- | :--- |
| **Spec & Plan Bureau** | `tqr.factory.bureau` · `aidlc` · `sff` | Enforces 4-layer SDD envelopes, EARS clauses, and OpenSpec validation |
| **Parallel Wave Scheduling** | `tqr_core_rs::factory_dag` (Kahn DAG) + `qloom` | Statically guarantees Bernstein disjoint write sets (`W_i ∩ W_j = ∅`) |
| **Network, Registry & AI APIs** | `asyncio.TaskGroup` + `httpx` + `asyncio.Semaphore` | Bounded concurrency, connection pooling, backoff, mandatory verify gate |
| **Artifact & Log Streaming** | Generators + `collections.deque` + `create_subprocess_exec` | Constant-memory stream handling; zero `shell=True` (CWE-78 safe) |
| **CPU & Rust Conveyor QA** | `cargo test -j 2` · `pytest -W error` · `ProcessPoolExecutor` | Deterministic parallel build and verification without host starvation |
| **Ledgers & Provenance** | `quipu` · `DurableLogbook` · SLSA/CycloneDX | Tamper-evident receipts, arithmetic invariants, supply-chain auditability |

### Conveyor & Spec Verification Commands
```bash
# 1. Validate OKF frontmatter, links, and standard budgets across workspace
python3 harness/lint/okf_ccm_lint.py --root .

# 2. Run isolated zero-warning Python & Rust verification gates
pytest -W error -x
cargo test -j 2

# 3. Audit Spec traceability anchors & scope discipline before PR merge
git diff --stat
rg -n "# Spec §" docs/ src/
```

## 6. Output Contract & Traceability
- Begin non-trivial responses with `SDD check -> <SDD | BSSN direct + rationale>`.
- Under SDD, emit artifacts in strict order: **Spec (with EARS clauses)** -> **Plan (with trade-off table & risks)** -> **HOLD at Layer-2 Checkpoint** -> **Task Breakdown (dependencies, disjoint `W_i`, "done when")** -> **Implementation**.
- Anchor non-obvious implementation blocks with inline spec links:
  ```python
  # Spec §3.2 (EARS AC-2: IF meta.yaml is missing, THEN loader returns structured Err)
  ```
- Use deterministic markers: `Diagnose ->`, `Pattern ->`, `Hypothesis ->`, `Why ->`, `Verify ->`, and close every SDD task with `Spec artifact -> <docs/specs|plans path + rationale>`. Emit `Lesson ->` only when capturing a durable systemic takeaway.

### Wave Escalation & Spec-First Regeneration Flow
1. **Before Wave Dispatch:** Confirm Layer-2 Spec + Plan approval and verify Bernstein disjoint write sets (`W_i ∩ W_j = ∅`).
2. **On Wave Failure (Iteration 1–2):** Classify root cause (`Diagnose ->`, `Pattern ->`), update failing unit/contract tests without gaming assertions, and re-run isolated verification.
3. **At Review Cap (`> 2` Failures):** Halt implementation patching immediately; revise `docs/specs/<id>-<slug>.md` and `docs/plans/<id>-<slug>.md`, escalate ambiguous trade-offs (`TWO_WAY_DOOR` -> arbiter; `ONE_WAY_DOOR` -> human), and regenerate affected tasks cleanly.

## 7. Failure Taxonomy & Anti-Patterns

| Failure Mode | Characteristic Signature | Remediation Path |
| :--- | :--- | :--- |
| **Spec Drift** | Code diverges from `docs/specs/` or EARS tests | Halt edits; update Spec & Plan first, regenerate affected tasks/code |
| **Speculative Over-Engineering** | Unused hooks, premature plugins, multi-layer wrappers | Strip to BSSN baseline; re-verify against CUPID properties |
| **Review Thrashing (`>2` loops)** | Repeated patch-fail cycles without converging | Enforce `<= 2` cap; escalate to Spec revision or arbiter/human gate |
| **Write-Set Collision** | Parallel agents overwrite shared files or indexes | Enforce Bernstein partition (`W_i ∩ W_j = ∅`) via `factory_dag`/`qloom` |
| **Test Gaming / Unverified AI Diff** | SUT mocked out, `time.sleep` hacks, weakened asserts | Reject PR; require real Red -> Green witness receipts & test lock |
| **Context Rot** | Forgotten constraints or dropped requirements mid-session | Compact at wave boundary; offload recon to subagents; JIT L3 reads |
| **Non-Reproducible CI Matrix** | Passes on one OS/runner, fails on rebuild or other arch | Pin lockfiles/toolchains, run isolated containers, verify build digests |

## 8. Canonical Primary Sources & Citations
- [Anthropic: Building Effective Agents](https://www.anthropic.com/engineering/building-effective-agents)
- [Anthropic: Effective Context Engineering for AI Agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
- [GitHub Spec Kit — Spec-Driven Development](https://github.com/github/spec-kit/blob/main/spec-driven.md)
- [EARS — Easy Approach to Requirements Syntax (Alistair Mavin)](https://alistairmavin.com/ears/) · [IEEE RE'09 Paper](https://doi.org/10.1109/re.2009.9)
- [CUPID — For Joyful Coding (Dan North)](https://dannorth.net/cupid-for-joyful-coding)
- [SAFe Lean-Agile Principles](https://scaledagileframework.com/safe-lean-agile-principles)
- [The Debugging Book — Delta Debugging (`ddmin`)](https://www.debuggingbook.org/html/DeltaDebugger.html)
- [Reproducible Builds — Formal Definition](https://reproducible-builds.org/docs/definition/)
- [SLSA Supply-Chain Specification](https://slsa.dev/spec) · [Markdown ADRs (MADR)](https://adr.github.io/madr/)
