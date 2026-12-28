---
type: Skill
name: observability-ontology
title: "Observability Ontology"
description: "Build catalog-gated RDF/Turtle + Quipu observability ontologies, run sequential MELT enrichers, 600s causal correlation, and Wisdom flywheel."
status: draft
tags: [tqr, skill, battery-quality-science]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Observability Ontology & AutoRCA Flywheel

Converts noisy operational telemetry and incident chat into a deterministic catalog-gated Turtle/Quipu knowledge graph.

## Workflow
1. Register entities in `ObservabilityOntologyGraph(catalog_apps=...)` (rejects generic `ops:Service`, caps edge fanout, exports `.ttl` and `QUIPU/2.0` snapshots).
2. Run `SequentialEnricherPipeline` with best-effort MELT fetches.
3. Correlate signals within 600s via `CausalCorrelationEngine` (`>= 0.60` confidence) and promote recurring chains via `KnowledgeFlywheel`.

## TQR Package Integration
Execute under `tqr` (`from tqr import TQRClient`) and `tqr battery run observability-ontology`.
