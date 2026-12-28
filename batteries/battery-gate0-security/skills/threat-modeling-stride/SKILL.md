---
name: threat-modeling-stride
type: Skill
description: Component-level STRIDE, PASTA, and trust boundary mapping engine for architecture security.
status: stable
tags:
- tqr
- skill
- threat-modeling-stride
ccm_layer: coding-security
tqr_version: 2026.10.20
generated:
  by: human:pack
  at: '2026-09-05T22:24:00Z'
verified:
- by: agent:antigravity
  at: '2026-10-25T13:00:00Z'
  note: OKF v0.2 batch harmonization
stale_after: '2027-04-25'
---
# Threat Modeling: STRIDE, PASTA & Trust Boundaries

Architectural threat modeling engine for analyzing software systems, identifying vulnerabilities before code is written, and establishing measurable security invariants. Grounded in component-level STRIDE, privacy-focused LINDDUN, and risk-centric PASTA methodologies.

---

## 1. Methodology Selection Matrix

Threat modeling is judgment under uncertainty: ranking threats and choosing controls based on attacker profiles, system criticality, and engineering budgets.

| Methodology | Primary Focus | Cost & Depth | When to Use |
|:---|:---|:---|:---|
| **STRIDE** | Software components, interfaces, and threat categories. | Low/Medium (~1 hour per component) | **Default** for every new component, API, or cross-boundary feature. |
| **LINDDUN** | Privacy, data protection, and user consent. | Medium (~1-2 hours) | Any component processing PII, personal data, or user tracking. |
| **PASTA** | pack risk, attacker simulation, and financial impact. | High (Days/Weeks) | Tier-1 systems, payments, authentication engines, and major architectural overhauls. |

---

## 2. STRIDE per Component Engine

STRIDE categorizes threats into six core vectors. For every component crossing a trust boundary, evaluate each category:

| Threat Category | Security Property Violated | Definition | Core Defensive Pattern |
|:---|:---|:---|:---|
| **S — Spoofing** | Authentication | Impersonating an authorized user, service, or machine identity. | Cryptographic authentication, mTLS, short-lived signed JWTs, FIDO2/WebAuthn. |
| **T — Tampering** | Integrity | Unauthorized modification of code, configuration, data at rest, or in transit. | TLS 1.3, HMAC signatures, database constraints, immutable append-only logs. |
| **R — Repudiation** | Non-Repudiation | An entity performing an action and denying having done so without proof. | Cryptographically signed audit trails, PEP 578 runtime hooks, centralized write-once logging. |
| **I — Information Disclosure** | Confidentiality | Unauthorized reading or exfiltration of sensitive information or metadata. | Encryption at rest/transit, Pydantic `SecretStr`, strict field masking, uniform error responses. |
| **D — Denial of Service** | Availability | Exhausting resources to degrade or halt service availability for legitimate users. | Rate limiting, I/O timeouts, bounded queues, memory caps, circuit breakers. |
| **E — Elevation of Privilege** | Authorization | Gaining unauthorized capabilities or administrative access. | Capability-based design, least privilege, ownership-aware database queries (BOLA defense). |

---

## 3. Trust Boundary Mapping

A **trust boundary** exists wherever data, execution control, or privilege transitions between different security zones or authority levels.

### The Five Boundary Classes
1. **Network Boundaries:** Public Internet ↔ CDN / Reverse Proxy ↔ Application VPC ↔ Internal Database Cluster.
2. **Process Boundaries:** OS Kernel ↔ Unprivileged Container ↔ Sandbox Subprocess.
3. **Privilege Boundaries:** Anonymous Web Visitor ↔ Authenticated User ↔ Organization Admin ↔ System Superuser.
4. **Tenancy Boundaries:** Tenant A Data & Compute ↔ Tenant B Data & Compute (Crucial for SaaS BOLA prevention).
5. **Data Classification Boundaries:** Public Marketing Data ↔ Internal Metadata ↔ Restricted PII ↔ Sensitive Financial/Auth Credentials.

### Data Flow Diagram (DFD) Elements
When mapping trust boundaries, trace:
- **External Entities (Actors):** Users, third-party vendor APIs, background webhooks.
- **Processes:** FastAPI routers, Celery background workers, LLM inference pipelines.
- **Data Stores:** PostgreSQL database, Redis caches, S3 object buckets, vector stores.
- **Data Flows:** HTTP requests, gRPC calls, Redis pub/sub streams.
- **Trust Boundaries (Red Dotted Lines):** Points where data flows cross between entities of differing trust levels.

