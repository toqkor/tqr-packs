---
name: learn
type: Skill
description: Task-end defect analysis, 5-Whys root cause discovery, and smallest ratchet proposal for continuous TQR harness kaizen.
version: 2.0.0
status: stable
tags:
- tqr
- kaizen
- 5-whys
- harness-ratchet
- reflection
- expel
- defect-analysis
ccm_layer: core-harness
tqr_version: 2026.10.20
generated:
  by: human:pack
  at: '2026-09-05T22:24:00Z'
verified:
- by: human:pack
  at: '2026-10-19T19:50:00Z'
stale_after: '2027-04-19'
metadata:
  okf_version: '0.3'
  icon: 🧠
disable-slash-command: true
---
## 📐 TQR Concept Contract

```yaml
routing:
  when:
    [
      learn,
      kaizen,
      defect-analysis,
      5-whys,
      root-cause-analysis,
      ratchet,
      expel,
      experience-distillation,
      post-mortem,
    ]
  reads:
    - ../../ccm/README.md
    - ../../rules/battery-quality-science.md
  never_load:
    - tests/fixtures/
  tools: [run_command, read_file, write_file, edit_file]
  computations: ["tqr doctor --json", "tqr-maintenance drift --json"]
  artifact: optional
```

# Skill: Learn (5-Whys Defect Analysis & Smallest Ratchet)

Applies structured post-task reflection to real execution errors, user corrections, and recovered dead ends. Enforces continuous Kaizen via the **Smallest Ratchet Principle**.

> [!IMPORTANT]
> **Propose-Only Invariant:** The agent is STRICTLY PROHIBITED from silently mutating always-on routers (`AGENTS.md`, `GEMINI.md`) or system rules without explicit, unambiguous user instruction within the active turn.

---

## 🎯 Trigger Conditions

Activate this skill when:
- An unexpected error, script crash, or tool failure occurred during execution.
- The user provided a corrective prompt ("No, do X instead", "Why did you do that?").
- The user explicitly requests learning or reflection (`/learn`, `learn`, `post-mortem`).
- The agent recovered from a circular rabbit hole or dead-end search.
- An outdated, drifting, or broken harness standard was discovered.
- **Implementation Regression Detected:** Any intermediate benchmark or metric shows regression instead of progress during active development or refactoring.
- *(Clean, one-shot turns with zero blockers skip this skill entirely: `Learn -> none`).*

---

## 🔄 Kaizen Regression Self-Correction Loop (Continuous Improvement)

When executing multi-phase implementations or tool integrations, apply continuous Kaizen ratcheting:

```mermaid
flowchart TD
    A["Baseline Metric (Pre-Implementation)"] --> B["Phase Execution"]
    B --> C["Intermediate Benchmark Measurement"]
    C --> D{"Metric Delta vs Baseline?<br/>(100-point scale)"}
    D -->|Progress (Delta >= +5%)| E["Green Gate: Proceed to Next Phase"]
    D -->|Neutral (Delta 0%..+5%)| F["Review Minor Inefficiencies"] --> E
    D -->|Regression (Delta < 0%)| G["🚨 HARD STOP: Regression Detected"]
    G --> H["1. 5-Whys Root Cause Analysis"]
    H --> I["2. Smallest Ratchet Rollback / Correction"]
    I --> J["3. Re-Benchmark until Delta >= 0%"]
    J --> B
```

### Self-Correction Invariants:
1. **Never Compound a Defect:** If an intermediate benchmark score decreases (e.g., token consumption spikes, latency increases, or accuracy drops), do NOT proceed to the next phase hoping it fixes itself. Freeze immediately.
2. **Deterministic Root-Cause (5-Whys):** Isolate whether the regression was caused by schema mismatch, unnecessary abstraction, un-indexed search, or circular polling.
3. **Smallest Sufficient Pivot:** Apply the minimal ratchet (tightening a parameter, pruning dead edges, adding a cache, or reverting the single regressing commit).
4. **Re-Test Gate:** Re-run the benchmark until the 100-point score exceeds the baseline before releasing code to the next stage.

---

## 🪜 The 5-Whys Root Cause Analysis Methodology

Shallow post-mortems blame "hallucination", "bad prompts", or "model error". The 5-Whys methodology digs into systemic harness gaps:

