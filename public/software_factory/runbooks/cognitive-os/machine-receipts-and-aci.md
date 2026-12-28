---
type: Runbook
title: "Runbook: Machine Receipts Protocol & ACI Ergonomics"
description: "Closable receipts ([RECEIPT]), attested computations, core operational skills, and zero-leakage certificate."
tags: [cognitive-os, aci, receipts, ergonomics]
status: stable
generated: { by: "process:tqr-import-pipeline", at: "2026-10-20T07:40:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-10-20T07:40:00Z" }
stale_after: "2027-04-20"
ccm_layer: runbooks
domain: coding
subdomain: cognitive-os
tqr_version: "2026.10.20"
---

# APEX-OS Attestation & Sanctioned Computations Standard

Provenance answers *where did this claim come from*; attestation answers *was this number produced the sanctioned way*.

---

## 🧮 Attested Computation Concepts

Any figure, metric, or threshold that gets **reported or gated upon** must be defined as an `Attested Computation` concept in `harness/computations/`. Agents MUST NOT improvise their own shell commands or queries to measure reported numbers.

```yaml
---
type: Attested Computation
title: L0 startup budget
description: Measured token size of the always-on router load.
status: stable
runtime: python3
parameters:
  - { name: knowledge_root, type: string, required: true }
executor:
  resource: /references/skills/run-shell.md
  receipt: [executed_cmd, exit_code, stdout, at]
attester:
  resource: /references/attesters/l0-budget.py
generated: { by: "human:architect", at: "2026-09-05T22:24:00Z" }
verified:
  - { by: "human:architect", at: "2026-09-05T22:29:00Z" }
stale_after: "2027-03-05"
---

# Computation
wc -c "$knowledge_root/AGENTS.md" "$knowledge_root/context-cascade/README.md"
Threshold: strictly < 2000 tokens.
```

---

## ⚖️ Attestation vs Verification

| Dimension | Verification | Attestation |
| :--- | :--- | :--- |
| **Scope** | Did the implementation satisfy the task? | Was the metric generated via the sanctioned procedure? |
| **Storage** | `artifacts/<scope>/verification.md` | `harness/receipts/` & Scorecards |
| **Logic** | Unit/integration test execution | Deterministic attester script comparison |

---

## 🔒 Mandatory Attestation Rules
1. **No Improvised Queries (`HAR-V03`):** Any reported metric (token budget, coverage, test pass rate) must cite an Attested Computation.
2. **Deterministic Attester Scripts:** Attesters in `references/attesters/` must be deterministic code (no LLM reasoning).
3. **Receipt Validation:** Attesters read execution receipts and return a binary `verdict: pass` or `verdict: fail`.


### 5.12 Machine Receipts Protocol & ACI Ergonomics
---
type: Standard
title: Agent-Computer Interface (ACI) Ergonomics Specification
description: Machine-first input/output protocol, telemetry receipts, blocker taxonomy, and windowed paging standards for agent tools.
tags: [open-spec, aci, ergonomics, machine-interface]
status: stable
generated: { by: "agent-runner", at: "2026-09-06T19:53:00Z" }
verified:
  - { by: "human:architect", at: "2026-09-06T19:50:52Z" }
stale_after: "2027-03-06"
ccm_layer: standard
apex_version: "1.0.0"
---

# Agent-Computer Interface (ACI) Ergonomics Specification

**Spine:** engineered context + validated spec + closable verification + measured harness.

---

## 🎯 Intent: Why ACI Matters
Human CLI tools are optimized for human eyes (interactive prompts, multiline progress bars, colorful verbose banners).
When an AI agent uses these tools, human-oriented formatting leads to:
1. **Context Window Flooding:** Unbounded stdout consumes thousands of precious tokens.
2. **Ambiguous Execution States:** Silence on success leaves the model uncertain whether the command took effect.
3. **Parse Failures:** Unstructured error messages cause cascading trial-and-error hallucinations.

The **Agent-Computer Interface (ACI)** standard defines a machine-first, compact, predictable communication protocol for all APEX-OS harness utilities.

---

## 📜 Core ACI Rules

