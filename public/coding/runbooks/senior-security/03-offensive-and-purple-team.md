---
type: Runbook
title: Stage 3 — Offensive Security & Purple Team (defender-oriented)
description: You can't validate a detection for an attack you don't understand. Purple teaming converts offensive knowledge into measured detection coverage — technique → execute → verify telem.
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

# Stage 3 — Offensive Security & Purple Team (defender-oriented)

> **Time:** ~3 weeks · **Prerequisites:** Stages 1–2 · **Learning objective:** Understand attacks well enough to build detections for them — web/API testing via OWASP WSTG, Active Directory/Entra attack paths (defensive framing), and breach-and-attack simulation (Atomic Red Team/Caldera) run as a measured purple-team loop mapped to MITRE ATT&CK.
> **Environment:** an isolated lab (GOAD/Ludus for AD, Juice Shop, kind/k3s), Burp, ProjectDiscovery suite, Atomic Red Team, Caldera. **Rule zero: written authorization and scope before any testing.**

---

## Why this stage matters

You can't validate a detection for an attack you don't understand. Purple teaming converts offensive knowledge into **measured detection coverage** — technique → execute → verify telemetry/detection → tune → re-run. For a defender, the output isn't "we got domain admin," it's "T1558.003 is now detected and alerting within N minutes, with this false-positive profile."

This stage stays defender-oriented: enough attacker tradecraft to build detections and remove attack paths, not operational offense.

---

## Concept 1 — Methodology & scope

**Definition.** Structured testing beats ad-hoc poking. Backbone standards:
- **OWASP WSTG** (Web Security Testing Guide) v4.2 (stable) + "latest" (maintained) — the checklist.
- **OWASP API Security Testing** — BOLA/BFLA with two accounts, mass assignment, etc.
- **PTES** and **NIST SP 800-115** — overall engagement structure.

**Rules of Engagement** come first: written authorization, scope (in/out), timing windows, data-handling, and a stop/contact procedure. No RoE, no testing.

**Anti-pattern ↔ Safe-pattern**
```
ANTI: run a scanner against prod "to see what happens."
SAFE: signed RoE + scoped targets + timing + stop contact; test staging or authorized prod windows only.
```

---

## Concept 2 — Recon & web tooling (continuous ASM)

A defender runs the *same* external-attack-surface scan attackers do — on a schedule — and fails CI on new critical exposures.

```bash
subfinder -d example.com -silent | httpx -silent -title -tech-detect -status-code \
  | nuclei -severity high,critical -rl 50
# ffuf for content discovery; amass for deep asset enumeration; Burp for manual authZ/logic
```

Nuclei templates encode known CVEs (e.g., the CVE-2025-1974 IngressNightmare template) and exposed panels. Wire this into a weekly job; diff results; alert on new criticals.

---

## Concept 3 — Active Directory & Entra (defensive framing)

Most enterprise compromise runs through AD. Know the top techniques **and their detections/mitigations**:

| Technique (ATT&CK) | What it does | Detect | Mitigate |
|---|---|---|---|
| **Kerberoasting** (T1558.003) | request service tickets, crack offline | Event **4769** RC4 (0x17) spikes | gMSA; AES-only; long SPN-account passwords |
| **AS-REP roasting** (T1558.004) | crack accounts w/o pre-auth | 4768 w/o pre-auth | require Kerberos pre-auth |
| **LLMNR/NBT-NS poisoning** (T1557.001) | Responder captures hashes | unexpected LLMNR responders | disable LLMNR/NBT-NS; SMB signing |
| **NTLM relay** | relay auth to another service | unusual auth chains | SMB/LDAP signing; EPA; channel binding |
| **AD CS ESC1–ESC16** | abuse cert templates → DA | Certipy/Locksmith audit; 4886/4887 | fix template perms; manager approval |
| **DCSync** (T1003.006) | replicate secrets from DC | 4662 replication by non-DC | restrict `Replicating Directory Changes` |

Tools (defensive use): **BloodHound CE** maps attack paths so you can *cut* them; **Certipy/Locksmith** audit AD CS; **Responder** demonstrates LLMNR risk in the lab.

**Anti-pattern ↔ Safe-pattern**
```
ANTI: service accounts with SPNs and weak, never-rotated passwords; RC4 enabled.
SAFE: gMSA (auto-rotated), AES-only, tiered admin; alert on 4769 RC4 bursts.
```

