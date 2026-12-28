---
type: Rule
trigger: "On any data extraction, computation, citation, or peer-review verification"
description: "SRB-06: 20 rules (SCI-R101..SCI-R120) governing FAIR data, computational reproducibility, retraction checks, and author != verifier separation."
tags: [science, rules, reproducibility, provenance, peer-review, fair]
status: stable
generated: { by: "agent:sci-domain-core", at: "2026-12-15T14:15:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: rules
x-tqr-version: "2027.01.03"
---

# SRB-06: Data Provenance, Reproducibility & Peer Review (`SCI-R101..SCI-R120`)

- `SCI-R101`: Enforce `author != verifier` separation for all quantitative extractions and final syntheses.
- `SCI-R102`: Never fabricate `human:<id>` verifications or self-attest in `verified:`.
- `SCI-R103`: Pin random seeds, software versions, and package hashes for all statistical scripts.
- `SCI-R104`: Store raw source data immutably; apply transformations only in reproducible scripts (`scratch/`).
- `SCI-R105`: Resolve and verify every DOI, ISBN, PMID, or URL against authoritative registries; mark unresolved as `UNVERIFIED`.
- `SCI-R106`: Screen cited papers against Crossref/Retraction Watch notices before inclusion.
- `SCI-R107`: Distinguish peer-reviewed publications from unrefereed preprints (`arXiv`, `bioRxiv`, `SSRN`).
- `SCI-R108`: Apply `FAIR` principles (Findable, Accessible, Interoperable, Reusable) to generated datasets.
- `SCI-R109`: Maintain exact bijection between in-text citations and reference list (`[1..N]`).
- `SCI-R110`: Ban secondary-only citation chains when the primary source is accessible.
- `SCI-R111`: Log all data exclusions, winsorization, and outlier rules with exact counts.
- `SCI-R112`: Verify arithmetic consistency (e.g., GRIM test for integer-scale means, percentages summing to 100%).
- `SCI-R113`: Disclose funding sources, conflicts of interest, and data-availability limitations.
- `SCI-R114`: Quarantine predatory-journal citations lacking transparent peer review or indexing.
- `SCI-R115`: Preserve exact quotation boundaries and page/folio numbers for verbatim extracts.
- `SCI-R116`: Separate empirical observation from model-based extrapolation in tables and figures.
- `SCI-R117`: Version-control analysis pipelines and record SHA-256 checksums for sealed datasets.
- `SCI-R118`: Require independent code/data audit before elevating any finding to `stable` tier.
- `SCI-R119`: Document negative and null results with the same rigor as positive findings.
- `SCI-R120`: Abstain when underlying data or methods cannot be audited due to opacity.
