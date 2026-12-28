---
type: Skill
name: quality-management-architect
title: "Quality Management Architect"
description: "Route and execute TQR quality work: ISO 9001:2015+Amd 1:2024 QMS, TPS/GM/Ford industrial excellence, Six Sigma, SPC/FMEA/MSA, QFD/Kano/Taguchi robust design, CoQ/EFQM/Baldrige economics, HACCP/ISO 22000:2018/GxP, VIM/GUM metrology, and IT delivery quality (DevOps, DORA, Agile, CM"
status: draft
tags: [tqr, skill, quality]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Quality Management Architect

1. **Load Router:** Read [`../../ccm/README.md`](../../ccm/README.md) and [`../../methodologies/agent_instructions_quality.md`](../../methodologies/agent_instructions_quality.md).
2. **StandardEditionGuard (Pre-Flight):** Never cite pre-2015/pre-2018 repealed clauses (e.g., ISO 9001:2008, ISO 19011:2003, OHSAS 18001, ISO 22000:2005, ISO/TS 16949) as active normative requirements. Enforce [`../../ccm/standards/standard_edition_precedence_and_migration.md`](../../ccm/standards/standard_edition_precedence_and_migration.md) and **Annex SL 2024 Climate Action Amendment 1** (cl. 4.1/4.2); verify editions via `tqr enterprise quality-library --check-edition "<standard>"`.
3. **Classify & Route:**
   - **ISO QMS / Certification / Food & Pharma Compliance:** ISO 9001:2015+Amd 1:2024, ISO 19011:2018, ISO 45001:2018, HACCP / ISO 22000:2018 / GxP ALCOA+ -> `/iso-certification-auditor`.
   - **Robust Design, VoC & Metrology:** Kano, QFD House of Quality, Taguchi Loss/S/N/OA, Inversion-Based AFA, VIM/GUM uncertainty & AIAG MSA `%GRR`/`ndc` -> `/robust-design-qfd-taguchi`.
   - **Quality Economics & Excellence:** Campanella PAF CoQ/COPQ, ISO 10014:2021, Deming 4 Funnel Rules anti-tampering, EFQM 2020/2025 RADAR, Malcolm Baldrige -> `/quality-economics-and-excellence`.
   - **Lean Production, Office Kaizen & Lean IT:** VSM, Takt, OEE, SMED, Office Kaizen, Kingman, CD3/WSJF -> `/lean-quality-coach`.
   - **IT Delivery Flow:** Phoenix Three Ways, DORA, SRE, Scrum/Kanban/XP, CMMI -> `/flow-delivery-coach`.
4. **Pick Framework:** Use `../../playbooks/framework-decision-matrix.md`, `../../playbooks/industrial-to-software-mapping.md`, and `../../playbooks/excellence-models-efqm-baldrige-tqm-playbook.md`.
5. **Gate Metrics & Engine:** Apply [`../../standards/quality-metrics-and-gates.md`](../../standards/quality-metrics-and-gates.md) (Cp/Cpk >= 1.33, MSA `%GRR < 10%` & `ndc >= 5`, CoQ/COPQ, Taguchi S/N, DPMO, AIAG-VDA AP, DORA, Little's Law). Compute deterministically via `qualitas` (`tqr quality spc|fmea|coq|taguchi|msa|lean|flow|iso|route`) and search primary corpus via `tqr enterprise quality-library --search "<query>"`.
6. **Close:** Emit `Verify ->` evidence; enforce `author != verifier`; route `ONE_WAY_DOOR` (certification commitments, recalls, org-wide rollouts) to `WAITING_HUMAN`.

**CLI:** `tqr quality route` · `tqr enterprise quality-library --search "<query>"` · `tqr enterprise quality-library --check-edition "<std>"`