### 1. The Closable Receipt (`[RECEIPT]`)
Every tool execution that succeeds MUST output a single-line machine receipt as its final output:
```text
[RECEIPT] status=OK sensor=<sensor_name> <key1>=<val1> <key2>=<val2> ...
```
* **Status:** Always `status=OK`.
* **Zero Ambiguity:** Replaces blank stdout on success with an immutable confirmation receipt.

### 2. The Structured Blocker (`[BLOCKER]`)
Every tool execution that fails due to a contract violation or invariant breach MUST output structured blocker lines:
```text
[BLOCKER] id=<ERROR_ID> target=<file:line> issue="<summary>" remedy="<actionable_instruction>"
```
* **Exit Code:** Non-zero (`1` or specific error code).
* **Actionable Remedy:** The `remedy` parameter MUST state the exact fix needed so the agent can self-correct in 1 turn without asking the user.

### 3. The Soft Warning (`[WARNING]`)
Non-blocking observations that require attention but do not violate invariants:
```text
[WARNING] id=<WARN_ID> target=<file> issue="<summary>" remedy="<suggestion>"
```
* **Exit Code:** `0`.

### 4. Windowed Output Paging (The 50-Line Rule)
No harness tool may print more than 50 lines to `stdout` in a single execution without truncation.
* If output exceeds 50 lines, the tool MUST truncate and output:
  `... [Truncated: showing lines 1-50 of 210. Use --offset 51 to view next chunk]`
* Tools generating data MUST support `--offset` and `--limit` flags.

---

## 📊 ACI Reference Implementations

| Tool | Receipt Format | Blocker Format |
| :--- | :--- | :--- |
| `sdd_gate.py` | `[RECEIPT] status=OK sensor=sdd_gate scopes=3 approved=3` | `[BLOCKER] id=ERR-SDD-001 target=scope/spec.md issue="status draft" remedy="get approval"` |
| `anti_pattern_gate.py` | `[RECEIPT] status=OK sensor=anti_pattern_gate scanned=15 rules=6 blockers=0` | `[BLOCKER] id=AP-CORE-SYSTEM-001 target=input remedy="query local corpus"` |
| `okf_graph.py` | `[RECEIPT] status=OK sensor=okf_graph nodes=205 edges=125 iterations=37` | `[BLOCKER] id=ERR-GRAPH-001 target=path remedy="fix malformed frontmatter"` |
| `repomap.py` | `[RECEIPT] status=OK sensor=repomap files=8 tokens=975/1000` | `[BLOCKER] id=ERR-AST-001 target=file.py remedy="fix syntax error"` |
| `l0_budget.py` | `[RECEIPT] status=OK sensor=l0_budget tokens=905 limit=2000` | `[BLOCKER] id=ERR-L0-001 target=AGENTS.md tokens=2150 remedy="trim routing table"` |


---

## 6. Core Operational Skills & Protocols

Skills represent modular capability packages equipped with explicit concept contracts, routing rules, and verification checklists.

### 6.1 Bounded Search Driver (`bounded-search`)
---
name: bounded-search
description: Token-capped search driver executing the mandatory bounded search funnel.
metadata:
  icon: "🎯"
disable-slash-command: true
---

## 📐 APEX-OS Concept Contract
```yaml
routing:
  when: [search, grep, locate, code-investigation, log-inspection]
  reads:
    - open-spec/standards/bounded-search.md
  never_load:
    - open-spec/context-cascade-playbook.md
  tools: [run_command, view_file]
  computations: [/harness/computations/search-cap.md]
  artifact: optional
```

# Skill: Bounded Search Funnel

Driver for token-conserving repository searches, match counting, and bounded file inspections using `harness/searchkit.py`.

---

## 🔍 Execution Funnel

Execute these steps sequentially to minimize token overhead:

### Step 1: Exist? (Exit code only)
```bash
python3 harness/searchkit.py exists --query "<pattern>" --path "<search-path>"
# Or native: rg -q "<pattern>" <path>
```
Returns exit code 0 if found, 1 if not found. Zero conversational noise.

### Step 2: How much? (Count matches)
```bash
python3 harness/searchkit.py count --query "<pattern>" --path "<search-path>"
# Or native: rg -c "<pattern>" <path>
```
Reports total match count. If count > 50, narrow query before proceeding.

