---
type: Skill
name: adk-council-guard
title: "Adk Council Guard"
description: "Build ADK 2.0 multi-agent councils with static_instruction immunity, single_turn parallel rebuttal rounds, and root fail-closed ModelArmor screening."
status: draft
tags: [tqr, skill, battery-multi-agent]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# ADK Council & Fail-Closed Guard

1. **Immutable Prompts:** Use `AgentSpec(static_instruction=...)` for untrusted/complex system prompts so `{var}` template injection is impossible.
2. **Council Pattern:** Run `CouncilOrchestrator` with `mode="single_turn"` counselors for parallel opening arguments and cross-critique rebuttals before Facilitator synthesis.
3. **Root Fail-Closed Screening:** Wrap the root app in `GuardedAgentApp` with `ModelArmorGuardPlugin(block_on_screening_failure=True)` so no subagent bypasses prompt/reply screening.
4. **Cloud Run Hardening:** Verify `--no-allow-unauthenticated` and `--min-instances=0` via `audit_cloud_run_deploy()`.

## TQR Package Integration
Execute under the `tqr` Python package (`from tqr import TQRClient`) and `tqr battery run adk-council`.
