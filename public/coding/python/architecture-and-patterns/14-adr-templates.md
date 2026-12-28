---
type: Reference
title: ADR Templates (2026)
description: Why → ADRs are the durable artifact of Staff-Engineer judgment. The format is less important than the discipline of writing them. Pick MADR as default; know when to use the others.
tags:
- tqr
- coding
- python
- architecture-and-patterns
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

# ADR Templates (2026)

> **Scope:** Architecture Decision Record templates and operational rules. Reference for Phase 4 and for `pet-project/docs/adr/`.

**Why →** ADRs are the durable artifact of Staff-Engineer judgment. The format is less important than the discipline of writing them. Pick MADR as default; know when to use the others.

---

## When to write an ADR

Triggers (any one):
1. Decision crosses service boundaries.
2. Decision is **irreversible** or expensive to reverse.
3. Decision affects >1 team.
4. Decision has a real alternative that was rejected.
5. You'll forget why in 6 months.

Skip ADRs for:
- Single-line fixes.
- Choices fully determined by upstream constraints.
- Local experiments that won't be merged.

---

## Template 1: Nygard original (2011)

**Use for:** quick ADRs; minimal ceremony; legacy compat.

```markdown
# NNNN. Title

Date: YYYY-MM-DD

## Status

Proposed | Accepted | Deprecated | Superseded by [NNNN](NNNN-...)

## Context

Forces at play, problem we're solving, constraints.

## Decision

What we will do.

## Consequences

What becomes easier, what becomes harder.
```

**Weakness:** doesn't force you to write down the alternatives considered.

Original blog: https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions

---

## Template 2: MADR (Markdown Any Decision Records) — **recommended default**

**Use for:** new projects; teams adopting ADRs in 2026.

```markdown
# NNNN. Title

* Status: proposed | accepted | rejected | deprecated | superseded by [NNNN](NNNN-...)
* Date: YYYY-MM-DD
* Deciders: @maintainer, @reviewer
* Tags: aws, dynamodb, schema

## Context and Problem Statement

What's the problem? What's at stake? One paragraph.

## Decision Drivers

* Performance: p99 < 50ms
* Maintainability: single engineer can onboard
* Cost: stays under $X/month

## Considered Options

* Option 1: single-table DDB
* Option 2: multi-table DDB
* Option 3: PostgreSQL with recursive CTEs

## Decision Outcome

Chosen option: **"Option 1: single-table DDB"** because access patterns are known and latency matters.

### Positive Consequences

* O(1) lookups for forward/reverse deps
* No JOINs (DDB has none anyway)

### Negative Consequences

* Schema is harder to evolve
* New entity types require GSI planning

## Pros and Cons of the Options

### Option 1: single-table DDB
* Good: known-pattern fast path
* Good: cheap at scale
* Bad: schema evolution friction

### Option 2: multi-table DDB
* Good: easier to evolve
* Bad: multiple round-trips for related entities

### Option 3: PostgreSQL
* Good: real JOINs, recursive CTEs
* Bad: ops overhead (managed RDS extra cost, scaling)

## Links

* [DeBrie's single-table guide](https://www.alexdebrie.com/posts/dynamodb-single-table/)
* Supersedes: NNNN-...
```

MADR home: https://adr.github.io/madr/

