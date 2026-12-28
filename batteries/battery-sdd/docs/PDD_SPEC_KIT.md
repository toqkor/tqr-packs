---
type: Reference
title: "TQR PDD Kit & Spec Kit Engine Guide"
description: "Specification-Driven Development, Multi-Agent Collaboration (Chopin), and Verus Rust SMT Formal Verification Bridge."
tags: [tqr, pdd, speckit, chopin, verus, rust, formal-verification, sdd]
status: stable
generated: { by: "system:tqr", at: "2026-11-10T16:00:00Z" }
verified:
  - { by: "human:pack", at: "2026-11-10T16:00:00Z" }
  - { by: "agent:antigravity", at: "2026-11-27T13:30:00Z" }
stale_after: "2027-05-27"
ccm_layer: L2
tqr_version: "2026.11.27"
---

# 📐 TQR PDD & Spec Kit Engine (`tqr.pdd`)

The **PDD Kit Battery** synthesizes the best paradigms from:
- [GitHub Next PDD Kit](https://githubnext.com/projects/pdd-kit/) & [itai-gendler/pdd-kit](https://github.com/itai-gendler/pdd-kit) (Proof-Driven & Product-Driven Development).
- [GitHub Next Chopin](https://githubnext.com/projects/chopin/) (Multi-agent iterative collaborative planning and consensus).
- [GitHub Spec Kit](https://github.com/github/spec-kit) (Specification-Driven Development: Constitution → Specify → Clarify → Plan → Tasks → Converge).
- [verus-lang/verus](https://github.com/verus-lang/verus) (Formal SMT verification reservation for the planned transition of the TQR engine to Rust).

---

## 🔄 1. The 6-Phase SDD Lifecycle

```mermaid
flowchart LR
    A["1. Constitution<br/>(Guardrails)"] --> B["2. Specify<br/>(User Stories & Criteria)"]
    B --> C["3. Clarify<br/>(Audit & Edge Cases)"]
    C --> D["4. Plan<br/>(Tech Architecture)"]
    D --> E["5. Tasks<br/>(Ordered DAG)"]
    E --> F["6. Converge<br/>(Diff Verification)"]
```

1. **Constitution (`Constitution`)**: System-wide invariants and guardrails (e.g. Gate 0 mandatory first action, zero `shell=True`, context budget limits).
2. **Specify (`Specification`)**: Feature specification declaring Overview, User Stories, and Acceptance Criteria in Markdown.
3. **Clarify (`clarify_spec`)**: Automated static analysis identifying ambiguous qualitative terms (*fast*, *intuitive*, *seamless*), missing error-handling edge cases, and constitutional conflicts.
4. **Plan (`plan_spec`)**: Derives technical architecture and affected components from clarified specifications.
5. **Tasks (`PlanTask`)**: Constructs a dependency-ordered execution DAG.
6. **Converge (`verify_convergence`)**: Evaluates implementation code diffs against acceptance criteria, computing a mathematical confidence score (0.0 to 1.0) and convergence status (`CONVERGED` vs `DIVERGENT`).

---

## 🎼 2. Chopin Multi-Agent Collaboration Engine (`tqr.pdd.chopin`)

Provides structured, turn-based consensus cycles between specialized subagent roles:
- **Architect**: Designs data structures, establishes system boundaries, and drafts interfaces.
- **Implementer**: Produces minimal diffs meeting the specification.
- **Verifier**: Audits code against acceptance criteria, runs test suites, and verifies formal invariants.
- **Auditor**: Enforces security policies, token budgets, and static analysis gates.

```python
from tqr.pdd.chopin import ChopinSession, AgentRole

session = ChopinSession(goal="Implement Consistent Hashing Cache")
session.record_turn(
    role=AgentRole.ARCHITECT,
    agent_id="agent-arch",
    proposal="Introduce 128 virtual nodes per physical partition",
    vote_approve=True
)
session.record_turn(
    role=AgentRole.VERIFIER,
    agent_id="agent-verif",
    proposal="Verify distribution variance is < 2.5%",
    vote_approve=True
)
consensus = session.compute_consensus()
# {"consensus": True, "approval_ratio": 1.0, "total_votes": 2}
```

---

## 🦀 3. Verus Rust Formal Verification Bridge (`tqr.pdd.proof`)

To prepare TQR for its planned transition to Rust as a unified native engine, the `VerusRustProofBridge` reserves formal verification integration with **Verus** (SMT-backed deductive verification for Rust):
1. **Symbolic Verification Today**: Validates product model invariants and constitutional rules in Python.
2. **Automated Verus Spec Generation**: Generates `verus! { ... }` formal proof code directly from `ProductModel` entities, fields, and invariants.
3. **Direct Binary Dispatch**: When `verus` is present on the host and `.rs` files are provided, executes `verus --crate-type=lib <file.rs>` in isolated verification mode.

```bash
# Export Verus Rust specification from Product Model
tqr pdd model --export-verus
```

---

## 🛠️ 4. CLI Commands

```bash
# View or export the canonical TQR Product Model
tqr pdd model
tqr pdd model --export-verus

# Initialize a new Product Model skeleton
tqr pdd init --name "MyService" --output model.json

# Clarify a feature specification Markdown
tqr pdd clarify spec.md

# Generate an implementation plan with dependency tasks
tqr pdd plan spec.md

# Emit or verify a 5-layer General-to-Specific proposal rationale
tqr pdd rationale --template --type refactoring --decisions "Cache Isolation,Lazy Boot"
tqr pdd rationale proposal.md

# Verify implementation diff convergence
tqr pdd converge --spec spec.md --diff diff.patch

# Run invariant and Verus proof checks
tqr pdd prove
```

---

## 5. 5-Layer First-Principles Proposal Rationale (`RULE-32`)

`tqr.pdd.speckit.verify_proposal_rationale` and MCP `tqr_proposal_rationale` audit architectural, migration, refactoring, and coding proposals across the 5 mandatory General-to-Specific layers (`okf/standards/proposal-rationale.md`):
1. **CS / OS / Protocol Fundamentals**
2. **Threat Model / Failure Mode**
3. **Engineering Trade-off & Design Choice** (including major-version compatibility)
4. **Language Runtime & Stdlib Implementation**
5. **SDK / Package Use Cases & Edge Cases**
