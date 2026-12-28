---
type: Reference
title: "SOP: Parliamentary Swarm Factions"
description: "Operational SOP for running Westminster 4-stage multi-faction parliamentary debates in TQR swarms and tqr-decide parliament."
tags: [tqr, decision_making, sop, parliament, swarm, factions]
status: stable
generated: { by: "agent:domain-architect", at: "2026-12-11T12:19:00Z" }
verified:
  - { by: "agent:domain-architect", at: "2026-12-11T12:19:00Z" }
stale_after: "2027-06-11"
ccm_layer: workflow
tqr_version: "2026.12.11"
---

# Parliamentary Swarm Factions SOP

1. **Convene the House:** Spawn `faction-gov`, `faction-opp`, `faction-cross`, and `speaker-arbiter` per [`standing_orders_and_faction_charter.md`](../../parliament/standing_orders_and_faction_charter.md).
2. **Stage 1 — Blind First Reading (`A08`):** Each bench convenes its `tqr-enterprise` caucus seats and posts its `[First Reading]` motion blindly to `@speaker-arbiter`.
3. **Stage 2 — Floor Debate & POIs:** `@speaker-arbiter` opens `[Second Reading - Floor Debate & Cross-Examination]` with 2 targeted Points of Information per bench.
4. **Stage 3 — Committee Amendments & Whip Votes:** Each bench posts its Right-of-Reply, tabled amendments, and Whip Vote to `@speaker-arbiter`.
5. **Stage 4 — Division & Bicameral Assent:** Run `tqr-decide parliament --topic "<task>" --preset <domain> --emit-bridges --json` (`src/tqr/decision/parliament.py`) or `tqr workflow run parliamentary_factions_crucible` to compute Dung AF grounded/preferred extensions, Shapley–Shubik & Banzhaf power indices, and Condorcet/Borda/Quadratic division. Render human Hansard via Eloquence v3.4 + orthography 2026 ([`PARLIAMENTARY_DEBATE_ARCHITECTURE.md`](../../../../docs/PARLIAMENTARY_DEBATE_ARCHITECTURE.md)), record transcript in `hansard_session_01_decision_domain.md`, and escalate `ONE_WAY_DOOR` to Founder Assent (`WAITING_HUMAN`).
