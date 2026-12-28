---
type: Reference
title: 'Senior Security Engineer Gap Curriculum (2025–2026): Cloud, IaC, Kubernetes, Detection, DFIR, GRC, IAM, Purple Team, Network, Data, PKI/PQC, leadership'
description: The highest-leverage gaps for an AppSec-strong engineer becoming a Senior Security Engineer are identity-first cloud security (keyless federation everywhere), Kubernetes admission.
tags:
- tqr
- coding
- security
- gap-curriculum
status: stable
generated:
  by: process:tqr-import-pipeline
  at: '2026-11-14T21:20:00Z'
verified:
- by: human:maintainer
  at: '2026-11-14T21:20:00Z'
stale_after: '2027-05-14'
ccm_layer: L2
tqr_version: 2026.11.13
---

# Senior Security Engineer Gap Curriculum (2025–2026): Cloud, IaC, Kubernetes, Detection, DFIR, GRC, IAM, Purple Team, Network, Data, PKI/PQC, leadership

The highest-leverage gaps for an AppSec-strong engineer becoming a Senior Security Engineer are **identity-first cloud security (keyless federation everywhere), Kubernetes admission and runtime control, and detection-as-code connected to an IR loop**. Those are the areas where the 2025–2026 incidents landed: IngressNightmare, the runc escapes, the Trivy/GitHub Actions compromise, and the edge-device CVEs. GRC and PKI/PQC build on those three foundations. Each stage below follows your template (header → why → anti-pattern↔safe-pattern → lab → tools → sources → self-check) and can be split into its own guide file.

## TL;DR
- **Build in this order: identity, then platform, then detection.** First replace long-lived credentials with OIDC/workload-identity federation. Then enforce Pod Security Admission "restricted", signed-image admission and default-deny NetworkPolicies. Then ship Sigma rules through CI, mapped to MITRE ATT&CK v18 Detection Strategies. Ingress-NGINX was retired on March 24, 2026, and the November 2025 runc escapes hit every runc-based stack, so patch-and-retire hygiene is part of the job.\[1\]\[2\]
- **Use the current framework versions.** These are NIST CSF 2.0 (adds Govern), SP 800-61r3 (April 2025), SP 800-63-4 (July 2025: phishing-resistant option required at AAL2; syncable passkeys allowed at AAL2 but not AAL3), RFC 9700 OAuth BCP (January 2025), PCI DSS 4.0.1 (future-dated requirements mandatory since March 31, 2025) and NIST IR 8547 final (October 2026: RSA/ECC deprecated after 2030, disallowed after 2035).\[3\]\[4\]\[5\]
- **Your security tooling is attack surface.** In March 2026 attackers force-pushed 76 of 77 trivy-action tags to credential-stealing commits.\[6\]\[7\] Pin Actions by SHA and treat scanners as tier-0. For certifications, the best fit for your profile is AWS Security Specialty (SCS-C03) or CCSP, then GCIH, then CISSP; OSCP+ is optional.

---

## Key Findings: what changed in 2025–2026

| Area | Change | Date | Impact |
|---|---|---|---|
| IR | NIST SP 800-61r3 supersedes r2; IR becomes a CSF 2.0 Community Profile | Apr 3, 2025 | Map playbooks to GV/ID/PR/DE/RS/RC\[8\]\[9\] |
| Detection | ATT&CK v18: Detection Strategies + Analytics replace Detections/Data Sources | Oct 28, 2025 | Re-map coverage to Analytics\[10\]\[11\] |
| K8s | IngressNightmare CVE-2025-1974 (CVSS 9.8) | Mar 24, 2025 | Webhooks reachable only from API server\[12\] |
| K8s | Ingress-NGINX retired, repo read-only | Mar 24, 2026 | Migrate to Gateway API (ingress2gateway 1.0)\[2\]\[13\] |
| Containers | runc CVE-2025-31133/-52565/-52881 escapes | Nov 5, 2025 | runc ≥1.2.8/1.3.3/1.4.0-rc.3\[14\]\[15\] |
| K8s | User namespaces default-on (v1.33), GA (v1.36) | 2025/2026 | `hostUsers: false`\[16\]\[17\] |
| CI supply chain | Trivy, trivy-action, setup-trivy, kics-github-action compromised (TeamPCP) | Mar 19–23, 2026 | SHA-pin; rotate exposed secrets\[7\]\[18\] |
| IaC | tfsec folded into `trivy config`; Terrascan archived | 2023–2025 | Checkov + Trivy/KICS + Conftest\[19\]\[20\] |
| Identity | NIST SP 800-63-4 final | Jul 31, 2025 | SMS OTP no longer meets AAL2+\[5\]\[21\] |
| OAuth | RFC 9700 (BCP 240) | Jan 2025 | No implicit/ROPC; PKCE S256\[22\] |
| PKI | CA/B SC-081v3: 200 → 100 → 47-day certs | Mar 2026/2027/2029 | ACME automation mandatory\[23\] |
| PQC | NIST IR 8547 final; HQC selected (Mar 2025) | Oct 27, 2026 | Inventory RSA/ECC; hybrid ML-KEM\[24\] |
| PQC | CNSA 2.0 acquisition gate | Jan 1, 2027 | Vendor PQC roadmaps\[25\] |
| PCI | 6.4.3/11.6.1 e-skimming controls mandatory | Mar 31, 2025 | Script inventory + tamper detection\[26\] |
| WAF | ModSecurity → OWASP (Jan 2024); CRS 3.3.x EOL | 2024–2026 | CRS v4 on ModSecurity or Coraza\[27\]\[28\] |

---

## Stage 1 — Cloud Security (AWS/GCP/Azure)

**Header:** core · 3–4 weeks · Outcome: keyless federated access, CSPM baseline, cloud detection pipeline.

**Why it matters.** Most cloud breaches come from identity and configuration problems: leaked long-lived keys, over-broad roles, public storage and disabled logging. Under shared responsibility, you own identity, data, configuration and workload code. A senior engineer's job is to make secure configuration the default through guardrails.

| Anti-pattern | Safe pattern |
|---|---|
| `AWS_ACCESS_KEY_ID` as a CI secret | CI OIDC → `AssumeRoleWithWebIdentity`, trust pinned to repo + environment |
| IAM user keys on on-prem servers | **IAM Roles Anywhere** (X.509 from your private CA → temporary creds) |
| GCP service-account JSON keys | **Workload Identity Federation**; org policy `iam.disableServiceAccountKeyCreation` |
| Azure client secrets | **Managed Identities** / workload identity federation |
| `"Action":"*","Resource":"*"` | Access Analyzer policy generation / IAM Recommender, permission boundaries, SCPs/RCPs |
| One account for everything | Landing zone; separate log-archive account; SCP deny `cloudtrail:StopLogging`, `guardduty:DeleteDetector` |
| Public buckets/ACLs | S3 Block Public Access (org), ACLs disabled; GCS public access prevention; Azure `allowBlobPublicAccess=false` |
| One static app key | **Envelope encryption**: KMS data key (DEK) encrypts locally; store wrapped DEK; rotate KEK in KMS |
| Secrets in env/image | Secrets Manager / Secret Manager / Key Vault fetched at runtime via workload identity |
| IMDSv1 | IMDSv2 required, hop limit 1 for containers (blunts SSRF credential theft) |

**CSPM/CIEM/CWPP/CNAPP.** CSPM finds misconfigurations. CIEM analyses effective and unused permissions. CWPP protects running workloads. CNAPP is the converged product. Open-source tools cover CSPM well; for CWPP use Falco/Tetragon.

**Snippet — GitHub Actions → AWS without keys**
```yaml
permissions: { id-token: write, contents: read }
steps:
  - uses: aws-actions/configure-aws-credentials@<FULL_COMMIT_SHA>
    with: { role-to-assume: "arn:aws:iam::111122223333:role/gha-deploy-prod", aws-region: eu-west-1 }
```
```json
"StringEquals": {"token.actions.githubusercontent.com:aud": "sts.amazonaws.com",
                 "token.actions.githubusercontent.com:sub": "repo:myorg/myrepo:environment:prod"}
```
Anti-pattern: `StringLike "repo:myorg/*"`. With that condition, every repository in the org can assume prod.

**Lab.**
1. Run `pipx install prowler && prowler aws --compliance cis_3.0_aws --status FAIL`, using a role with only SecurityAudit + ViewOnlyAccess.\[29\]
2. Fix the top 5 findings in OpenTofu.
3. Replace a CI key with OIDC. Then set a wildcard `sub` and show that a second repo can assume the role.
4. Run `aws guardduty create-sample-findings` and route the findings via EventBridge.
5. Implement envelope encryption in Python (`kms.generate_data_key` + AES-GCM).

