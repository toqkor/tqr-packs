---
type: Skill
name: last30days-pulse
title: "Last30Days Pulse"
description: "Last30Days cross-platform post+comment corroborator requiring >=3 independent platforms and quarantining single-source rants."
status: draft
tags: [tqr, skill, battery-mcp-server]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Last30Days Cross-Platform Pulse (`last30days-pulse`)

Ingests posts and nested comments within 30 days, promoting trends corroborated across `>= 3` independent platforms while quarantining single-user/single-platform noise.

## Usage

```python
from tqr import TQRClient

client = TQRClient()
res = client.harness.run_community_multimodal(action="last30days", mentions=[])
```

```bash
tqr battery run community-multimodal --args '{"action": "last30days", "mentions": []}'
tqr harness pulse --action last30days --json
```
