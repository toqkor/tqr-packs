---
name: quality-economics-and-excellence
description: "Audit Cost of Quality (Campanella PAF model: Prevention, Appraisal, Internal & External Failure) and hidden COPQ icebergs, enforce ISO 10014:2021 financial/economic benefit realization, apply Deming's 4 Funnel Rules anti-tampering discipline, and score organizations with EFQM 2020/2025 RADAR and Malcolm Baldrige 1,000-point excellence rubrics via qualitas coq and StandardEditionGuard. Do NOT trigger when: running Taguchi DOE/QFD engineering matrices, preparing ISO 9001 Stage-1/Stage-2 clause checklists, or writing application code."
skill_kind: encoded_preference
freedom: medium
type: Skill
title: "Quality Economics (PAF CoQ/COPQ), Anti-Tampering & Excellence Models (EFQM/Baldrige)"
tags: [tqr, quality, coq, copq, paf, efqm, baldrige, deming, iso-10014, economics]
status: stable
generated: { by: "agent:qm-skills-plugin", at: "2026-12-15T08:15:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: domain-skill
x-tqr-version: "2027.01.03"
x-tqr-domain: quality
---

# Quality Economics & Excellence Auditor (`quality-economics-and-excellence`)

Executable L2 governance and financial-quality skill uniting **Campanella PAF Cost of Quality (CoQ / COPQ)**, **ISO 10014:2021** economic benefit realization, **Deming's System of Profound Knowledge & 4 Funnel Rules**, **EFQM 2020/2025 RADAR**, and the **Malcolm Baldrige 1,000-point Excellence Rubric**. Enforces [`../../ccm/standards/cost_of_quality_and_excellence_models.md`](../../ccm/standards/cost_of_quality_and_excellence_models.md), [`../../ccm/standards/standard_edition_precedence_and_migration.md`](../../ccm/standards/standard_edition_precedence_and_migration.md), [`../../runbooks/cost-of-quality-paf-and-copq-audit.md`](../../runbooks/cost-of-quality-paf-and-copq-audit.md), [`../../playbooks/excellence-models-efqm-baldrige-tqm-playbook.md`](../../playbooks/excellence-models-efqm-baldrige-tqm-playbook.md), and [`references/coq-efqm-baldrige-rubrics.md`](references/coq-efqm-baldrige-rubrics.md).

## TQR Concept Contract

```yaml
routing:
  when: [cost-of-quality-audit, copq-analysis, efqm-radar-assessment, baldrige-scoring, deming-funnel-tampering, iso-10014-roi]
  reads:
    - domains/quality/ccm/README.md
    - domains/quality/ccm/standards/cost_of_quality_and_excellence_models.md
    - domains/quality/ccm/standards/standard_edition_precedence_and_migration.md
    - domains/quality/runbooks/cost-of-quality-paf-and-copq-audit.md
    - domains/quality/playbooks/excellence-models-efqm-baldrige-tqm-playbook.md
    - domains/quality/skills/quality-economics-and-excellence/references/coq-efqm-baldrige-rubrics.md
  never_load:
    - domains/leadership/
    - domains/capital_allocation/
  tools: [read_file, write_file, edit_file, run_command]
  computations: [harness/computations/lint-gate.md]
  artifact: quality
```

## Do NOT trigger when:

- Designing QFD House of Quality matrices, Kano surveys, or Taguchi orthogonal arrays (use `robust-design-qfd-taguchi`).
- Running ISO 9001/19011 compliance clause audits or accreditation checks (use `iso-certification-auditor`).
- Optimizing Kanban/DORA software delivery pipelines (use `flow-delivery-coach`) or shop-floor SMED/OEE (use `lean-quality-coach`).

## 1. StandardEditionGuard & Anti-Tampering Pre-Flight

1. **StandardEditionGuard:** Always anchor economic and excellence guidance to current editions — **ISO 10014:2021** (replaces ISO 10014:2006), **ISO 9004:2018** (replaces ISO 9004:2009), **ISO 9001:2015 + Amd 1:2024** (Climate Action cl. 4.1/4.2), **EFQM 2020/2025**, and current **Baldrige Criteria**. Verify via `tqr enterprise quality-library --check-edition "<standard>"`.
2. **Deming's 4 Funnel Rules (Anti-Tampering Gate):** Before proposing corrective spend or management intervention on a KPI variance, distinguish **common-cause** from **special-cause** variation:
   - **Rule 1 (Leave Stable System Alone):** Only optimal control rule for an in-control process; improve the system structurally instead of tweaking point-by-point.
   - **Rule 2 (Compensate from Last Outcome):** Doubles variance ($\sigma^2 \to 2\sigma^2$) — common managerial knee-jerk reaction.
   - **Rule 3 (Aim Opposite Last Outcome from Target):** Causes exploding oscillation.
   - **Rule 4 (Aim at Last Outcome / "Train-the-Trainer" Drift):** Causes unbounded random walk.
   - *Rule:* Never authorize CAPA or CoQ reallocation for common-cause noise without an SPC control chart confirming a special cause.

## 2. Campanella PAF Cost of Quality (CoQ) & COPQ Audit

Decompose total quality cost into four non-overlapping buckets (reconciled to General Ledger / ERP accounts so nothing is double-counted):
- **Cost of Good Quality (CoGQ):** `Prevention (P)` (training, design reviews, Poka-Yoke, MSA, supplier qualification) + `Appraisal (A)` (inspection, testing, calibration, audits).
- **Cost of Poor Quality (COPQ):** `Internal Failure (IF)` (scrap, rework, re-test, downtime, defect triage) + `External Failure (EF)` (warranty, returns, SLA penalties, recalls, churn, reputation loss).
- **Hidden COPQ Iceberg:** Explicitly separate visible GL failure costs from hidden operational losses (expediting, engineering fire-fighting, lost customer LTV, excess buffer inventory).
- **Economic Gates (via `qualitas coq`):**
  - `CoQ % of Revenue > 15%` or `COPQ share > 70%` of total CoQ -> **CRITICAL** structural failure burden; shift budget from reactive Appraisal/Failure to Prevention (1-10-100 leverage rule).
  - `Prevention share < 10%` of CoQ -> **WARNING** under-invested prevention; mandate Hoshin Kanri / ISO 10014:2021 prevention enterprise case.

## 3. Organizational Excellence Rubrics (EFQM 2020/2025 & Baldrige)

1. **EFQM 2020/2025 Model (1,000 pts across 3 Pillars / 7 Criteria):**
   - **Direction (200 pts):** Purpose, Vision & Strategy (100); Organisational Culture & Leadership (100).
   - **Execution (400 pts):** Engaging Stakeholders (100); Creating Sustainable Value (200); Driving Performance & Transformation (100).
   - **Results (400 pts):** Stakeholder Perceptions (200); Strategic & Operational Performance (200).
   - Score every Enabler and Result with **RADAR** (*Results, Approach, Deployment, Assessment & Refinement*) — never award maturity points without trend data (`>= 3` periods), external benchmarks, and causal links to approaches.
2. **Malcolm Baldrige Criteria (1,000 pts across 7 Categories):**
   - Leadership (120) · Strategy (85) · Customers (85) · Measurement, Analysis & Knowledge Management (90) · Workforce (85) · Operations (85) · Results (450).
   - Evaluate Processes via **ADLI** (*Approach, Deployment, Learning, Integration*) and Results via **LeTCI** (*Levels, Trends, Comparisons, Integration*).
3. **Office Kaizen & Strategic Alignment:** Translate excellence gaps into a 1-page **Hoshin Kanri X-Matrix** and eliminate administrative waste (excess approvals, handoff queues, rework loops) before scaling headcount.

## 4. Deterministic CLI Commands & FTS5 Corpus Queries

```bash
# 1. Compute PAF Cost of Quality, COPQ ratio, and Revenue % via qualitas
tqr quality coq --prevention 50000 --appraisal 80000 --internal-failure 140000 --external-failure 190000 --revenue 2500000 --json
qualitas coq --prevention 50000 --appraisal 80000 --internal-failure 140000 --external-failure 190000 --revenue 2500000 --json

# 2. Check active edition precedence & search FTS5 quality literature
tqr enterprise quality-library --check-edition "ISO 9004:2009" --json
tqr enterprise quality-library --search "Deming" --json
tqr enterprise quality-library --search "EFQM" --domain enterprise --json
```

## 5. Verification Checklist & Governance

- [ ] **StandardEditionGuard:** ISO 10014:2021, ISO 9004:2018, ISO 9001:2015+Amd 1:2024 verified; zero repealed clauses cited.
- [ ] **GL-Reconciled CoQ:** All 4 PAF buckets computed via `qualitas coq`; hidden COPQ separated from GL figures with explicit assumptions.
- [ ] **Anti-Tampering Check:** Deming Funnel Rules applied; common-cause variance routed to system redesign, not ad-hoc tampering.
- [ ] **Evidence-Backed Excellence Scoring:** EFQM RADAR / Baldrige ADLI-LeTCI scores cite concrete records (`>= 3` trend periods for top bands); zero fabricated maturity bands.
- [ ] **Independence & Door Type:** `author != verifier`; multi-year org-wide excellence transformations, budget reallocations, and external award submissions are `ONE_WAY_DOOR -> WAITING_HUMAN`.
