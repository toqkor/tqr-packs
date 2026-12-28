---
type: Rule
title: Enterprise Hub Governance and Sign-Off Rule
description: Enforce distinct Workbench view IDs, strict author!=verifier council sign-offs, and human review gates for ONE_WAY_DOOR inbox items.
trigger: model_decision
globs: "**/server/**/*.py, **/governance/**/*.md, **/factory.yaml"
status: draft
tags: [rule, battery, enterprise, governance, workbench]
generated: { by: "agent:w10-batteries-12-unify", at: "2026-12-25T10:50:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Rule: `battery-enterprise-hub` Governance and Sign-Off Invariants

Enforce these invariants across every enterprise hub view, route, and council decision.

1. **Preserve Distinct View IDs:** Keep view identifier `pack-enterprise-hub-board` separate from core's `enterprise-hub` tab so both render cleanly when operators enable this battery.
2. **Enforce Author-Verifier Separation:** Reject any council sign-off where `author` matches `verifier`.
3. **Hold One-Way Doors for Human Review:** Mark every `ONE_WAY_DOOR` inbox item with `requires_human_approval: true`.
4. **Guard Optional FastAPI Imports:** Wrap `from fastapi import APIRouter` inside `try/except ImportError` and return `[]` in bare-stdlib environments.
5. **Respect the 8000-Character Ceiling:** Keep host skill and rule files at or below `8000` characters and avoid literal loopback addresses in Markdown.
