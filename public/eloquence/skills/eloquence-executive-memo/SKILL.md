---
type: Skill
name: eloquence-executive-memo
title: "Eloquence Executive Memo"
description: "Executive decision memos, Amazon 6-pagers, Minto Pyramid SCQA briefs, and architecture ADRs/RFCs with BLUF openings, stop-slop 5D scoring, and exact metric deltas."
status: draft
tags: [tqr, skill, eloquence]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

## TQR Concept Contract

```yaml
routing:
  when:
    - executive-memo
    - executive_brief
    - board-update
    - amazon-6-pager
    - rfc
    - adr
    - decision-memo
    - executive_board
  reads:
    - okf/standards/human-presentation-eloquence.md
    - domains/eloquence/targets/rfc_adr_memo/rules.md
    - domains/eloquence/logic/README.md
  tools: [read_file, write_file, edit_file, run_command, tqr_eloquence]
  artifact: optional
```

# Eloquence Sub-Skill: Executive & Decision Memo (`eloquence-executive-memo`)

Write board updates, investment briefs, Amazon 6-pagers, and architecture decision records (`rfc_adr_memo`) that force a clear human decision in the first two lines.

## Core Architecture (Minto SCQA + Amazon 6-Pager + `stop-slop` 5D)

1. **BLUF in Top 15%:** Open with the decision, recommendation, or root cause (`Situation -> Complication -> Question -> Answer`), never a chronological warm-up.
2. **Replace Weasel Quantifiers (Amazon 6-Pager Law):** Ban `"significantly faster"`, `"many users"`, or `"major savings"`. Replace with exact deltas (`"p99 latency dropped from 420 ms to 19 ms across 50,000 replays"`).
3. **Trade-Off Tables Over Bullet Soup:** Present `>= 3` parallel options in a Markdown comparison table (Cost, Latency, Blast Radius, Reversibility), and use prose only for causality.
4. **5D Craft Gate (`>= 35/50`):** Audit *Directness*, *Rhythm*, *Trust*, *Authenticity*, and *Density*. Strip throat-clearing (`"Here's the thing:"`), binary contrasts (`"It's not X, it's Y"`), and fake-profound closers.
5. **Context-Gated STE-100:** For English engineering RFCs/ADRs (`engineering_it` + `inform_explain`), optionally run `asd-ste100` in **STE-Flavored (`descriptive`)** mode (`<= 25` words, active voice) to eliminate ambiguity; disable STE-100 for `executive_brief` narrative memos.

## TQR Execution (CLI, SDK & MCP)

```bash
tqr battery run eloquence-executive-memo --text "Draft memo..." --json
tqr eloquence plan --target-surface executive_brief --audience executive_board --intent persuade_decide
```

```python
from tqr import TQRClient

client = TQRClient()
audit = client.eloquence.audit(
    memo_text,
    target_surface="executive_brief",
    audience="executive_board",
    intent="persuade_decide",
)
```

## When NOT to Use

- Do **not** use for step-by-step on-call recovery procedures (use `asd-ste100` + `docs_runbook`).
- Do **not** use for creative storytelling, personal notes, or narrative essays (use `eloquence-voice-ghostwriter`).
