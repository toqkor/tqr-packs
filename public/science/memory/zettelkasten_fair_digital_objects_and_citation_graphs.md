---
type: Reference
title: "Zettelkasten, FAIR Digital Objects, and Citation Graphs"
description: "Machine-actionable scientific memory combining atomic Zettelkasten synthesis with FAIR Digital Object (FDO) PIDs and typed citation edges."
tags: [science, memory, zettelkasten, fair, fdo, citation_graph]
status: stable
generated: { by: "sci-subsystems", at: "2026-12-15T14:00:00Z" }
verified: []
stale_after: "2027-06-15"
---

# Zettelkasten, FAIR Digital Objects, and Citation Graphs

## 1. FAIR Digital Objects (FDO) Invariant
Every scientific artifact (dataset, protocol, model, synthesis note) is encapsulated with:
- **Persistent Identifier (PID):** DOI, Handle, ORCID, ROR, or content-addressed SHA-256 knot.
- **Kernel Metadata:** Author, creation timestamp, license, provenance, and edition/freshness status.
- **Typed Operations:** Machine-actionable MIME/schema bindings enabling automated discovery and reuse.

## 2. Atomic Zettelkasten & Typed Citation Edges
- **Atomicity:** One claim or mechanism per permanent note, written in own words with explicit falsifier and primary-source pointer.
- **Typed Edges (CiTO-inspired):** Distinguish `supports`, `replicates`, `extends`, `refutes`, `supersedes`, and `cites_as_historical`—preventing retracted or superseded papers from propagating as active evidence.