| Tool | What | Install | Catches | Misses |
|---|---|---|---|---|
| Prowler v5 | Multi-cloud CSPM, CIS/NIST/PCI/ISO mappings | `pipx install prowler` | Misconfig, compliance reports | Runtime threats, permission chains\[30\] |
| ScoutSuite | Multi-cloud audit report | `pipx install scoutsuite` | Snapshot misconfig | Continuous monitoring; less active |
| Steampipe/Powerpipe | SQL over cloud APIs + benchmarks | `brew install turbot/tap/steampipe` | Inventory, cross-account queries | Detection |
| Cloud Custodian | Policy-as-code + remediation | `pipx install c7n` | Enforces/auto-fixes | Only what you write; can be destructive |
| CloudSploit | Config scanner | git/npm | Baseline misconfig | Smaller community |
| GuardDuty / SCC / Defender + Sentinel | Managed threat detection | Console/IaC | Cred exfil, mining, anomalous APIs | App-logic abuse; needs routing |

**Sources.** AWS Security Pillar https://docs.aws.amazon.com/wellarchitected/latest/security-pillar/welcome.html · IAM Roles Anywhere https://docs.aws.amazon.com/rolesanywhere/latest/userguide/introduction.html · GitHub OIDC/AWS https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/configuring-openid-connect-in-amazon-web-services · GCP WIF https://cloud.google.com/iam/docs/workload-identity-federation · Azure managed identities https://learn.microsoft.com/en-us/entra/identity/managed-identities-azure-resources/overview · GCP Security framework https://cloud.google.com/architecture/framework/security · Azure WAF Security https://learn.microsoft.com/en-us/azure/well-architected/security/ · CIS Benchmarks https://www.cisecurity.org/cis-benchmarks · Prowler https://github.com/prowler-cloud/prowler

**Self-check.** Write a trust policy that lets only one repo's prod environment deploy. Why does envelope encryption make key rotation cheap? Name three SCPs every org needs. Which log shows a stolen session token being used from a new ASN?

---

## Stage 1b — Infrastructure-as-Code Security

**Header:** core · 1–2 weeks.

**Why it matters.** Cloud posture is decided in IaC, and state files routinely contain plaintext secrets.

**Licensing.** Terraform moved to the BSL in August 2023. **OpenTofu** is the MPL-2.0 fork under the Linux Foundation, and IBM completed its HashiCorp acquisition in 2025. OpenTofu (since 1.7) has **native client-side state and plan encryption** with PBKDF2, AWS/GCP KMS, Azure Key Vault, OpenBao or external key providers.\[31\]\[32\] Terraform does not have this.

| Anti-pattern | Safe pattern |
|---|---|
| Unencrypted state in a shared bucket | Versioned, locked, SSE-KMS backend **plus** OpenTofu `encryption {}` |
| Secrets in `.tf`/`tfvars` | Secrets manager; ephemeral resources / write-only attributes where supported |
| Floating module sources | Pinned versions; committed `.terraform.lock.hcl` hashed for all platforms |
| HCL-only scanning | Also scan plan JSON (resolves variables/modules) |
| Admin keys in CI | OIDC; read-only plan role, approval-gated apply role |
| Blanket `#checkov:skip` | Skip ID + justification + expiry, code-reviewed |

```hcl
terraform {
  encryption {
    key_provider "aws_kms" "main" { kms_key_id = "alias/opentofu-state", region = "eu-west-1", key_spec = "AES_256" }
    method "aes_gcm" "main" { keys = key_provider.aws_kms.main }
    state { method = method.aes_gcm.main }
    plan  { method = method.aes_gcm.main }
  }
}
```
To migrate existing state, add `method "unencrypted" "migrate" {}` as a `fallback` for one apply, then remove it.\[33\]

```rego
package main
import rego.v1
deny contains msg if {
  some r in input.resource_changes
  r.type == "aws_security_group_rule"
  "0.0.0.0/0" in r.change.after.cidr_blocks
  r.change.after.from_port <= 22
  msg := sprintf("%s opens SSH to the world", [r.address])
}
```
`tofu plan -out p && tofu show -json p > p.json && conftest test p.json`

**Lab.** Write a deliberately bad module and compare Checkov, `trivy config` and KICS on it. One practitioner comparison found that only Checkov flagged a wildcard admin IAM policy.\[20\] Add an org-specific Conftest rule and run it all in a SHA-pinned GitHub Action.

| Tool | What | Install | Catches | Misses |
|---|---|---|---|---|
| Checkov | Graph IaC scanner (TF, CFN, K8s, Helm, GHA) | `pipx install checkov` | Misconfig, cross-resource checks | Org logic without custom policies |
| Trivy `config` | tfsec successor; misconfig+vuln+secret | `brew install trivy` | tfsec check library (AVD IDs) | Some IAM semantics; verify binary provenance\[34\] |
| KICS | 2,000+ queries, many formats | Docker | Broad coverage | Its Action was compromised Mar 23, 2026 — pin SHA\[18\] |
| Conftest/OPA | Rego on any JSON/YAML | `brew install conftest` | Your rules on plan JSON | Anything unwritten |
| tfsec / Terrascan | Legacy / archived | — | — | Do not adopt\[20\] |

**Sources.** OpenTofu encryption https://opentofu.org/docs/language/state/encryption/ · tfsec→Trivy https://github.com/aquasecurity/tfsec · Checkov https://www.checkov.io · OPA https://www.openpolicyagent.org/docs · Conftest https://www.conftest.dev · Aqua Trivy advisory https://www.aquasec.com/blog/trivy-supply-chain-attack-what-you-need-to-know/

**Self-check.** Why is plan-JSON scanning more accurate than HCL scanning? What does the lock file not protect against? How would you prove that state is encrypted client-side?

---

## Stage 2 — Kubernetes & Cloud-Native Security

**Header:** core/advanced · 3–4 weeks.

**Why it matters.** Kubernetes concentrates privilege in the API server, admission webhooks, node agents and controllers. Compromising one of those privileged components usually compromises the whole cluster. The 4C model (Cloud → Cluster → Container → Code) means each layer is only as secure as the layer outside it.

**Incidents to teach from.**
- **IngressNightmare (CVE-2025-1974 plus CVE-2025-1097/1098/24514/24513).** Reported Dec 31, 2024 and disclosed Mar 24, 2025.\[12\]\[35\] Anyone on the pod network could reach the ingress-nginx admission webhook, inject NGINX config and get code execution during `nginx -t` in a pod that could read all cluster Secrets.\[36\]\[37\] Fixed in 1.11.5/1.12.1.\[12\] **Lesson:** admission webhooks are tier-0 and must be network-restricted.
- **Retirement.** The Kubernetes Steering and Security Response Committees warned that "choosing to remain with Ingress NGINX after its retirement leaves you and your users vulnerable to attack", calling it critical infrastructure for "about half of cloud native environments".\[38\] Check with `kubectl get pods -A --selector app.kubernetes.io/name=ingress-nginx`.
- **runc escapes (Nov 5, 2025).** CVE-2025-31133 (maskedPaths `/dev/null` symlink race), CVE-2025-52565 (`/dev/console` mount race) and CVE-2025-52881 (procfs write redirection).\[14\]\[39\] They affect Docker, containerd, CRI-O and managed Kubernetes.\[1\] Exploitation needs a malicious image or mount config, so **admission control on images** is the key compensating control.\[39\]\[40\]
- **NVIDIAScape (CVE-2025-23266, July 2025).** A container escape on GPU nodes running the NVIDIA Container Toolkit.

| Anti-pattern | Safe pattern |
|---|---|
| No pod policy | PSA: `pod-security.kubernetes.io/enforce: restricted` per namespace |
| Root in container = root on host | `runAsNonRoot`, drop ALL caps, read-only rootfs, `seccompProfile: RuntimeDefault`, **`hostUsers: false`** (containerd ≥2.0/CRI-O ≥1.30, runc ≥1.2)\[41\]\[42\] |
| `cluster-admin` for CI/humans | Namespaced Roles; audit `escalate`, `bind`, `impersonate`, `pods/exec`, `get secrets`, `nodes/proxy` |
| Flat pod network | Default-deny ingress+egress, then allow-list (Cilium/Calico FQDN egress) |
| Any image | Kyverno `verifyImages` / Sigstore policy-controller with keyless cosign + digest pinning |
| Secrets in Git | External Secrets Operator, Sealed Secrets, or Secrets Store CSI; KMS v2 etcd encryption |
| Auto-mounted SA tokens | `automountServiceAccountToken: false`; IRSA/EKS Pod Identity, GKE/AKS workload identity |
| Simple checks via webhooks | Native **ValidatingAdmissionPolicy (CEL)** — no network-reachable webhook |

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata: { name: default-deny-all, namespace: app }
spec: { podSelector: {}, policyTypes: [Ingress, Egress] }
```
```yaml
apiVersion: kyverno.io/v1
kind: ClusterPolicy
metadata: { name: verify-signed-images }
spec:
  validationFailureAction: Enforce
  rules:
  - name: require-cosign-keyless
    match: { any: [ { resources: { kinds: [Pod] } } ] }
    verifyImages:
    - imageReferences: ["ghcr.io/myorg/*"]
      mutateDigest: true
      attestors:
      - entries:
        - keyless:
            issuer: https://token.actions.githubusercontent.com
            subject: "https://github.com/myorg/*/.github/workflows/release.yml@refs/heads/main"
