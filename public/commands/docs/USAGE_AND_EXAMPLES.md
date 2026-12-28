# Usage and Examples Cookbook

Use these recipes to query the curated command atlas, verify prefix shapes, and enforce all 17 quarantine rules across Python, MCP, hooks, and HTTP.

## 1. Advise Safe Commands and Screen Untrusted Snippets

```python
from tqr_domain_commands import advise_commands, check_quarantine_patterns

recipes = advise_commands("git status", limit=2)
check = check_quarantine_patterns("chmod 777 ./secrets")
assert check["passed"] is False
assert check["matches"][0]["rule_id"] == "CMD_Q09_WORLD_WRITABLE_CHMOD"
```

## 2. Call `commands_advise` Over MCP JSON-RPC 2.0

```json
{
  "jsonrpc": "2.0",
  "id": 21,
  "method": "tools/call",
  "params": {
    "name": "commands_advise",
    "arguments": {
      "query": "mypy strict typing",
      "limit": 3
    }
  }
}
```

## 3. Simulate a `PreToolUse` Hook Screening

Send a sample command to `POST /api/v1/control-plane/hooks/simulate` on `<bind_host>:8010`:

```bash
curl -sS -X POST http://<bind_host>:8010/api/v1/control-plane/hooks/simulate \
  -H "Content-Type: application/json" \
  -d '{"event":"PreToolUse","payload":{"command":"git reset --hard HEAD"}}'
```

## 4. Query the Curated Atlas HTTP Endpoint

```bash
curl -sS "http://<bind_host>:8010/api/v1/packs/commands/atlas?q=pytest"
```

Run [../examples/01_quickstart_demo.py](../examples/01_quickstart_demo.py) for an executable reference script.
