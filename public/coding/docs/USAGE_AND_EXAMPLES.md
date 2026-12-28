# Usage and Examples Cookbook

Apply these concrete recipes to run CLI queries, AST diagnostics, refactoring checks, MCP calls, and HTTP requests against `tqr-domain-coding`.

## 1. Query the CS Lexicon from the CLI

```bash
# Look up one concept with JSON output
tqr cs-lexicon lookup parse-dont-validate --json

# List every defensive Python invariant
tqr cs-lexicon list --category defensive-python --json
```

## 2. Score Python Complexity and Verify a Refactoring

```python
from tqr_domain_coding import analyze_python_source, check_refactoring_safety

before = "def sign(x: int) -> int:\n    if x > 0:\n        return 1\n    if x < 0:\n        return -1\n    return 0\n"
after = "def sign(x: int) -> int:\n    return (1 if x > 0 else -1) if x != 0 else 0\n"

metrics = analyze_python_source(after, coverage_map={"sign": 1.0})
safety = check_refactoring_safety(before, after)
assert metrics["max_crap_score"] <= 5.0
assert safety["safe"] is True
```

## 3. Invoke `coding_ast_metrics` Over MCP JSON-RPC 2.0

```json
{
  "jsonrpc": "2.0",
  "id": 14,
  "method": "tools/call",
  "params": {
    "name": "coding_ast_metrics",
    "arguments": {
      "language": "rust",
      "source": "#![forbid(unsafe_code)]\npub fn inc(v: u32) -> u32 { v + 1 }\n",
      "coverage": { "inc": 1.0 }
    }
  }
}
```

## 4. Call the FastAPI Diagnostics and Lexicon Routes

```bash
curl -sS http://<bind_host>:8010/api/v1/packs/coding/lexicon?term=crap
curl -sS -X POST http://<bind_host>:8010/api/v1/packs/coding/diagnostics \
  -H "Content-Type: application/json" \
  -d '{"language":"python","source":"def ok(x: int) -> int:\n    return x\n"}'
```

Run [../examples/01_quickstart_demo.py](../examples/01_quickstart_demo.py) for an executable reference script.
