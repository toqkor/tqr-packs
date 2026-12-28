---
type: Standard
title: Architect-Editor Duality Standard (Aider SOTA + Antigravity Orchestrator)
description: Decoupling high-reasoning strategic planning from syntactic, zero-hallucination code application.
tags: [coding, standards, architect-editor, aider, duality, orchestrator, refactoring]
status: stable
generated: { by: "antigravity", at: "2026-09-06T20:34:30Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-13T00:00:00Z" }
stale_after: "2027-05-13"
tqr_version: "2026.11.13"
---

# Architect-Editor Duality Standard

## 1. Principle
Conflating high-level architectural reasoning with character-by-character text replacement causes reasoning degradation and syntax corruption. TQR strictly decouples these two responsibilities into complementary roles:

```mermaid
graph LR
    User["User Request"] --> Arch["Architect Role (Gemini 4 Carbon / Read-Only Plan)"]
    Arch -->|"exit_plan_mode: exact files, symbols, verify gates, Re-plan triggers"| Edit["Editor Role (Gemini 4 Hydrogen / Execution)"]
    Edit -->|"Executes localized diffs & batch tests"| Code["Pristine Codebase"]
    Code -->|"Emits test receipts / [plan review]"| Arch
```

## 2. Role Contracts
- **The Architect:** Analyzes the system, runs 5 Whys, verifies IFR, checks domain contracts, and specifies *what* must change and *why*.
- **The Editor:** Takes the approved specification and executes surgical replacements (via `edit_file` / `write_file` or AST tools) without introducing creative deviations.

## 3. Native Antigravity `Orchestrator (Carbon)` Realization
Antigravity's `Orchestrator (Carbon)` (`gemini-pro-orchestrator`) hardware-enforces this duality within a single conversation:
1. **Read-Only Architect Turn:** `write_file` and `edit_file` are harness-blocked while `Carbon` inspects context, runs read-only TQR MCP tools, and authors a deterministic plan with verification commands and `"Re-plan if:"` boundaries.
2. **Handoff (`exit_plan_mode`):** Control transfers to `Gemini 4 Hydrogen` (~195 tok/s) to create `scratch/` batch scripts, apply surgical diffs, and run tests (`~19%` faster, `~24%` lower quota).
3. **Escalation (`enter_plan_mode` / `[plan review]`):** If a verification fails twice, an assumption breaks, or a new design choice arises, the Editor halts immediately and hands control back to `Carbon` rather than guessing.

## 4. Offline System-1 Pre-Routing & Conformal Abstention
- **Fast Pre-Routing (`Laya` / `JevEffortRouter`):** Before invoking heavy `Carbon` reasoning, run an offline System-1 pre-router (`Laya` / `JevEffortRouter`) to classify task complexity, domain route, and effort tier locally at near-zero latency.
- **Conformal Abstention Gate:** When pre-router uncertainty exceeds the calibrated conformal threshold (underspecified spec, conflicting constraints, or high-entropy failure), abstain from speculative execution and escalate directly to `Carbon` read-only recon or user clarification.

## 5. Parallel WTM Isolation & Architectural Drift Gate (`15k LOC`)
- **WTM Isolated Git-Worktrees:** Execute parallel feature tracks inside dedicated **WTM** (`git worktree`) directories so concurrent Editors operate on Bernstein-disjoint workspaces with zero branch, index, or stash interference.
- **15k LOC Drift Checkpoint:** Enforce a mandatory architectural drift checkpoint every **`15k LOC`** touched or generated across a track: halt Editor writes, switch back to `Carbon` Architect review, and audit boundary integrity, coupling, duplication, and invariant compliance before continuing.

## 6. Privacy-First Local Extraction & Fast Rust CLI Primitives
- **Local Unstructured Extraction:** Parse sensitive documents and media offline prior to prompt assembly—use `MarkItDown` (Office/HTML/Markdown), `Docling` (complex PDFs and layout-aware tables), and `faster-whisper` (local speech-to-text)—ensuring zero third-party data leakage.
- **Fast Rust CLI Primitives:** Standardize recon, diffing, and footprint checks on deterministic Rust CLI tools (`fd` for file discovery, `eza` for structured listings, `delta` for syntax-highlighted diff inspection, and `dust` for storage profiling) instead of brittle legacy shell pipelines.
