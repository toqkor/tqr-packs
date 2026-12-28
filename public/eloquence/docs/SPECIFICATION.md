# Normative Specification

This specification defines every prose analyzer, scoring ceiling, CLI flag, MCP tool schema, and HTTP route provided by `eloquence` (`v2.3.0`).

Deterministic rules remove subjective editing debates, because every score penalty maps cleanly to a concrete finding and SHA-256 QUIPU receipt.

## 1. Diataxis Register Classifier (`classify_diataxis_register`)

The classifier strips fenced code blocks and counts cue frequencies for `tutorial`, `howto`, `reference`, and `explanation`. Markdown tables boost `reference`, while numbered step headings boost `tutorial`. Output includes `quadrant`, `confidence`, and `signal_scores`.

## 2. Williams Cohesion and Passive Detector (`analyze_williams_cohesion_and_passive`)

The analyzer extracts content words (length `>= 3`, excluding stopwords) per sentence and computes adjacent-sentence overlap `|A & B| / max(1, min(|A|, |B|))`. It also scans prose lines for English passive verb patterns (`am/is/are/was/were/be/been/being + participle`) and reports exact line numbers.

## 3. 21-Category Anti-AI-Slop and Em-Dash Linter (`lint_anti_slop_21`)

The linter evaluates 21 named regular-expression categories covering inflated buzzwords, cliche metaphors, filler openers, hedge padding, sycophantic closers, inflated adverbs, generic transitions, vague superlatives, throat clearing, nominalization chains, empty emphasis, redundant pairs, bureaucratic phrases, cliche framings, meta commentary, pseudo urgency, hype verbs, weasel quantifiers, padding conjunctions, rhetorical triads, and em-dash overuse (`\u2014`).

## 4. ASD-STE100 Clarity Scorer (`score_ste100_clarity`)

* **Procedural Mode:** Caps sentences at `20` words and flags chained multi-action instructions.
* **Descriptive Mode:** Caps sentences at `25` words.
* **Plain Verb Map:** Flags complex non-approved words and prints plain English replacements.
* **Pass Gate:** Requires `score >= 80.0`, `passive_voice_hits == 0`, and `long_sentences_count == 0`.

## 5. CLI, MCP, and HTTP Contracts

| Surface | Identifier / Route | Required Parameters |
| :--- | :--- | :--- |
| CLI | `tqr eloquence audit [--text \| --file] [--json] [--strict]` | Optional (falls back to clean sample) |
| CLI | `tqr eloquence ste100 [--text \| --file] [--mode] [--json]` | Optional (falls back to clean sample) |
| MCP Tool | `eloquence_audit` | `text` (optional `mode`) |
| MCP Tool | `eloquence_ste100` | `text` (optional `mode`) |
| HTTP | `GET /api/v1/packs/eloquence/status` | None |
| HTTP | `POST /api/v1/packs/eloquence/{audit,ste100}` | `text` (optional `mode`) |

## 6. Workbench, Palace, and Workflow Metadata

* **Workbench View:** `id = "pack-eloquence"`, `route = "#view=pack-eloquence"`, `endpoint = "/api/v1/packs/eloquence/status"`.
* **Palace Wing:** `id = "eloquence"`, `tunnels = ["decision_making", "linguistics"]`.
* **Workflow ID:** `pack_doc_publication_flow` (`workflows/eloquence_flow.yaml`).

Read [USAGE_AND_EXAMPLES.md](USAGE_AND_EXAMPLES.md) for runnable invocation examples.