---

## Concept 4 — Breach-and-Attack Simulation & the purple loop

**Definition.** BAS safely executes real techniques to test whether you detect them.
- **Atomic Red Team** — small, per-technique unit tests (`Invoke-AtomicTest T1059.001`).
- **MITRE Caldera** — multi-step adversary profiles / autonomous emulation.
- **CTID Adversary Emulation Library** — full, named-actor plans.
- **Stratus Red Team** — cloud-native (AWS/K8s) attack emulation, ATT&CK-mapped.
- **VECTR** — track exercises and detection deltas over time.

The **purple loop:** pick a technique → run the atomic → check telemetry/detection → tune the rule → re-run → record coverage in **ATT&CK Navigator**. Map everything to **ATT&CK v18** (Oct 2025), which replaced Data Sources with **Detection Strategies/Analytics**.

**Anti-pattern ↔ Safe-pattern**
```
ANTI: "coverage" = number of detection rules.
SAFE: coverage = techniques with Atomic-validated detections on telemetry you actually collect.
```

---

## Anti-pattern ↔ Safe-pattern catalog

### Pair 1 — Scanner = pentest
```
ANTI: ship a Nessus/nuclei report as "the pentest."
SAFE: automated scans for known issues + manual WSTG authZ/logic testing by a human.
```
### Pair 2 — One-off annual test
```
ANTI: annual pentest PDF, findings stale by Q2.
SAFE: continuous ASM + quarterly purple sprints with detection-delta metrics.
```
### Pair 3 — Attack without detection follow-through
```
ANTI: red team pops DA, writes report, leaves.
SAFE: every successful technique becomes a detection + a mitigation ticket (purple).
```
### Pair 4 — Testing prod blind
```
ANTI: run Responder/Caldera on the corporate network unscoped.
SAFE: isolated lab (GOAD/Ludus) or tightly scoped, authorized, monitored windows.
```
### Pair 5 — IOC-only detection
```
ANTI: block hashes/IPs from the last report.
SAFE: behavioral detections at the TTP layer (Pyramid of Pain), validated by BAS.
```

---

## Try-it-yourself prompts

1. Build the recon chain (`subfinder|httpx|nuclei`) against a target *you own*; schedule it; diff two runs.
2. In GOAD/Ludus, Kerberoast a weak service account; then write the 4769 RC4 detection and prove it fires.
3. `Invoke-AtomicTest T1003.001`; confirm your SIEM alerts; if not, find the telemetry gap.
4. Run one Caldera profile; record covered vs missed techniques in ATT&CK Navigator.

---

## Hands-on lab — one technique, end to end (purple)

**Goal.** Take a single ATT&CK technique from attack to validated detection to mitigation.

**Steps.**
1. Choose T1558.003 (Kerberoasting) in a lab AD (GOAD).
2. Execute it (Rubeus/impacket in-lab, or the Atomic test).
3. Confirm the telemetry exists (Event 4769, ticket encryption type).
4. Write/convert a detection (Sigma → your SIEM; see `../secure-engineering` detection discipline).
5. Validate: re-run, confirm alert + acceptable FP rate.
6. Mitigate: convert the account to gMSA, enforce AES, re-run — attack now fails.
7. Record in Navigator/VECTR: technique covered + mitigated.

**Verify.** You can show, for one technique: the attack works, the detection fires, the mitigation breaks the attack — with artifacts for each step.

Artifact: a `purple/T1558.003/` folder (attack notes, detection rule, mitigation change, Navigator layer).

---

## Tools used in this stage

| Tool | What | Install | Catches/Provides | Misses |
|---|---|---|---|---|
| Burp Suite | Manual web/API testing | app | injection, session, authZ logic | fully-automatic logic bugs |
| nuclei/httpx/subfinder/ffuf | Recon + known-CVE scanning | `go install` (ProjectDiscovery) | exposed panels, known CVEs | unknown logic flaws |
| BloodHound CE | AD/Entra attack-path graph | Docker | privilege paths to cut | non-AD lateral movement |
| Certipy / Locksmith | AD CS audit | pip/PS | ESC1–ESC16 misconfig | runtime abuse |
| Atomic Red Team | ATT&CK unit tests | `Install-Module invoke-atomicredteam` | telemetry/detection gaps | chained realism |
| MITRE Caldera | Adversary emulation | Docker/git | multi-step coverage | EDR-evasion realism |
| Stratus Red Team | Cloud attack emulation | `brew install stratus-red-team` | cloud detection gaps | on-prem |
| VECTR / ATT&CK Navigator | Track coverage | Docker/web | detection deltas over time | — |