**Why MADR is the 2026 default:**
- Explicit "Considered Options" with pros/cons (Nygard's omission).
- Markdown-native.
- VS Code extensions, IDE support.
- The template new teams pick in 2026.

---

## Template 3: Y-Statement (Zimmermann)

**Use for:** decisions that fit in one sentence. Add a longer ADR alongside if needed.

```
In the context of <use case / user story>,
facing <concern>,
we decided for <option>
to achieve <quality>,
accepting <downside>.
```

Example:
> In the context of conda graph storage, facing high reverse-dep query frequency, we decided for DynamoDB single-table with adjacency-list schema and GSI for reverse edges, to achieve sub-50ms p99 lookups, accepting schema-evolution friction.

Reference: Olaf Zimmermann's pattern catalog.

---

## Storage layout

```
pet-project/
└── docs/
    └── adr/
        ├── 0001-record-architecture-decisions.md
        ├── 0002-graph-data-model.md
        ├── 0003-ddb-single-table-schema.md
        ├── 0004-sns-fanout-pattern.md
        ├── 0005-lambda-runtime-version.md
        └── 0006-idempotency-strategy.md
```

**Rules:**
1. **Number sequentially.** No gaps. No renumbering.
2. **Never edit a decided ADR.** Supersede it with a new one that references the predecessor.
3. **Store in the same repo as the code.** Tech Radar guidance, 2016, still holds.
4. **Link from PRs.** PR description: "Implements ADR 0005."

ThoughtWorks Tech Radar (2016, still authoritative): https://www.thoughtworks.com/radar/techniques/lightweight-architecture-decision-records

---

## Operational patterns

### Cadence
1. One ADR per non-trivial PR. Most PRs don't need one.
2. **Retrospective ADRs are valid.** Decisions made before ADR practice still deserve documentation.
3. Review ADRs at the end of each phase. Mark stale ones as Deprecated.

### Review
1. PR review for ADRs focuses on **decision drivers** and **alternatives**, not formatting.
2. If reviewer can't tell why other options were rejected → reject the ADR.
3. If the decision has no real alternative → it's not an ADR, it's a note.

### Lifecycle
- **Proposed** → in review.
- **Accepted** → in effect.
- **Deprecated** → no longer applies; no replacement.
- **Superseded by NNNN** → replaced by a later ADR.

---

## AWS Prescriptive Guidance on ADRs

AWS recommends ADRs explicitly in its Prescriptive Guidance. The catch: AWS's templates lean Nygard-style. For new projects use MADR; for AWS-prescribed setups (CCoE, landing zones) check what their templates use.

Reference: https://docs.aws.amazon.com/prescriptive-guidance/latest/architectural-decision-records/

---

## Tooling

| Tool | Purpose |
|---|---|
| `adr-tools` (npryce) | Bash CLI for `adr new`, `adr link` — Nygard-style |
| `madr` (markdown-adr) | MADR-aware tooling |
| VS Code "ADR Manager" extension | UI for creating/linking ADRs |
| `conda-helpers/learning/adr_new.py` | Custom Typer CLI scaffolding MADR with next number |

```python
# conda-helpers/learning/adr_new.py
# Why: auto-number + MADR template in 30 lines
from pathlib import Path
import typer

app = typer.Typer()
TEMPLATE = """\
# {n:04d}. {title}

* Status: proposed
* Date: {date}
* Deciders:
* Tags:

## Context and Problem Statement

## Decision Drivers

## Considered Options

## Decision Outcome

### Positive Consequences

### Negative Consequences

## Pros and Cons of the Options
"""

@app.command()
def new(title: str, dir: Path = Path("docs/adr")):
    from datetime import date
    n = 1 + max((int(p.stem.split('-')[0]) for p in dir.glob("*.md")), default=0)
    slug = title.lower().replace(" ", "-")
    path = dir / f"{n:04d}-{slug}.md"
    path.write_text(TEMPLATE.format(n=n, title=title, date=date.today()))
    print(path)

if __name__ == "__main__":
    app()
```

---

## Closing sections

**Lesson →** ADRs are influence tools, not just records. The act of writing forces clarity; the artifact lets teammates learn from your reasoning without your presence. Both effects matter.

**For future →** Year-2 deliverable: write a `~/leadership/docs/adr/` series for personal decisions (model choice, framework adoption, conference target). ADR discipline is portable.

**Automate it →** `conda-helpers/learning/adr_new.py` (above) for scaffolding. `conda-helpers/learning/adr_lint.py` flags ADRs missing "Considered Options."

**Watch out for →**
1. Writing an ADR per commit. Most decisions aren't ADR-worthy.
2. Skipping alternatives because "there were none." There always are; if you can't think of one, that's a tell.
3. Editing decided ADRs. Supersede instead.
4. ADRs in a separate "docs" repo away from code. They rot.

**Post-mortem →** When a decision proves wrong, write a **superseding ADR**, not an edit. The audit trail is the value.

**Utility improvement →** `conda-helpers/learning/{adr_new.py, adr_lint.py, adr_index.py}` (regenerates `docs/adr/README.md`).

**Docs →** This template doc lives at `~/leadership/docs/reference/14-adr-templates.md`.
