---
type: Reference
title: 'Phase 6 Walkthrough: Polish, Publication, OSS Extract'
description: Phase 5 ended last week. The transitive-closure path is 12× faster. abi3 wheels build green across four platforms. The free-threading experiment is documented with a "wait" recomme.
tags:
- tqr
- coding
- python
- masterpiece-project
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

# Phase 6 Walkthrough: Polish, Publication, OSS Extract

> **Period:** Month 12 (~30 hours over 4 weeks) | **What ships:** Conference talk submitted; documentation site live; one OSS library on PyPI with full release pipeline; year-1 retrospective written

---

## Where you are now

Phase 5 ended last week. The transitive-closure path is 12× faster. abi3 wheels build green across four platforms. The free-threading experiment is documented with a "wait" recommendation. Eleven blog posts are out; the production service has been running for ~five months without incident; the eval suite has caught two real prompt regressions before they shipped.

You have a production system. You have ~27 ADRs. You have eleven blog posts. You have a service that hundreds of CVE triages have flowed through. Every artifact a Staff promotion conversation would ask for, exists.

Phase 6 is not about building more. It's about turning what exists into **evidence other humans can absorb in fifteen minutes**. That sounds smaller than the previous phases. It is. It also takes longer than you expect.

Four deliverables for the final month:

1. **Supply-chain hardening** — every release now ships with PEP 740 attestations, SLSA L3 provenance, a CycloneDX SBOM-in-wheel.
2. **A documentation site** at `condagraph.example.com/docs/` built with MkDocs Material.
3. **One OSS library extracted** from the project and published to PyPI with the full release pipeline.
4. **A conference talk submission**, a final blog post (#12), and the year-1 retrospective.

---

## Week 1: Supply-chain hardening

Phase 6 starts with the release pipeline because every subsequent week needs to *release things*. Get the pipeline right first; then every artifact you produce benefits.

The release workflow gets a full rewrite:

```yaml
# .github/workflows/release.yml
# Why: PyPI Trusted Publishers + PEP 740 attestations + SLSA L3 + SBOM-in-wheel
name: Release

on:
  push:
    tags: ['v*']

permissions:
  id-token: write       # required for PyPI OIDC
  attestations: write   # required for PEP 740 attestations
  contents: write       # GitHub release
  packages: read

jobs:
  wheels:
    name: Build wheels on ${{ matrix.os }} (${{ matrix.arch }})
    runs-on: ${{ matrix.os }}
    strategy:
      fail-fast: false
      matrix:
        include:
          - { os: ubuntu-latest,    arch: x86_64 }
          - { os: ubuntu-24.04-arm, arch: aarch64 }
          - { os: macos-latest,     arch: arm64 }
          - { os: windows-latest,   arch: AMD64 }
    steps:
      - uses: actions/checkout@v4
      - uses: dtolnay/rust-toolchain@stable
      - uses: pypa/cibuildwheel@v3
        env:
          CIBW_BUILD: "cp310-*"
          CIBW_ARCHS: ${{ matrix.arch }}
      - uses: actions/upload-artifact@v4
        with:
          name: wheels-${{ matrix.os }}-${{ matrix.arch }}
          path: wheelhouse/*.whl

  sdist:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v8
      - run: uv build --sdist
      - uses: actions/upload-artifact@v4
        with: { name: sdist, path: dist/*.tar.gz }

  provenance:
    needs: [wheels, sdist]
    runs-on: ubuntu-latest
    steps:
      - uses: actions/download-artifact@v4
        with: { merge-multiple: true, path: dist }
      - name: Generate SLSA provenance
        uses: slsa-framework/[email protected]
        with:
          base64-subjects: ${{ needs.wheels.outputs.subjects }}
      - name: Generate CycloneDX SBOM
        run: |
          uv tool install cyclonedx-bom
          cyclonedx-py environment --output-format json --output-file sbom.cdx.json
      - uses: actions/upload-artifact@v4
        with: { name: provenance, path: '*.intoto.jsonl sbom.cdx.json' }

  publish:
    needs: [wheels, sdist, provenance]
    environment: pypi    # configured in PyPI as Trusted Publisher
    runs-on: ubuntu-latest
    steps:
      - uses: actions/download-artifact@v4
        with: { merge-multiple: true, path: dist }
      - name: Publish to PyPI (with PEP 740 attestations)
        uses: pypa/[email protected]
        with:
          attestations: true   # auto-generates and uploads PEP 740 attestation

  github-release:
    needs: publish
    runs-on: ubuntu-latest
    steps:
      - uses: actions/download-artifact@v4
        with: { merge-multiple: true, path: dist }
      - uses: softprops/action-gh-release@v2
        with:
          files: |
            dist/*
            sbom.cdx.json
          generate_release_notes: true
```

Four security layers in one file:

**Trusted Publishers (OIDC).** No API token in the repo. The PyPI project is configured to trust *this specific workflow* from *this specific repo*. The `id-token: write` permission lets GitHub mint a short-lived OIDC token that PyPI verifies. If the workflow file gets modified maliciously, the OIDC claims change and PyPI rejects the upload.

**PEP 740 attestations.** The `attestations: true` flag in the publish action automatically generates a Sigstore-signed statement saying "this wheel was built by *this* workflow run from *this* commit." Downstream consumers can verify the provenance via `pypi-attestations` — the chain of custody from commit to wheel is cryptographically tied.

**SLSA L3 provenance.** The `slsa-github-generator` action emits a non-forgeable provenance document tying the artifact to the GitHub Actions run that built it. Combined with PEP 740, you get the full SLSA Build Track L3 picture.

**CycloneDX SBOM.** A complete inventory of dependencies is generated at build time and attached to the GitHub Release. When (not if) a future CVE affects a transitive dep, downstream consumers can grep the SBOM to know whether they're affected.

The first tag push (`v0.6.0`) takes ~18 minutes to produce a release. The output:

- 4 wheels (one per platform), each with a `.publish.attestation` sibling on PyPI
- 1 sdist with the same
- 1 `provenance.intoto.jsonl` SLSA statement
- 1 `sbom.cdx.json` CycloneDX SBOM
- 1 GitHub Release linking all of the above

Verify the chain works:

```console
$ uv tool install pypi-attestations
$ uv pip download condagraph==0.6.0 --no-deps -d /tmp/verify
$ pypi-attestations verify pypi /tmp/verify/condagraph-0.6.0-py3-none-any.whl
OK: condagraph-0.6.0-py3-none-any.whl  attested-by github.com/youruser/condagraph .github/workflows/release.yml
```

ADR 0028 records the release-philosophy commitment:

> Every release of CondaGraph from v0.6.0 onward ships with PEP 740 attestations
> and SLSA L3 provenance. No release will skip these gates. If the CI workflow
> regresses, the release is held until the workflow regression is fixed.
> Provenance is a property, not a feature.

---

## Week 2: The documentation site

MkDocs Material is the default for Python OSS in 2026. Five files configure the entire site:

```yaml
# mkdocs.yml
# Why: minimal config, opinionated defaults, fast nav
site_name: CondaGraph
site_url: https://condagraph.example.com/docs/
repo_url: https://github.com/youruser/condagraph
repo_name: youruser/condagraph

theme:
  name: material
  features:
    - navigation.tabs
    - navigation.sections
    - navigation.expand
    - content.code.copy
    - content.code.annotate
    - search.suggest
    - search.highlight
  palette:
    - scheme: default
      primary: deep purple
      toggle: { icon: material/brightness-7, name: Switch to dark mode }
    - scheme: slate
      primary: deep purple
      toggle: { icon: material/brightness-4, name: Switch to light mode }

plugins:
  - search
  - mkdocstrings:
      handlers:
        python:
          options:
            show_source: true
            show_root_heading: true
  - git-revision-date-localized

markdown_extensions:
  - admonition
  - pymdownx.details
  - pymdownx.superfences
  - pymdownx.tabbed:
      alternate_style: true
  - pymdownx.highlight:
      anchor_linenums: true
  - toc:
      permalink: true

nav:
  - Home: index.md
  - Getting Started:
      - Installation: getting-started/install.md
      - First query: getting-started/first-query.md
      - MCP setup: getting-started/mcp.md
  - Architecture:
      - Overview: architecture/overview.md
      - The graph engine: architecture/graph.md
      - The event pipeline: architecture/events.md
      - AI integration: architecture/ai.md
  - Operations:
      - Runbook: ops/runbook.md
      - SLOs: ops/slos.md
      - Chaos day report: ops/chaos-day-1.md
  - Decision Records:
      - 0001 Record architecture decisions: adr/0001.md
      # ... all 30 ADRs auto-listed via gen-files plugin ...
  - API Reference: api.md
  - Blog:
      - 2026/Q3 Building a graph from scratch: blog/2026-09-graph-scratch.md
      # ... 12 blog posts ...
  - About:
      - Year-1 retrospective: about/year-1-retro.md
```

The trick that earns the time investment: `mkdocstrings` auto-generates API reference from Python docstrings. The `api.md` file is literally:

```markdown
# API Reference

## Graph engine

::: condagraph.kahn
    options:
      members: [kahn_sort, TopologicalOrder, Cycle]

::: condagraph.transitive

## Models

::: condagraph.models

## Storage

::: condagraph.storage.repository
::: condagraph.storage.dynamodb_repo
```

Every public function and class with a docstring appears in the rendered site with type signatures, source links, and examples. Future-you, six months from now, looking up a function: this is for you.

Deploy via GitHub Pages on every push to `main`:

```yaml
# .github/workflows/docs.yml
name: Docs
on:
  push:
    branches: [main]
permissions: { contents: write, pages: write, id-token: write }
jobs:
  build-deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with: { fetch-depth: 0 }   # required for git-revision-date plugin
      - uses: astral-sh/setup-uv@v8
      - run: uv sync --group docs
      - run: uv run mkdocs gh-deploy --force
```

The site is live ~3 minutes after merge. The `docs` dependency group:

```toml
# pyproject.toml — added section
[dependency-groups]
docs = [
    "mkdocs-material>=9.5",
    "mkdocstrings[python]>=0.27",
    "mkdocs-git-revision-date-localized-plugin>=1.3",
]
```

ADR 0029 records why MkDocs over Sphinx:

> MkDocs Material picked over Sphinx for: (1) Markdown source (matches blog/ADR
> format, no rST context switch), (2) mkdocstrings auto-generates API ref from
> docstrings, (3) the default Material theme is production-quality without
> customization, (4) 3-minute deploy from push.
>
> Trade-off: less powerful for ReadTheDocs-style multi-version docs. Acceptable
> for a single-version project at this stage. Revisit if the project ever needs
> per-major-version doc trees.

---

## Week 3: The OSS extract

The candidate for extraction is `condagraph.safe_types` — the `PathFromStr`, `UUIDFromStr`, `DateTimeFromStr`, `IPv4FromStr` boundary-coercion aliases from Phase 1. It's a 60-line utility that solves a problem every Pydantic-V2-strict-mode user hits. Perfect OSS scope: small, useful, well-defined.

The extracted library lives in its own repo: `youruser/pydantic-safe-types`. Repo structure:

```
pydantic-safe-types/
├── README.md
├── LICENSE                          # MIT
├── CHANGELOG.md
├── pyproject.toml
├── src/
│   └── pydantic_safe_types/
│       ├── __init__.py
│       ├── py.typed                 # PEP 561 marker
│       └── _aliases.py
├── tests/
│   ├── test_aliases.py
│   └── test_yaml_integration.py
├── docs/
│   ├── index.md
│   ├── usage.md
│   └── changelog.md
├── changes/                         # towncrier fragments
│   └── 1.feature.md
├── mkdocs.yml
└── .github/workflows/
    ├── ci.yml
    └── release.yml
```

The full `pyproject.toml` (this is what enables the release pipeline + tooling):

```toml
# pyproject.toml
[build-system]
requires = ["hatchling>=1.29"]      # 1.29+ for PEP 770 SBOM-in-wheel
build-backend = "hatchling.build"

[project]
name = "pydantic-safe-types"
version = "1.0.0"
description = "Boundary-coercion type aliases for Pydantic V2 strict mode"
readme = "README.md"
license = { file = "LICENSE" }
authors = [{ name = "maintainer Lytvynenko", email = "[email protected]" }]
requires-python = ">=3.10"
keywords = ["pydantic", "validation", "types", "yaml", "coercion"]
classifiers = [
    "Development Status :: 5 - Production/Stable",
    "License :: OSI Approved :: MIT License",
    "Programming Language :: Python :: 3 :: Only",
    "Programming Language :: Python :: 3.10",
    "Programming Language :: Python :: 3.11",
    "Programming Language :: Python :: 3.12",
    "Programming Language :: Python :: 3.13",
    "Programming Language :: Python :: 3.14",
    "Typing :: Typed",
]
dependencies = ["pydantic>=2.0"]

[project.urls]
Homepage      = "https://github.com/youruser/pydantic-safe-types"
Documentation = "https://youruser.github.io/pydantic-safe-types/"
Issues        = "https://github.com/youruser/pydantic-safe-types/issues"
Changelog     = "https://github.com/youruser/pydantic-safe-types/blob/main/CHANGELOG.md"

[dependency-groups]
dev  = ["pytest>=8", "pytest-cov>=7", "ruff>=0.15", "mypy>=1.13", "pyyaml"]
docs = ["mkdocs-material>=9.5", "mkdocstrings[python]>=0.27"]

[tool.ruff]
target-version = "py310"
line-length    = 100

[tool.mypy]
strict = true
python_version = "3.10"

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts   = ["--cov=src", "--cov-branch", "--cov-fail-under=95"]

[tool.towncrier]
package   = "pydantic_safe_types"
directory = "changes"
filename  = "CHANGELOG.md"
title_format = "## [{version}] - {project_date}"
[[tool.towncrier.type]]
directory   = "feature"
name        = "Features"
showcontent = true
[[tool.towncrier.type]]
directory   = "bugfix"
name        = "Bug Fixes"
showcontent = true
```

The library itself is the same 60 lines you wrote in Phase 1 — copy-pasted, with a tighter docstring and one new public symbol (`__all__`):

```python
# src/pydantic_safe_types/_aliases.py
# Why: published 1:1 from CondaGraph's safe_types.py; the original is now the test bed
"""Boundary-coercion type aliases for Pydantic V2 strict mode.

YAML and JSON parsers return primitives (str, int). Pydantic V2 in strict mode
refuses to coerce those primitives to richer types (Path, UUID, datetime). The
correct fix is a BeforeValidator at the boundary, which these aliases provide.
"""
from datetime import datetime
from ipaddress import IPv4Address
from pathlib import Path
from typing import Annotated
from uuid import UUID
from pydantic import BeforeValidator

__all__ = [
    "PathFromStr", "UUIDFromStr", "DateTimeFromStr", "IPv4FromStr",
]

def _to_path(v: object) -> Path:
    if isinstance(v, Path): return v
    if isinstance(v, str):  return Path(v)
    raise TypeError(f"cannot coerce {type(v).__name__} to Path")

def _to_uuid(v: object) -> UUID:
    if isinstance(v, UUID): return v
    if isinstance(v, str):  return UUID(v)
    raise TypeError(f"cannot coerce {type(v).__name__} to UUID")

def _to_dt(v: object) -> datetime:
    if isinstance(v, datetime): return v
    if isinstance(v, str):      return datetime.fromisoformat(v)
    raise TypeError(f"cannot coerce {type(v).__name__} to datetime")

def _to_ipv4(v: object) -> IPv4Address:
    if isinstance(v, IPv4Address): return v
    if isinstance(v, str):         return IPv4Address(v)
    raise TypeError(f"cannot coerce {type(v).__name__} to IPv4Address")

PathFromStr     = Annotated[Path,        BeforeValidator(_to_path)]
UUIDFromStr     = Annotated[UUID,        BeforeValidator(_to_uuid)]
DateTimeFromStr = Annotated[datetime,    BeforeValidator(_to_dt)]
IPv4FromStr     = Annotated[IPv4Address, BeforeValidator(_to_ipv4)]
```

The `__init__.py` re-exports:

```python
# src/pydantic_safe_types/__init__.py
from pydantic_safe_types._aliases import (
    PathFromStr, UUIDFromStr, DateTimeFromStr, IPv4FromStr,
)
__version__ = "1.0.0"
__all__ = ["PathFromStr", "UUIDFromStr", "DateTimeFromStr", "IPv4FromStr"]
```

The README is short and motivates the library in 30 seconds — that matters more than any other doc for OSS adoption:

```markdown
# pydantic-safe-types

Boundary-coercion type aliases for Pydantic V2 strict mode.

## Why

YAML and JSON parsers return strings. Pydantic V2 in `strict=True` mode refuses
to coerce strings to `Path`, `UUID`, `datetime`, or `IPv4Address`. The fix is a
`BeforeValidator` at the boundary. This library packages the four aliases you
actually need into 60 lines of code, fully typed, zero dependencies beyond Pydantic.

## Install

```bash
pip install pydantic-safe-types
```

## Use

```python
from pydantic import BaseModel, ConfigDict
from pydantic_safe_types import PathFromStr, DateTimeFromStr

class Config(BaseModel):
    model_config = ConfigDict(strict=True)
    log_dir: PathFromStr
    created_at: DateTimeFromStr

# This now works, even though the YAML parsed both fields as strings:
Config(log_dir="/var/log/app", created_at="2026-09-04T12:00:00Z")
```

## What's included

- `PathFromStr` — `pathlib.Path`
- `UUIDFromStr` — `uuid.UUID`
- `DateTimeFromStr` — `datetime.datetime` (ISO-8601)
- `IPv4FromStr` — `ipaddress.IPv4Address`

## License

MIT.
```

CondaGraph now imports *from* this library instead of carrying its own copy:

```python
# src/condagraph/safe_types.py — now just a re-export shim for backward compat
from pydantic_safe_types import (
    PathFromStr, UUIDFromStr, DateTimeFromStr, IPv4FromStr,
)
__all__ = ["PathFromStr", "UUIDFromStr", "DateTimeFromStr", "IPv4FromStr"]
```

Tag `v1.0.0` in the new repo. The release workflow (copy of the one from week 1) runs. ~12 minutes later, `pydantic-safe-types` is on PyPI with attestations + SLSA L3 + SBOM.

Announce it: one short blog post (this becomes blog #12 — see week 4), one r/Python post, one Bluesky/Mastodon post. Submit it to the awesome-pydantic list. Done.

ADR 0030 records the extraction philosophy:

> Extracting a single utility per year keeps OSS overhead manageable. Future
> extractions are evaluated by: (1) is the utility self-contained? (2) does it
> solve a problem outside CondaGraph? (3) can it be maintained in <2 hours/quarter?
> `pydantic-safe-types` meets all three. The Rust `graph_solver` from Phase 5 is
> a candidate for next year; it does not currently meet criterion (2) — its API
> is too CondaGraph-specific to be generally useful.

---

## Week 4: The talk, the final blog, the year retro

### The conference talk submission

The talk is the year's story compressed to 30 minutes. Most CFPs want three things: title, abstract, outline. The submission that landed:

```markdown
# Title
Building, evaluating, and operating an AI-augmented dependency graph service
— what one year of solo work taught me

## Abstract (max 250 words)

In 2026 I set myself a challenge: in 6 hours per week for one year, build a
production cloud-native service that combines distributed-systems patterns,
modern AI engineering, and Rust performance work — and operate it in production.
The result is CondaGraph: a service that ingests conda-forge feedstock changes
in real time, answers dependency queries via REST and MCP, and runs an
AI-assisted CVE triage workflow with versioned prompts and CI evals.

This talk is not about CondaGraph specifically. It is about what I learned
trying to make every part of a 2026 Python production service work: SLSA L3
attestations on every release, OpenTelemetry traces across SNS/SQS/Lambda,
Pydantic V2 strict-mode boundary coercion, FastAPI vs Powertools cold-start
trade-offs, single-table DynamoDB for graph workloads, PyO3 0.28 with
free-threading-safe modules, Inspect AI for offline evals, promptfoo for CI
regression gates, MCP server scaffolding, and the cibuildwheel matrix that
made the Rust hot path shippable.

I will share three things that surprised me, three patterns I now consider
non-negotiable, and the calibrated retrospective of what shipped versus
what I'd planned to ship. Attendees will leave with a concrete template
for their own year-long project, a list of patterns to copy, and the
honest cost in hours of each layer.

## Outline
- 5 min: The project and why I chose it
- 8 min: The three patterns I now consider non-negotiable
- 8 min: The three things that surprised me
- 6 min: Calibrated retrospective and what's in the repo
- 3 min: Q&A
```

Submit to EuroPython 2026 (if window is open) or PyCon US 2027. Submission is the deliverable. Acceptance is a bonus. If accepted, that's another month-long deliverable (preparing the talk); if rejected, the abstract becomes the structure for blog post #12.

### The year-1 retrospective

This is the artifact that closes the loop on the entire year. It lives at `docs/retrospectives/year-1.md` and is roughly 1500 words. The template:

```markdown
# CondaGraph Year-1 Retrospective

## What I committed to (overview, month 0)

[Copy the original commitment from the masterpiece overview]

## What I shipped

### Phase 1: Local graph engine
- [list of actual deliverables]
- Variance from spec: [e.g. "1 GoF refactor not 3; other 2 moved to Phase 2"]

### Phase 2: API + persistence
[same structure for each phase]

...

### Phase 6: Polish + publication
[same]

## The five most important things this year proved

1. [Concrete claim backed by evidence, e.g. "I can operate a production
   distributed system" — pointing to chaos-day report]
2. [...]
3. [...]
4. [...]
5. [...]

## The three things that didn't go as planned

1. [Honest account, e.g. "Free-threading deployment was deferred; ecosystem
   wasn't ready" — pointing to ADR 0027]
2. [...]
3. [...]

## Calibration data: estimate vs actual

| Phase | Estimated hours | Actual hours | Ratio |
|---|---|---|---|
| 0     | 12   | 14   | 1.17 |
| 1     | 50   | 58   | 1.16 |
| 2     | 50   | 47   | 0.94 |
| 3     | 80   | 92   | 1.15 |
| 4     | 50   | 48   | 0.96 |
| 5     | 50   | 41   | 0.82 |
| 6     | 30   | 35   | 1.17 |
| Total | 322  | 335  | 1.04 |

I consistently underestimated phases that involved infrastructure setup
(0, 1, 3, 6) and slightly overestimated phases that built on prior layers
(2, 4, 5). Calibration ratio of ~1.04 across the year is acceptable;
ratio of ~1.15 on infrastructure-heavy phases is my "personal multiplier"
worth applying to future estimates.

## What I would do differently if I started today

[Honest list of 3-5 concrete things]

## What I will use this for

[Promotion conversation; specific evidence pointers; what the next year
of work looks like building on this foundation]

## Acknowledgments

[People who reviewed proposals, gave feedback on blog drafts, etc.
This matters more than people think for both gratitude and visibility.]
```

The calibration table is the part that will most surprise a Staff promotion conversation. Most engineers cannot show year-over-year estimate-vs-actual data. You can. That is itself a Staff-level signal.

### Blog post #12

The final blog post writes the year's arc compactly. Outline:

1. **What I built and why** (3 paragraphs)
2. **The architecture in one diagram** (the diagram from overview doc)
3. **The five patterns I now consider non-negotiable** (paraphrased from the talk)
4. **The three surprises** (paraphrased from the talk)
5. **What the eleven prior blog posts add up to** (linked index)
6. **The library you can install today** (`pip install pydantic-safe-types`)
7. **What I'm doing in year 2** (one short paragraph)

Title: *"What I learned building, evaluating, and operating a production AI-augmented service in 6 hours per week for a year."* Long but search-friendly. Cross-post to dev.to and HN. Link from your `staffeng.com` profile.

### Final tasks

- All ADRs reviewed; cross-references updated.
- Mentorship artifact: hand the runbook and onboarding doc to a junior colleague at Anaconda. Have them attempt to deploy a fresh stack from the docs alone. Time how long it takes. Fix what they get stuck on. Document the timing.
- One internal lunch-and-learn presentation at Anaconda. Same material as the conference talk, internal audience. Recorded if possible.
- Phase 6 retro written.

---

## What's in the repo at end of Phase 6 (and the year)

```
condagraph/
├── site/                              ← MkDocs Material output (gh-pages branch)
├── docs/
│   ├── adr/{0001..0030}.md            ← 30 ADRs
│   ├── retrospectives/
│   │   ├── phase-{1..6}.md
│   │   └── year-1.md                  ← THE deliverable
│   ├── reflections/2026-06.md … 2027-05.md  ← 12 monthly reflections
│   ├── runbook.md
│   ├── chaos-day-1.md
│   ├── onboarding.md                  ← tested by junior
│   ├── perf/{profile-2027-Q1.md, free-threading-2027-Q1.md}
│   └── talk/2026-eurpython-submission.md
├── blog/                              ← 12 published posts; canonical sources
│   ├── 01-what-im-building.md
│   ├── 02-graph-from-scratch.md
│   ├── ...
│   └── 12-year-retrospective.md
├── infra/, rust/, src/, tests/, evals/, benches/, migrations/  ← all prior phases unchanged
├── pyproject.toml                     ← v0.6.0 published with attestations
├── mkdocs.yml
└── .github/workflows/
    ├── ci.yml, eval.yml, wheels.yml, release.yml, docs.yml

# Separately, the OSS extract repo:
pydantic-safe-types/
├── README.md, LICENSE, CHANGELOG.md
├── pyproject.toml
├── src/pydantic_safe_types/{__init__.py, py.typed, _aliases.py}
├── tests/{test_aliases.py, test_yaml_integration.py}
├── docs/
├── mkdocs.yml
└── .github/workflows/{ci.yml, release.yml}
```

Final stats:
- ~3500 lines of Python in CondaGraph
- ~250 lines of Rust
- ~80 lines in `pydantic-safe-types`
- ~6500 lines of Markdown (specs, ADRs, reflections, retros, blog posts)
- 30 ADRs
- 12 blog posts
- 6 retrospectives + 1 year retro
- 1 OSS library on PyPI
- 1 conference talk submitted

The Markdown-to-code ratio (~6500/3750 ≈ 1.7×) is the actual signature of a Staff-shaped project. Tutorials show you code. Production proves you think.

---

## The promotion conversation, ready

Three months later, the promotion conversation arrives. You don't have to assemble evidence — it's been assembled all year. The packet writes itself:

| Staff competency | Single most concrete artifact to cite |
|---|---|
| Designs systems end-to-end | The architecture diagram + ADR index |
| Operates production systems | The chaos-day report + 6-month uptime numbers |
| Cross-domain technical depth | The five-phase progression: graph → DB → cloud → AI → Rust |
| Distributed-systems judgment | DDIA-vocabulary in the design docs + ADR 0011 (DDB choice) |
| Modern AI engineering | The eval suite results, prompt versioning, refusal handling |
| Visible expertise | 12 blog posts + conference talk submission + OSS library |
| Influence without authority | The 6 proposal documents circulated, the mentorship artifact |
| Architectural decision-making | 30 ADRs with rationale and rejected alternatives |
| Mentoring & knowledge transfer | Onboarding guide (tested), internal lunch-and-learn |
| Finishes what you start | The year-1 retrospective with the calibration table |

If even half of these cells point to concrete artifacts, the conversation is no longer about whether to promote — it's about how soon.

---

## Closing sections

**Lesson →** Phase 6's defining lesson is that *making your work legible to others* is itself engineering, not marketing. A production system without a runbook is a liability; the same system with an ADR-indexed documentation site, attested releases, and a published OSS extract is a portfolio. The legibility work in this month converts the prior eleven months from "things I did" into "evidence anyone can absorb."

**For future →** Year 2 builds on this base. Pick one direction (probably AI engineering, given 2026 trends + your eval-suite head start) and go three layers deeper. Don't restart; deepen. The same masterpiece-project framework applies — write the next year's spec on the same template you wrote this year's, treating year 1's retro as your calibration data.

**Automate it →** Add to `conda-helpers/release/`:

```python
# conda-helpers/release/release_check.py
# Why: verify a release artifact carries all the provenance it should
import subprocess, sys
from pathlib import Path

def check(wheel: Path, expected_repo: str) -> bool:
    """Verify: PEP 740 attestation present + SLSA provenance + SBOM."""
    checks = {
        "PEP 740 attestation": (wheel.with_suffix(".whl.publish.attestation")).exists(),
        "SLSA provenance":      (wheel.parent / f"{wheel.stem}.intoto.jsonl").exists(),
        "SBOM (CycloneDX)":     any(wheel.parent.glob("sbom.cdx.json")),
    }
    failed = [name for name, ok in checks.items() if not ok]
    for name, ok in checks.items():
        print(f"  [{'OK' if ok else 'MISSING'}] {name}")
    if failed:
        print(f"\n✗ Release verification failed: missing {failed}")
        return False
    print("\n✓ Release verification passed")
    return True

if __name__ == "__main__":
    sys.exit(0 if check(Path(sys.argv[1]), sys.argv[2]) else 1)
```

Wire into `release.yml` as a final gate before the GitHub Release step.

**Watch out for →**
1. Spending Phase 6 on more *building*. The temptation is real. Resist it. Phase 6 is for legibility, not features.
2. Publishing OSS without `py.typed` marker. Downstream users get no type info and `mypy --strict` breaks.
3. Skipping the calibration table in the year retro. It is the most uncomfortable section to write and the most valuable.
4. Treating the conference talk submission as optional. Submitting (even if rejected) is a separate skill from delivering; both are Staff-level.
5. Forgetting to actually *publish* the documentation site. Building it without deploying is the most common Phase 6 self-own.

**Post-mortem →** End of year: complete the year retrospective. Compare every original commitment from the masterpiece overview to actual delivery. The variance pattern (where you over- or underestimated) is your personal calibration multiplier — apply it to year-2 estimates. Write down one concrete process change you'll make in year 2; this is the single most useful sentence in the entire retrospective.

**Utility improvement →** `conda-helpers/release/{release_check.py, sbom_generate.sh, attestation_verify.py}` and `conda-helpers/oss/{extract_module.py, init_release_pipeline.sh, mkdocs_skeleton.py}`.

**Docs →** This walkthrough lives at `~/leadership/docs/reference/46-phase-6-walkthrough.md`. It is the final phase doc. On the Monday after Phase 6 ends, re-read [40-masterpiece-overview.md](40-masterpiece-overview.md) and decide what year 2 looks like.
