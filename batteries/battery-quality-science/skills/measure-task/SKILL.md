---
type: Skill
name: measure-task
title: "Measure Task"
description: "Telemetry scorecard tracking, input/output token metrics accounting, and persistent JSONL ledger logging for TQR tasks."
status: draft
tags: [tqr, skill, battery-quality-science]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

## 📐 TQR Concept Contract

```yaml
routing:
  when:
    [
      measure-task,
      telemetry,
      token-accounting,
      scorecard,
      task-close,
      metrics,
      ledger,
    ]
  reads:
    - okf/standards/telemetry-scorecard.md
  never_load:
    - okf/ccm-playbook.md
  tools: [run_command, view_file, write_to_file]
  computations: []
  artifact: optional
```

# Skill: Measure Task Telemetry & Token Scorecard

Continuous operational accounting, efficiency telemetry, and JSONL ledger recording for substantive task executions.

> [!NOTE]
> **Soft Ceiling Invariant:** Telemetry tracking uses soft ceilings (informational warnings). It monitors and reports resource consumption without arbitrarily aborting or interrupting active execution.

---

## 📊 The 8 Telemetry Scorecard Dimensions

Every task tracks 8 fundamental operational metrics to monitor efficiency and detect context rot:

| Metric Dimension | Key | Definition | Unit / Formula |
| :--- | :--- | :--- | :--- |
| **Units Produced** | `units` | Substantive work items completed (e.g. files refactored, skills authored, tests passed). | Integer count |
| **Search Probes** | `greps` | Text, code, and symbol search operations executed. | Integer count |
| **Network Calls** | `fetches` | External HTTP/HTTPS API or curl requests made. | Integer count |
| **File Mutations** | `edits` | Number of `write_to_file` and `replace_file_content` calls. | Integer count |
| **Cache Reuse** | `cached` | Prompt cache hits, reused artifacts, or memoized receipts. | Integer count |
| **Token Volume** | `tok_in` / `tok_out` | Input and output token counts. Estimated as `~bytes / 4` until exact sensor data. | Estimated tokens |
| **Token Unit Cost**| `tok_per_unit` | Average tokens consumed per completed unit of work. | $(\text{tok\_in} + \text{tok\_out}) / \text{units}$ |
| **Budget Ratio** | `budget_pct` | Percentage of target token/effort budget consumed. | $\text{actual\_tok} / \text{budget\_tok} \times 100\%$ |

---

## 💬 Chat Summary Format

At task conclusion, emit an inline metrics summary:

```text
Metrics -> ~3 greps · ~2 edits · ~0 fetch · ~3.2k/1.1k tok · ~budget 38% · source:estimate
```

### Soft Warning Sentinel ($\ge 90\%$ Budget):
If `budget_pct` reaches or exceeds $90\%$, append the warning tag to prompt immediate task closure:

```text
Metrics -> ~8 greps · ~5 edits · ~1 fetch · ~18.5k/4.2k tok · ~budget 94% · warn:budget>=90% · source:estimate
```

---

## 📁 JSONL Telemetry Ledger Logging

Upon substantive task closure, append a single valid JSON record to the monthly ledger at `<knowledge-root>/metrics/<YYYY-MM>-<skill>.jsonl` (e.g. `~/.config/tqr/metrics/2026-10-cognitive-os.jsonl`):

```json
{
  "ts": "2026-10-19T19:50:00Z",
  "skill": "apex-architect",
  "units": 1,
  "greps": 3,
  "fetches": 0,
  "edits": 2,
  "cached": 1,
  "tok_in": "~3200",
  "tok_out": "~1100",
  "tok_per_unit": "~4300",
  "budget_pct": "~38",
  "source": "estimate",
  "artifact": "artifacts/cognitive-os/",
  "status": "COMPLETED"
}
```

### Ledger Logging Invariants:
1. **Append-Only:** Never overwrite existing ledger files; always append using single-line JSON format.
2. **Sensor Source:** Mark `"source": "estimate"` when using byte-ratio heuristics, and `"source": "sensor"` when backed by exact token telemetry.
3. **Escalation Tag:** If `budget_pct >= 90`, include `"warn": "budget>=90%"`.

---

## 📈 Telemetry Inspection & Reporting

To audit token efficiency trends across sessions:

```bash
# View recent task metrics
tail -n 10 ~/.config/tqr/metrics/*.jsonl

# Quick count of total units completed this month
grep -o '"units":[0-9]*' ~/.config/tqr/metrics/$(date +%Y-%m)-*.jsonl
```

---

## 🛡️ TQR Package Integration
This skill operates strictly under the TQR framework and must always use the `tqr` Python package (`import tqr`, `from tqr import TQRClient`, or `tqr.batteries`) and the unified CLI (`tqr battery run measure-task`) for all subroutines, verification checks, and state transitions. Never bypass the `tqr` runtime or Gate 0 security invariants.
