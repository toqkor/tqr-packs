---
type: Skill
name: symphony-board
title: "Issue-Board Workflow & Authority Control Plane"
description: "Declarative WORKFLOW.md validator and issue-board authority envelope: Ticket!=Session!=PR decoupling, exact Decimal FinOps budgets, and host-brokered credentials."
status: stable
tags: [tqr, skill, battery-factory-flows]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-28T10:00:00Z" }
verified: ["human:maintainer"]
stale_after: "2027-06-28"
---

# Issue-Board Workflow & Authority Control Plane

Validates repository `WORKFLOW.md` contracts (`tracker`, `polling`, `workspace`, `agent`, exact `Decimal` `daily_budget_usd`, prompt template) and enforces `Ticket != Session != PR` decoupling with host-brokered credential proxies and `ONE_WAY_DOOR` human approvals.

## Usage

```python
from tqr_battery_factory_flows import (
    parse_and_validate_workflow_md,
    validate_board_authority_envelope,
)
```

Invoke via MCP tool `factory_meow` with `action="workflow_contract"` or `action="board_authority"`, or CLI `tqr meow list --json`.
