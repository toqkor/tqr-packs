---
type: Reference
title: Supply-Chain Security Playbook (2026)
description: Why → OWASP Top 10:2025 elevated A03 Software Supply Chain Failures to its own slot (replacing "Vulnerable & Outdated Components"). The threat surface stopped being "are my deps pa.
tags:
- tqr
- coding
- python
- security-engineering
- supply-chain
status: stable
generated:
  by: process:tqr-import-pipeline
  at: '2026-11-14T21:20:00Z'
verified:
- by: human:maintainer
  at: '2026-11-14T21:20:00Z'
stale_after: '2027-05-14'
ccm_layer: L3
tqr_version: 2026.11.13
---

# Supply-Chain Security Playbook (2026)

> **Scope:** SLSA v1.2, PEP 740 attestations, PEP 761 (post-PGP), Sigstore, SBOMs, Trusted Publishers. For your conda packaging work and the pet-project's release pipeline.

**Why →** OWASP Top 10:2025 elevated **A03 Software Supply Chain Failures** to its own slot (replacing "Vulnerable & Outdated Components"). The threat surface stopped being "are my deps patched?" and became "can I prove this artifact came from this source code?" Conda packaging sits in the middle of that proof chain — leverage opportunity for maintainer.

---

## The three specs that matter

| Spec | Status (May 2026) | What it gives you |
|---|---|---|
| **SLSA v1.2** | Approved Nov 2025 | Build Track L1-L3 + new **Source Track** (review/branch-protection bypass coverage) |
| **PEP 740** | **Final**; live on PyPI | Sigstore-signed attestations on PyPI releases via Trusted Publishers |
| **PEP 761** | Accepted; **in effect for Python 3.14** | PGP signatures discontinued for CPython artifacts; Sigstore-only going forward |

Canonical URLs:
- SLSA: https://slsa.dev/spec/v1.2/
- PEP 740: https://peps.python.org/pep-0740/
- PEP 761: https://peps.python.org/pep-0761/
- Sigstore: https://www.sigstore.dev/

---

## Trusted Publishers (the OIDC pattern)

**Why →** API tokens leak. OIDC tokens are short-lived, scoped, and tied to a specific workflow.

```yaml
# .github/workflows/release.yml
# Why: id-token: write enables PyPI OIDC; no API token needed
name: Release
on:
  push:
    tags: ['v*']

jobs:
  publish:
    runs-on: ubuntu-latest
    environment: pypi  # GitHub environment, configured in PyPI as trusted publisher
    permissions:
      id-token: write       # OIDC token
      attestations: write   # PEP 740 attestations
      contents: read
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v8
      - run: uv build
      - uses: pypa/[email protected]  # auto-attests via PEP 740
```

Configuration in PyPI: Project → Publishing → Add a new pending publisher. Owner, repository, workflow filename, environment.

Docs: https://docs.pypi.org/trusted-publishers/

---

## PEP 740 attestations (verifying)

**Adoption rate (PyPI Year in Review, Dec 2025):** "17% of all uploads to PyPI in the last year included an attestation." Up from 0% before Nov 14, 2024 GA.

```python
# conda-helpers/security/verify_pypi_attestation.py
# Why: refuse to use a wheel that isn't attested + signed by the expected publisher
from pypi_attestations import Attestation, Distribution, GitHubPublisher

def verify_attestation(wheel_path: str, expected_repo: str) -> bool:
    dist = Distribution.from_file(wheel_path)
    publisher = GitHubPublisher(repository=expected_repo, workflow="release.yml")
    attestation = Attestation.from_file(f"{wheel_path}.publish.attestation")
    try:
        attestation.verify(publisher, dist)
        return True
    except Exception as e:
        print(f"verification failed: {e}")
        return False
```

`pypi-attestations` lib: https://pypi.github.io/pypi-attestations/

---

## SBOMs (CycloneDX vs SPDX)

| Format | When |
|---|---|
| **CycloneDX 1.6** | CI tooling default; lightweight; security-focused |
| **SPDX 3.0** | License compliance; gov/enterprise; profile system (security, AI/ML, build) |

Generate at build time:

```bash
# Why: syft scans the built artifact, not just the source — catches vendored deps
syft scan dist/your-package-1.0-py3-none-any.whl \
  -o cyclonedx-json=sbom.cdx.json \
  -o spdx-json=sbom.spdx.json
```

