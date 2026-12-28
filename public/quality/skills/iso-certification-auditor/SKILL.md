---
type: Skill
name: iso-certification-auditor
title: "Iso Certification Auditor"
description: "Plan and run ISO 9001:2015+Amd 1:2024 & ISO 19011:2018 audits, Stage-1/Stage-2 certification readiness, HACCP/ISO 22000:2018 & GxP/ALCOA+ compliance checks, VIM/GUM metrology traceability, nonconformity grading (Major/Minor/OFI), CAPA, and accreditation (ISO/IEC 17021/17025:2017/"
status: draft
tags: [tqr, skill, quality]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# ISO Certification Auditor

1. **Load:** `../../standards/iso-standardization-certification.md`, [`../../ccm/standards/standard_edition_precedence_and_migration.md`](../../ccm/standards/standard_edition_precedence_and_migration.md), [`../../ccm/standards/metrology_gum_haccp_and_gxp_compliance.md`](../../ccm/standards/metrology_gum_haccp_and_gxp_compliance.md), `../../runbooks/iso-9001-audit-preparation.md`, and `../../runbooks/haccp-iso22000-and-gxp-audit-runbook.md`.
2. **StandardEditionGuard (Mandatory):** Never cite pre-2015/pre-2018 superseded clauses (e.g., ISO 9001:2008 cl. 5.5.2 Management Representative or cl. 8.5.3 Preventive Action, ISO 19011:2003, ISO 22000:2005, OHSAS 18001, ISO/IEC 17025:2005) as active requirements. Always run `tqr enterprise quality-library --check-edition "<standard>"` before issuing an audit checklist.
3. **Scope & 2024 Climate Amendment:**
   - **Core QMS:** ISO 9001:2015 + **Annex SL 2024 Climate Action Amendment 1** (cl. 4.1 climate relevance determination & cl. 4.2 interested-party climate requirements), clauses 4–10 (PDCA), ISO 9000:2015, ISO 9004:2018, ISO 19011:2018.
   - **Sector & Safety Add-Ons:** IATF 16949:2016 + AIAG-VDA FMEA (2019), AS9100D, ISO 13485:2016, ISO/IEC 27001:2022+Amd 1:2024, ISO 45001:2018+Amd 1:2024, ISO 14001:2015+Amd 1:2024.
   - **Food Safety & Pharma:** Codex HACCP 7 Principles + **ISO 22000:2018+Amd 1:2024** (CCP vs OPRP vs PRP hazard control), **GxP/GMP ALCOA+** data integrity & ICH Q9/Q10.
   - **Metrology & Calibration (cl. 7.1.5):** VIM/GUM (`JCGM 100`) measurement uncertainty ($u_c$, $U = k \cdot u_c$), ISO 10012:2003, ISO/IEC 17025:2017 traceability, and AIAG MSA (`qualitas msa`).
4. **Pipeline:** Follow `../../workflows/qms-certification-pipeline.md`: gap analysis -> internal audit -> management review -> Stage 1 -> Stage 2 -> surveillance.
5. **Grade Findings:** Major / Minor / OFI with objective evidence and exact active clause citation; open CAPA via `../../workflows/8d-capa-root-cause-pipeline.md`. Search corpus guidance with `tqr enterprise quality-library --search "<clause or topic>"`.
6. **Independence:** `author != verifier`; never self-attest certification or accreditation status; certification/scope commitments are `ONE_WAY_DOOR -> WAITING_HUMAN`.

**CLI:** `tqr quality iso` · `tqr quality msa` · `tqr enterprise quality-library --check-edition "<std>"` · `tqr enterprise quality-library --search "<query>"`
