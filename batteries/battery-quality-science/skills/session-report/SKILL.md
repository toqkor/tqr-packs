---
type: Skill
name: session-report
title: "Session Report"
description: "Generate PII-free session analytics and impact receipts from Antigravity CLI brain/ transcripts."
status: draft
tags: [tqr, skill, battery-quality-science]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Session Report & Impact Receipts

Summarizes Antigravity CLI activity from `~/.gemini/antigravity-cli/brain/*/transcript.jsonl` into Markdown impact receipts (`tqr.harness.session_receipts`):

```python
from tqr.harness.session_receipts import render_receipt_markdown, summarize_brain_sessions

summary = summarize_brain_sessions(days=7)
print(render_receipt_markdown(summary))
```
