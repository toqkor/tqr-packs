---
type: Skill
name: corpus-domain-curator
title: "Corpus Domain Curator"
description: "Safely extend TQR domains, subdomains, playbooks, references, skills, rules, and MCP tools without duplication, bloat, or broken routing via DomainCorpusCurator and tqr_corpus_curator."
status: draft
tags: [tqr, skill, battery-genesis-sdk]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Domain Corpus Curator Skill

Extend TQR's knowledge corpus—domains, subdomains, runbooks, references, skills, rules, and MCP tools—while preserving Cascade routing, Bernstein disjointness, and size/duplication ceilings.

## Quick Execution (CLI, Python SDK, MCP)

- **CLI & Battery Gate**:
  ```bash
  tqr battery run --params '{"domain": "coding"}' --json corpus-domain-curator
  ```
- **Python SDK (`tqr`)**:
  ```python
  from tqr import TQRClient, DomainCorpusCurator, evaluate_corpus_curation

  client = TQRClient()
  curator = DomainCorpusCurator()
  status = evaluate_corpus_curation(action="status")
  verdict = evaluate_corpus_curation(action="audit", target_path="skills/my-skill/SKILL.md")
  ```
- **MCP Tool (`tqr_corpus_curator`)**:
  - `tqr_corpus_curator(action="plan", domain="<domain>", artifact_type="skill|rule|runbook|standard|reference", title="<title>")`
  - `tqr_corpus_curator(action="audit", target="<path>")`
  - `tqr_corpus_curator(action="register", target="<path>", router="<ccm_readme>")`
  - `tqr_corpus_curator(action="append_changelog", version="<ver>", summary="<entry>")`
  - `tqr_corpus_curator(action="sync_plugin")`

---

## Curation Protocol (6-Gate Extension Workflow)

1. **Deduplication & Placement Check**: Run `tqr_corpus_curator(action="audit", target=...)` to verify no existing domain, skill, or standard already owns the concept. Reject overlapping fragments.
2. **Assign Exact CCM Layer**:
   - Normative invariants (`<= 120` lines per `HAR-S01`) -> `okf/standards/`
   - Scoped behavioral mandates (`applyTo`, zero verbatim copy per `HAR-D01`) -> `rules/`
   - Step-by-step operational SOPs -> `domains/<domain>/runbooks/<subdomain>/`
   - Executable agent workflows (`<= 500` lines, `<= 24 KB`, Rule 31 SDK/CLI refs) -> `skills/<name>/SKILL.md`
   - Heavy lookup tables or house guides -> `skills/<name>/references/`
3. **Metadata & Freshness Contract**: Enforce `type`, `status: stable`, `verified` (`human:maintainer`), `stale_after` (+6 months), and `tqr_version`.
4. **Router & Catalog Wiring**: Update the domain's `ccm/README.md` or `catalog.yaml` only after the target artifact passes validation, keeping L0->L1->L2->L3 Cascade resolution intact.
5. **Bernstein Disjointness for Parallel Waves**: When multiple agents curate simultaneously, assign strictly non-overlapping paths and verify via `tqr_concurrency_gate`.
6. **Verify Before Sealing**: Run `tqr battery run --params '{"domain": "<domain>"}' --json corpus-domain-curator` and `evaluate_corpus_curation(action="audit", target_path=...)` to confirm zero broken links, zero hook-safety violations, and compliant byte/line budgets.

## When NOT to Use

- Do not use this curator to bypass `HAR-S01` (`<= 120` lines for standards) by splitting one incoherent standard into arbitrary fragments; tighten prose first via `publishing-craft`.