---

## References

- OWASP WSTG — `https://owasp.org/www-project-web-security-testing-guide/`; API Security — `https://owasp.org/www-project-api-security/`
- PTES — `http://www.pentest-standard.org`; NIST SP 800-115 — `https://csrc.nist.gov/pubs/sp/800/115/final`
- ProjectDiscovery docs — `https://docs.projectdiscovery.io`; nuclei templates — `https://github.com/projectdiscovery/nuclei-templates`
- BloodHound — `https://bloodhound.specterops.io`; Certipy — `https://github.com/ly4k/Certipy`; Locksmith — `https://github.com/TrimarcJake/Locksmith`
- Atomic Red Team — `https://github.com/redcanaryco/atomic-red-team`; Caldera — `https://caldera.mitre.org`
- CTID Adversary Emulation Library — `https://github.com/center-for-threat-informed-defense/adversary_emulation_library`
- Stratus Red Team — `https://stratus-red-team.cloud`; VECTR — `https://vectr.io`
- MITRE ATT&CK v18 (Oct 2025) — `https://attack.mitre.org/resources/updates/updates-october-2025/`; Navigator — `https://mitre-attack.github.io/attack-navigator/`
- GOAD lab — `https://github.com/Orange-Cyberdefense/GOAD`; Ludus — `https://ludus.cloud`; OWASP Juice Shop — `https://owasp.org/www-project-juice-shop/`

---

## Connections

- **secure-engineering Stage 7** (harness) — probes/canaries are the same validate-your-controls idea for agents.
- **This track Stage 2** — AD CS/ESC maps back to PKI (Stage 6); AD attacks are identity attacks.
- **Detection engineering** (in the gap curriculum) — purple loop feeds the Sigma/ATT&CK coverage map.

---

## Self-check

1. What must a Rules of Engagement document contain?
2. Why is a scanner report not a pentest?
3. Write (in words) a Kerberoasting detection and its main false-positive source.
4. Difference between BAS and a pentest?
5. What does "coverage" actually mean in a purple program?
6. Name the mitigation that defeats Kerberoasting.

<details><summary>Answers</summary>

1. Authorization, scope (in/out), timing, data handling, and a stop/contact procedure. 2. Scanners find known issues; they can't reason about enterprise logic/authZ — a human testing WSTG does. 3. Alert on Event 4769 with RC4 (0x17) ticket encryption, especially bursts from one principal; FP source = legacy apps/accounts that still use RC4. 4. BAS safely runs techniques continuously to test detections; a pentest is a scoped human-led assessment of exploitability. 5. Techniques with validated detections on telemetry you collect — not rule count. 6. gMSA (auto-rotated strong passwords) + AES-only Kerberos.
</details>

---

## Lesson → / For future → / Automate it → / Watch out for → / Post-mortem →

- **Lesson →** offense is a means to better defense; every technique you learn should end in a detection and a removed attack path.
- **For future →** stand up a permanent lab (GOAD/Ludus + Juice Shop + kind); run quarterly purple sprints; track coverage in Navigator.
- **Automate it →** continuous ASM (`subfinder|httpx|nuclei`) failing CI on new criticals; Atomic tests in a scheduled detection-validation job.
- **Utility improvement →** `conda-helpers/security/asm/scan.py` (recon chain + diff + alert) and a `purple/` template folder (attack/detect/mitigate/record).
- **Watch out for →** unscoped tooling on production networks; and installing DFIR/offense tools (Velociraptor, C2) that attackers also abuse — alert on their unexpected presence.
- **Post-mortem →** for every red finding, ask: did we detect it? how fast? did we remove the path? File a detection + a mitigation, not just a report line.

---

**Docs →** Store at `GENERIC_GUIDES/security/senior-track/03-offensive-and-purple-team.md`.
**Next:** `04-enterprise-network-security.md`.
