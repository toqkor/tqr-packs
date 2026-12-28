---
type: Runbook
title: "Runbook: Python Supply-Chain Security"
description: "PEP 740 attestations, Trusted Publishers, dependency hash pinning, SBOM."
tags: [coding, python, supply-chain, pep-740, sbom]
status: stable
generated: { by: "process:tqr-import-pipeline", at: "2026-10-20T07:40:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-10-20T07:40:00Z" }
stale_after: "2027-04-20"
ccm_layer: runbooks
domain: coding
subdomain: security
tqr_version: "2026.10.20"
---

# Stage 6 — Supply-Chain Security

> **Time:** ~14 hours · **Prerequisites:** Stage 0 + Stage 1h (static analysis) · **Iceberg quadrant:** AI-augmentable
> **Learning objective:** Trust nothing you didn't sign or hash. Replace long-lived tokens with OIDC. Ship attestations, SBOMs, and signed commits by default. Verify every dependency.
> **Environment:** stdlib + `pip-audit`, `osv-scanner`, `cosign`, `gitsign`, `uv`, `deptry`, `vulture`. Conda env at the bottom.

---

## Why this stage matters

Supply chain — the path code takes from a developer's keyboard to your production environment — is now the largest attack surface in software security. Every dependency you import, every artifact you publish, every CI step that runs is a step where an attacker can inject themselves.

The reference incident: the **Ultralytics PyPI compromise of December 2024**. Versions 8.3.41, .42, .45, .46 of `ultralytics` (~60 million downloads) were poisoned with a cryptocurrency miner. The attack chain was a GitHub Actions `pull_request_target` injection that, combined with cached workflow runners, exfiltrated the long-lived PyPI API token and used it to publish a malicious release. The structural fix existed *before* the attack — PyPI Trusted Publishers (OIDC, ephemeral, scoped to one workflow) would have made the stolen token useless within minutes of the workflow ending.

Three concrete payoffs from this stage:

1. **PEP 740 attestations + Trusted Publishers + signed commits.** Every artifact has a verifiable identity; long-lived tokens are eliminated. The Ultralytics chain becomes structurally impossible.
2. **`pip-audit` + `osv-scanner` + Renovate in CI.** Every dependency is checked against advisories on every PR; security updates merge automatically when CI is green.
3. **SBOM (PEP 770) + SLSA L2/L3 provenance.** Downstream consumers — including your own production deploys — can verify what's in a package and where it came from.

The end state: every Python project you ship in 2026 has Trusted Publishers configured, PEP 740 attestations on every release, signed commits via gitsign, an SBOM in every wheel, and `pip-audit` blocking PRs that introduce vulnerable dependencies. The work is one-time per project; the protection is continuous.

---

## Concept 1 — The PEPs you must know

| PEP | Status | What it does |
|---|---|---|
| **PEP 440** | Final, 2013 | Version identifiers — the spec for `1.2.3`, `1.2.3.post1`, `1.2.3.dev0`, `1.2.3+local` |
| **PEP 561** | Final, 2017 | `py.typed` marker — declares a package ships type stubs |
| **PEP 668** | Final, 2022 | Externally-managed environments — `pip install` refuses on system Python |
| **PEP 708** | Provisional, 2023 | Index "tracks" — mitigation for dependency confusion |
| **PEP 740** | Final, 2024 | Index-hosted digital attestations on PyPI |
| **PEP 751** | Accepted, April 2025 | `pylock.toml` — standardized lockfile format |
| **PEP 770** | Accepted, 2025 | SBOM in installed packages (`.dist-info/sboms/`) |

Three of these (740, 751, 770) directly address supply-chain integrity; one (708) addresses dependency confusion. Combined with **SLSA** and **Trusted Publishers**, they make modern Python packaging meaningfully secure.

---

## Concept 2 — Trusted Publishers (replace long-lived tokens)

PyPI Trusted Publishers uses OIDC: GitHub Actions (and other CI providers) prove their identity to PyPI cryptographically per workflow run, and PyPI issues a short-lived publish token in return. No long-lived API tokens are stored anywhere.

### Setup walkthrough

**Step 1 — On PyPI:** Project → Publishing → "Add a Trusted Publisher" → fill:
- Repository owner (e.g., `your-org`)
- Repository name (e.g., `your-package`)
- Workflow filename (e.g., `release.yml`)
- Environment name (recommended; e.g., `pypi`)

**Step 2 — Create a protected GitHub Environment** named `pypi`:
- Required reviewers: 1+
- Wait timer: 5 min (optional buffer)
- Deployment branch rule: tags only

**Step 3 — In the repository:**

```yaml
# .github/workflows/release.yml
name: Release
on:
  push:
    tags: ["v*"]      # only release on tag push

permissions:
  id-token: write     # OIDC token for the workflow
  contents: read

jobs:
  publish:
    environment: pypi  # protected environment from Step 2
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.13" }
      - run: pip install build
      - run: python -m build
      - uses: pypa/gh-action-pypi-publish@release/v1
        # ↑ no `password:`! The action uses OIDC + Trusted Publishers
        # PEP 740 attestations are emitted by default
```