---

## 4. PASTA: 7-Stage Risk-Centric Framework

For mission-critical and high-impact systems, PASTA aligns technical vulnerabilities directly with pack objectives:

1. **Stage 1: Define Objectives:** Establish pack context, compliance requirements (SOC2, GDPR, HIPAA), and financial asset values.
2. **Stage 2: Define Technical Scope:** Enumerate all software components, libraries, frameworks, cloud infrastructure, and network interfaces.
3. **Stage 3: Application Decomposition:** Build detailed DFDs and identify all trust boundaries and actors.
4. **Stage 4: Threat Analysis:** Ingest threat intelligence, CVEs, and adversary profiling relevant to the industry and stack.
5. **Stage 5: Vulnerability & Weakness Analysis:** Correlate findings from static analysis, pen-tests, and architectural reviews with CWE entries.
6. **Stage 6: Attack Modeling & Simulation:** Construct attack trees mapping the sequence of exploits required for an adversary to reach high-value assets.
7. **Stage 7: Risk & Impact Analysis:** Quantify probability and pack impact to prioritize mitigations and establish residual risk acceptance.

---

## 5. Architectural Threat Model Template

Store all threat models as living markdown artifacts in version control alongside the code (`docs/threat-models/<component>.md`):

```markdown
# Threat Model: <Component Name>

- **Status:** Draft | Under Review | Approved
- **Owner:** @team-or-handle
- **Last Reviewed:** 2026-MM-DD
- **Target Release:** vX.Y.Z

## 1. System Overview & Scope
- **Component Purpose:** Brief description of functionality and responsibilities.
- **In Scope:** Source files, APIs, worker queues, and database tables.
- **Out of Scope:** Third-party cloud provider internal infrastructure.

## 2. Trust Boundaries & Data Flow
- **Inbound Boundaries:** Public HTTPS requests passing through Cloudflare reverse proxy into API router.
- **Outbound Boundaries:** Outgoing webhook calls to client-specified URLs.
- **Data Classification:** Ingests user emails (PII) and API keys (Confidential).

## 3. STRIDE Analysis Matrix

| ID | Component / Interface | STRIDE Threat | Threat Scenario Description | Mitigation & Controls | Verification Method |
|:---|:---|:---|:---|:---|:---|
| T1 | `POST /api/v1/invoices` | Spoofing | Attacker submits invoice under another tenant's identity. | Enforce tenant ID from validated JWT claims; reject client-provided tenant ID. | Automated auth test (`test_tenant_isolation`). |
| T2 | Webhook Egress | SSRF | User supplies `http://169.254.169.254/` to steal AWS IAM credentials. | Validate target IP against private/loopback CIDRs before connecting; disable redirects. | Negative integration test with loopback URL. |
| T3 | `GET /invoices/{id}` | Elevation | User changes ID to view competitor's invoice (BOLA). | Query enforces `WHERE id = :id AND tenant_id = :tenant_id`. | Negative authz test verifying 404 response. |
| T4 | Batch CSV Import | Denial of Service | Attacker uploads a 2GB malformed CSV, consuming server memory. | Enforce 10MB upload limit in middleware; stream rows via memory-bounded generator. | Load test with oversized payload. |

## 4. Residual Risk & Assumptions
- Document any accepted risks, compensating operational controls, or third-party dependencies.
```

---

## 6. Threat Modeling Verification Checklist

- [ ] **Boundary Identification:** All process, network, and tenancy transitions are explicitly documented.
- [ ] **STRIDE Coverage:** Every component crossing a trust boundary has analyzed all 6 threat vectors.
- [ ] **BOLA Mitigation:** Every entity-accessing endpoint has an ownership-anchored query specification.
- [ ] **Capability Narrowing:** Component APIs require the minimum necessary interfaces rather than broad access tokens.
- [ ] **Verification Tracing:** Every documented mitigation maps to an automated unit, integration, or property-based test.

*Reference Runbook:* For complete walkthroughs and case studies, see `Stage 5 — Threat Modeling & Architecture Runbook`.

---

## 🛡️ TQR Package Integration
This skill operates strictly under the TQR framework and must always use the `tqr` Python package (`import tqr`, `from tqr import TqrClient`, or `tqr.batteries`) and the unified CLI (`tqr battery run threat-modeling-stride`) for all subroutines, verification checks, and state transitions. Never bypass the `tqr` runtime or Gate 0 security invariants.
