---
type: Skill
name: robust-design-qfd-taguchi
title: "Robust Design Qfd Taguchi"
description: "Execute Kano Voice-of-Customer triage, Akao QFD 4-phase House of Quality translation, Taguchi Quadratic Loss & Signal-to-Noise (S/N) robust parameter design (Orthogonal Arrays L4/L8/L9), Inversion-Based Anticipatory Failure Analysis (AFA), and AIAG MSA %GRR/ndc measurement-system gating."
status: draft
tags: [tqr, skill, quality]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Robust Design, QFD, Kano & Taguchi Engineer (`robust-design-qfd-taguchi`)

Executable L2 quality-engineering skill for translating Voice of Customer (VoC) into noise-insensitive product/process designs before mass production or release. Enforces [`../../ccm/standards/qfd_kano_taguchi_robust_design.md`](../../ccm/standards/qfd_kano_taguchi_robust_design.md), [`../../ccm/standards/standard_edition_precedence_and_migration.md`](../../ccm/standards/standard_edition_precedence_and_migration.md), `../../runbooks/qfd-kano-and-taguchi-doe-runbook.md`, and mathematical reference [`references/qfd-kano-taguchi-formulas.md`](references/qfd-kano-taguchi-formulas.md).

## TQR Concept Contract

```yaml
routing:
  when: [qfd-house-of-quality, kano-voc-triage, taguchi-robust-design, orthogonal-array-doe, msa-gage-rr-gate, failure-inversion-afa]
  reads:
    - domains/quality/ccm/README.md
    - domains/quality/ccm/standards/qfd_kano_taguchi_robust_design.md
    - domains/quality/ccm/standards/standard_edition_precedence_and_migration.md
    - domains/quality/runbooks/qfd-kano-and-taguchi-doe-runbook.md
    - domains/quality/skills/robust-design-qfd-taguchi/references/qfd-kano-taguchi-formulas.md
  never_load:
    - domains/domain/
    - domains/domain/
  tools: [read_file, write_file, edit_file, run_command]
  computations: [harness/computations/lint-gate.md]
  artifact: quality
```

## Do NOT trigger when:

- Auditing ISO 9001/19011 clauses, Stage-1/Stage-2 certification readiness, or CAPA grading (use `iso-certification-auditor`).
- Auditing Campanella PAF Cost of Quality, COPQ, EFQM RADAR, or Baldrige rubrics (use `quality-economics-and-excellence`).
- Diagnosing Takt/OEE/SMED/Kingman VSM flow (use `lean-quality-coach`) or DORA/Kanban IT delivery (use `flow-delivery-coach`).

## 1. Pre-Flight Gates (StandardEditionGuard + MSA Data-Trust)

1. **StandardEditionGuard:** Never cite repealed pre-2015/pre-2018 standards (e.g., ISO 9001:2008, ISO/TS 16949, ISO 19011:2003) as active normative requirements. Verify editions first via `tqr enterprise quality-library --check-edition "<standard>"`. Active design-quality anchors: **ISO 9001:2015 + Amd 1:2024** (cl. 8.3), **IATF 16949:2016**, **AIAG-VDA FMEA (2019)**, **AIAG MSA 4th Ed.**, and **JCGM 100 (GUM)**.
2. **MSA Gate Before DOE (Mandatory):** Never run a Taguchi experiment or QFD target verification on an unverified gage. Compute `%GRR` and `ndc` via `qualitas msa` (`tqr quality msa`):
   - `%GRR < 10%` and `ndc >= 5`: measurement system acceptable — proceed to DOE.
   - `10% <= %GRR <= 30%`: conditionally acceptable — log risk & improvement action before confirmation run.
   - `%GRR > 30%` or `ndc < 5`: **HARD STOP** — repair gage repeatability/reproducibility before collecting experimental data.

## 2. Four-Stage Robust Design Pipeline

### Stage A — Kano VoC Triage & Decay Check
Classify every customer requirement using paired functional/dysfunctional questions into **Must-Be (M)**, **One-Dimensional (O)**, **Attractive (A)**, **Indifferent (I)**, or **Reverse (R)**. Account for **Kano Decay** (`Attractive -> One-Dimensional -> Must-Be` over market cycles); never trade away a Must-Be attribute to fund an Attractive delighter.

