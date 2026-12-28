---
type: Skill
name: validating-json-data
title: "Validating Json Data"
description: "Deterministic JSON/JSONL processing and schema validation for OKF metadata, telemetry ledgers, transcripts, and structured datasets using jsonschema and jq."
status: draft
tags: [tqr, skill, battery-mcp-server]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Validating JSON Data

Deterministic techniques for inspecting, transforming, and validating structured JSON and JSONL datasets within TQR workflows.

---

## 🎯 When to Use

- Validating OKF frontmatter and JSON schemas against formal specifications.
- Filtering or analyzing conversation transcripts (`transcript.jsonl`) or metrics ledgers.
- Verifying JSON payloads from API integrations and MCP tool calls.

---

## 🛠️ Verification & Validation Tools

### 1. JSON Schema Validation with Python
```python
import json
import jsonschema


def validate_payload(data: dict, schema: dict) -> bool:
    try:
        jsonschema.validate(instance=data, schema=schema)
        return True
    except jsonschema.ValidationError as err:
        print(f"Validation Error at {list(err.path)}: {err.message}")
        return False
```

### 2. High-Efficiency JSONL Processing with `jq`
- Extract specific fields from streaming logs:
  ```bash
  jq -c '{step: .step_index, type: .type, status: .status}' transcript.jsonl
  ```
- Filter for specific tool calls:
  ```bash
  jq -r '.tool_calls[]? | select(.name == "run_command") | .arguments.CommandLine' transcript.jsonl
  ```
- Validate JSON formatting and syntax:
  ```bash
  jq empty data.json && echo "Valid JSON" || echo "Syntax error"
  ```

---

## 🔒 Invariants
- Never guess JSON keys or structure; inspect sample lines using `head -n 2 <file.jsonl> | jq .`
- Ensure all schema updates are backward-compatible with existing telemetry logs.

---

## 🛡️ TQR Package Integration
This skill operates strictly under the TQR framework and must always use the `tqr` Python package (`import tqr`, `from tqr import TQRClient`, or `tqr.batteries`) and the unified CLI (`tqr battery run validating-json-data`) for all subroutines, verification checks, and state transitions. Never bypass the `tqr` runtime or Gate 0 security invariants.