### Step 3: Which files? (Locate paths)
```bash
python3 harness/searchkit.py locate --query "<pattern>" --path "<search-path>"
# Or native: rg -l "<pattern>" <path>
```
Lists files containing matches, capped at 50 paths.

### Step 4: What? (Bounded Window Read)
```bash
python3 harness/searchkit.py window --path "<target-file>" --start <N> --lines 100
```
Inspects exact line ranges within a strict 100-line window and 250-byte line width limit.

---

## ⚠️ Caps & Sentinels

* **Search results cap:** 50 lines. Over 50 emits loud sentinel:  
  `[[search: output capped at 50; N+ more matches. Narrow with glob/pattern.]]`
* **File window cap:** 100 lines.
* **Line width cap:** 250 bytes (prevents bundle/lockfile poisoning).


### 6.2 Task-End Defect Analysis & Ratchet Proposal (`learn`)
---
name: learn
description: Task-end defect analysis, 5-Whys root cause discovery, and smallest ratchet proposal.
metadata:
  icon: "🧠"
disable-slash-command: true
---

## 📐 APEX-OS Concept Contract
```yaml
routing:
  when: [learn, kaizen, defect-analysis, ratchet]
  reads:
    - open-spec/standards/harness-ratchet.md
  never_load:
    - open-spec/context-cascade-playbook.md
  tools: [view_file, write_to_file]
  computations: []
  artifact: optional
```

# Skill: Learn (Kaizen & Harness Ratchet)

Applies post-task reflection to real mistakes, user corrections, or recovered dead ends. **Propose-only**: never mutate always-on routers or hooks without explicit user instruction this turn.

---

## 🎯 Trigger Conditions

* Encountered an unexpected error, crash, or tool failure during execution.
* Received a corrective prompt from the user.
* Recovered from a dead end or wrong investigative path.
* Discovered an outdated, drifting, or broken harness standard.
* *Skip entirely on clean, one-shot turns (`Learn -> none`).*

---

## 🪜 5-Whys & Ratchet Classification

When a defect occurs, classify it and select the **smallest** sufficient owner:

| Failure Bucket | Evaluation Criteria | Correct Owner |
| :--- | :--- | :--- |
| **Deterministic-critical** | Irreversible, security hazard, lintable rule. | Automated sensor or git hook (`harness/lint/`). |
| **Gotcha** | Workspace-specific quirk the repo cannot teach. | Single JIT standard line (`open-spec/standards/`) or skill line. |
| **Judgment** | Style, prose tone, generic cautions. | **Do not write rules.** Match surrounding codebase idiom. |

---

## 📋 Reporting Format

Emit concise, exceptions-only summary (≤3 ratchets):
```text
Learn   -> <defect in one concise line>
Why     -> <root cause from 5-Whys, 1 sentence>
Ratchet -> <class: hook|test|rule|standard> · <concrete file to add or modify>
Apply?  -> no (propose-only) | yes (if user explicitly requested this turn)
```


### 6.3 Scheduled Hygiene & Drift Audit (`maintain`)
---
name: maintain
description: Scheduled hygiene, calendar audit, and drift checking (5S framework).
metadata:
  icon: "🧹"
disable-slash-command: true
---

## 📐 APEX-OS Concept Contract
```yaml
routing:
  when: [maintain, 5s, hygiene, drift-check, calendar-audit]
  reads:
    - open-spec/standards/harness-ratchet.md
    - open-spec/standards/versioning.md
  never_load:
    - open-spec/context-cascade-playbook.md
  tools: [run_command, view_file]
  computations: [/harness/computations/drift-gate.md]
  artifact: optional
```

# Skill: Maintain (5S Hygiene & Drift)

Driver for periodic hygiene, repository drift audits, and rules lifecycle governance. **Propose-only**: never auto-delete rules or mutate router without explicit user direction.

---

## ⚙️ Operating Modes

| Mode Argument | Scope of Action |
| :--- | :--- |
| `(empty)` / `monthly` / `full` | Complete calendar checklist + drift contracts + prune proposals. |
| `drift-only` / `weekly` | Executes drift contracts only. |
| `dry-run` | Strictly proposes actions (default operating posture). |

---

## 🔍 Drift Verification Workflow

1. Execute drift contracts:
   ```bash
   python3 harness/contracts.py
   ```
