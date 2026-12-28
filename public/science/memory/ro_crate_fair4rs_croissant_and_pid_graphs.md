---
type: Reference
title: "RO-Crate 1.2, FAIR4RS, Croissant 1.0 & ORCID/ROR/DataCite 4.6 PID Graphs"
description: "Persistent scientific memory architecture for FAIR4RS software compliance, RO-Crate 1.2 packaging, MLCommons Croissant 1.0 dataset descriptors, and DataCite 4.6 / ORCID / ROR PID graphs."
tags: [science, memory, ro-crate, fair4rs, croissant, datacite, orcid, ror, pid-graph]
status: draft
generated: { by: "agent:sci-sota-webgap", at: "2026-12-15T16:05:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: memory
x-tqr-version: "2027.01.03"
---

# RO-Crate 1.2, FAIR4RS, Croissant 1.0 & PID Graphs

## 1. FAIR4RS Actionable Software Compliance
- Move beyond raw GitHub links: mint a Zenodo DOI or Software Heritage `SWHID`, include `CITATION.cff` / `codemeta.json`, declare an SPDX license, and pin dependency lockfiles (`SCI-R143`).

## 2. RO-Crate 1.2 Packaging (June 2025)
- **Root Manifest:** `ro-crate-metadata.json` (JSON-LD + Schema.org) plus optional `ro-crate-preview.html`.
- **1.2 Capabilities:** Formalizes **Profile Crates** (multi-profile conformance), **Detached Crates** (API-served metadata without local zip/folder), **Inter-Crate Referencing**, and **FAIR Signposting** ("Webby FDO") (`SCI-R144`).

## 3. MLCommons Croissant 1.0
- Four-layer JSON-LD (`dct:conformsTo: "http://mlcommons.org/croissant/1.0"`):
  1. **Dataset Metadata:** Name, license, version, citation.
  2. **Resource Layer:** `cr:FileObject` (`sha256`, `encodingFormat`) and `cr:FileSet`.
  3. **Structure Layer:** `cr:RecordSet` and `cr:Field` with JSONPath/regex transforms.
  4. **Semantic Layer:** Explicit train/val/test splits and ML task types (`SCI-R145`).

## 4. DataCite Schema 4.6 & ORCID/ROR PID Graph
- **DataCite 4.6:** Adds `resourceTypeGeneral` (`Award`, `Project`), `relatedIdentifierType` (`RRID`, `CSTR`), `relationType` (`IsTranslationOf`/`HasTranslation`), `contributorType` (`Translator`), and `dateType` (`Coverage`).
- **PID Graph:** Binds researchers (`ORCID iD`), institutions (`ROR ID`), grants, and outputs into a queryable provenance network (`SCI-R146`).
