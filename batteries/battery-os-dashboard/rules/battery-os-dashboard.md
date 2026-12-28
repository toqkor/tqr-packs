---
type: Rule
title: OS Dashboard Telemetry and Workbench Hygiene Rule
description: Enforce read-only live telemetry aggregation, HTML escaping of white-label brand names, optional FastAPI guards, and 8000-char hook ceilings.
trigger: model_decision
globs: "**/server/**/*.py, **/workbench*.py, **/config.toml, **/identity.toml"
status: draft
tags: [rule, battery, dashboard, telemetry, workbench]
generated: { by: "agent:w10-batteries-12-unify", at: "2026-12-25T10:50:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Rule: `battery-os-dashboard` Telemetry and Workbench Hygiene

Enforce these invariants across every OS dashboard widget, view, and route.

1. **Escape Every Brand String:** Pass all dynamic `display_name`, `profile`, and `kernel_backend` strings through `html.escape(..., quote=True)` before emitting widget descriptors.
2. **Guard Optional FastAPI Imports:** Wrap `from fastapi import APIRouter` inside `try/except ImportError` and return `[]` so bare-stdlib discovery reports zero `load_errors`.
3. **Preserve Canonical Route Contracts:** Keep view route `#view=pack-battery-os-dashboard` and endpoint `/api/v1/packs/battery-os-dashboard/status` stable.
4. **Clamp Hook Budgets:** Enforce `1 <= max_hook_chars <= 8000` across telemetry widgets and host assets.
5. **Avoid Literal Loopback Addresses:** Refer to the local server as `<bind_host>:8010` inside documentation and rules because Gate-0 rejects raw loopback literals.
