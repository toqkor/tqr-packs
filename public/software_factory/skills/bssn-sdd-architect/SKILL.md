---
type: Skill
name: bssn-sdd-architect
title: "Bssn Sdd Architect"
description: "Gate non-trivial engineering work through Best Simple System for Now (BSSN), CUPID properties, SAF value-stream triage, EARS requirements, and 4-layer Spec-Driven Development with mandatory Layer-2 review checkpoints."
status: stable
tags: [tqr, skill, software-factory]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: ["human:maintainer"]
stale_after: "2027-06-28"
---

# Skill: BSSN & SDD Architect

## Do NOT trigger when:
- Applying single-line fixes, version bumps, typo edits, or trivial patches shorter than writing a spec.
- Running exploratory debugging/investigation where the deliverable is diagnosis rather than mergeable code.
- Running local throwaway experiments that will not be merged.
- Diagnosing Python/Conda/Rattler packaging or RPATH/ABI binary failures (route to `systematic-build-debugger`).

## TQR Concept Contract
```yaml
routing:
  when: [multi-day-feature, ai-generated-merge-pr, architectural-change, cross-platform-change, ambiguous-requirements]
  reads:
    - ../../methodologies/agent_instructions_software_factory.md
    - ../../rules/software-factory-governance.md
  never_load:
    - tests/fixtures/
  tools: [read_file, write_file, edit_file, run_command]
  computations: ["tqr doctor --json", "pytest -p no:cacheprovider -q"]
  artifact: software-factory-sdd
  eval_cases: [gp-06, gp-08]
```

## Mandatory Pre-Read
- `bssn-cupid-sdd-gating.md`
- [agent_instructions_software_factory.md](../../methodologies/agent_instructions_software_factory.md)

## Step 1: 5-ON / 4-OFF SDD Gate (`SDD check ->`)
Emit `SDD check -> <SDD | BSSN direct + rationale>` before any design or coding:
- **SDD ON (5 Triggers):** (1) Features `>1` day; (2) AI-generated code for merge; (3) Architectural shifts, shared helpers, or new CLIs; (4) Cross-platform/cross-feedstock work; (5) Any task where a post-mortem would ask *"was this requirement clear?"*.
- **SDD OFF / BSSN Direct (4 Triggers):** (1) Single-line fixes/version bumps; (2) Exploratory debugging; (3) Local unmerged experiments; (4) Spec takes longer than the fix.
- **Bias:** A **5-minute spec beats a 2-hour rewrite** when uncertain—never spec-drive a one-liner. Specs obey **Best Simple System for Now (BSSN)** (solve current ambiguity only).

## Step 2: Spec & Plan Templates (`docs/specs/` & `docs/plans/`)
```markdown
# Spec: <ID>-<slug> (docs/specs/<id>-<slug>.md)
## 1. Intent & Scope (In-Scope / Out-of-Scope)
## 2. Constraints & Edge Cases
## 3. EARS Acceptance Criteria
- [AC-1] WHEN <trigger>, the <system> shall <observable response>.
- [AC-2] IF <fault>, THEN the <system> shall <safe failure response>.
## 4. Non-Functional Requirements (ABI, Perf, Reproducibility, Security)
```
```markdown
# Plan: <ID>-<slug> (docs/plans/<id>-<slug>.md)
## 1. Technical Approach (CUPID + BSSN baseline)
## 2. Trade-Off Comparison Table (Option | Pros | Cons | Blast Radius | Verdict)
## 3. Risks, Open Questions & Integration Points
## 4. Task Breakdown (ID | Dependencies | Disjoint Write Set W_i | Done When)
```

## Step 3: Mandatory Layer-2 Gate & `<= 2` Review Cap
- **HARD LAYER-2 CHECKPOINT:** Stop after generating Spec + Plan. Do NOT write Layer-4 implementation code until Spec + Plan are reviewed and approved (or explicitly waived).
- **Spec-First Regeneration:** On any requirement change, update `docs/specs/` and `docs/plans/` **first**, then regenerate affected tasks and code—never patch implementation in isolation.
- **Review Cap:** Allow at most `<= 2` review/fix iterations per wave; if still failing, escalate back to Spec revision or human judgment.

## Step 4: Implementation, Anti-Test-Gaming Gate & Verification
- Synthesize **CUPID** code anchored with `# Spec §X.Y (<EARS AC-N>)` on every non-obvious block.
- **Anti-Test-Gaming Landmines (HARD BAN):** NEVER mock/monkeypatch the System Under Test (SUT), NEVER insert arbitrary `time.sleep(...)` delays, and NEVER weaken or delete failing assertions to force green runs.
- Run deterministic verification gates before closing:

```bash
# Validate TQR ecosystem & pack conformance
tqr doctor --json

# Execute isolated unit & contract verification (zero warnings, fail-fast)
PYTHONDONTWRITEBYTECODE=1 pytest -p no:cacheprovider -W error -x

# Verify scope discipline & spec traceability anchors
git diff --stat
```

- Close every SDD task with:
  - `Spec artifact -> <docs/specs|plans/<id>-<slug>.md + commit/review rationale>`
  - `Verify -> <exact CLI commands run + observed pass receipts>`
  - `Lesson -> <concise takeaway>` (only if a reusable pattern emerged).