```text
Symptom: Subprocess call crashed with SyntaxError.
  ├── Why 1 (Action): Executed `python -c "complex regex"`.
  ├── Why 2 (Rule Gap): Quotes were stripped by the shell wrapper during command dispatch.
  ├── Why 3 (Knowledge Gap): Agent attempted inline script execution instead of writing a scratch script.
  ├── Why 4 (Invariant Gap): Invariant forbidding `python -c` was not enforced by pre-flight linting.
  └── Why 5 (Systemic Root Cause): Missing automated sensor in the harness to reject inline shell python calls.
```

### The 5 Diagnostic Probes:
1. **What physically failed?** (The proximate symptom, exit code, or exception).
2. **Why was that specific tool/command executed?** (Immediate proximate driver).
3. **What false assumption or knowledge deficit led to that choice?** (Heuristic gap).
4. **Why didn't existing checks or runbooks intercept the mistake?** (Process gap).
5. **What structural invariant or sensor must be introduced so this class of error can never happen again?** (Harness ratchet).

---

## ⚖️ Defect Classification & The Smallest Ratchet Matrix

Every defect must be categorized into one of three buckets to identify the **smallest sufficient mechanism**:

| Failure Bucket | Evaluation Criteria | Correct Smallest Ratchet | Anti-Pattern to Avoid |
| :--- | :--- | :--- | :--- |
| **Deterministic-Critical** | Irreversible changes, security violations, broken builds, syntax errors, leaked secrets. | **Automated sensor or pre-commit hook** (`harness/lint/` or git hook). | ❌ Adding conversational text to system prompt that the model can ignore. |
| **Gotcha / Quirk** | Workspace idiosyncrasy, path quirk, library deprecation, environment edge-case. | **Single JIT standard line** (`okf/standards/`) or atomic experience card (`EXP-xxx.md`). | ❌ Polluting the L0 Root Router with narrow, domain-specific instructions. |
| **Judgment / Style** | Prose tone, code aesthetic, subjective preferences. | **Match codebase idiom.** Zero new rules. | ❌ Writing rigid procedural rules for creative or contextual decisions. |

---

## 🗃️ ExpeL Experiential Trajectory Distillation (SQLite FTS5)

Verified lessons are harvested and indexed as atomic cards in private local vaults (`~/.local/share/tqr/vaults/kaizen/`):

### 0. Post-Compaction Full-Session Harvesting Rule
Whenever `<CONTEXT_SUMMARY>` is present on a `/learn` or `post-mortem` turn, do **NOT** distill from the summary alone: read the full `<appDataDir>/brain/<conversation-id>/.system_generated/logs/transcript.jsonl` via parallel `flash` `scout-researcher` line-slice readers (handling `Partial read` via `ByteOffset` so zero lines are skipped) and `read_board(since=0)` when `/swarm` was used.

### 1. Atomic Experience Card Schema
```markdown
---
type: Experience
id: EXP-0042
title: "Anti-Localhost MediaWiki Link Invariant"
category: "security-networking"
tags: [localhost, networking, mediawiki, cwe-200]
blast_radius: "production portal"
status: stable
stale_after: "2027-06-10"
---

## 1. Trigger Condition
When generating wikitext, templates, or HTML for `example.org`.

## 2. Anti-Pattern
Emitting `http://localhost:8080/...` or `<bind_host>` links in public wikitext.

## 3. Corrective Invariant (Ratchet)
Always use sovereign relative paths (`/api/v2/...`) or canonical production domain (`https://example.org`). Run pre-flight regex sweep before saving.
```

### 2. Fast JIT Recall & Database Sync
- **Pre-Flight Query (Token-Minimal):**
  ```bash
  python3 ~/.local/share/tqr/vaults/kaizen/expel_db.py query "<keywords>" --limit 3
  ```
  Returns ultra-dense invariants (~40 tokens per matched rule) directly into context.
- **Index Sync:**
  ```bash
  python3 ~/.local/share/tqr/vaults/kaizen/expel_db.py sync
  ```

---

## 📋 Reporting Format

When proposing a learning ratchet at task completion, emit this 4-line receipt:

```text
Learn   -> <defect description in one concise line>
Why     -> <root cause from 5-Whys, 1 sentence>
Ratchet -> <class: hook|sensor|standard|expel> · <concrete file to add or modify>
Apply?  -> no (propose-only) | yes (if user explicitly requested this turn)
```

---

## 🛡️ TQR Package Integration
This skill operates strictly under the TQR framework and must always use the `tqr` Python package (`import tqr`, `from tqr import TqrClient`, or `tqr.batteries`) and the unified CLI (`tqr battery run learn`) for all subroutines, verification checks, and state transitions. Never bypass the `tqr` runtime or Gate 0 security invariants.
