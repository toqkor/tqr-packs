---
type: Runbook
title: Stage 7 — Certification & leadership Roadmap (mapped to your background)
description: Your AppSec and supply-chain depth already covers CISSP Domain 8 and much of CCSP's application domain — so don't pay to re-prove it. Hiring managers for Senior Security Engineer r.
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

# Stage 7 — Certification & leadership Roadmap (mapped to your background)

> **Time:** ongoing · **Prerequisites:** Stages 1–6 as study material · **Learning objective:** Sequence security certifications that *prove* the gaps your résumé doesn't yet show (cloud, detection/IR, governance), build a security home lab, and run a "detection/attack-as-code" practice loop — leveraging your Python/conda/packaging + AppSec depth rather than re-proving it.
> **Environment:** Proxmox/UTM, Security Onion or Wazuh+Elastic, GOAD/Ludus, kind/k3s + Falco/Kyverno, CloudGoat/Stratus Red Team.

---

## Why this stage matters

Your AppSec and supply-chain depth already covers **CISSP Domain 8** and much of **CCSP's application domain** — so don't pay to re-prove it. Hiring managers for Senior Security Engineer roles screen for **cloud, detection/IR, and governance**. Take certifications in that order; let your existing packaging/AppSec work carry the rest.

---

## Concept 1 — The sequencing logic

**Principle.** Certify the gap, not the strength. Lead with cloud (proves Stage 1–2), then IR/detection (proves blue-team credibility), then the senior/lead filter (CISSP).

| Priority | Cert | Why for *you* | Current facts (verify before booking) |
|---|---|---|---|
| 1 | **AWS Security Specialty (SCS-C03)** *or* **CCSP** | Cloud proof; builds directly on Stages 1–2 | SCS-C03 live since **Dec 2, 2025** (C02 retired Dec 1, 2025); domains incl. Detection 16%, IR 14%, Infra 18%, IAM 20%, Data 18%, Governance 14%; adds GenAI/ML security. CCSP has a **new outline (Aug 1, 2026)** and CAT format since Oct 1, 2025 |
| 2 | **GIAC GCIH** (SEC504) | IR/detection credibility — your biggest résumé gap | ~69% pass for versions from May 10, 2025; ~$999/attempt, ~$499 renewal |
| 3 | **CISSP** | Senior/lead screening filter | Outline effective **Apr 15, 2024** (D1 Security & Risk Mgmt 16%, D8 Software Dev Security 10%); CAT, 100–150 items, 3h; needs 5y experience (waiverable) |
| Optional | **Azure SC-100** / **GCP PCSE** | If your org is Azure/GCP-heavy | SC-100 outline refreshed **Oct 21, 2026** (secure AI adoption, Entra Agent ID) |
| Optional | **GCSA** (SEC540) *or* **GCFA** | DevSecOps automation (**best fit for your CI/packaging background**) / deep DFIR | GCSA ~66% pass; GCFA ~71% |
| Optional | **OSCP+** / **GPEN** | Only if you'll lead purple/offense | OSCP+ since **Nov 1, 2024**, **expires after 3 years** (OSCP didn't); revised AD section; **scaled scoring from Dec 1, 2026**. GPEN adds Azure/Entra + C2 |

> **Best single pick for your profile:** **AWS SCS-C03** (or CCSP if multi-cloud) first, then **GCSA** — it rewards exactly the IaC/CI/packaging automation you already do. CISSP when you want the senior/lead title filter.

---

## Concept 2 — Build a security home lab

Treat the lab as the practice ground for Stages 1–6. Everything as code; every exercise ends in a merged PR.

- **Hypervisor:** Proxmox on a 64 GB mini-PC, or **UTM** on macOS (note: Apple Silicon complicates Windows/AD labs — budget for that).
- **Blue stack:** **Security Onion**, or **Wazuh + Elastic**, plus **Velociraptor** and **osquery**.
- **AD targets:** **GOAD** or **Ludus** (automated AD ranges).
- **Cloud-native:** **kind/k3s** with **Falco + Kyverno**; **Juice Shop** behind Coraza (Stage 4).
- **Cloud:** a dedicated AWS org with SCPs + budgets, plus **CloudGoat**, **Stratus Red Team** (ATT&CK-mapped cloud emulation), and **Kubernetes Goat**.

**Anti-pattern ↔ Safe-pattern**
```
ANTI: "study" = watch videos, take the exam, forget.
SAFE: lab-driven — each concept becomes a working artifact (rule/policy/playbook) in Git.
```

---

## Concept 3 — The detection/attack-as-code practice loop

The habit that compounds: for each technique you learn, run the full loop and commit the result.

```
pick technique (ATT&CK) → execute (Atomic/Caldera/Stratus) → verify telemetry/detection
   → write/tune detection (Sigma) → re-run → record coverage (Navigator) → PR
```

Public contributions (Sigma rules, Kyverno/Falco policies, Atomic tests) plus your existing **packaging-security** work are strong, verifiable hiring signals — arguably more than another cert.

---

## Anti-pattern ↔ Safe-pattern catalog

### Pair 1 — Certify your strength
```
ANTI: start with a web-appsec cert you could already pass.
SAFE: certify the gap (cloud, IR, governance); let your AppSec work speak for itself.
```
### Pair 2 — Paper cert, no lab
```
ANTI: pass the exam, never built it.
SAFE: every domain has a working lab artifact you can demo in an interview.
```
### Pair 3 — Collect certs
```
ANTI: chase 6 certs for the alphabet soup.
SAFE: 2–3 targeted certs + a public portfolio of detections/policies/contributions.
```

