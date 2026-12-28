# Usage and Examples Cookbook

Use these concrete recipes to integrate `tqr-domain-artifacts` across Python scripts, MCP clients, and FastAPI services.

## 1. Validate a Local Epic Directory

```python
from pathlib import Path
from tqr_domain_artifacts import validate_artifact_bundle

report = validate_artifact_bundle(
    Path("./epics/feature-auth"),
    required_stages=("spec", "plan", "tasks", "verification"),
)
if not report.valid:
    for err in report.errors:
        print("ERROR:", err)
```

## 2. Seal and Re-Check a SHA-256 Artifact Ledger

```python
from tqr_domain_artifacts import build_artifact_ledger, verify_ledger_integrity

docs = {
    "spec.md": "# Spec\n\nDefine ledger format.\n",
    "plan.md": "# Plan\n\nCompute Merkle root.\n",
    "tasks.md": "# Tasks\n\n- Run pytest.\n",
}
snapshot = build_artifact_ledger(docs)
check = verify_ledger_integrity(snapshot, docs)
assert check["valid"] is True
```

## 3. Call `artifacts_inspect` Over MCP JSON-RPC 2.0

Send a `tools/call` envelope to `tqr-mcp` (over stdio or `POST /mcp` on `<bind_host>:8010`):

```json
{
  "jsonrpc": "2.0",
  "id": 10,
  "method": "tools/call",
  "params": {
    "name": "artifacts_inspect",
    "arguments": {
      "documents": {
        "spec.md": "# Spec\n\nValidate payload.\n",
        "plan.md": "# Plan\n\nShip v2.\n",
        "tasks.md": "# Tasks\n\n- Test.\n"
      }
    }
  }
}
```

## 4. Validate via FastAPI Endpoint

Submit a `POST /api/v1/packs/artifacts/validate` request against `<bind_host>:8010`:

```bash
curl -sS -X POST http://<bind_host>:8010/api/v1/packs/artifacts/validate \
  -H "Content-Type: application/json" \
  -d '{"documents":{"spec.md":"# Spec\nBody\n","plan.md":"# Plan\nBody\n","tasks.md":"# Tasks\nBody\n"}}'
```

Run [../examples/01_quickstart_demo.py](../examples/01_quickstart_demo.py) for an executable reference script.
