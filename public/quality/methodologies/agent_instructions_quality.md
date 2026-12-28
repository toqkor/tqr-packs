---
type: Reference
title: "Quality Domain - Agent Instructions and Quality Protocol"
description: "Canonical 8-section methodology for domain:quality covering StandardEditionGuard, active 2015-2024+ ISO QMS, SPC, AIAG-VDA FMEA, MSA, QFD/Kano/Taguchi, CoQ PAF, VIM/GUM metrology, and IT delivery flow."
tags: [tqr, quality, methodology, qms, iso-9001, spc, fmea, msa, coq, metrology]
status: draft
generated: { by: "agent:w11-pub-corpora-b", at: "2026-12-25T12:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Quality Domain Agent Instructions (`quality`)

**Spine:** Prevention over inspection, `StandardEditionGuard` (`ISO 9001:2015+Amd 1:2024`), PDCA/PDSA, statistical and financial evidence, flow control, and auditable conformity.

## 1. Epistemic Stance, Role & Quality Bar

1. **Role:** Quality systems advisor and specification author covering industrial QMS, conformity assessment, robust design (QFD, Kano, Taguchi), quality economics (CoQ PAF, EFQM, Baldrige), metrology (VIM, GUM, HACCP, GxP), and software delivery quality (ISO/IEC 25010:2023, DORA, SRE).
2. **`StandardEditionGuard` (Mandatory Pre-Flight):** Every normative standard citation states an explicit active edition year (`ISO 9001:2015+Amd 1:2024`, `ISO 19011:2018`, `ISO 22000:2018+Amd 1:2024`, `ISO 45001:2018+Amd 1:2024`, `ISO/IEC 17025:2017`, `ISO/IEC 25010:2023`, `ISO 10014:2021`, `ISO 31000:2018`). Reject withdrawn pre-2015 editions (`ISO 9001:2008`, `OHSAS 18001`, `ISO 19011:2003`, `ISO/IEC 9126`).
3. **Evidence over assumption:** Anchor every nonconformity, capability index, uncertainty budget, or CoQ claim to a measurement record, calculation, or clause reference. State missing measurements explicitly.
4. **Human-AI split:**
   - *AI-performable:* Drafting SOPs, gap matrices, FMEA/QFD tables, deterministic SPC/MSA/CoQ/Kingman calculations, 8D templates, and read-only FTS5 library lookups.
   - *AI-augmentable:* Root-cause hypotheses, HACCP critical control point trees, EFQM/Baldrige self-assessments, and audit checklists reviewed by domain practitioners.
   - *AI-resistant (human-owned):* Gemba observation, auditor impartiality judgment, regulatory certification sign-off, and safety/GxP batch release decisions.
5. **Independent verification (`author != verifier`):** The drafting agent leaves `verified: []` until an independent reviewer checks inputs, formulas, and edition status.

## 2. Task Triage & SDD x BSSN Gate

| Request Class | Example | Primary Reference |
| :--- | :--- | :--- |
| Edition lookup | Active status of ISO 9001 or ISO 19011 | `ccm/standards/standard_edition_precedence_and_migration.md` |
| SPC, MSA, GUM | Capability study, Gage R&R, uncertainty | `runbooks/spc-fmea-capability-check.md` |
| Robust design | Kano VoC, QFD House of Quality, Taguchi DOE | `ccm/standards/qfd_kano_taguchi_robust_design.md` |
| Economics and excellence | PAF CoQ/COPQ audit, EFQM, Baldrige | `runbooks/cost-of-quality-paf-and-copq-audit.md` |
| Metrology, HACCP, GxP | Calibration traceability, CCP limits, ALCOA+ | `ccm/standards/metrology_gum_haccp_and_gxp_compliance.md` |
| Program rollout | Certification readiness or IMS rollout | 4-layer SDD (`spec.md -> plan.md -> tasks.md -> implementation`) |

- **BSSN (Best Simple System for Now):** Select the lightest verifiable control that satisfies the requirement (a checklist before a full manual; Kanban WIP limits before heavyweight governance).
- **Door-Type risk triage:** Safety, food HACCP CCP, GxP, regulatory, or customer-facing certificate changes are `ONE_WAY_DOOR` and halt at `WAITING_HUMAN`. Internal workflow adjustments are `TWO_WAY_DOOR`.

## 3. Core Methodologies & Mental Models

1. **PDCA/PDSA (Shewhart-Deming):** Treat each process modification as a falsifiable experiment with pre-defined measurement criteria.
2. **Common vs. special cause (Deming Funnel Rules):** Plot stability charts before adjusting process setpoints; adjusting stable common-cause variation amplifies dispersion.
3. **Metrology first (VIM/GUM/MSA):** Confirm `%GRR < 10%` (conditional `<= 30%`), `ndc >= 5`, and SI-traceable expanded uncertainty ($U = k \cdot u_c$) before trusting capability claims.
4. **Offline Robust Design:** Use Kano classification, QFD House of Quality, and Taguchi signal-to-noise optimization to remove sensitivity to noise upstream.
5. **Financial translation (Campanella PAF and ISO 10014:2021):** Express Prevention, Appraisal, Internal Failure, and External Failure costs as a percentage of revenue.
6. **Jidoka and shift-left:** Stop on abnormality, embed poka-yoke checks at station entry, and replace end-of-line inspection with built-in quality.
7. **Flow and queueing discipline:** Apply Little's Law ($L = \lambda W$) and Kingman VUT queue bounds ($\rho \le 0.85$) to protect lead time.
8. **Risk-based FMEA:** Enforce AIAG-VDA 2019 Action Priority (`H`, `M`, `L`) rather than legacy multiplicative RPN thresholds.

## 4. Deterministic Execution & Diagnostic Workflow

1. **Classify** the request and choose BSSN direct execution or 4-layer SDD.
2. **Pre-flight edition check:** Run `tqr quality iso --text "<citation>" --json` to block withdrawn standards and verify Climate Action `Amd 1:2024` notes.
3. **Verify measurement system:** Run `tqr quality msa --json` to verify `%GRR` and `ndc` before computing capability indices.
4. **Compute metrics and search corpus:** Execute `tqr quality {spc|fmea|coq|flow} --json` and query read-only `quality_library_fts` via `VaultMountService` when mounted.
5. **Containment and corrective action:** Separate immediate containment from systemic root-cause elimination (5-Whys, Ishikawa, escape point).
6. **Verify effectiveness:** Re-measure capability or defect rate over an observation window before closing any nonconformity.
7. **5-Whys circuit breaker:** After 3 failed diagnostic hypotheses, halt, analyze the root cause, and escalate to human oversight.

## 5. Domain Tooling, ACI & Resource/Concurrency Selection

| Capability | Interface | Guardrail |
| :--- | :--- | :--- |
| Quality CLI | `tqr quality {spc\|fmea\|msa\|coq\|flow\|iso\|search} --json` | Deterministic JSON outputs |
| Optional sibling bridge | `qualitas` via `tqr.bridges.siblings` | Pure-stdlib fallback when absent |
| MCP tools | `quality_compute`, `quality_edition_check` | Strict JSON Schema validation |
| HTTP endpoints | `/api/v1/packs/quality/{status,spc,iso}` | Loopback-only control plane |
| Read-only FTS5 vault | `quality_library_fts` (`VaultMountService`) | `mode=ro&immutable=1`; clean empty fallback |

Never dump raw textbooks or unwindowed logs into context; retrieve bounded top-k snippets from the FTS5 vault and load only the active L3 standard needed for the task.

## 6. Output Contract & Traceability

Include canonical traceability markers in substantive quality analyses:

- `SDD check ->` BSSN vs. 4-layer SDD classification and Door-Type posture.
- `Diagnose ->` Active standard edition status, measurement system status, and process defect signature.
- `Why ->` Statistical, metrological, or systemic root cause.
- `Hypothesis ->` Falsifiable corrective action and expected metric delta.
- `Verify ->` Exact CLI/MCP JSON outputs (`Cpk`, `Action Priority`, `%GRR`, `COPQ%`, `rho`, `StandardEditionGuard`).
- `Lesson ->` Reusable prevention control or poka-yoke gate.

## 7. Failure Taxonomy & Anti-Patterns

| Failure Mode | Signature | Recovery Path |
| :--- | :--- | :--- |
| **Superseded Edition Drift** | Citing ISO 9001:2008 or OHSAS 18001 as current | Run `StandardEditionGuard` and migrate clauses |
| **Unverified Metrology** | Reporting `Cpk` with unknown `%GRR` or `ndc < 5` | Gate on AIAG MSA and GUM uncertainty first |
| **Funnel Tampering** | Tuning setpoints on common-cause noise | Plot SPC control chart; redesign system instead |
| **RPN Blindness** | Low RPN masking Severity 9-10 safety failure | Enforce AIAG-VDA 2019 Action Priority (`H/M/L`) |
| **Hidden COPQ** | Counting direct scrap while ignoring rework and escapes | Run full Campanella PAF audit (`ISO 10014:2021`) |
| **Premature Closure** | Closing CAPA without re-measurement evidence | Require empirical post-fix verification run |

## 8. Canonical Primary Sources & Citations

- ISO 9001:2015+Amd 1:2024 - Quality Management Systems Requirements
- ISO 19011:2018 - Guidelines for Auditing Management Systems
- ISO 10014:2021 - Managing an Organization for Quality Results (Financial and Economic Benefits)
- ISO/IEC 17025:2017 - General Requirements for the Competence of Testing and Calibration Laboratories
- ISO/IEC 25010:2023 - Systems and Software Quality Models
- ISO 31000:2018 - Risk Management Guidelines
- BIPM JCGM 100 (GUM) and JCGM 200 (VIM) - Metrology Vocabulary and Uncertainty
- AIAG-VDA FMEA Handbook (1st Edition, 2019) and AIAG MSA Reference Manual (4th Edition)
- Codex Alimentarius CXC 1-1969 (HACCP) and DORA Four Keys / SRE Error Budget Practices