---

## Try-it-yourself prompts

1. Map your current résumé to the SCS-C03 and CISSP domains; mark what you can already demonstrate.
2. Stand up the blue stack (Wazuh+Elastic) and ingest one Windows + one Linux host.
3. Run one Stratus Red Team attack in a throwaway AWS account; detect it.
4. Contribute one Sigma rule or Kyverno policy upstream.

---

## Hands-on lab — the portfolio

**Goal.** Build a public (sanitized) portfolio that proves the senior gaps.

**Steps.**
1. A `homelab/` repo-as-code: Proxmox/UTM + kind + GOAD definitions.
2. A `detections/` repo: 10 Sigma rules mapped to ATT&CK v18, CI-converted, Atomic-validated.
3. A `policies/` repo: Kyverno image-verification + Falco rules + OPA/Conftest IaC checks.
4. A `playbooks/` repo: the three IR playbooks (CI credential leak, cloud key misuse, container escape) mapped to NIST 800-61r3.
5. Book **one** cert (SCS-C03 or CCSP) with a date.

**Verify.** You can point an interviewer at working code for each senior gap — not just a certificate image.

Artifact: 3–4 public (sanitized) repos + one booked exam.

---

## Tools / resources used in this stage

| Resource | What | Notes |
|---|---|---|
| Proxmox / UTM | Lab hypervisor | UTM on Apple Silicon ≠ easy Windows/AD |
| Security Onion / Wazuh+Elastic | Blue stack | pick one; learn SPL **and** KQL |
| GOAD / Ludus | AD ranges as code | GOAD for classic AD attacks |
| kind/k3s + Falco + Kyverno | Cloud-native lab | ties to secure-engineering Stage 3 |
| CloudGoat / Stratus Red Team / Kubernetes Goat | Attack ranges | ATT&CK-mapped; throwaway accounts only |
| ATT&CK Navigator / VECTR | Coverage tracking | shows detection deltas over time |

---

## References

- AWS SCS-C03 — `https://aws.amazon.com/certification/certified-security-specialty/`; C02→C03 appendix — `https://docs.aws.amazon.com/aws-certification/latest/security-specialty-03/security-specialty-03-appendix-b.html`
- ISC2 CISSP outline — `https://www.isc2.org/certifications/cissp/cissp-certification-exam-outline`; CCSP outline — `https://www.isc2.org/certifications/ccsp/ccsp-certification-exam-outline`
- Microsoft SC-100 study guide — `https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/sc-100`
- GIAC GCIH — `https://www.giac.org/certifications/certified-incident-handler-gcih`; GCSA — `https://www.giac.org/certifications/cloud-security-automation-gcsa`; GCFA — `https://www.giac.org/certifications/certified-forensic-analyst-gcfa`; pricing — `https://www.giac.org/pricing`
- OffSec OSCP+ — `https://www.offsec.com/blog/everything-you-need-to-know-about-the-oscp-plus/`; scoring update — `https://www.offsec.com/blog/oscp-grading-update/`
- GCP Professional Cloud Security Engineer — `https://cloud.google.com/learn/certification/cloud-security-engineer`
- Labs: GOAD — `https://github.com/Orange-Cyberdefense/GOAD`; Ludus — `https://ludus.cloud`; CloudGoat — `https://github.com/RhinoSecurityLabs/cloudgoat`; Stratus Red Team — `https://stratus-red-team.cloud`; Kubernetes Goat — `https://madhuakula.com/kubernetes-goat/`

---

## Connections

- Every prior stage in this track is study material for one or more of these certs.
- **secure-engineering** + **python-security-curriculum** are your existing portfolio — surface them.

---

## Self-check

1. Why certify the gap instead of the strength?
2. Which cert best fits your CI/packaging automation background, and why?
3. What makes a portfolio stronger than another certificate?
4. What's the one habit (loop) that compounds skill the fastest?

<details><summary>Answers</summary>

1. Hiring screens for cloud/IR/governance; your AppSec depth is already evidenced, so new certs should close the visible gaps. 2. **GCSA (SEC540)** — it's DevSecOps-automation focused, matching your IaC/CI/packaging strengths. 3. Working, public artifacts (detections, policies, playbooks) prove capability directly; a cert proves exam performance. 4. The detection/attack-as-code loop: technique → execute → detect → tune → record → PR.
</details>

---

## Lesson → / For future → / Automate it → / Watch out for → / Post-mortem →

- **Lesson →** prove the gaps (cloud, IR, governance) with 2–3 targeted certs and a public portfolio; don't re-certify your AppSec strength.
- **For future →** book SCS-C03 or CCSP first; keep a permanent home lab; ship one detection/policy/playbook artifact per month.
- **Automate it →** lab-as-code (GOAD/Ludus/kind); detection-validation in CI; a template repo for the purple loop.
- **Utility improvement →** a `homelab/` IaC repo + a `detections/` repo wired to ATT&CK Navigator — reuse for study and for interviews.
- **Watch out for →** cert collecting without labs; Apple-Silicon friction for Windows/AD ranges; and letting exam prep crowd out hands-on artifacts.
- **Post-mortem →** each quarter, review which lab artifacts you shipped vs certs chased; weight toward the artifacts.

---

**Docs →** Store at `GENERIC_GUIDES/security/senior-track/07-certification-and-leadership-roadmap.md`.

**Track complete.** Return to `00-senior-track-index.md`. Deepen **Stage 2 (IAM/Zero Trust)** and **Stage 6 (PKI/PQC)** via a follow-up research pass if you want control-by-control depth.
