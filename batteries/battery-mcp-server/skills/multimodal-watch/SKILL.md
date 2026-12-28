---
type: Skill
name: multimodal-watch
title: "Multimodal Watch"
description: "Injection-screened /watch video keyframe+transcript synthesizer paired with Ponytail YAGNI gate and Humanizer AI-tell linter."
status: draft
tags: [tqr, skill, battery-mcp-server]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Multimodal `/watch`, Ponytail & Humanizer (`multimodal-watch`)

Screens video/repo metadata via SkillSpector + Gate 0 before fusing `[mm:ss]` visual cues with audio transcripts, and exposes Ponytail YAGNI + Humanizer structural tell checks.

## Usage

```python
from tqr import TQRClient

client = TQRClient()
res = client.harness.run_community_multimodal(action="humanizer_lint", text="Plain factual note.")
```

```bash
tqr battery run community-multimodal --args '{"action": "ponytail_gate"}'
tqr harness pulse --action ponytail_gate --json
```
