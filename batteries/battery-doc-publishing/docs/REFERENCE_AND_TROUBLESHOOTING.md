# Reference and Troubleshooting: `battery-doc-publishing`

This guide specifies the Diataxis registers, dialectical ADR rubric, ASD-STE100 lint rules, and remediation steps for `battery-doc-publishing`.

## Configuration Reference

| Setting | Source File | Value | Purpose |
| :--- | :--- | :--- | :--- |
| `pack_protocol` | `pack.toml` | `"harness-pack/v1.1"` | Enables zero-domain core discovery |
| `workflows_dir` | `pack.toml` | `"workflows"` | Declares workflow formula location |
| `max_hook_chars` | `pack.toml` | `8000` | Enforces host asset size ceiling |
| `workflow.id` | `pack_doc_publication_flow.yaml` | `"battery_doc_publication_flow"` | Identifies the 4-wave doc pipeline |

## Normative Specification

1. **Four Diataxis Quadrants:** `classify_diataxis_register()` classifies text strictly into `tutorial`, `howto`, `reference`, or `explanation`.
2. **Dialectical ADR Rubric:** `check_adr_rubric()` requires six sections: `status`, `context`, `alternatives`, `tradeoffs`, `decision`, and `consequences`.
3. **ASD-STE100 Prose Clarity:** `lint_technical_prose()` strips fenced code blocks, then flags passive constructions, em-dashes, cliche filler phrases, unapproved verbs, heading level jumps, synthetic register meta-banners, and raw script HTML tags.
4. **Fail-Closed Publication Flow:** `battery_doc_publication_flow` runs four sequential waves (`wave-1-classify`, `wave-2-lint`, `wave-3-adr-rubric`, `wave-4-publish-gate`) with disjoint write sets.
5. **Zero External Runtime Dependencies:** `plugin.py` uses Python standard library modules only so `PackRegistry.discover()` mounts directly with zero `load_errors`.

## Troubleshooting Playbook

### Symptom: `classify_diataxis_register()` assigns an unexpected quadrant

* **Cause:** The document blends tutorial walkthrough prose with specification tables or lacks clear quadrant cues.
* **Fix:** Split mixed content into separate files so each file uses natural tutorial, how-to, reference, or explanation structure without synthetic register meta-banners.

### Symptom: `lint_technical_prose()` fails with `STE100_PASSIVE_VOICE` or `DOC_EM_DASH`

* **Cause:** Sentences rely on passive verb pairs or em-dash clauses instead of direct subject-verb-object statements.
* **Fix:** Name the concrete actor as the sentence subject, switch to active verbs, and replace em-dashes with colons or short sentences.

### Symptom: `check_adr_rubric()` scores below `100.0`

* **Cause:** The ADR omits explicit `Alternatives` or `Trade-offs` headings, so dialectical tension stays unrecorded.
* **Fix:** Add dedicated `## Alternatives` and `## Trade-offs` sections listing rejected options and concrete engineering trade-offs.