```

**Runtime and mesh.** Falco (CNCF graduated) raises syscall/eBPF alerts, and experimental rules exist for the runc symlink technique.\[43\] Tetragon adds **in-kernel enforcement** (it can SIGKILL on a policy match). Istio (sidecar/ambient) and Linkerd provide automatic mTLS with SPIFFE-style identities. Without AuthorizationPolicies, though, every workload in the mesh is still trusted.

**Lab.** Use `kind` with Cilium:
1. Run `kube-bench`, `kubescape scan framework nsa,mitre`, `trivy k8s --report summary` and `polaris audit`.
2. Enforce PSA restricted and record what breaks.
3. Add default-deny and verify with `kubectl exec ... curl`.
4. Show Kyverno rejecting an unsigned image.
5. Trigger Falco's shell-in-container rule.
6. In the lab only, deploy ingress-nginx 1.11.4 and confirm the nuclei CVE-2025-1974 template flags it. Then replace it with a Gateway API controller.

| Tool | What | Catches | Misses |
|---|---|---|---|
| kube-bench | CIS K8s Benchmark (Job) | Node/control-plane drift | RBAC semantics; managed control planes |
| Kubescape (`brew install kubescape`) | NSA/MITRE/CIS posture, RBAC | Broad posture | Runtime |
| Trivy k8s | Vuln/misconfig/secret | Image CVEs | Behavior |
| Polaris | Workload best practice + admission | Missing securityContext/limits | Network/RBAC depth |
| kube-hunter | Legacy probing | — | No longer actively maintained |
| Kyverno / Gatekeeper | Admission policy (YAML/Rego) | Non-compliant/unsigned | Node-level bypass |
| Falco / Tetragon | eBPF detect / enforce | Shells, escapes in progress | Abuse via legitimate API calls |

**Sources.** PSS https://kubernetes.io/docs/concepts/security/pod-security-standards/ · RBAC good practices https://kubernetes.io/docs/concepts/security/rbac-good-practices/ · userns https://kubernetes.io/blog/2025/04/25/userns-enabled-by-default/ · Ingress NGINX statement https://www.kubernetes.io/blog/2026/01/29/ingress-nginx-statement/ · retirement https://kubernetes.io/blog/2025/11/11/ingress-nginx-retirement/ · IngressNightmare https://www.wiz.io/blog/ingress-nginx-kubernetes-vulnerabilities · runc (CNCF) https://www.cncf.io/blog/2025/11/28/runc-container-breakout-vulnerabilities-a-technical-overview/ · CIS K8s https://www.cisecurity.org/benchmark/kubernetes · Kyverno https://kyverno.io/docs/writing-policies/verify-images/ · Falco https://falco.org/docs/ · Tetragon https://tetragon.io/docs/

**Self-check.** Which single NetworkPolicy would have blunted IngressNightmare? Which RBAC verbs are effectively cluster-admin? What does `hostUsers: false` change after a runc escape?

---

## Stage 3 — Detection Engineering & Threat Hunting

**Header:** core · 3–4 weeks · Outcome: Sigma-in-Git → CI → SIEM, ATT&CK-mapped and validated coverage.

**Why it matters.** Detection-as-code applies your existing software engineering practice (review, tests, CI) to a field that is still largely managed by clicking in consoles.

**Models.**
- **Pyramid of Pain.** Hashes and IPs are trivial for attackers to change; TTPs are hard. Prioritise behavioural detections.
- **ATT&CK v18 (Oct 28, 2025).** Enterprise has 14 tactics, 216 techniques, 475 sub-techniques, **691 Detection Strategies and 1,739 Analytics**. Data Sources are deprecated.\[11\] Map each rule to a technique and to an Analytic.
- **Lifecycle.** Hypothesis → telemetry check → Sigma rule → unit test → convert → deploy → measure FP rate and health → tune or retire.

| Anti-pattern | Safe pattern |
|---|---|
| Rules edited in SIEM UI | Sigma in Git, PR review, `sigma check`, CI conversion, API deploy |
| IOC-only feeds | TTP behavioral rules mapped to Analytics |
| Coverage = rule count | Coverage = techniques with Atomic-validated detections on telemetry you collect |
| Collect everything raw | Normalize (ECS/OCSF/ASIM) via Vector/Cribl/Logstash |

```bash
pipx install sigma-cli
sigma plugin install splunk      # or elasticsearch, kusto, opensearch
sigma check rules/
sigma convert -t splunk -p splunk_windows rules/windows/process_creation/
```
For Python CI tests, use pySigma directly (`SigmaCollection.from_yaml`, `SplunkBackend().convert`).\[44\]

**YARA / YARA-X.** Use YARA for content matching on files and memory. VirusTotal's Rust rewrite, YARA-X, is the forward path (`yr check` for compatibility).

**Hunting.** Use a hypothesis-driven, TTP-based loop. **Velociraptor** runs fleet-wide VQL hunts. **osquery** gives SQL over host state (`SELECT * FROM processes WHERE on_disk = 0;`). In August 2025 the Sophos Counter Threat Unit found an attacker who installed Velociraptor and used it to launch a VS Code tunnel to C2. Sophos advised treating this tradecraft "as a precursor to ransomware". Cisco Talos later reported ransomware actors using the vulnerable Velociraptor v0.73.4.0 (CVE-2025-6264, fixed in ≥0.73.5). Alert on unexpected DFIR agents.

**SIEM.** For learning, use Wazuh, Elastic Security or OpenSearch Security Analytics (which runs Sigma natively). Enterprise options are Splunk ES and Microsoft Sentinel. Learn both SPL and KQL.

**Lab.**
1. Set up Elastic or Wazuh with a Windows VM running Sysmon and a Linux VM running auditd.
2. Run `Invoke-AtomicTest T1003.001` and `T1059.001`.
3. Write Sigma rules and convert them in GitHub Actions.
4. Re-run the atomics and record coverage in ATT&CK Navigator.

| Tool | What | Install | Catches | Misses |
|---|---|---|---|---|
| sigma-cli/pySigma | Lint + convert | `pipx install sigma-cli` | Portable logic | Bad field mappings |
| YARA / YARA-X | File/memory patterns | `brew install yara` / `cargo install yara-x-cli` | Known families | Novel/packed/fileless |
| Wazuh / Elastic | OSS SIEM/XDR | Docker | Host events, prebuilt rules | Commercial scale |
| Velociraptor / osquery | Hunting | Binary / brew | Fleet artifacts, state | Prevention |
| Atomic Red Team | ATT&CK tests | `Install-Module invoke-atomicredteam` | Telemetry gaps | Chained behavior |

**Sources.** ATT&CK v18 https://attack.mitre.org/resources/updates/updates-october-2025/ · Sigma https://sigmahq.io/docs/guide/getting-started.html · pipelines https://sigmahq.io/docs/digging-deeper/pipelines.html · YARA-X https://virustotal.github.io/yara-x/ · Velociraptor https://docs.velociraptor.app · osquery https://osquery.readthedocs.io · Atomic Red Team https://github.com/redcanaryco/atomic-red-team · Elastic rules https://github.com/elastic/detection-rules

**Self-check.** Convert one rule to SPL and KQL and explain the field differences. How do you prove that a rule works?

---

## Stage 4 — Incident Response & DFIR

**Header:** core · 3 weeks · Outcome: CSF-mapped IR plan, three playbooks, a triage kit, one tabletop.

**What changed.** NIST SP 800-61r3 (Apr 3, 2025) supersedes the 2012 r2 and spreads IR across **all six CSF 2.0 Functions**.\[9\]\[45\] Govern, Identify and Protect are preparation; Detect, Respond and Recover are the response; lessons learned feed back into risk management.\[46\] Keep SANS PICERL as the operational checklist and use CSF IDs (DE.CM, DE.AE, RS.AN, RS.MI, RC.RP) as the governance map.\[8\]

| Anti-pattern | Safe pattern |
|---|---|
| IR plan PDF nobody read | Playbooks in Git: trigger, authority, actions, evidence, escalation, comms templates |
| Reimage first | Triage capture first (order of volatility), then contain |
| Host's own tools | Trusted tools; collect via Velociraptor/KAPE/UAC to external storage |
| No custody record | Chain of custody + SHA-256 per artifact |
| Rotate "the" key | Rotate everything the compromised identity could reach; hunt for old-credential use |
| Ad-hoc cloud access | Pre-provisioned forensic role/account, snapshot runbook, ≥1-year log retention |

**Playbook: CI credential leak (Trivy pattern).**
1. Define the window (trivy-action compromise ran from about 17:43 UTC on 2026-03-19 to 05:40 UTC on 2026-03-20).\[47\]\[48\]
2. List the secrets the affected workflows could access.
3. Revoke and rotate them.
4. Query CloudTrail/audit logs for those identities since the window opened.
5. Check for exfiltration indicators, such as an unexpected `tpcp-docs` repository.\[49\]
6. Pin to safe SHAs.
7. Run a post-incident review.

**Forensics.**
- **Memory:** Volatility 3 (`vol -f mem.raw windows.pslist`, `windows.malfind`); acquire with WinPmem, AVML or LiME.
- **Disk:** Sleuth Kit/Autopsy (`fls -r -m / img.dd > body; mactime -b body`).
- **Timeline:** Plaso (`log2timeline.py --storage-file case.plaso img.dd; psort.py -o l2tcsv case.plaso`) with Timesketch.
- **Cloud:** disk snapshots, control-plane logs, flow logs and IdP sign-ins. In SaaS incidents the IdP is the primary crime scene.

**Tabletop.** Run 90 minutes with injects every 15 minutes. Measure time to detect, decide, contain and achieve validated recovery.\[46\] CISA publishes free CTEP packages.

| Tool | What | Catches | Misses |
|---|---|---|---|
| Volatility 3 (`pipx install volatility3`) | Memory analysis | Injection, hidden procs | Acquisition; symbol gaps |
| Sleuth Kit/Autopsy | Disk forensics | Deleted files, MAC times | Encrypted volumes |
| Plaso/Timesketch | Super-timelines | Cross-artifact sequence | Speed on huge images |
| Velociraptor/KAPE/UAC | Triage collection | Fast targeted artifacts | Full-disk fidelity |

**Sources.** SP 800-61r3 https://csrc.nist.gov/pubs/sp/800/61/r3/final · NIST IR project https://csrc.nist.gov/projects/incident-response · SP 800-86 https://csrc.nist.gov/pubs/sp/800/86/final · CISA playbooks https://www.cisa.gov/resources-tools/resources/federal-government-cybersecurity-incident-and-vulnerability-response-playbooks · CISA CTEP https://www.cisa.gov/resources-tools/services/cisa-tabletop-exercise-packages · ENISA https://www.enisa.europa.eu/topics/incident-response · Volatility https://volatility3.readthedocs.io · Plaso https://plaso.readthedocs.io · Microsoft Trivy guidance https://www.microsoft.com/en-us/security/blog/2026/03/24/detecting-investigating-defending-against-trivy-supply-chain-compromise/

**Self-check.** Map the six CSF Functions to IR artifacts. What is the order of volatility? What evidence do you lose by reimaging first?

---

## Stage 5 — GRC, Compliance & Program Maturity (engineer's view)

**Header:** core · 2–3 weeks · Outcome: technical controls mapped to CSF/800-53/ISO/SOC 2 with automated evidence.

**Why it matters.** At senior level you turn frameworks into pipelines. Auditors need evidence, and engineers can generate it continuously.

- **NIST CSF 2.0 (Feb 2024).** Govern (new), Identify, Protect, Detect, Respond, Recover. Govern includes supply-chain risk management (GV.SC). Use current and target Organizational Profiles as your roadmap.
- **SP 800-53 Rev 5.** 20 control families. The engineering-heavy ones are AC, AU, CM, IA, SC, SI, SA and SR. Baselines are in 800-53B; machine-readable versions are in **OSCAL**.
- **ISO/IEC 27001:2022.** Clauses 4–10 plus **93 Annex A controls in 4 themes**. New controls include threat intelligence, cloud services, data masking, DLP, monitoring and secure coding. The 2013 transition ended Oct 31, 2025.
- **SOC 2.** Trust Services Criteria (Security/CC1–CC9 plus Availability, Processing Integrity, Confidentiality, Privacy). Type I tests design at a point in time; Type II tests operating effectiveness over a period.
- **PCI DSS 4.0.1.** All 51 future-dated requirements have been mandatory since Mar 31, 2025, including **6.4.3** (payment-page script authorization/integrity) and **11.6.1** (tamper detection). SAQ A merchants instead confirm their site is "not susceptible to attacks from scripts". The underlying requirements still exist.\[50\]\[51\]
- **CIS Controls v8.1.** 18 controls with IG1–IG3 and a Govern mapping. IG1 is your first 90 days.
- **SAMM 2 vs BSIMM.** SAMM is prescriptive self-assessment (5 functions × 3 practices); use it to set targets. BSIMM describes what real firms do; use it to benchmark.
- **FAIR.** Risk = Loss Event Frequency × Loss Magnitude, estimated as ranges with Monte Carlo.
- **EU.** NIS2, DORA (from Jan 17, 2025) and the **Cyber Resilience Act**. CRA reporting obligations apply from Sept 11, 2026 and full application is in Dec 2027. CRA "open-source steward" provisions affect packaging maintainers.

| Anti-pattern | Safe pattern |
|---|---|
| Audit screenshots | Compliance-as-code: Prowler/Steampipe outputs, CI attestations, OSCAL as evidence |
| Duplicate controls per framework | One common control set, crosswalked via NIST OLIR/CPRT |
| High/Med/Low risk | FAIR ranges for top risks |
| Untestable policies | Each statement has a measurable check |

**Lab.**
1. Run `prowler aws --compliance iso27001_2022_aws` and export OCSF JSON.
2. Map failing checks to CSF 2.0 in Python.
3. Do a SAMM assessment of your packaging workflow.
4. Do a FAIR Monte Carlo (`numpy`) for "malicious package published under our name".

**Tools.** Prowler/Powerpipe (evidence), Compliance Trestle (OSCAL), CISO Assistant (open-source GRC), `pyfair`. None of these judges whether a control is *effective*; that takes testing and incident data.

**Sources.** CSF 2.0 https://www.nist.gov/cyberframework · 800-53r5 https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final · OSCAL https://pages.nist.gov/OSCAL/ · ISO 27001 https://www.iso.org/standard/27001 · PCI SAQ A update https://blog.pcisecuritystandards.org/important-updates-announced-for-merchants-validating-to-self-assessment-questionnaire-a · CIS v8.1 https://www.cisecurity.org/controls/v8-1 · SAMM https://owaspsamm.org · BSIMM https://www.blackduck.com/resources/analyst-reports/bsimm.html · FAIR https://www.fairinstitute.org · CRA https://digital-strategy.ec.europa.eu/en/policies/cyber-resilience-act

**Self-check.** What does Govern add? Explain SOC 2 Type I vs Type II. Why do 6.4.3/11.6.1 still matter to SAQ A merchants?

---

## Stage 6 — IAM, AuthN/AuthZ & Zero Trust

**Header:** core/advanced · 3–4 weeks.

**Why it matters.** Identity is the perimeter. Recent examples include OAuth refresh-token theft through SaaS integrations: Google Threat Intelligence Group attributes to UNC6395 the abuse of Salesloft Drift OAuth access and refresh tokens, which exfiltrated Salesforce data from Aug 8 to at least Aug 18, 2025. Others are Entra ID's cross-tenant actor-token flaw CVE-2025-55241 (Sept 2025) and ruby-saml parser differentials CVE-2025-25291/25292 (March 2025).

**Zero Trust.** NIST SP 800-207 defines a Policy Engine/Administrator (PDP) and Policy Enforcement Points, with per-session, context-based least privilege and no implicit network trust. **CISA ZTMM 2.0** has five pillars (Identity, Devices, Networks, Applications & Workloads, Data), three cross-cutting capabilities, and four stages from Traditional to Optimal.

**OAuth/OIDC (RFC 9700, Jan 2025; folded into OAuth 2.1).**
- Use Authorization Code + **PKCE S256**. Public clients MUST use it; confidential clients SHOULD.\[52\]
- No implicit grant and no ROPC.\[22\]\[53\]
- Match redirect URIs exactly.\[52\]
- Issue audience-restricted, short-lived access tokens.
- Rotate refresh tokens or sender-constrain them (DPoP RFC 9449 / mTLS RFC 8705).\[52\]
- Return `iss` (RFC 9207) to defeat mix-up attacks.\[22\]
- Validate OIDC ID tokens (`iss`, `aud`, `exp`, `nonce`) and never use them as API access tokens.
- Common bugs: loose redirects, missing state/PKCE, JWT `alg=none` or RS/HS confusion, unchecked `aud`, tokens in logs, over-scoped consents, SAML signature wrapping.

| Anti-pattern | Safe pattern |
|---|---|
| SMS/TOTP/push as strong MFA | FIDO2/WebAuthn passkeys or PIV; SP 800-63-4: AAL2 must offer phishing-resistant; AAL3 needs non-exportable keys (no synced passkeys)\[4\]\[5\] |
| Static DB passwords | Vault/OpenBao **dynamic secrets** with leases; **transit** for encryption-as-a-service |
| Service API keys | **SPIFFE/SPIRE** attested, auto-rotated SVIDs |
| Standing admin | PAM + **JIT** (Entra PIM, AWS TEAM, Teleport, SSH CA) |
| `if user.is_admin` everywhere | RBAC → ABAC → ReBAC: **OpenFGA/SpiceDB** (Zanzibar), **Cedar** or **OPA** |
| Accept any IdP JWT | Pin issuer/JWKS, `alg` allow-list, `aud`, `exp`, ≤60 s skew |

**Vault vs OpenBao.** Vault has been BSL since 2023. **OpenBao** is the MPL-2.0 Linux Foundation fork with an API-compatible core.

**Lab.**
1. Build a Keycloak + `authlib` client using Auth Code + PKCE.
2. Attack it with redirect-prefix tricks, replay without the verifier and `alg=none`, then fix each issue.
3. Add a passkey with `py_webauthn`.
4. Run OpenBao dev mode with dynamic Postgres credentials and transit.
5. Model folder-editor inheritance in OpenFGA.

| Tool | What | Catches/Provides | Misses |
|---|---|---|---|
| Keycloak | OSS IdP | Realistic OIDC/SAML flows | Prod hardening |
| OpenBao/Vault | Secrets, PKI, transit | Removes static secrets | Unseal ceremony, policy sprawl |
| SPIRE | Workload identity | Attested identities | Apps must use SVIDs |
| OpenFGA/SpiceDB, Cedar/OPA | AuthZ engines | Fine-grained policy | Each other's strengths |
| jwt_tool, SAML Raider | Token testing | JWT/SAML misvalidation | Consent logic |

**Sources.** SP 800-207 https://csrc.nist.gov/pubs/sp/800/207/final · ZTMM 2.0 https://www.cisa.gov/zero-trust-maturity-model · SP 800-63-4 https://pages.nist.gov/800-63-4 · RFC 9700 https://www.rfc-editor.org/info/rfc9700/ · DPoP https://www.rfc-editor.org/rfc/rfc9449 · OIDC Core https://openid.net/specs/openid-connect-core-1_0.html · Zanzibar https://research.google/pubs/zanzibar-googles-consistent-global-authorization-system/ · OpenFGA https://openfga.dev/docs · Cedar https://docs.cedarpolicy.com · SPIFFE https://spiffe.io/docs/latest/ · OpenBao https://openbao.org/docs/ · CISA phishing-resistant MFA https://www.cisa.gov/resources-tools/resources/implementing-phishing-resistant-mfa

**Self-check.** Why doesn't PKCE authenticate the client? Why are synced passkeys excluded from AAL3? When would you choose ReBAC over ABAC?

---

## Stage 7 — Offensive Security / Purple Team (defender-oriented)

**Header:** intermediate · 3 weeks · **Rule zero: written authorization and scope before any testing.**

**Why it matters.** You can't validate detections for attacks you don't understand. Purple teaming turns offensive knowledge into measured detection coverage.

**Methodology.** Use the OWASP **WSTG** (v4.2 stable plus the maintained "latest" version) as the checklist backbone, alongside PTES and NIST SP 800-115. For APIs, test BOLA/BFLA with two accounts.

**Recon toolkit.** `subfinder -d example.com | httpx -title -tech-detect | nuclei -severity high,critical`, plus `ffuf`, Amass and Burp Suite. Defender use: run the same chain weekly against your own external attack surface and fail CI on new critical findings.

**Active Directory (defensive view).**
- **BloodHound CE** graphs attack paths so defenders can remove them.
- **Kerberoasting (T1558.003):** detect via Event 4769 with RC4 (0x17) tickets. Mitigate with gMSAs and AES-only.
- **Responder/LLMNR poisoning (T1557.001):** disable LLMNR/NBT-NS and enforce SMB signing.
- **AD CS ESC1–ESC16:** audit with Certipy/Locksmith.

**Adversary emulation.** Atomic Red Team gives unit tests. **MITRE Caldera** runs multi-step profiles. The CTID Emulation Library has full plans. Prelude has shifted to a commercial product. The loop is: technique → run → check telemetry/detection → fix → re-run → record in Navigator/VECTR.

| Anti-pattern | Safe pattern |
|---|---|
| Annual pentest PDF | Continuous purple sprints with detection deltas |
| Scanner output = pentest | Manual authZ/logic testing per WSTG |
| Testing prod without RoE | Signed RoE, scope, timing, stop contact |

| Tool | Catches | Misses |
|---|---|---|
| Burp Suite | Injection, session, manual authZ | Logic without a human |
| nuclei/httpx/subfinder/ffuf (`go install`) | Known CVEs (e.g., CVE-2025-1974 template), exposed panels | Unknown logic bugs |
| BloodHound CE | AD/Entra privilege paths | Non-AD lateral movement |
| Caldera / Atomic Red Team | Chains / telemetry gaps | EDR-evasion realism |

**Sources.** WSTG https://owasp.org/www-project-web-security-testing-guide/ · API Security https://owasp.org/www-project-api-security/ · SP 800-115 https://csrc.nist.gov/pubs/sp/800/115/final · ProjectDiscovery https://docs.projectdiscovery.io · BloodHound https://bloodhound.specterops.io · Caldera https://caldera.mitre.org · CTID library https://github.com/center-for-threat-informed-defense/adversary_emulation_library

**Self-check.** Write a Kerberoasting detection and list its false-positive sources. What is the difference between BAS and a pentest? What must an RoE contain?

---

## Stage 8 — Enterprise Network & Infrastructure Security

**Header:** intermediate · 2–3 weeks.

**Why it matters.** Edge devices were a fast-growing initial-access target in 2025, though not the top one. Verizon's 2025 DBIR found that edge devices and VPNs made up 22% of vulnerability-exploitation targets, almost eight times the 3% in the previous report. Only about 54% of those vulnerabilities were fully remediated, with a median of 32 days, and credential abuse remained the most common initial-access vector. Examples: Ivanti Connect Secure CVE-2025-0282 (January), Citrix "CitrixBleed 2" CVE-2025-5777 (June), and Cisco ASA/FTD CVE-2025-20333/20362, which led to CISA Emergency Directive 25-03 (September). Segmentation and egress control limit the blast radius once one of these is breached.

| Anti-pattern | Safe pattern |
|---|---|
| VPN = full LAN | **ZTNA** per-app (identity + posture); microsegmentation |
| Allow-all egress | Default-deny egress via proxy with FQDN allow-lists; DNS only via your resolvers |
| Internet-exposed management | Isolated mgmt plane; hours-level patch SLA for KEV edge CVEs; off-box logs |
| No east-west visibility | **Zeek** (conn/dns/ssl/JA4 logs) + **Suricata** (ET Open) on mirrors |
| WAF stuck in detect | **OWASP CRS v4** on ModSecurity or **Coraza** (100% CRS v4 test pass): PL1 detect → tune → block\[27\] |
| Plain DNS | Protective DNS/RPZ sinkhole; DoT/DoH to your resolvers; block rogue DoH; DNSSEC sign + validate |
| Inspect all TLS | Selective inspection; the inspection CA becomes a high-value target |

**Other concepts.** WireGuard uses Noise IK, Curve25519 and ChaCha20-Poly1305, but has no user identity and no native PQC; use its PSK or Rosenpass as a hybrid. SASE = SD-WAN + SWG + CASB + ZTNA + FWaaS. For DDoS, absorb volumetric attacks upstream (CDN/anycast) and hide origin IPs.

**Lab.**
1. Build three VLANs with default-deny between them (OPNsense or nftables).
2. Run Security Onion or Suricata + Zeek on a mirror port.
3. Put Coraza/Caddy + CRS v4 in front of Juice Shop, send SQLi, read the anomaly score and tune an exclusion.
4. Set up an Unbound RPZ sinkhole and observe it in Zeek `dns.log`.

| Tool | Catches | Misses |
|---|---|---|
| Suricata | Known exploits, policy violations | Encrypted payloads, novel attacks |
| Zeek | Rich hunt metadata | Not a blocker |
| ModSecurity/Coraza + CRS v4 | Generic injection/XSS/RCE | enterprise logic, authZ |
| Unbound/BIND RPZ | Known-bad domains | Direct-IP C2, DoH bypass |

**Sources.** SP 800-41r1 https://csrc.nist.gov/pubs/sp/800/41/r1/final · SP 800-81-2 https://csrc.nist.gov/pubs/sp/800/81/2/final · CRS https://coreruleset.org · CRS engines https://coreruleset.org/docs/1-getting-started/1-4-engine_integration_options/ · Coraza https://github.com/corazawaf/coraza · Suricata https://docs.suricata.io · Zeek https://docs.zeek.org · CISA Protective DNS https://www.cisa.gov/resources-tools/services/protective-domain-name-system-dns-resolver · WireGuard https://www.wireguard.com/papers/wireguard.pdf · KEV https://www.cisa.gov/known-exploited-vulnerabilities-catalog

**Self-check.** Explain CRS anomaly scoring and paranoia levels. Which architectural control limits the damage from a compromised edge appliance?

---

## Stage 9 — Data Security & Privacy Engineering

**Header:** intermediate · 2 weeks.

**Why it matters.** Regulators and attackers both target the data itself. Minimisation, deletion and de-identification reduce both regulatory and breach exposure.

| Anti-pattern | Safe pattern |
|---|---|
| Unknown PII locations | Discovery (Macie, GCP Sensitive Data Protection, Purview, **Presidio**) tied to GDPR Art. 30 records |
| Disk encryption = done | Layered: disk/TDE + **field-level envelope** encryption, keys in KMS/HSM |
| One key for all tenants | Per-tenant DEKs → **crypto-shredding** (erases backups too) |
| Encrypt PANs everywhere | **Tokenization** (vault or FPE, SP 800-38G) shrinks PCI scope |
| App-only tenant filters | Postgres **RLS** (`CREATE POLICY ... USING (tenant_id = current_setting('app.tenant')::uuid)`, `FORCE ROW LEVEL SECURITY`) |
| "Anonymized" = names removed | k-anonymity/l-diversity checks or **differential privacy** (OpenDP; NIST SP 800-226) |
| DSAR by grep | Subject-indexed data map; automated export/erasure incl. logs and backup expiry |
| `rm` for disposal | NIST SP 800-88 Clear/Purge/Destroy; crypto-erase for SSDs |

**BYOK vs HYOK.** With BYOK the provider's KMS still holds and uses the key. HYOK/external key managers (AWS XKS, Google Cloud EKM, Azure Double Key Encryption) keep the key outside the provider, at a cost in availability and latency.

**Lab.**
1. Run Presidio over fake PII.
2. Implement per-tenant envelope encryption plus crypto-shredding.
3. Prove that Postgres RLS blocks a buggy cross-tenant query.
4. Release OpenDP counts at ε=1 vs ε=0.1 and compare the error.

**Tools.** Presidio (`pip install presidio-analyzer`; misses context-dependent and non-English PII without tuning), OpenDP (privacy-budget accounting is on you), ARX (k-anonymity), and cloud DLP (finds structured patterns, weaker on free text and images).

**Sources.** NIST Privacy Framework https://www.nist.gov/privacy-framework · SP 800-226 https://csrc.nist.gov/pubs/sp/800/226/final · SP 800-88 https://csrc.nist.gov/pubs/sp/800/88/r1/final · SP 800-38G https://csrc.nist.gov/pubs/sp/800/38/g/upd1/final · SP 800-57 https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final · GDPR https://eur-lex.europa.eu/eli/reg/2016/679/oj · Postgres RLS https://www.postgresql.org/docs/current/ddl-rowsecurity.html · Presidio https://microsoft.github.io/presidio/ · OpenDP https://docs.opendp.org

**Self-check.** When is tokenization better than encryption? Why does crypto-shredding solve deletion from backups?

---

## Stage 10 — PKI, Key Management & Post-Quantum

**Header:** advanced · 2–3 weeks.

**Certificate lifecycle.**
- **CA/B SC-081v3** sets maximum public TLS validity to **200 days from Mar 15, 2026**, **100 days from Mar 15, 2027** and **47 days from Mar 15, 2029**, when domain-validation reuse drops to 10 days.\[54\]
- Automate with **ACME (RFC 8555)** plus ARI: certbot/lego/Caddy for public certs and **cert-manager** in Kubernetes.
- For a private CA, use **step-ca** or OpenBao/Vault PKI: offline root, name-constrained intermediates, leaf certs that live hours to days, SSH certificates.
- Monitor Certificate Transparency (crt.sh, Cert Spotter).
- Revocation is moving toward CRLs plus short lifetimes; Let's Encrypt ended OCSP in 2025.

**Key management (SP 800-57).** Covers generation in FIPS 140-3 HSM/KMS, single-purpose keys, cryptoperiods, backup, revocation and destruction. Root key ceremonies need dual control and split knowledge.

**Post-quantum.**
- **Standards:** FIPS 203 ML-KEM, FIPS 204 ML-DSA and FIPS 205 SLH-DSA were finalized Aug 13, 2024. FN-DSA (FIPS 206) is in draft. **HQC** was selected as the backup KEM in March 2025.\[55\]
- **NIST IR 8547 final (Oct 27, 2026):** RSA, ECDSA, EdDSA, DH and ECDH are **deprecated after 2030 at all strengths and disallowed after 2035**. This is tighter than the draft, which spared ≥128-bit signatures from the 2030 step.\[56\]\[57\]
- **CNSA 2.0** (for National Security Systems, NSS): new acquisitions must be CNSA 2.0-compliant from **Jan 1, 2027**; non-supporting equipment is phased out by Dec 31, 2030; use is mandated by Dec 31, 2031. Firmware signing must be exclusive by 2030; OS/web/cloud by 2033. The suite is ML-KEM-1024, ML-DSA-87 and LMS/XMSS.\[58\]\[59\]\[60\]
- **Deployed now:** Chrome, Firefox and Cloudflare use `X25519MLKEM768`; OpenSSL 3.5 ships ML-KEM, ML-DSA and SLH-DSA; OpenSSH 10.0 defaults to `mlkem768x25519-sha256`.
- **Priority:** because of harvest-now-decrypt-later, migrate key exchange first and signatures later.\[61\]

| Anti-pattern | Safe pattern |
|---|---|
| Calendar-based renewal | ACME + ARI + expiry alerts |
| 5–10-year internal certs | Short-lived certs (step-ca, SPIFFE, cert-manager) |
| Hard-coded algorithms | Crypto-agility + **CBOM** (CycloneDX) inventory |
| "Wait for PQC" | Inventory now; hybrid KEX in TLS/SSH; vendor roadmaps |
| Online root CA | Offline HSM root with ceremony |

**Lab.**
1. `step ca init`, then issue 24-hour certs and auto-renew them.
2. Set up cert-manager with an ACME staging issuer.
3. Run `openssl s_client -groups X25519MLKEM768 -connect cloudflare.com:443` and `ssh -Q kex | grep mlkem`.
4. Use `openssl genpkey -algorithm ML-DSA-65` to sign and verify a file.
5. Build a CBOM for one repo.

**Tools.** step-ca, cert-manager, certbot/lego, OpenSSL 3.5+/oqs-provider, crt.sh, testssl.sh/sslyze (these miss app-level pinning logic), cbomkit.

**Sources.** FIPS 203 https://csrc.nist.gov/pubs/fips/203/final · FIPS 204 https://csrc.nist.gov/pubs/fips/204/final · FIPS 205 https://csrc.nist.gov/pubs/fips/205/final · IR 8547 https://csrc.nist.gov/pubs/ir/8547/final · HQC https://www.nist.gov/news-events/news/2025/03/nist-selects-hqc-fifth-algorithm-post-quantum-encryption · CNSA 2.0 https://media.defense.gov/2022/Sep/07/2003071834/-1/-1/0/CSA_CNSA_2.0_ALGORITHMS_.PDF · CISA PQC https://www.cisa.gov/quantum · SC-081v3 https://cabforum.org/2025/04/11/ballot-sc081v3-introduce-schedule-of-reducing-validity-and-data-reuse-periods/ · RFC 8555 https://www.rfc-editor.org/rfc/rfc8555 · step-ca https://smallstep.com/docs/step-ca/ · cert-manager https://cert-manager.io/docs/

**Self-check.** Why migrate key exchange before signatures? What does 10-day DCV reuse imply for your DNS-01 automation?

---

## Stage 11 — Certification & leadership Roadmap

**Bottom line.** Your AppSec and supply-chain depth already covers CISSP Domain 8 and much of CCSP's application domain. Employers will check for cloud, detection/IR and governance, so take certifications in that order.

| Priority | Cert | Why for you | Current facts (verified Nov 2026) |
|---|---|---|---|
| 1 | **AWS Security Specialty (SCS-C03)** or **CCSP** | Cloud proof, builds on Stages 1–2 | SCS-C03 live since **Dec 2, 2025** (C02 ended Dec 1, 2025): Detection 16%, IR 14%, Infra 18%, IAM 20%, Data Protection 18%, Foundations/Governance 14%; adds GenAI/ML security. CCSP **new outline Aug 1, 2026**; CAT format since Oct 1, 2025\[62\]\[63\]\[64\]\[65\] |
| 2 | **GIAC GCIH** (SEC504) | IR/detection credibility | 69% pass for versions from May 10, 2025; $999/attempt, $499 renewal\[66\]\[67\] |
| 3 | **CISSP** | Senior/lead filter | Outline effective **Apr 15, 2024** (D1 16%, D8 10%); CAT 100–150 items, 3 h\[68\]\[69\] |
| Optional | **SC-100** / GCP PCSE | Azure/GCP shops | SC-100 outline refreshed **Oct 21, 2026** (secure AI adoption, Entra Agent ID)\[70\] |
| Optional | **GCSA** (SEC540) / **GCFA** | DevSecOps automation (best fit for your CI/packaging background) / deep DFIR | GCSA 66% pass; GCFA 71%\[71\]\[72\] |
| Optional | **OSCP+** / GPEN | Purple-team leadership | OSCP+ since **Nov 1, 2024**, expires after 3 years (OSCP doesn't), revised AD section; **scaled scoring from Dec 1, 2026**. GPEN adds Azure/Entra and C2\[73\]\[74\]\[75\] |

**Home lab.**
- **Hypervisor:** Proxmox on a 64 GB mini-PC, or UTM on macOS (Apple Silicon complicates Windows labs).
- **Blue stack:** Security Onion, or Wazuh + Elastic, with Velociraptor and osquery.
- **Targets:** GOAD or Ludus for AD, k3s/kind with Falco + Kyverno, Juice Shop behind Coraza.
- **Cloud:** a dedicated AWS org with SCPs and budgets, plus CloudGoat, **Stratus Red Team** (ATT&CK-mapped cloud attack emulation) and Kubernetes Goat.
- **Everything as code:** every purple-team exercise ends in a merged PR (a rule, policy or playbook). Public Sigma, Kyverno and Falco contributions, along with your packaging security work, carry real hiring weight.

**Sources.** OSCP+ https://www.offsec.com/blog/everything-you-need-to-know-about-the-oscp-plus/ · OffSec scoring https://www.offsec.com/blog/oscp-grading-update/ · SCS-C03 https://docs.aws.amazon.com/aws-certification/latest/security-specialty-03/security-specialty-03-appendix-b.html · AWS announcement https://aws.amazon.com/blogs/training-and-certification/big-news-aws-expands-ai-certification-portfolio-and-updates-security-certification/ · CISSP https://www.isc2.org/certifications/cissp/cissp-certification-exam-outline · CCSP https://www.isc2.org/certifications/ccsp/ccsp-certification-exam-outline · SC-100 https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/sc-100 · GCIH https://www.giac.org/certifications/certified-incident-handler-gcih · GCSA https://www.giac.org/certifications/cloud-security-automation-gcsa · Stratus Red Team https://stratus-red-team.cloud

---

## Recommendations (90-day plan)
1. **Weeks 1–3, identity and cloud:** remove static CI keys (OIDC with a pinned `sub`), run Prowler CIS, deploy org SCPs and GuardDuty/SCC/Defender, and implement envelope encryption once by hand.
2. **Weeks 4–5, IaC:** adopt OpenTofu with encrypted state; run Checkov + `trivy config` + Conftest on plan JSON; SHA-pin all Actions and verify scanner versions.
3. **Weeks 6–8, Kubernetes:** PSA restricted, default-deny, Kyverno keyless verification, Falco, and `hostUsers: false`. Remove ingress-nginx and confirm runc ≥1.2.8/1.3.3.
4. **Weeks 9–11, detection and IR:** a Sigma repo with CI and 20 rules validated by Atomic tests and mapped to v18 Analytics. Write three playbooks (CI credential leak, cloud key misuse, container escape) mapped to 800-61r3 and run one tabletop.
5. **Week 12, governance and crypto:** map controls to CSF 2.0 and ISO Annex A with automated evidence, build a crypto inventory, enable hybrid PQC key exchange, and book SCS-C03 or CCSP.

## Caveats
- Several late-2026 items (NIST IR 8547 final, CNSA 2.0 FAQ revisions, CloudSEK's August 2026 Trivy victim lookup) are reported mainly through secondary analyses. Verify against the primary NIST/NSA PDFs before citing them in policy.
- Trivy tag counts differ by source (75 vs 76 tags). The safe versions given are trivy ≤0.69.3, trivy-action 0.35.0 and setup-trivy 0.2.6, but one vendor advisory lists setup-trivy up to 0.2.6 as affected. Follow Aqua's advisory.
- Third-party descriptions of OSCP+ AD exam mechanics, and the SCS-C03 question count and timing, are not confirmed on official pages.
- Tool maintenance status changes quickly: kube-hunter is no longer actively maintained, Terrascan is archived and tfsec gets no new checks. Re-verify before adopting any tool, and treat security-tool distribution channels as part of your supply chain.

## Sources

1. [runC Container Escape Vulnerabilities - FortiGuard Labs](https://fortiguard.fortinet.com/threat-signal-report/6248)
2. [Ingress NGINX Retires Mar 2026: EKS Gateway API Fix \[2026\]](https://shattered.io/eks-auto-mode-gateway-api-ingress-nginx-retirement-migration-2026/)
3. [Official websites use .gov](https://csrc.nist.gov/projects/incident-response)
4. [WWPass ∙ Phishing-Resistant MFA in 2025: Buyer’s Guide to NIST SP 800-63-4 & OMB M-22-09](https://www.wwpass.com/blog/phishing-resistant-mfa-in-2025-buyer-s-guide-to-nist-sp-800-63-4-omb-m-22-09)
5. [NIST's 2025 identity guidance drew a line around syncable passkeys — Patch & Proof](https://patchandproof.com/desk/nist-sp-800-63-4-digital-identity-2025/)
6. [Guidance for detecting, investigating, and defending against the Trivy supply chain compromise](https://www.microsoft.com/en-us/security/blog/2026/03/24/detecting-investigating-defending-against-trivy-supply-chain-compromise/)
7. [Update: Ongoing Investigation and Continued Remediation](https://www.aquasec.com/blog/trivy-supply-chain-attack-what-you-need-to-know/)
8. [Updated NIST Incident Response Guidance: SP 800-61 Rev. 3 - Tandem](https://tandem.app/blog/updated-nist-incident-response-guidance-sp-800-61-rev-3)
9. [Official websites use .gov](https://csrc.nist.gov/news/2025/nist-revises-sp-800-61)
10. [MITRE ATT&CK v18: New Detection Strategies and Analytics Redefine Cyber Defense](https://cymulate.com/blog/mitre-attack-v18/)
11. [Updates - Updates - October 2025](https://attack.mitre.org/resources/updates/updates-october-2025/)
12. [IngressNightmare: Understanding CVE‑2025‑1974 in Kubernetes Ingress-NGINX](https://www.fortinet.com/blog/threat-research/ingressnightmare-understanding-cve-2025-1974-in-kubernetes-ingress-nginx)
13. [Ingress-NGINX Is Dead: Complete Migration Guide to Kubernetes Gateway API (2026)](https://medium.com/@surbhi19/ingress-nginx-is-dead-complete-migration-guide-to-kubernetes-gateway-api-2026-63dfcb766aba)
14. [New runc vulnerabilities allow container escape: CVE-2025-31133, CVE-2025-52565, CVE-2025-52881](https://www.sysdig.com/blog/runc-container-escape-vulnerabilities)
15. [Dangerous runC flaws could allow hackers to escape Docker containers](https://www.bleepingcomputer.com/news/security/dangerous-runc-flaws-could-allow-hackers-to-escape-docker-containers/)
16. [Kubernetes v1.33: User Namespaces enabled by default!](https://kubernetes.io/blog/2025/04/25/userns-enabled-by-default/)
17. [Kubernetes 1.36 Security Changes: userns, kubelet, gitRepo](https://www.matthewswong.com/en/blog/kubernetes-1-36-user-namespaces-kubelet-authz-gitrepo-removed/)
18. [Trivy Compromised by "TeamPCP"](https://www.wiz.io/blog/trivy-compromised-teampcp-supply-chain-attack)
19. [tfsec vs Trivy 2026: Why Aqua Consolidated tfsec Into Trivy](https://appsecsanta.com/iac-security-tools/tfsec-vs-trivy)
20. [tfsec to Trivy Migration: Scanning Terraform with trivy config](https://www.aiopsone.com/blog/trivy-config-iac-scanning/)
21. [NIST password guidelines: SP 800-63B explained](https://netwrix.com/en/resources/blog/nist-password-guidelines/)
22. [RFC 9700 OAuth Security BCP Guide: What to Fix](https://nhimg.org/oauth-security-bcp-rfc-9700-guide)
23. [The 47-Day Certificate Schedule: SC-081v3, DCV Reuse, and What to Automate](https://tlsradar.com/blog/sc-081-certificate-validity-schedule)
24. [NIST IR 8547 Final: Post-Quantum Deadlines Become Vendor Requirements](https://labs.cloudsecurityalliance.org/research/csa-research-note-nist-ir8547-pqc-transition-20261030-csa-st/)
25. [NSA Updates CNSA 2.0 After NIST Finalizes PQC Standards](https://postquantum.com/security-pqc/nsa-cnsa-2-0-faq-v2-1-update/)
26. [Coffee with the Council Podcast: Guidance for PCI DSS E-commerce Requirements Effective After 31 March 2025](https://blog.pcisecuritystandards.org/coffee-with-the-council-podcast-guidance-for-pci-dss-e-commerce-requirements-effective-after-31-march-2025)
27. [Engine and Integration Options :: CRS Documentation](https://coreruleset.org/docs/1-getting-started/1-4-engine_integration_options/)
28. [OWASP CRS Project](https://coreruleset.org/)
29. [Prowler 5 Full Setup in 2026 (CLI + Prowler Cloud)](https://www.aiopsone.com/blog/prowler-5-setup-2026/)
30. [Prowler](https://hackviser.com/tactics/tools/prowler)
31. [OpenTofu State File Encryption Overview](https://spacelift.io/blog/opentofu-state-encryption)
32. [How to Encrypt State with TF\_ENCRYPTION in OpenTofu](https://oneuptime.com/blog/post/2026-03-20-tf-encryption-state-opentofu/view)
33. [OpenTofu](https://tinfoilcipher.co.uk/2025/09/11/opentofu-state-encryption-in-aws-kms/)
34. [Checkov vs tfsec (Trivy) vs Terrascan: Terraform Scanning 2026](https://protego.me/blog/terraform-security-scanning-checkov-vs-terrascan-vs-tfsec)
35. [CVE-2025-1974: The IngressNightmare in Kubernetes](https://www.wiz.io/blog/ingress-nginx-kubernetes-vulnerabilities)
36. ['IngressNightmare': Critical Ingress NGINX RCE Vulnerability](https://orca.security/resources/blog/ingressnightmare-critical-ingress-nginx-rce-vulnerabilities/)
37. [IngressNightmare: The Design Flaw That Breaches the Kubernetes…](https://deafnews.it/en/news/cybersecurity/ingressnightmare-the-design-flaw-that-breaches-the-kubernetes-perimeter)
38. [Ingress NGINX: Statement from the Kubernetes Steering and Security Response Committees](https://www.kubernetes.io/blog/2026/01/29/ingress-nginx-statement/)
39. [runc container breakout vulnerabilities: A technical overview](https://www.cncf.io/blog/2025/11/28/runc-container-breakout-vulnerabilities-a-technical-overview/)
40. [Runc Vulnerabilities Can Be Exploited to Escape Containers - SecurityWeek](https://www.securityweek.com/runc-vulnerabilities-can-be-exploited-to-escape-containers/)
41. [Enhanced Security in Kubernetes 1.33 with easier use of user namespaces](https://medium.com/@Kubway/enhanced-security-in-kubernetes-1-33-with-easier-use-of-user-namespaces-13389bc019bf)
42. [Kubernetes 1.33: what changed for operations - Jacar](https://jacar.es/en/kubernetes-1-33-the-sneak-peek-from-an-operations-lens/)
43. [Critical runC Vulnerabilities: Docker & Kubernetes Container Escape Risks](https://www.gopher.security/news/critical-runc-vulnerabilities-allow-container-escape-in-docker-kubernetes)
44. [Threat Hunting with Sigma Rules](https://www.wirsingsecurity.com/tutorials/threat-hunting-with-sigma-rules/)
45. [Incident Response Recommendations and Considerations for Cybersecurity Risk Management: A CSF 2.0 Community Profile (NIST SP 800-61 Rev. 3) · Cybersecurity Database](https://www.cybersecuritydatabase.org/en/documents/us-nist-sp-800-61r3-incident-response-2025/)
46. [NIST SP 800-61r3 incident response in CSF 2.0 · Velqory](https://velqory.com/blogue/nist-resposta-incidentes-csf-2026)
47. [The Trivy Supply Chain Compromise: What Happened and Playbooks to Respond](https://www.legitsecurity.com/blog/the-trivy-supply-chain-compromise-what-happened-and-playbooks-to-respond)
48. [Trivy Compromised a Second Time - Malicious v0.69.4 Release, aquasecurity/setup-trivy, aquasecurity/trivy-action GitHub Actions Compromised - StepSecurity](https://www.stepsecurity.io/blog/trivy-compromised-a-second-time---malicious-v0-69-4-release)
49. [Trivy Supply Chain Incident: GitHub Actions Compromise Breakdown](https://www.upwind.io/feed/trivy-supply-chain-incident-github-actions-compromise-breakdown)
50. [Important Updates Announced for Merchants Validating to Self-Assessment Questionnaire A](https://blog.pcisecuritystandards.org/important-updates-announced-for-merchants-validating-to-self-assessment-questionnaire-a)
51. [PCI DSS SAQ Types: What Changed Under v4.0.1 and What It Means for Your Audit](https://www.cybersierra.co/blog/pci-dss-saq-types)
52. [OAuth Security in 2026: RFC 9700 Checklist — NamoID Blog](https://namoid.in/blog/oauth-security-checklist-rfc-9700)
53. [OAuth 2.0 & OpenID Connect: The Complete Guide to What the Standards Actually Say](https://mrutyunjaypatil.medium.com/oauth-2-0-openid-connect-the-complete-guide-to-what-the-standards-actually-say-e92f040a4251)
54. [47-day TLS certificates: SC-081v3 timeline and impact](https://nhigovernance.com/learn/47-day-certificates.html)
55. [Operationalising Post Quantum TLS Automated Configuration Profiling and Hybrid PQC Deployment in Financial Infrastructure](https://arxiv.org/pdf/2605.17955)
56. [NIST IR 8547 Is Final: RSA and ECC Now Have an Expiry Date](https://www.encryptionconsulting.com/nist-ir-8547-final-pqc-transition/)
57. [NIST IR 8547 Final: What Changed From the Draft](https://postquantum.com/security-pqc/nist-ir-8547-final/)
58. [CNSA 2.0 Compliant Crypto Solution](https://pqshield.com/cnsa-2-0-compliant-crypto-solution/)
59. [What Is CNSA 2.0?](https://www.encryptionconsulting.com/education-center/what-is-cnsa-2-0/)
60. [CNSA 2.0 Timeline: NSA Deadlines 2027, 2030, 2031](https://duokey.com/en/resources/cnsa-2-0-timeline-nsa-quantum-resistant-deadlines)
61. [Study of Post Quantum status of Widely Used Protocols](https://arxiv.org/pdf/2603.28728)
62. [Appendix: Comparison of SCS-C02 and SCS-C03 - AWS Certified Security - Specialty](https://docs.aws.amazon.com/aws-certification/latest/security-specialty-03/security-specialty-03-appendix-b.html)
63. [AWS expands AI certification portfolio and updates security certification](https://aws.amazon.com/blogs/training-and-certification/big-news-aws-expands-ai-certification-portfolio-and-updates-security-certification/)
64. [ISC2 Refreshes CCSP Exam](https://www.isc2.org/Insights/2026/06/isc2-ccsp-exam-outline-revised)
65. [Computerized Adaptive Testing Examination Format Updates](https://www.isc2.org/insights/2025/05/computerized-adaptive-testing-examination-format-updates)
66. [GIAC Certified Incident Handler (GCIH)](https://www.giac.org/certifications/certified-incident-handler-gcih)
67. [GIAC Certification Pricing and Fees](https://www.giac.org/pricing)
68. [Review the ISC2 CISSP Certification Exam Outline](https://www.isc2.org/certifications/cissp/cissp-certification-exam-outline)
69. [What the Current CISSP Outline Changed, and When](https://certgps.com/article/cissp-2025-exam-changes)
70. [Study guide for Exam SC-100: Microsoft Cybersecurity Architect](https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/sc-100)
71. [GIAC Certified Forensic Analyst (GCFA)](https://www.giac.org/certifications/certified-forensic-analyst-gcfa)
72. [GIAC Cloud Security Automation (GCSA)](https://www.giac.org/certifications/cloud-security-automation-gcsa)
73. [Everything you need to know about the OSCP+](https://www.offsec.com/blog/everything-you-need-to-know-about-the-oscp-plus/)
74. [OSCP+ Scoring Update: What You Need to Know](https://www.offsec.com/blog/oscp-grading-update/)
75. [GIAC Penetration Tester Certification (GPEN)| Cybersecurity Certification](https://www.giac.org/certifications/penetration-tester-gpen)