### Stage B — Akao QFD 4-Phase Cascade & House of Quality (HoQ)
Cascade customer `WHATs` across 4 linked matrices: **Product Planning (HoQ)** -> **Part/Module Deployment** -> **Process Planning** -> **Production/Control Plan**.
- Score `WHAT x HOW` relationships on the `9 / 3 / 1` (strong / moderate / weak) scale to compute absolute & relative technical importance weights.
- Inspect the **Correlation Roof** (`++ / + / - / --`) to locate negative technical trade-offs (`-` / `--`). Every severe roof conflict MUST be escalated to **Structured Contradiction Resolution** (`domain:domain`) or **Taguchi Parameter Design** rather than sub-optimal compromise.

### Stage C — Taguchi 3-Stage Offline Quality & Orthogonal Arrays
Execute **System Design** -> **Parameter Design** -> **Tolerance Design** (tighten tolerances *only* after parameter design fails to meet target loss).
1. **Quadratic Loss Function:** Replace step-function goal-post inspection with $L(y) = k(y - m)^2$ where $k = A_0 / \Delta_0^2$, and batch expected loss $E[L] = k[\sigma^2 + (\mu - m)^2]$.
2. **S/N Ratio Selection:** Choose the response polarity before running the matrix:
   - **Nominal-the-Best (NTB):** $\eta = 10 \log_{10}(\bar{y}^2 / s^2)$
   - **Smaller-the-Better (STB):** $\eta = -10 \log_{10}(\frac{1}{n}\sum y_i^2)$
   - **Larger-the-Better (LTB):** $\eta = -10 \log_{10}(\frac{1}{n}\sum 1/y_i^2)$
3. **Crossed Array Design:** Pair control factors in an inner **Orthogonal Array** (`L4(2^3)`, `L8(2^7)`, `L9(3^4)`, `L12`, `L18`) against uncontrollable noise factors in an outer array.
4. **Two-Step Optimization:** (1) Maximize S/N ratio to minimize sensitivity to noise; (2) tune an adjustment factor (high mean effect, low S/N effect) to move $\mu$ onto target $m$. Confirm with an independent confirmation run.

### Stage D — Inversion-Based Anticipatory Failure Analysis (AFA)
Invert the HoQ & Parameter Design: ask *"How can we deliberately guarantee this design fails under field noise?"* Map induced failure mechanisms back into **AIAG-VDA FMEA Action Priority (`H / M / L`)** and **Poka-Yoke** error-proofing before design freeze.

## 3. Deterministic CLI Commands & Corpus Retrieval

Never hand-compute Taguchi loss, S/N ratios, or Gage R&R indices. Use `qualitas` (`tqr quality`) and the FTS5 quality corpus:

```bash
# 1. Verify active standard edition & search local FTS5 quality literature
tqr enterprise quality-library --check-edition "ISO/TS 16949" --json
tqr enterprise quality-library --search "Taguchi" --json
tqr enterprise quality-library --search "QFD" --domain domain --json

# 2. Gate measurement system before DOE (AIAG MSA %GRR & ndc)
tqr quality msa --ev 0.12 --av 0.08 --pv 1.40 --tolerance 8.0 --json
qualitas msa --ev 0.12 --av 0.08 --pv 1.40 --tolerance 8.0 --json

# 3. Compute Taguchi Quadratic Loss & Signal-to-Noise ratios
tqr quality taguchi --mode nominal --target 10.0 --tolerance 0.5 --failure-cost 50.0 --values 9.95,10.02,10.01,9.98 --json
qualitas taguchi --mode smaller --values 0.12,0.15,0.11,0.14 --json
```

## 4. Verification Checklist & Governance

- [ ] **StandardEditionGuard:** Active editions verified; zero superseded clauses cited as normative.
- [ ] **MSA Cleared:** `%GRR < 10%` (or documented conditional `<= 30%`) and `ndc >= 5` computed via `qualitas msa`.
- [ ] **HoQ Roof Resolved:** Negative `HOW x HOW` correlations mapped to Structured Contradiction Resolution / Parameter Design without silent trade-offs.
- [ ] **Two-Step Taguchi Confirmation:** Optimal factor levels validated with confirmation run (`Verify ->`) and loss reduction `$ / unit` quantified.
- [ ] **Independence & Door Type:** `author != verifier`; design freeze, safety tolerance widening, or production tooling release are `ONE_WAY_DOOR -> WAITING_HUMAN`.
