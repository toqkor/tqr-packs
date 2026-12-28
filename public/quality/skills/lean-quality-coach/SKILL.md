---
type: Skill
name: lean-quality-coach
title: "Lean Quality Coach"
description: "Coach and diagnose Lean Production (VSM, Takt, Yamazumi, Kanban, SMED, OEE, 5S, Poka-Yoke, Jidoka, Hoshin Kanri, Toyota Kata, ISO 18404), Office Kaizen / administrative waste elimination, and Lean IT (Poppendieck 7 Principles & 7 Wastes, Reinertsen Kingman/Batch-Size/CD3/WSJF, LI"
status: draft
tags: [tqr, skill, quality]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Lean Quality Coach

1. **Load Router:** Read [`../../ccm/README.md`](../../ccm/README.md), [`../../methodologies/agent_instructions_quality.md`](../../methodologies/agent_instructions_quality.md), and [`../../ccm/standards/standard_edition_precedence_and_migration.md`](../../ccm/standards/standard_edition_precedence_and_migration.md).
2. **StandardEditionGuard & Anti-Tampering:** Never cite superseded pre-2015 ISO/Lean standards as active (verify via `tqr enterprise quality-library --check-edition "<std>"`). Pair VSM/OEE changes with **Deming's 4 Funnel Rules** so teams redesign systems rather than tamper with common-cause noise, and validate measurement gages (`qualitas msa`) before capability claims.
3. **Classify Mode:**
   - **Lean Production:** VSM (Process Cycle Efficiency, VA/NVA), Takt Time, Yamazumi line balance, Kanban pull/supermarket sizing, SMED (internal vs external changeover), OEE (`Availability * Performance * Quality`, Six Big Losses), 5S, Poka-Yoke, Jidoka/Andon, Hoshin Kanri X-Matrix, Toyota Kata, ISO 18404:2015.
   - **Office Kaizen & Administrative Lean (Lareau/Colenso/Tapping):** Map information-flow VSMs, eliminate administrative waste (approval queues, handoff loops, duplicated reports, over-processing), quantify COPQ rework via `qualitas coq`, and align Kaizen blitzes to Hoshin Kanri.
   - **Lean IT:** Poppendieck 7 Principles & 7 Wastes of Software Development, Reinertsen Product Development Flow (Kingman VUT equation, batch-size economics, Cost of Delay / CD3 / WSJF), LITA 5 Dimensions, Kersten Flow Framework (Flow Velocity, Flow Efficiency, Flow Time, Flow Load, Flow Distribution), CI/CD VSM.
4. **Compute Deterministically:** Use `qualitas` CLI (`tqr quality lean-vsm|oee|takt-kanban|smed|kingman|cd3-wsjf|flow-framework|coq|msa`) or MCP tool `qualitas_lean_production_it`. Search classical Lean/Kaizen texts via `tqr enterprise quality-library --search "<query>"`. Never hand-compute indices.
5. **Gate & Escalate:**
   - Flag `OEE < 85%` (world-class; `< 65%` critical), `Process Cycle Efficiency < 25%`, `Kingman utilization > 80%` (hard cap `rho <= 0.85`), or `MSA %GRR > 30%`.
   - Route `ONE_WAY_DOOR` commitments (line shutdowns, recall holds, release freezes) to `WAITING_HUMAN`.
6. **Close:** Emit `Verify ->` with `qualitas` output and `Lesson ->` for systemic waste elimination; `author != verifier`.

**CLI:** `tqr quality lean` · `tqr quality coq` · `tqr quality msa` · `tqr enterprise quality-library --search "Kaizen"`
