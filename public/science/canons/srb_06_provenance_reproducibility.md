---
type: Knowledge
kind: canon-rulebook
rulebook_id: SRB-06
title: "SRB-06: Data Provenance, Reproducibility & Peer Review (SCI-R101..SCI-R120)"
status: draft
verified: []
---

# SRB-06: Data Provenance, Reproducibility & Peer Review

- `SCI-R101` [error]: Enforce `author != verifier` separation for all quantitative extractions and final syntheses.
- `SCI-R102` [error]: Never fabricate `human:<id>` verifications or self-attest in `verified:`.
- `SCI-R103` [error]: Pin random seeds, software versions, and package hashes for all statistical scripts.
- `SCI-R104` [error]: Store raw source data immutably; apply transformations only in reproducible scripts (`scratch/`).
- `SCI-R105` [error]: Resolve and verify every DOI, ISBN, PMID, or URL against authoritative registries; mark unresolved as `UNVERIFIED`.
- `SCI-R106` [error]: Screen cited papers against Crossref/Retraction Watch notices before inclusion.
- `SCI-R107` [error]: Distinguish peer-reviewed publications from unrefereed preprints (`arXiv`, `bioRxiv`, `SSRN`).
- `SCI-R108` [error]: Apply `FAIR` principles (Findable, Accessible, Interoperable, Reusable) to generated datasets.
- `SCI-R109` [error]: Maintain exact bijection between in-text citations and reference list (`[1..N]`).
- `SCI-R110` [error]: Ban secondary-only citation chains when the primary source is accessible.
- `SCI-R111` [error]: Log all data exclusions, winsorization, and outlier rules with exact counts.
- `SCI-R112` [error]: Verify arithmetic consistency (e.g., GRIM test for integer-scale means, percentages summing to 100%).
- `SCI-R113` [error]: Disclose funding sources, conflicts of interest, and data-availability limitations.
- `SCI-R114` [error]: Quarantine predatory-journal citations lacking transparent peer review or indexing.
- `SCI-R115` [error]: Preserve exact quotation boundaries and page/folio numbers for verbatim extracts.
- `SCI-R116` [error]: Separate empirical observation from model-based extrapolation in tables and figures.
- `SCI-R117` [error]: Version-control analysis pipelines and record SHA-256 checksums for sealed datasets.
- `SCI-R118` [error]: Require independent code/data audit before elevating any finding to `stable` tier.
- `SCI-R119` [error]: Document negative and null results with the same rigor as positive findings.
- `SCI-R120` [error]: Abstain when underlying data or methods cannot be audited due to opacity.
