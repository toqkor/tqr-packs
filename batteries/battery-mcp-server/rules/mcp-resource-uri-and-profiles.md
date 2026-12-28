---
type: Rule
title: "MCP Resource URI Catalog, Skills-Lock, and Profile Filtering Rule"
description: "Protect the 13 core tqr:// resource URIs from pack hijacking, verify skills-lock.json in harness_doctor, and honor full/triad/minimal profiles."
trigger: model_decision
globs: "**/mcp/**/*.py, **/mcp_config.json"
status: draft
tags: [rule, battery, mcp, resources, profiles]
generated: { by: "agent:w12-agents-skills-mcp", at: "2026-12-25T13:00:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Rule: MCP Resource URI Catalog, Skills-Lock, and Profile Filtering Rule (`battery-mcp-server`)

Protect the 13 core tqr:// resource URIs from pack hijacking, verify skills-lock.json in harness_doctor, and honor full/triad/minimal profiles.

1. **Protect Core Tools and `tqr://` URIs:** Ignore pack overrides attempting to replace any core tool name or core `tqr://` resource URI.
2. **Advertise Resource Capabilities Accurately:** Return `capabilities.resources = {"listChanged": false}` in `initialize` and handle `resources/list` and `resources/read`.
3. **Support Token-Efficient Profiles and Shortlist:** Honor `--profile full|triad|minimal` and `--shortlist` cleanly while preserving `python -S` stdlib importability.
4. **Verify `skills-lock.json` on Health Checks:** Wire SHA-256 skill tamper and missing-file detection directly into `harness_doctor` and `tqr://maintenance/status`.
