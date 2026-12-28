---
type: Runbook
title: Stage 1 — GRC & Security-Program Maturity (engineer's view)
description: A senior engineer doesn't fill in spreadsheets for auditors — they make controls testable and evidence continuous. Frameworks are the shared vocabulary between you, leadership, aud.
tags:
- tqr
- coding
- security
- senior-security
- runbook
status: stable
generated:
  by: process:tqr-import-pipeline
  at: '2026-11-14T21:20:00Z'
verified:
- by: human:maintainer
  at: '2026-11-14T21:20:00Z'
stale_after: '2027-05-14'
ccm_layer: runbooks
tqr_version: 2026.11.13
---

# Stage 1 — GRC & Security-Program Maturity (engineer's view)

> **Time:** ~2–3 weeks · **Prerequisites:** none · **Learning objective:** Turn security frameworks into pipelines — map technical controls to NIST CSF 2.0 / 800-53 / ISO 27001 / SOC 2 / PCI DSS, generate audit evidence automatically, measure program maturity (SAMM/BSIMM), and quantify risk (FAIR) instead of guessing with heat maps.
> **Environment:** Python (`pyfair`, `numpy`), Prowler/Steampipe for evidence, optional OSCAL tooling (Compliance Trestle).

---

## Why this stage matters

A senior engineer doesn't fill in spreadsheets for auditors — they make controls *testable* and evidence *continuous*. Frameworks are the shared vocabulary between you, leadership, auditors, and customers. The skill is translation: "encrypt data in transit" ↔ `SC-8` ↔ ISO `A.8.24` ↔ PCI `4.2.1` ↔ CSF `PR.DS-02`, each backed by a check that runs in CI.

The 2024–2025 shifts you must know: CSF 2.0 added a **Govern** function (making supply-chain and risk governance first-class), ISO 27001 moved to the **2022** control set (transition ended Oct 31, 2025), and PCI DSS **4.0.1** made its future-dated requirements — including anti-skimming controls — mandatory.

---

## Concept 1 — NIST CSF 2.0 as a roadmap

**Definition.** Six Functions: **Govern (GV)**, Identify (ID), Protect (PR), Detect (DE), Respond (RS), Recover (RC). Govern is new in 2.0 and includes `GV.SC` (Cybersecurity Supply Chain Risk Management). You express where you are (Current Profile) and where you're going (Target Profile) and close the gap.

**Mechanism.** CSF is outcome-based, not prescriptive. Use the **CSF 2.0 Reference Tool** and OLIR crosswalks to map CSF outcomes to 800-53 controls, ISO, CIS, etc. Tiers (1 Partial → 4 Adaptive) describe rigor, not maturity per se.

**Anti-pattern ↔ Safe-pattern**
```
ANTI: adopt CSF by writing a policy doc that restates the categories.
SAFE: build a Current/Target Profile spreadsheet-as-code; each outcome links to a
      control, an owner, and an automated check; review the gap quarterly.
```

---

## Concept 2 — SP 800-53 Rev 5 + OSCAL

**Definition.** 20 control families (AC, AU, AT, CA, CM, CP, IA, IR, MA, MP, PE, PL, PM, PS, PT, RA, SA, SC, SI, SR). The engineering-heavy ones: **AC** (access control), **AU** (audit/logging), **CM** (config mgmt), **IA** (identity/auth), **SC** (system/comms protection), **SI** (system integrity), **SA** (acquisition/SDLC), **SR** (supply chain). Baselines (Low/Mod/High) live in 800-53B.

**OSCAL** (Open Security Controls Assessment Language) makes controls, baselines, SSPs, and assessment results **machine-readable** (JSON/XML/YAML) — the key to compliance-as-code.

```bash
pipx install compliance-trestle
trestle init
# import a catalog/profile, author an SSP as structured data, emit assessment results
```

---

## Concept 3 — ISO/IEC 27001:2022 & SOC 2

- **ISO 27001:2022** = management-system clauses 4–10 (context, leadership, planning, support, operation, performance evaluation, improvement) + **Annex A: 93 controls in 4 themes** (Organizational 37, People 8, Physical 14, Technological 34). New-in-2022 controls to note: threat intelligence (A.5.7), cloud services (A.5.23), ICT readiness for continuity (A.5.30), config management (A.8.9), information deletion (A.8.10), data masking (A.8.11), DLP (A.8.12), monitoring (A.8.16), web filtering (A.8.23), secure coding (A.8.28). The 2013→2022 transition **ended Oct 31, 2025**.
- **SOC 2** = AICPA Trust Services Criteria. **Security (Common Criteria CC1–CC9)** is mandatory; Availability, Processing Integrity, Confidentiality, Privacy are optional. **Type I** tests control *design* at a point in time; **Type II** tests *operating effectiveness* over a period (usually 3–12 months). Engineers supply the evidence: access reviews, change tickets, scan results, alert records.

**Anti-pattern ↔ Safe-pattern**
```
ANTI: maintain separate control sets per framework → duplicated effort, drift.
SAFE: one internal "common control set"; crosswalk to CSF/ISO/SOC2/PCI via NIST OLIR/CPRT;
      each control implemented once, evidenced once, reused across audits.
```

---

## Concept 4 — PCI DSS 4.0.1 & CIS Controls v8.1

- **PCI DSS 4.0.1**: 12 requirements under 6 goals; supports a **customized approach** (meet the objective your way, with a targeted risk analysis) vs the **defined approach**. All future-dated requirements are **mandatory since Mar 31, 2025**, including **6.4.3** (authorize + integrity-check every payment-page script) and **11.6.1** (tamper/skimming detection on the payment page) — the response to Magecart e-skimming. Even SAQ A merchants must now confirm their site isn't susceptible to script attacks. Scope is defined by where cardholder data flows; **segmentation** shrinks it.
- **CIS Controls v8.1**: 18 controls, each with Safeguards grouped into **Implementation Groups IG1 (basic cyber hygiene) → IG3**. v8.1 adds a Govern alignment and maps to CSF 2.0. IG1 is your first-90-days checklist (inventory, secure config, access control, logging, backups).

---

## Concept 5 — Maturity models: SAMM 2 vs BSIMM

- **OWASP SAMM 2** is **prescriptive**: 5 enterprise functions (Governance, Design, Implementation, Verification, Operations) × 3 practices each × maturity levels 1–3. Self-assess, pick a target, build a roadmap. Free.
- **BSIMM** is **descriptive**: a yearly observational study of what real firms actually do (100+ activities across 12 practices). Use it to benchmark against peers, not as a to-do list.
- **DSOMM** (OWASP DevSecOps Maturity Model) is the pipeline-focused analog.

Use SAMM to set targets; use BSIMM to argue "here's what comparable orgs invest in."

---

## Concept 6 — Risk quantification with FAIR

**Definition.** FAIR models **Risk = Loss Event Frequency × Loss Magnitude**, decomposed into estimable factors (threat event frequency, vulnerability, primary/secondary loss) expressed as **ranges**, then run through **Monte Carlo** to get a loss distribution — not a red/amber/green cell.

```python
# pip install pyfair
from pyfair import FairModel
m = FairModel(name="Malicious package published under our name")
m.input_data("Loss Event Frequency", mean=0.2, stdev=0.1)        # events/yr
m.input_data("Loss Magnitude", low=50_000, mode=250_000, high=2_000_000)
m.calculate_all()
print(m.export_results().describe())   # annualized loss exposure distribution
```

**Anti-pattern ↔ Safe-pattern**
```
ANTI: "High/Medium/Low" risk heat map → not comparable, not defensible to a CFO.
SAFE: FAIR ranges + Monte Carlo for the top 5 risks → dollar-denominated, prioritizable.
```

---

## Anti-pattern ↔ Safe-pattern catalog

### Pair 1 — Evidence by screenshot
```
ANTI: auditor asks for proof → engineer takes console screenshots once a year.
SAFE: compliance-as-code — Prowler/Steampipe/CI attestations emit timestamped JSON evidence continuously.
```
### Pair 2 — Framework silos
```
ANTI: ISO project, SOC 2 project, PCI project run independently.
SAFE: one control set, crosswalked (OLIR/CPRT); audit once, map everywhere.
```
### Pair 3 — Untestable policy
```
ANTI: "All data must be encrypted." (no check, no scope)
SAFE: "All S3 buckets enforce SSE-KMS; verified by Prowler check s3_bucket_default_encryption on every PR."
```
### Pair 4 — Maturity theater
```
ANTI: claim SAMM level 3 with no evidence.
SAFE: score each practice against observed artifacts; keep the assessment in Git with links.
```
### Pair 5 — Qualitative-only risk
```
ANTI: risk register of colored cells.
SAFE: FAIR for the top risks; qualitative only for the long tail.
```

---

## Try-it-yourself prompts

1. Pick one control ("MFA on all admin access") and write its CSF outcome, 800-53 ID, ISO Annex A ID, and PCI requirement. Then write the automated check that proves it.
2. Run `prowler aws --compliance iso27001_2022_aws` (read-only role) and export findings; map 10 failing checks to CSF 2.0 Functions.
3. Do a one-hour SAMM self-assessment of your own packaging/release workflow.
4. Run the FAIR snippet above; change LEF from 0.2 to 0.5 and see how annualized loss exposure shifts.

---

## Hands-on lab — control-to-evidence pipeline

**Goal.** Produce a small, real compliance-as-code artifact for one scope (e.g., a cloud account or a repo).

**Steps.**
1. Define 10 controls in a YAML "common control set": `{id, statement, csf, 800-53, iso, pci, owner, check}`.
2. For each, wire an automated check: Prowler/Steampipe query, a CI job result, or a Conftest policy.
3. Emit a dated evidence bundle (JSON) on every CI run; store it outside the repo being audited.
4. Build a one-page Current vs Target CSF Profile from the pass/fail results.
5. Write one FAIR model for your top risk and attach the dollar figure to the roadmap.

**Verify.** An auditor (or a teammate playing one) can trace any control → automated check → timestamped evidence without you touching a console.

Artifact: a `compliance/` folder with the control set, checks, and an evidence bundle — reusable across audits.

---

## Tools used in this stage

| Tool | What | Install | Catches | Misses |
|---|---|---|---|---|
| Prowler v5 | Multi-cloud CSPM w/ CIS/ISO/PCI/NIST mappings | `pipx install prowler` | Misconfig + compliance evidence | Whether a control is *effective* |
| Steampipe/Powerpipe | SQL over cloud + benchmark packs | `brew install turbot/tap/steampipe` | Cross-account posture queries | Runtime behavior |
| Compliance Trestle | OSCAL authoring (SSP, results) | `pipx install compliance-trestle` | Machine-readable controls/evidence | Judgment |
| CISO Assistant / Eramba | Open-source GRC registers | Docker | Control tracking, audits | Automated evidence (bring your own) |
| pyfair | FAIR Monte Carlo risk | `pip install pyfair` | Dollar-denominated risk | Garbage-in estimates |
| NIST CPRT / OLIR | Official crosswalks | web | Framework mappings | — |

---

## References

- NIST CSF 2.0 — `https://www.nist.gov/cyberframework`; Reference Tool — `https://csrc.nist.gov/projects/cybersecurity-framework/filters`
- NIST SP 800-53 Rev 5 — `https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final`; 800-53B baselines — `https://csrc.nist.gov/pubs/sp/800/53/b/upd1/final`
- OSCAL — `https://pages.nist.gov/OSCAL/`; Compliance Trestle — `https://oscal-compass.github.io/compliance-trestle/`
- NIST CPRT (crosswalks) — `https://csrc.nist.gov/projects/cprt`; OLIR — `https://csrc.nist.gov/projects/olir`
- ISO/IEC 27001:2022 — `https://www.iso.org/standard/27001`; 27002:2022 — `https://www.iso.org/standard/75652.html`
- AICPA SOC 2 / Trust Services Criteria — `https://www.aicpa-cima.com/topic/audit-assurance/audit-and-assurance-greater-than-soc-2`
- PCI DSS 4.0.1 — `https://www.pcisecuritystandards.org/document_library/`; SAQ A update — `https://blog.pcisecuritystandards.org/important-updates-announced-for-merchants-validating-to-self-assessment-questionnaire-a`
- CIS Controls v8.1 — `https://www.cisecurity.org/controls/v8-1`
- OWASP SAMM — `https://owaspsamm.org`; DSOMM — `https://owasp.org/www-project-devsecops-maturity-model/`; BSIMM — `https://www.blackduck.com/resources/analyst-reports/bsimm.html`
- FAIR Institute — `https://www.fairinstitute.org`; Open FAIR (The Open Group) — `https://www.opengroup.org/open-fair`
- EU: NIS2 — `https://eur-lex.europa.eu/eli/dir/2022/2555`; DORA — `https://eur-lex.europa.eu/eli/reg/2022/2554`; Cyber Resilience Act — `https://digital-strategy.ec.europa.eu/en/policies/cyber-resilience-act`

---

## Connections

- **Python curriculum Stage 7** (vuln disclosure) — SLAs/KPIs feed CSF `RS`/`RC` metrics.
- **secure-engineering Stage 7** (harness) — CI merge gates are your continuous-control evidence source.
- **This track Stage 6** (PKI/PQC) — crypto inventory (CBOM) is evidence for ISO `A.8.24` / 800-53 `SC-12/13`.

---

## Self-check

1. What did CSF 2.0 add, and why does it matter for supply chain?
2. Difference between SOC 2 Type I and Type II?
3. Why do PCI 6.4.3/11.6.1 still matter even to SAQ A merchants?
4. SAMM vs BSIMM — when do you use each?
5. Why is a FAIR range more useful than a High/Med/Low cell?
6. What does OSCAL enable that a Word SSP doesn't?

<details><summary>Answers</summary>

1. The **Govern** function (incl. `GV.SC`), making risk/supply-chain governance first-class rather than implied. 2. Type I = design at a point in time; Type II = operating effectiveness over a period (needs sustained evidence). 3. They confirm the payment page isn't susceptible to e-skimming scripts; the underlying risk exists regardless of SAQ type. 4. SAMM (prescriptive) to set targets and build a roadmap; BSIMM (descriptive) to benchmark against peers. 5. It's dollar-denominated and comparable, so you can prioritize spend and defend it to finance. 6. Machine-readable controls/baselines/SSPs/results → compliance-as-code, automated evidence, and crosswalk reuse.
</details>

---

## Lesson → / For future → / Automate it → / Watch out for → / Post-mortem →

- **Lesson →** frameworks are a translation layer; your job is to make each control testable and its evidence continuous.
- **For future →** every new system ships with its controls mapped to the common control set and at least one automated check each.
- **Automate it →** Prowler/Steampipe evidence on a schedule; OSCAL assessment results from CI; a quarterly CSF Current→Target gap diff.
- **Utility improvement →** `conda-helpers/security/compliance/controls.yaml` + `emit_evidence.py` (runs checks, writes a dated JSON bundle). Reusable across repos/accounts.
- **Watch out for →** maturity theater and screenshot evidence — both collapse under a real audit or incident.
- **Post-mortem →** after any audit finding, ask: was there a control? a check? did the check run? File the gap as a new automated check, not a new policy paragraph.

---

**Docs →** Store at `GENERIC_GUIDES/security/senior-track/01-grc-and-program-maturity.md`.
**Next:** `02-iam-and-zero-trust.md`.