Attach to GitHub Release as artifact + reference from PEP 740 attestation.

**hatchling 1.29 (Feb 2026)** added **PEP 770 SBOM-in-wheel** support — CycloneDX gets bundled inside the `.whl` itself.

---

## Dependency scanning (pip-audit primary)

```bash
# Why: PyPA-blessed, OSV-backed, fails CI on CVE
uv pip install pip-audit
pip-audit --strict --requirement requirements.txt
```

**uv 0.11.16** added preview `uv audit` — same OSV backend, integrated with the lockfile.

---

## Secrets scanning

```yaml
# .github/workflows/secrets.yml
# Why: gitleaks runs on every PR; trufflehog deep-scans history on a schedule
- uses: gitleaks/gitleaks-action@v2
  env:
    GITLEAKS_LICENSE: ${{ secrets.GITLEAKS_LICENSE }}  # required for orgs
```

Also wire `gitleaks protect --staged` as a pre-commit hook.

---

## SLSA v1.2 Build Track L3 for the pet project

Requirements:
1. **Hardened build platform** (GitHub-hosted runners qualify when used via reusable workflows).
2. **Signed provenance** (slsa-github-generator does this automatically).
3. **Non-forgeable provenance** (OIDC-tied to the workflow run).

```yaml
# Why: slsa-github-generator emits SLSA L3 provenance for Python builds
- uses: slsa-framework/[email protected]
  with:
    artifact-id: ${{ steps.build.outputs.artifact-id }}
```

`slsa-verifier` consumes the resulting provenance to verify before install.

---

## The conda angle (specialist leverage)

Conda packages don't yet ship PEP 740 attestations natively. Opportunities for maintainer:
1. **rattler-build attestation emitter** — propose attestations for conda artifacts (Rust-based; matches your stack).
2. **conda-forge feedstock OIDC** — apply Trusted Publishers pattern to conda-forge CI.
3. **SBOMs for conda channels** — extend `syft` to recognize conda metadata.

This is a Staff-Engineer-shaped contribution opportunity.

---

## Decision table

| Question | Default |
|---|---|
| How to upload to PyPI? | **Trusted Publishers (OIDC)** — never API tokens |
| Sign release artifacts? | **Sigstore via PEP 740 attestations** (PGP is gone in 3.14) |
| Generate SBOMs? | **CycloneDX 1.6** with `syft`; SPDX only if compliance demands |
| Dep scanning in CI? | `pip-audit --strict` (or `uv audit` preview) |
| Secrets scanning? | `gitleaks` pre-commit + CI |
| Target SLSA level? | **Build Track L3** for shipped artifacts |
| When SBOM-in-wheel? | When using hatchling 1.29+; PEP 770 |

---

## Closing sections

**Lesson →** The supply-chain story has shifted from "scan dependencies" to "prove provenance." Attestations are now table stakes for any package you publish. The 17% PyPI adoption rate means joining the leading 20% is achievable in a quarter.

**For future →** When you publish your first OSS utility (Phase 4 deliverable), do it with Trusted Publishers + PEP 740 attestations + SLSA L3 from day one. This is itself a publishable blog post.

**Automate it →** `conda-helpers/security/release_check.py` — `release-check dist/*.whl` verifies attestation, SBOM presence, and CVE scan passed. Fails if any layer missing.

**Watch out for →**
1. Treating Sigstore as "PGP with a UI." It is OIDC-tied; rotation is automatic; no key management.
2. Generating SBOMs at the wrong stage. Generate against the *built artifact*, not the source.
3. Wildcard `id-token: write` permissions. Scope to the specific job.
4. Trusting `pip install` without `pip-audit`. The OSV database catches CVEs `pip` doesn't.

**Post-mortem →** When a supply-chain incident hits a dep: was it in the lockfile? Did we have a fresh SBOM? Could we have caught it with `pip-audit` in CI? Three Yes-answers means the process works; any No is a Phase 4 task.

**Utility improvement →** `conda-helpers/security/{verify_pypi_attestation.py, release_check.py, sbom_generate.sh}`.

**Docs →** This playbook lives at `~/leadership/docs/reference/21-supply-chain-security.md`.
