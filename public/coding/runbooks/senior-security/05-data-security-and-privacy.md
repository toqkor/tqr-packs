---
type: Runbook
title: Stage 5 — Data Security & Privacy Engineering
description: Regulators and attackers both target the data. Minimization, deletion, and de-identification reduce breach impact and regulatory exposure at once. A senior engineer designs data-la.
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

# Stage 5 — Data Security & Privacy Engineering

> **Time:** ~2 weeks · **Prerequisites:** Stages 1–2 · **Learning objective:** Protect the data itself — classify and discover it, apply layered encryption with sound key management (envelope encryption, per-tenant keys, crypto-shredding), reduce scope with tokenization, enforce multi-tenancy with row-level security, and implement GDPR/CCPA technical controls and de-identification (k-anonymity, differential privacy).
> **Environment:** Python (Presidio, OpenDP), Postgres (RLS), a cloud KMS or local equivalent.

---

## Why this stage matters

Regulators and attackers both target the data. **Minimization, deletion, and de-identification** reduce breach impact *and* regulatory exposure at once. A senior engineer designs data-layer controls that survive an application compromise: even with app access, an attacker shouldn't get plaintext PII or cross-tenant data.

---

## Concept 1 — Classification & discovery

**Definition.** You can't protect what you can't find. Classify data (e.g., Public / Internal / Confidential / Restricted), then **discover** where it actually lives — tied to **GDPR Article 30** records of processing.

Tools: **AWS Macie**, **GCP Sensitive Data Protection (DLP)**, **Microsoft Purview**, and **Microsoft Presidio** (open-source PII detection/anonymization for text/code).

```python
# pip install presidio-analyzer presidio-anonymizer
from presidio_analyzer import AnalyzerEngine
res = AnalyzerEngine().analyze(text="Email alice@example.com, SSN 123-45-6789", language="en")
print([(r.entity_type, r.score) for r in res])
```

**Anti-pattern ↔ Safe-pattern**
```
ANTI: assume PII only lives in the "users" table.
SAFE: automated discovery across DBs, logs, buckets, caches; map to RoPA; re-scan on schedule.
```

---

## Concept 2 — Encryption-at-rest & key management strategy

**Definition.** Layer it:
- **Disk/TDE** protects against stolen media — but not an app compromise.
- **Field/column-level envelope encryption** protects specific sensitive fields even if the DB is read.

**Envelope encryption:** a per-record/per-tenant **DEK** encrypts the data locally; the DEK is wrapped by a **KEK** held in KMS/HSM. Rotating the KEK is cheap (re-wrap DEKs, not re-encrypt data). **Per-tenant DEKs** enable **crypto-shredding** — delete the key and that tenant's data (including in backups) is unrecoverable.

```python
# envelope encryption (AWS KMS illustration)
dk = kms.generate_data_key(KeyId="alias/app", KeySpec="AES_256")   # plaintext + wrapped DEK
ct = AESGCM(dk["Plaintext"]).encrypt(nonce, plaintext, aad)
store(ct, dk["CiphertextBlob"], nonce)   # keep only the WRAPPED dek; discard plaintext dek
```

**BYOK vs HYOK.** BYOK: you import a key but the provider's KMS still uses it. **HYOK / external key store** (AWS XKS, Google Cloud EKM, Azure Double Key Encryption) keeps the key outside the provider — stronger control, at a cost in availability/latency. Use **FIPS 140-3** modules where required.

**Tokenization vs encryption.** Replace a PAN/SSN with a token (vault-based or **format-preserving encryption**, NIST SP 800-38G). Tokenization **removes data from PCI scope** in systems that only handle tokens.

---

## Concept 3 — Database security & multi-tenancy

**Definition.** Enforce tenant isolation in the database, not just the app.

```sql
-- Postgres Row-Level Security
ALTER TABLE orders ENABLE ROW LEVEL SECURITY;
ALTER TABLE orders FORCE ROW LEVEL SECURITY;           -- applies even to table owner
CREATE POLICY tenant_isolation ON orders
  USING (tenant_id = current_setting('app.tenant_id')::uuid);
-- app sets: SET app.tenant_id = '...';  per request/connection
```