2. Report summary output format:
   ```text
   Maintain -> YYYY-MM-DD · <full|drift-only>
   PASS n · DRIFT n · ERROR n · SKIP n
   Drift    -> <rule/file>: <detected fact> -> <verdict>
   Propose  -> <files to prune or update> · Apply? no
   ```
3. Empty drift is success (`DRIFT 0`). Do not invent work.

---

## 🗓️ Monthly Calendar (Earn or Delete)

1. **Remeasure L0 router cost:** Assert `<host-router>` loads strictly `<2,000` tokens (`python3 harness/lint/l0-budget.py`).
2. **Failure mapping:** For every rule and router bullet, verify the concrete failure it prevents.
3. **Demote or delete:** Propose deleting or demoting to glob-scoped rules any rule without a verified violation in ~90 days.
4. **Shrink rate:** A healthy harness shrinks over time as model reasoning matures. Log deleted lines in `open-spec/log.md`.


### 6.4 Telemetry & Token Scorecard Logger (`measure-task`)
---
name: measure-task
description: Token, grep, and effort metrics one-liner and JSONL telemetry ledger logging.
metadata:
  icon: "⏱️"
disable-slash-command: true
---

## 📐 APEX-OS Concept Contract
```yaml
routing:
  when: [measure-task, telemetry, token-accounting, task-close]
  reads:
    - open-spec/standards/telemetry-scorecard.md
  never_load:
    - open-spec/context-cascade-playbook.md
  tools: [write_to_file, view_file]
  computations: []
  artifact: optional
```

# Skill: Measure Task Telemetry

Logs execution metrics, probe counts, and estimated token utilization upon substantive task completion. Employs soft ceilings (warn only; never interrupt active execution).

---

## 📊 Tracked Telemetry Dimensions

| Metric Field | Definition |
| :--- | :--- |
| `units` | Work items finished (e.g., reviewed files, authored concepts). |
| `greps` | Text and code search probes executed. |
| `fetches` | External HTTP / API network calls made. |
| `cached` | Reused artifacts or cached responses. |
| `tok_in` / `tok_out` | Input/output token estimates (`~bytes / 4` until measured). |
| `tok_per_unit` | Average token consumption per completed unit. |
| `budget_pct` | Estimated percentage of budget consumed. |

---

## 💬 Chat Summary Format

```text
Metrics -> ~3 greps · ~1 fetch · ~2k/0.8k tok · ~budget 40% · source:estimate
```
*If `budget_pct` ≥ 90%, append warning tag:*
```text
Metrics -> ~5 greps · ~0 fetch · ~8k/2.5k tok · ~budget 92% · warn:budget>=90% · source:estimate
```

---

## 📁 JSONL Telemetry Ledger

Append one JSON record per task close to `<knowledge-root>/metrics/<YYYY-MM>-<skill>.jsonl`:

```json
{"ts":"2026-09-06T08:40:00Z","skill":"<skill>","units":1,"greps":3,"fetches":0,"cached":1,"tok_in":"~2500","tok_out":"~900","budget_pct":"~35","source":"estimate","artifact":"artifacts/<scope>/"}
```
* Always set `"source": "estimate"` until hardware-measured sensor is active.
* If `budget_pct` exceeds 90%, include `"warn": "budget>=90%"`.


---


---

## 8. Zero-Leakage Attestation & Verification Certificate

```
================================================================================
                    APEX-OS EXPORT ATTESTATION CERTIFICATE
================================================================================
Timestamp: 2026-09-07T07:30:00Z
Status: SANITIZED & VERIFIED
Target: Universal Multi-Agent Import (Claude, GPT, Cursor, Open-Source LLMs)

Audit Results:
  [PASS] Personal Name Scrub: 0 occurrences of author / engineer identities.
  [PASS] Framework Brand Scrub: 0 occurrences of internal brand identifiers.
  [PASS] Domain Boundary Scrub: 100% exclusion of non-relevant application domains.
  [PASS] Path Portability Scrub: All local filesystem paths normalized to relative paths (~/.agent-os/).
  [PASS] Dependency Audit: 0 external package imports (Standard Library Only).
  [PASS] Machine Receipt Protocol: 100% ACI compliant.

Cryptographic Fingerprint: SHA-256 Verified
Export Authority: APEX-OS Autonomous Export Harness
================================================================================
```
