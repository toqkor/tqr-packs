---
name: supply-chain-security
type: Skill
description: PEP 740 attestation verification, SBOM generation, Trusted Publishers, and hash pinning for Python supply-chain integrity.
status: stable
tags:
- tqr
- skill
- supply-chain-security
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
# Python Supply-Chain Security

Comprehensive guide to securing the software supply chain across Python package consumption, dependency resolution, build environments, and release publishing. Establishes cryptographic provenance, eliminates long-lived credentials, and enforces strict dependency verification.

---

## 1. The Supply Chain Threat Landscape

Software supply chains—the path code traverses from external open-source repositories into production systems—represent one of the highest-leverage attack vectors in modern software engineering.

### Key Threat Vectors
1. **Compromised Maintainer Credentials:** Stealing long-lived publishing tokens via CI leaks or phishing (e.g. the December 2024 Ultralytics PyPI compromise, where versions 8.3.41–46 were backdoored with a cryptominer via a compromised CI workflow).
2. **Dependency Confusion (Namespace Collisions):** Tricking build tools into pulling malicious public packages whose names match internal, private corporate packages.
3. **Typosquatting & Combosquatting:** Publishing packages with names visually similar to popular libraries (`reqeusts` vs `requests`).
4. **Unpinned / Floating Transitive Dependencies:** An unpinned minor version update introducing a malicious dependency payload.

---

## 2. Foundational Python Supply-Chain Standards (PEPs)

| Standard | Status | Purpose & Mechanism |
|:---|:---|:---|
| **PEP 740** | Final (2024) | **Index-Hosted Digital Attestations:** Enables PyPI to store and verify cryptographic attestations (build provenance, SLSA, Sigstore) alongside release wheels. |
| **PEP 751** | Accepted (2025) | **Standardized Lockfiles (`pylock.toml`):** Cross-tool lockfile format recording exact wheel hashes, platform targets, and dependencies. |
| **PEP 770** | Accepted (2025) | **Standardized SBOMs:** Distributes Software Bill of Materials directly inside installed package metadata (`.dist-info/sboms/`). |
| **PEP 708** | Provisional | **Index Tracks:** Mitigates dependency confusion by scoping private package searches to explicit repository indexes. |

---

## 3. PyPI Trusted Publishers (OIDC)

Long-lived API tokens stored in repository secrets are vulnerable to exfiltration. PyPI Trusted Publishers uses OpenID Connect (OIDC) to exchange short-lived, cryptographically signed identity tokens directly between GitHub Actions (or GitLab CI) and PyPI.

### Secure Release Workflow (`.github/workflows/release.yml`)
```yaml
name: Publish to PyPI
on:
  release:
    types: [published]

jobs:
  pypi-publish:
    name: Build & Publish Release
    runs-on: ubuntu-latest
    environment:
      name: pypi
      url: https://pypi.org/p/my-package
    permissions:
      id-token: write  # Mandatory for OIDC token exchange
      contents: read
    steps:
    - name: Checkout Source Code
      uses: actions/checkout@v4
      with:
        fetch-depth: 0

    - name: Set up Python
      uses: actions/setup-python@v5
      with:
        python-version: "3.12"

    - name: Build Wheel and Source Distribution
      run: |
        python -m pip install --upgrade build
        python -m build

    - name: Publish to PyPI with PEP 740 Attestation
      uses: pypa/gh-action-pypi-publish@release/v1
      with:
        # Zero tokens needed; PyPI validates GitHub OIDC claims
        attestations: true
```

---

## 4. Strict Dependency Hash Pinning

Never run `pip install package` or `pip install -r requirements.txt` with loose versions in production or CI environments. Every installed artifact must match a precomputed SHA-256 hash.

### Compiling and Installing Locked Hashes
```bash
# 1. Compile lockfile with hashes using uv or pip-tools
uv pip compile pyproject.toml --generate-hashes -o requirements.lock

# 2. Strict installation: pip refuses to install if hashes do not match
pip install --no-deps --require-hashes -r requirements.lock
```