**Anti-pattern ↔ Safe-pattern**
```
ANTI: every query filters by tenant_id in application code → one missed WHERE = cross-tenant leak.
SAFE: RLS + FORCE enforces isolation in the engine; a buggy query returns nothing, not other tenants.
```

---

## Concept 4 — Privacy engineering & de-identification

- **Pseudonymization** (reversible with a key) vs **anonymization** (irreversible). "Removed names" ≠ anonymized.
- **k-anonymity / l-diversity / t-closeness** (tool: **ARX**) for releasing datasets without re-identification.
- **Differential privacy** (NIST **SP 800-226**; **OpenDP**, Google DP, Tumult) adds calibrated noise with a privacy budget **ε** — smaller ε = more privacy, more error.

```python
# OpenDP — a differentially private count (sketch)
import opendp.prelude as dp
dp.enable_features("contrib")
meas = dp.m.make_count(dp.vector_domain(dp.atom_domain(T=int)), dp.symmetric_distance()) >> \
       dp.m.then_laplace(scale=1.0)   # ε tied to scale; smaller scale = more noise
```

- **NIST Privacy Framework** aligns with CSF for governance.

---

## Concept 5 — GDPR/CCPA technical controls & disposal

Translate legal requirements into code:
- **Data minimization & purpose limitation** — collect/retain only what's needed; enforce retention jobs.
- **DSAR / access & erasure** — a subject-indexed data map so you can **export** and **erase** across DBs, logs, caches, **and backups** (backup expiry or crypto-shredding).
- **Consent & data residency** — record consent; pin storage region.
- **Secure disposal** — NIST **SP 800-88** Clear / Purge / Destroy; **crypto-erase** for SSDs (destroy the key).

**Anti-pattern ↔ Safe-pattern**
```
ANTI: "right to erasure" handled by a manual grep; backups ignored.
SAFE: subject-indexed map + automated export/erase; per-tenant keys so backups crypto-shred on key delete.
```

---

## Anti-pattern ↔ Safe-pattern catalog

### Pair 1 — Disk encryption = done
```
ANTI: rely on TDE/disk encryption only → app compromise reads plaintext.
SAFE: add field-level envelope encryption for the sensitive columns.
```
### Pair 2 — One key for all tenants
```
ANTI: single KEK; no crypto-shredding; deletion can't reach backups.
SAFE: per-tenant DEKs → delete key = erase tenant everywhere.
```
### Pair 3 — Encrypt PANs everywhere
```
ANTI: PANs encrypted but flowing through many systems → huge PCI scope.
SAFE: tokenize at the edge; downstream systems see tokens only → scope shrinks.
```
### Pair 4 — App-only tenant filters
```
ANTI: WHERE tenant_id = ? in every query.
SAFE: Postgres RLS + FORCE in the engine.
```
### Pair 5 — "Anonymized" = names removed
```
ANTI: drop names, keep quasi-identifiers → re-identifiable.
SAFE: k-anonymity checks or differential privacy with a tracked ε budget.
```

---

## Try-it-yourself prompts

1. Run Presidio over a fake dataset; measure what it misses (non-English, contextual PII).
2. Implement per-tenant envelope encryption; delete a tenant's key and show the data is unrecoverable.
3. Enable Postgres RLS + FORCE; run a query missing the tenant filter and confirm it returns nothing.
4. Release a DP count at ε=1 vs ε=0.1; compare error.

---

## Hands-on lab — survivable data layer

**Goal.** Build a data layer where an app compromise doesn't yield plaintext PII or cross-tenant data.

**Steps.**
1. Discovery: Presidio scan → a small RoPA map.
2. Encryption: envelope-encrypt the sensitive columns; KEK in KMS; per-tenant DEKs.
3. Isolation: Postgres RLS + FORCE; prove cross-tenant queries fail.
4. Erasure: implement DSAR export + crypto-shred (delete tenant key).
5. De-identify: produce an analytics extract via k-anonymity or a DP aggregate.

**Verify.** With full app DB read access (simulated), you still can't recover a tenant's plaintext after key deletion, and cross-tenant reads return nothing.

Artifact: a `data-security/` module (envelope crypto helper, RLS migration, DSAR/erase job) reusable across services.

---

## Tools used in this stage

