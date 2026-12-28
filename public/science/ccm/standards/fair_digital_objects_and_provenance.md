---
type: Standard
title: FAIR Digital Objects and Provenance Graphs Standard
description: Operational standard for FAIR Principles, FDO Forum architecture, W3C PROV-O lineage, RO-Crate packaging, and DCAT 3 metadata.
tags: [science, fair, fdo, prov-o, ro-crate, dcat, provenance]
status: draft
generated: { by: "antigravity:sci-deep-research", at: "2026-12-15T14:00:00Z" }
verified: []
stale_after: "2027-06-15"
tqr_version: "2027.01.03"
---

# FAIR Digital Objects and Provenance Graphs Standard

## 1. Principle
Scientific datasets, computational workflows, and knowledge graphs MUST be **machine-actionable**—not merely human-readable—by operationalizing the **FAIR Guiding Principles** (`DOI:10.1038/sdata.2016.18`) through **FAIR Digital Objects (FDOs)** and standardized **W3C** provenance vocabularies.

## 2. FAIR Operational Mandates
- **Findable (F1–F4):** Assign globally unique, persistent, resolvable identifiers (PIDs: DOI, Handle, ARK, ORCID, ROR) and rich metadata indexed in searchable catalogs.
- **Accessible (A1–A2):** Ensure PIDs resolve via open, standardized protocols (HTTPS/REST) and preserve metadata even if underlying bit-streams are restricted or retired.
- **Interoperable (I1–I3):** Express metadata in formal, shared knowledge-representation languages (JSON-LD, RDF/Turtle, OWL2) using FAIR vocabularies (`DCAT 3`, `DCMI Terms`, `Schema.org`).
- **Reusable (R1–R1.3):** Attach explicit machine-readable licenses (CC-BY, CC0, MIT), domain-relevant community standards, and complete provenance.

## 3. FAIR Digital Object (FDO) Architecture
Per the **FDO Forum** specification, every managed research asset is structured as an FDO:
1. **Bit Sequence:** The immutable payload (dataset, code, model weights, or document) stored independently of location.
2. **Persistent Identifier (PID):** Globally unique identifier decoupled from physical storage URLs.
3. **FDO Record:** Machine-actionable attribute-value record resolved directly from the PID, minimally declaring:
   - **FDO Profile:** Schema governing structural validation of the record.
   - **FDO Type:** Machine-actionable type identifier dictating valid operations on the bit sequence.

## 4. Provenance & Packaging Stack
- **W3C PROV-O (`https://www.w3.org/TR/prov-o/`):** Model every transformation using `prov:Entity` (artifacts), `prov:Activity` (computations/experiments), and `prov:Agent` (human/software actors) linked via `prov:wasGeneratedBy`, `prov:used`, and `prov:wasAttributedTo`.
- **RO-Crate (`https://www.researchobject.org/ro-crate/`):** Package multi-file research outputs, workflows, and contextual metadata in `ro-crate-metadata.json` (JSON-LD + `Schema.org`).
- **W3C DCAT 3 (`https://www.w3.org/TR/vocab-dcat-3/`):** Expose dataset catalogs, distributions, and dataset series using `dcat:Dataset` and `dcat:DataService`.

## 5. Verification Gate
- Reject scientific data bundles lacking a persistent license, unresolved local-only file paths, or unattributed transformations.
- Require cryptographic checksums (SHA-256) on all FDO bit-sequence manifests and RO-Crate descriptors.
- Validate JSON-LD contexts against `Schema.org` / `DCAT 3` / `PROV-O` before ingesting into downstream knowledge graphs.
- Ensure metadata tombstones remain resolvable via `HTTPS` even when underlying restricted or sensitive datasets are archived or access-controlled.

## 6. Minimal FDO Checklist
1. **PID Assigned:** Globally unique, resolvable Handle/DOI/ARK (`F1`).
2. **FDO Record Valid:** Declares `FDO Profile` and `FDO Type` (`F2`, `I1`).
3. **Provenance Linked:** `prov:wasGeneratedBy` + `prov:wasAttributedTo` (`R1.2`).
4. **License Explicit:** Machine-readable SPDX/URI license (`R1.1`).
