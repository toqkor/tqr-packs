# Normative Specification

This specification defines the CNL checker, English orthography and typography rules, Markov terminology-drift math, CLI flags, MCP tools, and HTTP routes for `linguistics` (`v2.0.0`).

Deterministic linguistic rules prevent subtle corpus regressions, because every violation reports an exact rule ID, line number, and canonical SHA-256 `receipt_sha256`.

## 1. CNL and ASD-STE100 Checker (`check_cnl_ste100`)

The checker strips fenced code blocks, splits sentences, and checks two invariants:

1. **Sentence Word Ceiling:** Flags any sentence exceeding `max_sentence_words` (default `20`).
2. **Active-Voice Check:** Flags English passive verb patterns (`am/is/are/was/were/be/been/being + participle`) with exact line numbers.

Output reports `score` (`0.0..100.0`), `passed` (`long_sentences_count == 0` and `passive_voice_hits == 0`), and `receipt_sha256`.

## 2. Orthography and Typography Rules (`check_orthography_and_typography`)

| Rule ID | Condition | Remediation |
| :--- | :--- | :--- |
| `ORTHO-001` | Repeated adjacent word | Delete duplicate word |
| `ORTHO-002` | Multiple internal spaces | Collapse to single ASCII space |
| `ORTHO-003` | Unbalanced `()` or `[]` | Close every open delimiter |
| `ORTHO-004` | Em-dash or curly quote | Replace with plain ASCII punctuation |
| `ORTHO-005` | Canonical English spelling deviation | Replace with standard technical spelling |
| `ORTHO-006` | Missing space after sentence punctuation | Insert one space after `.`, `!`, or `?` |

The engine also returns `normalized_text` applying safe deterministic cleanups without modifying files on disk.

## 3. Markov Terminology-Drift Detector (`detect_markov_terminology_drift`)

Tokenizes alphabetic words (`len >= 2`), builds normalized first-order bigram distributions `P` (baseline) and `Q` (target), and computes:

* **Jensen-Shannon Divergence (`js_divergence`):** Base-2 symmetric divergence bounded in `[0.0, 1.0]`.
* **L1 Distance (`l1_distance`):** Total variation distance `0.5 * sum(|P(b) - Q(b)|)`.
* **Drift Gate:** Flags `drift_detected = (js_divergence >= threshold)` (default `threshold = 0.35`) and lists the top `10` drifted transitions.

## 4. CLI, MCP, and HTTP Contracts

| Surface | Identifier / Route | Required Parameters |
| :--- | :--- | :--- |
| CLI | `tqr orthography check [--text \| --file] [--json] [--strict]` | Optional (clean sample default) |
| CLI | `tqr orthography cnl [--text \| --file] [--max-words] [--json]` | Optional (clean sample default) |
| CLI | `tqr orthography drift [--baseline] [--target] [--threshold] [--json]` | Optional (clean sample default) |
| MCP Tool | `linguistics_check` | `text` (optional `max_sentence_words`) |
| MCP Tool | `linguistics_drift` | `baseline_text`, `target_text` (optional `threshold`) |
| HTTP | `GET /api/v1/packs/linguistics/status` | None |
| HTTP | `POST /api/v1/packs/linguistics/orthography` | `text` (optional `max_sentence_words`) |
| HTTP | `POST /api/v1/packs/linguistics/drift` | `baseline_text`, `target_text` (optional `threshold`) |

## 5. Workbench and Knowledge Palace Metadata

* **Workbench View:** `id = "pack-linguistics"`, `route = "#view=pack-linguistics"`, `endpoint = "/api/v1/packs/linguistics/status"`.
* **Palace Wing:** `id = "linguistics"`, `tunnels = ["eloquence", "okf"]`.

Read [USAGE_AND_EXAMPLES.md](USAGE_AND_EXAMPLES.md) for runnable invocation recipes.
