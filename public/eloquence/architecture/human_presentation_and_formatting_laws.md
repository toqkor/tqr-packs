---
type: Rule
title: "Human Presentation & Formatting Laws (Axis 7)"
description: "Mandatory Axis 7 rules for eloquence v3.0.0: Evidence -> Mechanism -> Human Takeaway / Decision framing, prose vs table vs list ergonomics, cognitive load, and Provost cadence sigma."
tags: [eloquence, architecture, rules, formatting, ergonomics, okf]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-29T22:57:00Z" }
verified: []
stale_after: "2027-05-29"
ccm_layer: rules
tqr_version: "2026.11.29"
---

# Human Presentation & Formatting Laws (Axis 7)

**Spine:** Present verified evidence first, explain the causal mechanism second, close with an explicit human takeaway or decision, and match visual form (prose, table, or list) to cognitive load.

These laws govern **Axis 7** of `eloquence v3.0.0` for every human-facing response produced by TQR and Antigravity (`agy`).

---

## Law 1: Results & Conclusions Framing (`Evidence -> Mechanism -> Human Takeaway / Decision`)

Every analytical report, audit, code review, or recommendation MUST follow a three-stage framing sequence:

1. **Evidence:** State directly observed facts, file paths, counts, or test outcomes first. Never open with generic reassurance or speculative praise.
2. **Mechanism:** Explain *why* the observed behavior occurs (causal chain, constraint, or trade-off) in concrete terms.
3. **Human Takeaway / Decision:** Close with the exact consequence for the reader or the specific decision options with trade-offs.

For executive surfaces (`email`, `slack_messengers`, `rfc_adr_memo`), lead with the **BLUF Decision** in line 1, then immediately back it with `Evidence -> Mechanism`.

---

## Law 2: Prose vs. Table vs. List Ergonomics

Choose the visual container by information shape—never convert a natural paragraph into a bullet list, and never bury multi-dimensional comparisons inside prose:

| Information Shape | Required Format | Hard Constraint |
| :--- | :--- | :--- |
| Causal explanation, narrative, persuasion, nuance | **Flowing Prose** | Williams Old->New topic-to-stress flow; no bullet crutches |
| `>= 3` items sharing `>= 2` attributes (matrix, audit, trade-offs) | **Markdown Table** | Short scannable cells (`<= 12` words/cell); align numbers right |
| Ordered procedure, preconditions, or bounded checklist | **Numbered / Bullet List** | `3–7` items per group; flat (`<= 1` nesting level) |
| High-stakes warning, boundary, or invariant | **Blockquote / Callout** | Single crisp sentence; never stack consecutive callouts |

---

## Law 3: Cognitive Load & Progressive Disclosure

- **Chunking Ceiling:** Keep visual groups to `3–5` items (and never exceed `7` without a subheading).
- **Wall-of-Text Guard:** On scannable surfaces (`ai_chat_response`, `website`, `docs_runbook`, `github_readme`), insert a structural break (heading, table, or code block) before any prose block exceeds `120` words.
- **Zero Duplicate Summaries:** Never repeat the same conclusion in an intro paragraph, a table, and a closing summary. State each fact once in its highest-leverage container.
- **Executable Clarity:** Put commands, file links, and copyable snippets in fenced blocks or clickable links, never inline inside dense paragraphs.
- **Dual-Density Operational Workspaces (Full-Page Focus + Compact Mode):** High-volume interactive streams (channels, meetings, triage queues, logs, inboxes) MUST provide (a) an `Esc`-reversible **Full-Page Focus mode** (`100vw × calc(100vh - topbar)`) and collapsible navigation rails so the primary stream occupies `>= 65%` of viewport height (never trapped in `< 40%`), and (b) a persisted **Compact Mode** that folds multi-row summary banners, formatting toolbars (`Aa`), and secondary badges into single-line rows (`<= 3` inline metadata tokens: *Actor · Primary Role/Direct Pill · Timestamp*) with click-to-expand clamping on long bodies and structured cards.
- **Zero Duplicate Chrome:** Never display identical live status badges, counters, or action strips simultaneously in global sticky bars and nested pane headers.

---

## Law 4: Provost Cadence (`sigma`) & Living Speech Rhythm

Sentence length uniformity signals synthetic prose. Maintain deliberate **Provost burstiness** (sentence-length standard deviation `sigma` in words) matched to the target surface:

| Surface Group | Target `sigma` Floor | Cadence Pattern |
| :--- | :---: | :--- |
| `slack_messengers`, `github_readme` | `>= 1.5` | Crisp imperatives + short context clauses |
| `email`, `ai_chat_response`, `docs_runbook` | `>= 1.8` | Direct opener + measured explanation + sharp close |
| `social_media_post`, `website`, `rfc_adr_memo` | `>= 2.5` | Punchy hook + analytical middle + resonant takeaway |
| `article`, `research`, `speech` | `>= 3.0` | Wide rhythmic contrast (`4`-word punch beside `24`-word period) |
| `book` | `>= 3.5` | Full literary cadence and narrative pacing |

---

## Law 5: Pre-AI Craft & Zero-Slop Gate

- **Zero RLHF Throat-Clearing:** Cut filler openers ("Certainly!", "It is worth noting that", "In today's fast-paced world").
- **Concrete Actors:** Prefer named subjects and active verbs over nominalizations and passive evasions.
- **Mandatory Verification:** Before finalizing high-visibility prose, validate against `tqr_publishing_craft` and `tqr_gate0_inspect` (zero PII, zero private IPs, zero synthetic clichés).

---

## Law 6: Perceptual Legibility & Dual-Theme Contrast (WCAG 2.1/2.2 AA)

- **Luminance Contrast Floor (`SC 1.4.3 / 1.4.11`):** Every visible human-readable text element across BOTH `[data-theme="dark"]` and `[data-theme="light"]` surfaces (including elevated neutral cards `#eef2f7` / `#f0f2f7`) MUST achieve WCAG relative-luminance contrast **`>= 4.5:1`** for normal text (`< 18px` / `< 14px` bold) and **`>= 3.0:1`** for large/bold text and active UI state pills.
- **Semantic CSS Token & Layout Hygiene:** Bind accent foregrounds to dual-theme CSS custom properties (`var(--gh-*)`, `var(--os-*)`) — never hardcode single-theme pastel/white hexes (`#ffffff`, `#58a6ff`, `#f0b429`, `#aff5b4`) on un-themed state selectors (such as `.unread`) or dark modal hexes (`#1e2228`) behind theme-variable text. Derive translucent badge tints via `color-mix(in srgb, var(--token) 14%, transparent)` (never `${token}22` suffix concatenation), pair `background-image: linear-gradient(...)` badges with an explicit solid `background-color` fallback, and drop hidden child tracks in CSS Grid (`grid-template-columns: minmax(0, 1fr)` rather than `0px minmax(0, 1fr)` when a collapsed pane uses `display: none`).

---

## When NOT to Use

Do **not** apply these human-presentation laws to machine-to-machine wire formats or raw telemetry: `.quipu`, `.qloom`, `.convergence_engine`, `JSON-RPC`, binary payloads, or raw CLI telemetry.

---

## References

- [`README.md`](README.md) — L1 `eloquence v3.0.0` architecture overview.
- [`master_taxonomy_and_routing_matrix.md`](master_taxonomy_and_routing_matrix.md) — Axes 1–6 routing specification.
- [`../editing/README.md`](../editing/README.md) — Target-adaptive editing and Orthography-2019 rules.