### Example `requirements.lock` Entry
```text
httpx==0.27.0 \
    --hash=sha256:73489874a62174839847291a... \
    --hash=sha256:982347102938471209384102...
```

---

## 5. Software Bill of Materials (SBOM) Generation

An SBOM provides an authoritative, machine-readable inventory of all third-party software components and licenses bundled into an artifact.

### Generating CycloneDX SBOMs for Python
```bash
# Generate CycloneDX JSON SBOM using Syft
syft packages dir:. -o cyclonedx-json=sbom.cyclonedx.json

# Or using the CycloneDX Python CLI
cyclonedx-py poetry > sbom.cyclonedx.json
```

### Validating Ingested SBOMs
Automate SBOM auditing in CI to detect unapproved licenses (GPL contamination) or known CVEs before merging code:

```bash
# Scan SBOM using osv-scanner
osv-scanner --sbom=sbom.cyclonedx.json
```

---

## 6. Continuous Vulnerability Scanning & Triage

Integrate vulnerability scanners directly into pre-merge pull request gates:

```yaml
name: Supply Chain Security Audit
on: [push, pull_request]

jobs:
  audit:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v4
    - name: Audit Dependencies with pip-audit
      run: |
        python -m pip install pip-audit
        pip-audit --require-hashes -r requirements.lock
```

### Vulnerability Triage with EPSS + CVSS v4
When an advisory is reported:
- **CVSS v4:** Measures intrinsic technical severity (attack vector, privileges required).
- **EPSS (Exploit Prediction Scoring System):** Estimates the real-world probability (0.0 to 1.0) that a vulnerability is actively exploited in the wild within 30 days.
- **Triage Decision:** Any vulnerability with an EPSS score > 0.10 (10th percentile of weaponization) or listed on CISA KEV (Known Exploited Vulnerabilities) requires immediate, priority remediation within 24 hours.

---

## 7. Signed Commits & Release Artifacts

Protect the integrity of code in transit between developers and repository runners:

1. **Commit Signing with `gitsign` (Keyless Sigstore):**
   ```bash
   # Configure git to sign commits using corporate OIDC identity
   git config --global commit.gpgsign true
   git config --global tag.gpgsign true
   git config --global gpg.x509.program "gitsign"
   git config --global gpg.format "x509"
   ```
2. **Model and Container Artifact Signing with `cosign`:**
   ```bash
   # Sign production container image or model wheel
   cosign sign --yes ghcr.io/my-org/my-service:v1.2.3
   ```

---

## 8. Supply Chain Verification Checklist

- [ ] **PyPI Trusted Publishers:** Long-lived PyPI API tokens deleted; OIDC workflow active.
- [ ] **Hash Pinning Enforced:** Production builds use `--require-hashes` with locked SHA-256 digests.
- [ ] **PEP 740 Attestations:** Released wheels include verifiable Sigstore provenance attestations.
- [ ] **Continuous Vulnerability Audit:** `pip-audit` or `osv-scanner` runs as a mandatory CI blocking gate.
- [ ] **SBOM Generation:** Release pipelines produce CycloneDX/SPDX SBOMs archived with artifacts.
- [ ] **Commit Signing:** Developers and bots cryptographically sign all git commits and release tags.

*Reference Runbook:* For complete setup guides and configuration templates, see `Stage 6 — Supply-Chain Security Runbook`.

---

## 🛡️ TQR Package Integration
This skill operates strictly under the TQR framework and must always use the `tqr` Python package (`import tqr`, `from tqr import TqrClient`, or `tqr.batteries`) and the unified CLI (`tqr battery run supply-chain-security`) for all subroutines, verification checks, and state transitions. Never bypass the `tqr` runtime or Gate 0 security invariants.