| Tool | What | Install | Catches/Provides | Misses |
|---|---|---|---|---|
| Presidio | PII detection/anonymization | `pip install presidio-analyzer` | structured + many PII types | contextual/non-English w/o tuning |
| AWS Macie / GCP DLP / Purview | Cloud data discovery | console/IaC | structured-pattern PII at scale | free-text/image nuance |
| cloud KMS/HSM + envelope crypto | Key management | SDK | wrapped DEK/KEK, FIPS modules | key-usage design is on you |
| Postgres RLS | In-engine tenant isolation | built-in | cross-tenant leak prevention | app-layer logic flaws |
| ARX | k-anonymity/l-diversity | GUI/Java | re-identification risk | utility trade-offs |
| OpenDP / Tumult | Differential privacy | `pip install opendp` | formal privacy guarantees | ε-budget accounting is yours |

---

## References

- NIST Privacy Framework — `https://www.nist.gov/privacy-framework`; SP 800-226 (DP) — `https://csrc.nist.gov/pubs/sp/800/226/final`
- NIST SP 800-88r1 (media sanitization) — `https://csrc.nist.gov/pubs/sp/800/88/r1/final`; SP 800-38G (FPE) — `https://csrc.nist.gov/pubs/sp/800/38/g/upd1/final`; SP 800-57 (key mgmt) — `https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final`
- GDPR — `https://eur-lex.europa.eu/eli/reg/2016/679/oj`; CCPA/CPRA — `https://cppa.ca.gov/regulations/`
- Postgres RLS — `https://www.postgresql.org/docs/current/ddl-rowsecurity.html`
- Microsoft Presidio — `https://microsoft.github.io/presidio/`; OpenDP — `https://docs.opendp.org`; ARX — `https://arx.deidentifier.org`; Tumult Analytics — `https://docs.tmlt.dev`
- AWS XKS — `https://docs.aws.amazon.com/kms/latest/developerguide/keystore-external.html`; Google Cloud EKM — `https://cloud.google.com/kms/docs/ekm`; Azure DKE — `https://learn.microsoft.com/en-us/purview/double-key-encryption`

---

## Connections

- **Python curriculum Stage 5 (LINDDUN)** — privacy threat modeling; this stage is the technical control layer.
- **This track Stage 1 (GRC)** — classification/RoPA/erasure are evidence for ISO `A.8.10/8.11/8.12` and GDPR.
- **This track Stage 6 (PKI/keys)** — KEK lifecycle and FIPS modules live there.

---

## Self-check

1. Why does envelope encryption make KEK rotation cheap?
2. How do per-tenant keys solve deletion from backups?
3. When is tokenization better than encryption?
4. Why enforce tenancy with RLS instead of app code?
5. What does ε control in differential privacy?

<details><summary>Answers</summary>

1. Rotating the KEK only re-wraps DEKs; the bulk data isn't re-encrypted. 2. Delete the tenant's key and its ciphertext — including in backups — becomes unrecoverable (crypto-shredding). 3. When you want to remove data from scope (e.g., PCI) so downstream systems never hold the real value. 4. A single missed `WHERE tenant_id` in app code leaks cross-tenant; RLS+FORCE enforces isolation in the engine. 5. The privacy budget: smaller ε = more noise/privacy, larger ε = more accuracy/less privacy.
</details>

---

## Lesson → / For future → / Automate it → / Watch out for → / Post-mortem →

- **Lesson →** protect the data so it survives an app compromise: find it, encrypt the sensitive fields, isolate tenants in the engine, and make deletion reach backups.
- **For future →** every service with PII: discovery mapped to RoPA, field-level envelope encryption, per-tenant keys, RLS, and automated DSAR/erase.
- **Automate it →** scheduled Presidio/Macie discovery; retention/erasure jobs; a CI check that sensitive columns are encrypted and RLS is enabled.
- **Utility improvement →** `conda-helpers/security/data/envelope.py` + an RLS migration template + a DSAR export/erase runner.
- **Watch out for →** "anonymized = names removed," PII in logs/caches/backups, and single-key designs that can't crypto-shred.
- **Post-mortem →** after any data incident, ask: was the field encrypted? the tenant isolated in-engine? could we have crypto-shredded? Encode the gap.

---

**Docs →** Store at `GENERIC_GUIDES/security/senior-track/05-data-security-and-privacy.md`.
**Next:** `06-pki-key-management-pqc.md`.
