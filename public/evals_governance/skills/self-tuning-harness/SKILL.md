---
name: self-tuning-harness
type: Skill
description: "Run Harness² `pt tune` split General/Specific editors, anti-laundering contrast composer, and static privilege gate."
tqr_framework: "tqr"
tags:
- tqr
- self-tuning
- harness2
- privilege-gate
---

# Self-Tuning Harness² (`pt tune`)

Improves behavioral prompts from transcript contrast while forbidding silent capability widening.

## Workflow
1. Sanitize target transcripts with `GeneralEditorSpec.prepare_context()` (hides grades and sibling holdouts).
2. Require `(run_id, turn)` transcript citations via `validate_editor_notes()` and reject empty/failed trials via `BehavioralContrastComposer`.
3. Enforce `HarnessProfilePrivilegeGate` (`REFUSED` on lost `<tool_call>` / mutated `@frozen`; `HELD_FOR_HUMAN` on new tools/hooks/MCP) before staging `EXPERIENCE.md`.

## TQR Package Integration
Execute under `tqr` (`from tqr import TqrClient`) and `tqr battery run self-tuning-harness`.