**Step 4 — Verify** at `pypi.org/p/<your-package>` — the "Provenance" badge appears next to your release. Click it; the attestation includes the GitHub workflow URL, the run ID, the commit SHA, and the artifact digest.

### Why this matters

The Ultralytics attack stole a long-lived PyPI token and used it for ~6 hours before discovery. Trusted Publishers eliminates the *steal-able artifact*: there is no long-lived token. The OIDC token is valid for ~5 minutes and tied to one specific workflow on one specific commit. Even if the token leaks (it shouldn't — it lives in CI worker memory only), it expires before an attacker can use it.

### Verification across projects

`trailofbits.github.io/are-we-pep740-yet/` tracks Trusted-Publisher adoption for top PyPI projects. Use it as a discovery tool: which of your dependencies are *not* yet published via Trusted Publishers? Those are higher supply-chain risk; consider alternatives or pin tighter.

---

## Concept 3 — PEP 740 attestations

PEP 740 specifies how PyPI hosts cryptographic attestations attached to release artifacts. The attestations are Sigstore-signed bundles documenting *who built the artifact, on what infrastructure, from what source*.

### What's in an attestation

A PEP 740 attestation is a Sigstore bundle (DSSE envelope + Rekor transparency-log entry) containing:
- **Subject** — SHA-256 of the artifact (the wheel or sdist).
- **Predicate** — provenance metadata (workflow URL, commit SHA, build timestamp).
- **Signature** — Sigstore-issued; verifiable via the OIDC issuer.
- **Transparency log proof** — Rekor entry the public can audit.

### Verification

```bash
# pypi-attestations is the official Trail of Bits tool
$ pip install pypi-attestations
$ pypi-attestations verify --pypi <package-name> <version>
# >>> verified: True  (workflow=https://github.com/.../release.yml, commit=abc123)
```

You can also fetch the attestation directly via the Simple API:

```bash
$ curl -H "Accept: application/vnd.pypi.simple.v1+json" \
       https://pypi.org/simple/<package>/ | jq '.files[] | {filename, provenance}'
# >>> ...
# >>> "provenance": "https://pypi.org/simple/<package>/<filename>.provenance"
```

### What attestation does *not* prove

- It proves the artifact was built by the named workflow from the named commit.
- It does **not** prove the source code is benign — a compromised contributor's commit is still attested.
- It does **not** prove reproducibility — two builds from the same commit may differ.

For benignness, you need code review (Stage 1h plus human eyes); for reproducibility, you need SLSA L3+ (Concept 5).

---

## Concept 4 — `pylock.toml` (PEP 751)

PEP 751 standardized the lockfile format Python long lacked. Until 2025, every tool had its own (`requirements.txt` with hashes via pip-tools, `poetry.lock`, `Pipfile.lock`, `uv.lock`). `pylock.toml` is the common format.

### What it contains

```toml
# pylock.toml — abbreviated
lock-version = "1.0"
created-by = "pip"
requires-python = ">=3.13"

[[packages]]
name = "pydantic"
version = "2.10.4"
sdist = { name = "pydantic-2.10.4.tar.gz", url = "...", hashes = { sha256 = "..." } }
wheels = [
  { name = "pydantic-2.10.4-py3-none-any.whl", url = "...", hashes = { sha256 = "..." } },
]

[[packages]]
name = "pydantic_core"
version = "2.27.2"
# ...
```

Key properties:
- **Hashes for every artifact** — equivalent to `pip install --require-hashes`.
- **Resolved versions only** — no version ranges.
- **Reproducible** — same `pylock.toml` produces the same install on any compatible Python.
- **Tool-portable** — `pip lock`, `uv lock`, future tools all read/write the same format.

### Generate and verify

```bash
# pip ≥ 25.1 generates pylock.toml
$ pip lock -o pylock.toml

# uv (recommended for speed) — generates a uv-flavored lock; pylock-compatible
$ uv lock

# Install from pylock.toml with hash verification
$ pip install --requirement pylock.toml
```

### CI integration

```yaml
- run: pip install --require-hashes -r pylock.toml
- run: pip-audit --strict           # scan resolved deps for advisories
- uses: google/osv-scanner-action/osv-scanner-action@v2
  with:
    scan-args: |-
      --lockfile=pylock.toml
      --recursive
      --skip-git
```

`pip-audit` (≥2.9.0) and `osv-scanner` both consume `pylock.toml` directly.

---

## Concept 5 — SBOM in packages (PEP 770)

PEP 770 added Software Bill of Materials to Python packages. The SBOM lives at `.dist-info/sboms/<sbom-id>.cdx.json` (CycloneDX) or `.spdx.json` (SPDX) inside the wheel.

### What's in an SBOM

A SBOM enumerates every dependency a package was *built with* — including pinned hashes, licenses, and (where available) source commits. CycloneDX format is the most common.

```json
{
  "bomFormat": "CycloneDX",
  "specVersion": "1.5",
  "components": [
    {
      "type": "library",
      "name": "pydantic_core",
      "version": "2.27.2",
      "hashes": [{"alg": "SHA-256", "content": "..."}],
      "licenses": [{"license": {"id": "MIT"}}]
    }
  ]
}
```

### Why SBOMs matter

- **Triage at speed.** When a CVE drops in `pydantic-core 2.27.2`, the SBOM tells every consumer "yes, you're affected" or "no, you're on 2.27.3" in seconds — no `pip freeze` archaeology.
- **License compliance.** Auditors can enumerate every dependency's license without running your code.
- **Regulatory readiness.** EU CRA, US Executive Order 14028, and many corporate procurement processes now require SBOMs.

### How to generate

`auditwheel ≥6.5.0` emits CycloneDX SBOMs into wheels by default for projects that include compiled extensions. Pure-Python projects can use:

```bash
$ pip install cyclonedx-bom
$ cyclonedx-py environment > sbom.json
# Place under <pkg>/.dist-info/sboms/sbom.cdx.json before packaging
```

For services (not redistributed packages), generate the SBOM at deploy time:

```bash
$ syft scan dir:. -o cyclonedx-json > sbom.json
# syft is the most-used standalone SBOM generator; works on dirs and containers
```

### Verifying SBOM completeness

```bash
$ pip install pip-audit
$ pip-audit --requirement sbom.json --strict     # scan SBOM for vulnerable components
```

---

## Concept 6 — SLSA v1.2

SLSA (Supply-chain Levels for Software Artifacts) is a framework with three independent tracks: **Source**, **Build**, **Provenance**. Each track has levels 0 → 3 (or 4 for Build).

### Build track (most relevant for Python)

| Level | Requirement | What you get |
|---|---|---|
| **L0** | None | "yolo" |
| **L1** | Provenance exists | A document saying "I built this" |
| **L2** | Hosted, signed provenance | The provenance is signed by a hosted build platform |
| **L3** | Hardened build | Build runs in an isolated, ephemeral environment; build script is in version control |

PyPI Trusted Publishers + PEP 740 + GitHub-hosted runners ≈ **Build L2** today. **L3** requires hardened runners (no SSH, no debug tabs, ephemeral) and source-fetch immutability (commit SHA, not branch).

### Source track

| Level | Requirement |
|---|---|
| **L1** | Source is version-controlled |
| **L2** | History is verified (signed commits, branch protection) |
| **L3** | Two-party review on every change |

You hit L2 with `gitsign` + protected branches. L3 needs CODEOWNERS and required PR reviews.

### Why SLSA matters for you

- **Public projects:** L2 is achievable with the configurations in this stage; L3 is reachable with a few more controls.
- **Internal projects:** even if you don't formally claim a level, the same controls (signed commits, hardened CI, attestation) reduce risk in the same way.
- **Procurement / regulatory:** EU CRA and US EO 14028 increasingly reference SLSA. Tracking your level prepares you for compliance discussions.

### How to claim L3

```yaml
# .github/workflows/release.yml — L3-aiming
on:
  push: { tags: ["v*"] }
permissions:
  id-token: write
  contents: read
  attestations: write   # GitHub Attestations API; bundles SLSA provenance with the artifact

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          ref: ${{ github.sha }}    # immutable; not a branch
          persist-credentials: false
      - run: python -m build

      # Generate SLSA L3 provenance
      - uses: actions/attest-build-provenance@v2
        with:
          subject-path: 'dist/*'

      - uses: pypa/gh-action-pypi-publish@release/v1
```

`actions/attest-build-provenance` is GitHub's official SLSA L3 generator. The artifact gets a verifiable SLSA provenance attestation alongside the PEP 740 attestation.

---

## Concept 7 — Sigstore / cosign / gitsign

Sigstore is the keyless-signing infrastructure underlying PEP 740, SLSA provenance, and modern container signing. Three relevant tools:

- **cosign** — signs and verifies blobs, container images.
- **gitsign** — signs Git commits and tags using OIDC (no GPG keys).
- **sigstore-python** — Python SDK for verifying signatures programmatically.

### Sign every commit (gitsign)

```bash
# Install
$ brew install sigstore/tap/gitsign        # macOS
$ go install github.com/sigstore/gitsign@latest

# Configure
$ git config --global gpg.x509.program gitsign
$ git config --global gpg.format x509
$ git config --global commit.gpgsign true
$ git config --global tag.gpgsign true

# Now every git commit prompts for OIDC (browser flow, ~5 sec)
$ git commit -m "fix: CVE-2026-XXXX"
# >>> Your browser has been opened to visit:
# >>>   https://oauth2.sigstore.dev/auth/...
# >>> commit signed with gitsign
```

### Verify a commit

```bash
$ gitsign verify HEAD \
    --certificate-identity=alice@example.com \
    --certificate-oidc-issuer=https://accounts.google.com
# >>> tlog index: 12345678
# >>> good signature for HEAD
```

The `--certificate-identity` flag pins *who* must have signed; the `--certificate-oidc-issuer` flag pins *which OIDC provider*. Together they prevent a stolen Sigstore credential from a different issuer being used.

### Sign a release artifact (cosign)

```bash
$ cosign sign-blob dist/mypackage-1.0.0-py3-none-any.whl \
    --bundle dist/mypackage-1.0.0-py3-none-any.whl.sigstore.json
```

The `.sigstore.json` bundle contains the signature, the certificate, and the Rekor transparency-log entry. Distribute the bundle alongside the artifact.

### Verify a downloaded artifact

```bash
$ cosign verify-blob dist/mypackage-1.0.0-py3-none-any.whl \
    --bundle dist/mypackage-1.0.0-py3-none-any.whl.sigstore.json \
    --certificate-identity=https://github.com/your-org/mypackage/.github/workflows/release.yml@refs/tags/v1.0.0 \
    --certificate-oidc-issuer=https://token.actions.githubusercontent.com
```

The identity here pins *the workflow*, not a person — that's the Trusted-Publishers / OIDC pattern.

### Why this works

Sigstore eliminates long-lived signing keys. Every signature ties to an OIDC identity at signing time, recorded in a public transparency log (Rekor). Verification is by *identity policy*, not key fingerprint. A stolen key is impossible because there is no key.

---

## Concept 8 — Dependency confusion (PEP 708)

Dependency confusion: an attacker uploads a package to PyPI with the same name as your *internal* package. Your CI's resolver picks the higher version number — the attacker's — and runs their code.

### The classic incident

In 2021, Alex Birsan ran the same attack against npm, PyPI, and RubyGems and compromised packages at Apple, Microsoft, and others. The same pattern continues to drop CVEs every few months.

### PEP 708 mitigation (provisional)

PEP 708 lets a public index declare "tracks" — metadata that says "this name is also published on a private index, and you should prefer that one." Adoption is partial as of 2026; rely on hash-pinning and explicit index priority for now.

### Practical defenses today

1. **Hash-pin everything.** `pip install --require-hashes -r pylock.toml` refuses to install any package whose hash doesn't match.
2. **Use `--index-url` for private indexes**, not `--extra-index-url`. The latter falls back to PyPI on miss.
3. **Reserve names on PyPI.** If you have an internal `mycorp-utils`, *publish a stub on PyPI* under that name to prevent attackers from claiming it.
4. **`pip` ≥24.x respects `Requires-Dist` more strictly**; upgrade.

Bandit B413 and Semgrep `p/supply-chain` flag `--extra-index-url` patterns.

---

## Concept 9 — `pip-audit` and `osv-scanner` in CI

These are the workhorse tools for "is anything we depend on currently known-vulnerable?"

### `pip-audit`

```bash
$ pip install pip-audit
$ pip-audit                                    # scan current env
$ pip-audit --requirement pylock.toml          # scan a lockfile
$ pip-audit --strict                           # exit non-zero on any finding
```

`pip-audit` queries the OSV database (`osv.dev`) and PyPI's own advisory data. Output includes CVE IDs, severity, and fix versions.

### `osv-scanner`

```bash
$ osv-scanner --lockfile=pylock.toml --recursive
```

`osv-scanner` is multi-ecosystem (Python, npm, Cargo, Go, Maven). For polyglot projects, it's the unified tool.

### CI integration

```yaml
# .github/workflows/security.yml — Stage 6 additions
jobs:
  pip-audit:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
      - run: pip install pip-audit
      - run: pip-audit --strict --requirement pylock.toml

  osv-scanner:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: google/osv-scanner-action/osv-scanner-action@v2
        with:
          scan-args: |-
            --lockfile=pylock.toml
            --recursive
            --skip-git
```

Run on every PR, nightly, and on receipt of advisory webhooks.

### Renovate / Dependabot

Keep dependencies fresh automatically.

```json
{
  "extends": ["config:base"],
  "lockFileMaintenance": { "enabled": true, "schedule": ["before 5am on monday"] },
  "vulnerabilityAlerts": { "enabled": true, "schedule": ["at any time"] },
  "packageRules": [
    {
      "matchUpdateTypes": ["patch", "pin"],
      "automerge": true,
      "automergeType": "branch"
    }
  ]
}
```

Patch updates auto-merge on green CI; minor updates need human review; major updates are tracked as stories.

---

## Concept 10 — conda-forge specifics

conda-forge is the largest community Python channel and warrants its own discipline.

### Feedstock provenance

Each conda-forge package lives in a *feedstock* repository (`github.com/conda-forge/<package>-feedstock`). The recipe is reviewed when the feedstock is created or when a maintainer is added. Builds run on shared CI; the staging channel `cf-staging` plus per-feedstock secret tokens scope uploads.

The 2025 conda-forge audit (CON-01, public) confirmed BINSTAR token exposure during 2025-02 → 2025-04 (CVE-2025-31484); response was rotation, scope reduction, an OSTIF audit, and a public post-mortem at `conda-forge.org/blog/`. Treat conda-forge as community-trusted, not high-assurance.

### Version-tracking integrity

conda-forge feedstocks track upstream releases via `version.yaml` and the `regro-cf-autotick-bot`. The bot uses a feedstock's `meta.yaml` and a per-source URL pattern to detect new versions.

For high-assurance: pin to a specific feedstock commit and verify the upstream tarball's hash before bumping.

### Recipe-pinning for reproducibility

```yaml
# conda recipe meta.yaml — pin everything
requirements:
  build:
    - {{ compiler("c") }}        # version pinned by conda-forge global pinnings
  host:
    - python {{ python }}
    - pip
  run:
    - python {{ python }}
    - pydantic >=2,<3            # bound, not unbounded
```

The `{{ compiler("c") }}` and `{{ python }}` Jinja templates resolve to specific versions per the global pinnings file — reproducible across builds.

### Feedstock signing (in progress)

conda-forge does not yet sign packages with Sigstore (as of 2026). Planning is active; track `conda-forge.org/blog/` for the rollout. Until then, package hashes on `conda-forge.org` are the trust root.

---

## Concept 11 — Reviving an unmaintained package — the checklist

A dependency you rely on goes silent. The maintainer is unreachable. You consider forking. The supply-chain risks of taking over a package are nontrivial.

Pre-flight checklist:

1. **Open an issue on the original repo** asking for a maintenance update; wait 30 days.
2. **Email last-active maintainers** via PyPI's `Author-email` field; wait 30 days.
3. **PyPI request for transfer** with documented evidence (PEP 541 — Package Index Name Retention).
4. **Fork** if no transfer; rename to `<pkg>-community` to avoid name confusion.
5. **Add `SECURITY.md`** (Stage 7), Trusted Publishers, attestations, SBOM.
6. **Audit every transitive dependency**: `pip-audit`, `osv-scanner`, mypy `--strict`, CodeQL, Ruff `S`-rules, Bandit. Read the past 24 months of issues.
7. **Pin all hashes** in your fork's lockfile; document each pin in `CHANGELOG.md`.
8. **Resign-the-bus-factor**: at least two contributors with publish access; rotate the publishing OIDC identity quarterly.

### When *not* to revive

- The package's maintenance burden exceeds your team's capacity. Better to migrate to an active alternative or vendor-in (copy code, with attribution and license compliance).
- The package is small enough to inline. A 200-line utility you can vendor directly is rarely worth a maintenance commitment.

### When to revive

- The package has many active downstream users you communicate with regularly (the userbase will help maintain).
- You're already using the package heavily and would otherwise have to fork anyway.
- The original maintainer asks you to take over (formal transfer is best — you inherit the PyPI name and existing trust).

---

## Concept 12 — Continuous dependency hygiene

Beyond CVE scanning, prune what you don't need.

### `deptry` — find unused / missing deps

```bash
$ pip install deptry
$ deptry .
# >>> Missing dependencies in pyproject.toml:
# >>>   - 'requests' (used in src/foo.py)
# >>> Obsolete dependencies in pyproject.toml:
# >>>   - 'beautifulsoup4'
```

Run monthly. Unused dependencies are attack surface.

### `vulture` — find dead code

```bash
$ pip install vulture
$ vulture src/
# >>> src/foo.py:45: unused function 'old_handler' (60% confidence)
```

Dead code is also attack surface. Run with `--min-confidence 80` to reduce false positives; review surviving findings monthly.

### `pip-licenses` — license audit

```bash
$ pip install pip-licenses
$ pip-licenses --format=json --with-urls
# >>> [{"Name": "pydantic", "Version": "2.10.4", "License": "MIT", ...}, ...]
```

Wire into CI; refuse copyleft licenses if your project requires permissive (or vice versa). Many internal compliance teams require this report quarterly.

### Quarterly upgrade cadence

```markdown
| Practice | Cadence |
|---|---|
| Lockfile regeneration | Weekly, automated |
| Patch updates | Auto-merge on green CI |
| Minor updates | Weekly human review |
| Major updates | Tracked as stories; never auto |
| `pip-audit` / `osv-scanner` | Every PR + nightly + on advisory webhook |
| `deptry` / `vulture` | Monthly |
| `pip-licenses` audit | Quarterly |
```

Document this in `SECURITY.md`. Tie KPIs (Stage 7) to the cadence.

---

## Anti-pattern ↔ Safe-pattern catalog

### Pair 1 — Long-lived PyPI token (CWE-1392, the Ultralytics root cause)

```yaml
# Noncompliant
- run: twine upload dist/* --username __token__ --password ${{ secrets.PYPI_TOKEN }}
```

```yaml
# Compliant
- uses: pypa/gh-action-pypi-publish@release/v1
  # OIDC + Trusted Publishers; no token
```

### Pair 2 — Unpinned dependencies (CWE-829)

```toml
[project]
dependencies = ["pydantic", "fastapi"]
```

```toml
# Compliant — bounded versions; full hash-pinning in pylock.toml
[project]
dependencies = ["pydantic>=2,<3", "fastapi>=0.115,<1"]
```

### Pair 3 — `pull_request_target` + checkout of PR (CWE-94, the Ultralytics chain)

```yaml
# Noncompliant — runs PR code with secrets
on: pull_request_target
jobs:
  test:
    steps:
      - uses: actions/checkout@v4
        with: { ref: ${{ github.event.pull_request.head.sha }} }
      - run: ./build.sh    # PR code runs with secrets
```

```yaml
# Compliant — pull_request (no secrets) for tests; pull_request_target only for static analysis without checkout
on: pull_request
```

### Pair 4 — `--extra-index-url` with private index (CWE-829, dependency confusion)

```bash
# Noncompliant
pip install --extra-index-url https://internal/simple foo
# pip might fetch foo from PyPI if the version is higher there
```

```bash
# Compliant
pip install --index-url https://internal/simple foo
# only the internal index is consulted
```

### Pair 5 — No SBOM in distributed package

```python
# Noncompliant — wheel with no SBOM
$ python -m build
```

```bash
# Compliant
$ pip install cyclonedx-bom
$ cyclonedx-py environment > <pkg>/.dist-info/sboms/sbom.cdx.json
$ python -m build
```

### Pair 6 — Unsigned commits

```bash
# Noncompliant
$ git commit -m "fix"
```

```bash
# Compliant
$ git config --global commit.gpgsign true
$ git config --global gpg.format x509
$ git config --global gpg.x509.program gitsign
$ git commit -m "fix"           # signed via OIDC
```

### Pair 7 — No CVE scanning

```yaml
# Noncompliant
jobs:
  test:
    steps: [{run: pytest}]
```

```yaml
# Compliant
jobs:
  test: ...
  pip-audit:
    steps: [{run: "pip-audit --strict"}]
  osv-scanner:
    steps: [{uses: "google/osv-scanner-action/osv-scanner-action@v2"}]
```

### Pair 8 — Resurrecting a package without re-audit

```bash
# Noncompliant — fork → publish; same code, new ownership
```

```bash
# Compliant — checklist from Concept 11; publish only after full audit + SECURITY.md + Trusted Publishers
```

---

## Try-it-yourself prompts

```bash
# 1. Inspect a recent release's PEP 740 attestation
$ pip install pypi-attestations
$ pypi-attestations verify --pypi cryptography 44.0.0
# Predict: which workflow URL appears in the attestation?
```

```bash
# 2. Generate a SBOM for the current Python environment
$ pip install cyclonedx-bom
$ cyclonedx-py environment | jq '.components | length'
# Predict the count for a typical stage-6 conda env.
```

```bash
# 3. Run pip-audit on your active project
$ cd ~/path/to/project
$ pip-audit --requirement requirements.txt
# Predict: any findings? If yes, are they fix-available?
```

```bash
# 4. Check which of your dependencies use Trusted Publishers
$ python - <<'PY'
import requests
DEPS = ["pydantic", "fastapi", "httpx", "structlog", "cryptography", "argon2-cffi"]
for d in DEPS:
    j = requests.get(f"https://pypi.org/pypi/{d}/json").json()
    info = j.get("info", {})
    print(d, "=>", info.get("version"))
PY
# Cross-reference with trailofbits.github.io/are-we-pep740-yet/
```

(Answers: 1 → workflow path of the cryptography release pipeline; varies by version. 2 → typically 30–50 components for the Stage 6 env. 3 → most well-pinned projects: 0; older projects: usually a few medium-severity findings. 4 → most modern major projects are PEP 740-enabled in 2026.)

---

## Hands-on lab — make one of your projects PEP 740 + SLSA-L2

**Goal.** Pick one of your active projects (a personal package, or a small internal tool you control). Take it from "publishes via long-lived token" to "publishes via Trusted Publishers with PEP 740 attestations." Verify the attestation. Sign the release commit with gitsign. Add `pip-audit` + `osv-scanner` to CI.

**Time:** ~120 minutes.

### Steps

1. **PyPI side:** Add a Trusted Publisher; create a `pypi` GitHub Environment with required reviewer.
2. **Repo side:** Replace the publish job with `pypa/gh-action-pypi-publish@release/v1` (no token).
3. **Sign commits:** Configure gitsign locally; verify `git verify-commit HEAD`.
4. **Generate `pylock.toml`:** `pip lock` (or `uv lock`); commit it.
5. **CI security gate:** Add `pip-audit --strict --requirement pylock.toml` and the `osv-scanner` job.
6. **SBOM:** Generate one and include it in the wheel (or in the GitHub Release).
7. **Cut a release:** Push a `v*` tag; observe the workflow; verify the PEP 740 attestation on `pypi.org/p/<your-package>`.

### Verification

```bash
$ pypi-attestations verify --pypi <your-package> <new-version>
# >>> verified: True (workflow=https://github.com/.../release.yml@refs/tags/v...)

$ git verify-commit HEAD
# >>> good signature for HEAD via Sigstore

$ pip-audit --strict --requirement pylock.toml
# >>> No vulnerabilities found.
```

The artifact: a project that meets SLSA Build L2 and ships PEP 740 attestations by default. Replicate to subsequent projects in 30 minutes each.

---

## Tools used in this stage

| Tool | Purpose | Install | Catches | Misses | Docs |
|---|---|---|---|---|---|
| `pip` ≥25.1 | Resolve, install, lock | `conda install pip` | nothing automatic | discipline-based | pip.pypa.io |
| `uv` | Fast resolver + lock + install | `conda install uv` | as above | similarly | docs.astral.sh/uv |
| `pip-audit` | CVE scanning of envs/locks | `conda install pip-audit` | known advisories | unpublished bugs | github.com/pypa/pip-audit |
| `osv-scanner` | Multi-ecosystem CVE scan | binary | broader than pip-audit | as above | google.github.io/osv-scanner |
| `pypa/gh-action-pypi-publish` | OIDC-based publish | GitHub Action | long-lived tokens | nothing on its own | github.com/pypa/gh-action-pypi-publish |
| `pypi-attestations` | PEP 740 verify | `pip install pypi-attestations` | unattested releases | semantic content | github.com/trailofbits/pypi-attestations |
| `gitsign` | Keyless commit signing | `brew install sigstore/tap/gitsign` | unsigned commits | author identity beyond OIDC | docs.sigstore.dev/cosign/sign-with-OIDC/ |
| `cosign` | Sign blobs / containers | `brew install cosign` | unsigned artifacts | as above | docs.sigstore.dev |
| `cyclonedx-bom` (`cyclonedx-py`) | SBOM generation | `conda install cyclonedx-python-lib` | shipped without SBOM | non-Python deps (use `syft`) | github.com/CycloneDX/cyclonedx-python |
| `syft` | Multi-ecosystem SBOM | binary | broader SBOM | language-specific details | github.com/anchore/syft |
| `deptry` | Unused/missing deps | `pip install deptry` | dependency drift | semantic | github.com/fpgmaas/deptry |
| `vulture` | Dead-code detection | `pip install vulture` | unused functions/classes | semantic | github.com/jendrikseipp/vulture |
| Renovate / Dependabot | Auto-PRs for updates | GitHub Apps | stale dependencies | nothing on its own | docs.renovatebot.com / github.com/dependabot |

---

## References

- PEP 440: `peps.python.org/pep-0440/`
- PEP 561: `peps.python.org/pep-0561/`
- PEP 668: `peps.python.org/pep-0668/`
- PEP 708: `peps.python.org/pep-0708/`
- PEP 740: `peps.python.org/pep-0740/`
- PEP 751: `peps.python.org/pep-0751/`
- PEP 770: `peps.python.org/pep-0770/`
- PyPI Trusted Publishers: `docs.pypi.org/trusted-publishers/`
- PyPI Attestations: `docs.pypi.org/attestations/`
- Are we PEP 740 yet?: `trailofbits.github.io/are-we-pep740-yet/`
- SLSA v1.2 spec: `slsa.dev/spec/v1.2/`
- SLSA Source track: `slsa.dev/spec/v1.2/source-requirements/`
- SLSA Build track: `slsa.dev/spec/v1.2/build-requirements/`
- Sigstore: `docs.sigstore.dev`
- gitsign: `docs.sigstore.dev/cosign/sign-with-OIDC/`
- cosign: `docs.sigstore.dev/cosign/overview/`
- CycloneDX spec: `cyclonedx.org`
- SPDX spec: `spdx.dev`
- pip-audit: `github.com/pypa/pip-audit`
- OSV-Scanner: `google.github.io/osv-scanner/`
- OSV.dev: `osv.dev`
- Ultralytics PyPI compromise post-mortem (Dec 2024): `blog.pypi.org/posts/2024-12-11-ultralytics-attack-analysis/`
- Reversing Labs analysis of the same: `reversinglabs.com/blog/compromised-ultralytics-pypi-package-delivers-crypto-coinminer`
- conda-forge security blog: `conda-forge.org/blog/`
- conda-forge audit (CON-01, OSTIF): `ostif.org`
- Renovate: `docs.renovatebot.com`
- Dependabot: `docs.github.com/en/code-security/dependabot`
- Bernat — *Securing the Python Supply Chain*: `bernat.tech/posts/securing-python-supply-chain/`
- Trail of Bits, *Building secure Python packages* series: `blog.trailofbits.com`
- US Executive Order 14028: `whitehouse.gov/briefing-room/presidential-actions/2021/05/12/executive-order-on-improving-the-nations-cybersecurity/`
- EU Cyber Resilience Act: `digital-strategy.ec.europa.eu/en/policies/cyber-resilience-act`

---

## Connections

- **Back to Stage 1g** — long-lived secrets (PyPI tokens) are the structural problem; OIDC is the structural fix.
- **Back to Stage 1h** — `pip-audit` and `osv-scanner` join the static-analysis stack.
- **Back to Stage 5** — your build pipeline is a component with its own STRIDE table; supply-chain controls are mitigations for those threats.
- **Forward to Stage 7** — when a CVE lands in a dependency, the response is a downstream-aware patch + advisory + emergency release.
- **Forward to Stage 8** — model artifacts get the same Sigstore signature + SBOM treatment.
- **Forward to Stage 9** — every quarterly tabletop covers the supply-chain runbook.

---

## Self-check

1. What's the structural fix for the Ultralytics-class compromise?
2. What does PEP 740 prove, and what does it not prove?
3. Why is `--extra-index-url` worse than `--index-url` for private packages?
4. What's the difference between SLSA Build L2 and L3?
5. Why is gitsign preferable to GPG for commit signing in 2026?
6. When would you use `osv-scanner` over `pip-audit`?
7. What's the practical difference between `pylock.toml` (PEP 751) and `requirements.txt` with hashes?
8. After the conda-forge token-exposure incident (CVE-2025-31484), what's the appropriate level of trust for conda-forge packages?

<details>
<summary>Answers</summary>

1. PyPI Trusted Publishers (OIDC, ephemeral, scoped to one workflow). The OIDC token is valid ~5 minutes, tied to a specific commit + workflow; even if exfiltrated, it's useless minutes later. The Ultralytics chain becomes structurally impossible.
2. PEP 740 attestations prove the artifact was built by the named workflow, on the named platform, from the named commit, with the named digest. They do *not* prove the source code is benign (a compromised contributor can still produce attested artifacts) and do *not* prove reproducibility (need SLSA L3+).
3. `--extra-index-url` consults both indexes and picks the highest version; an attacker who claims your internal package name on PyPI with a higher version wins. `--index-url` consults only the named index; no PyPI fallback.
4. L2 = hosted, signed provenance from a hosted build platform. L3 = hardened build environment (no SSH, ephemeral runners), source is fetched immutably (commit SHA), build script is fully version-controlled. PyPI Trusted Publishers + GitHub-hosted runners is L2; getting to L3 requires `actions/attest-build-provenance` and stricter workflow hygiene.
5. gitsign uses Sigstore OIDC: keyless, ephemeral certificates, tied to your identity provider, recorded in a public transparency log. No long-lived GPG key to lose, rotate, or have stolen. Identity-policy verification (`--certificate-identity`) is more robust than pinning a key fingerprint.
6. `osv-scanner` is multi-ecosystem (Python, npm, Cargo, Go, Maven). Use it for polyglot projects, container images, or when you want a single CLI for all scanning. `pip-audit` is Python-specific and integrates more deeply with PyPI advisories.
7. `pylock.toml` is PEP-standardized; tool-portable (pip, uv, future tools all read/write the same format). `requirements.txt --hash` is an ad-hoc convention. Functionally equivalent today; `pylock.toml` is the long-term answer.
8. Community-trusted, not high-assurance. The CON-01 audit found a real exposure window; package signing via Sigstore is in progress but not yet shipped. For high-assurance, pin to specific feedstock commits and verify upstream tarball hashes manually; for routine use, conda-forge is fine but treat its trust model as similar to PyPI's pre-Trusted-Publishers era.

</details>

---

## Lesson → / For future → / Automate it → / Watch out for → / Post-mortem →

- **Lesson →** every artifact has a publisher identity, not a token. Every commit has a Sigstore signature, not a GPG key. Every dependency has a hash, an SBOM entry, and a CVE scan on every PR. The structural fixes exist; adoption is the work.
- **For future →** every new project starts with Trusted Publishers configured *before* the first release. The release workflow is the same template across projects; the per-project config is small (`pyproject.toml` packaging metadata + `pylock.toml`).
- **Automate it →** `pip-audit --strict` and `osv-scanner` in CI; Renovate for daily updates; a quarterly cron that runs `deptry`, `vulture`, `pip-licenses` and posts findings to your dashboard. Pre-commit refuses any commit with `--extra-index-url`.
- **Utility improvement →** `conda-helpers/security/release/` — a directory containing the GitHub Actions templates (`release.yml` for Trusted Publishers, `security.yml` for the scan jobs), the `SECURITY.md` template (full version comes in Stage 7), and the `pyproject.toml` snippet with packaging best practices. Drop into every new project.
- **Watch out for →** "we'll set up Trusted Publishers next quarter" — that's how the Ultralytics-class compromise lands. Day-one or never; retrofitting is harder than starting clean.
- **Post-mortem →** for every supply-chain CVE you read about (Python or otherwise), name (a) which control would have prevented it, (b) which scanner would have caught it, (c) which adoption gap let it happen. Pattern reveals which controls your own projects most need to prioritize.

---

**Docs →** Store this stage at `docs/learning/security/07-stage6-supply-chain-security.md`. Cross-link from `00-master-index.md`. The `release.yml` and `security.yml` templates from the lab belong in `conda-helpers/security/release/`.

---

**Next:** [`08-stage7-vulnerability-response-and-disclosure.md`](./08-stage7-vulnerability-response-and-disclosure.md) — Vulnerability Response & Disclosure.
