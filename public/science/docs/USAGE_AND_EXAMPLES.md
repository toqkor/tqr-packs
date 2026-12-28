# Usage and Examples Cookbook (`tqr-domain-science`)

Use these self-contained recipes to run `tqr-domain-science` from Python, CLI, MCP JSON-RPC, and FastAPI HTTP clients without modifying host directories.

## 1. Python API Verification

Import all four epistemic engines directly from `tqr_domain_science`:

```python
from tqr_domain_science import (
    check_falsifiability,
    check_scientific_edition,
    compute_evalue,
    evaluate_tost_and_abstention,
)

fal = check_falsifiability(
    hypothesis="Regimen A shortens hospital stay by at least one day.",
    falsifier="Refuted if difference stays below 1 day or p >= 0.05.",
    observable="length of stay",
    threshold="p < 0.05",
)
assert fal["epistemic_status"] == "VERIFIED"

ev = compute_evalue(rr=2.5, ci_low=1.6)
assert ev["e_value"] > 4.4

ed = check_scientific_edition("Protocol applies PRISMA 2020 and CONSORT 2025.")
assert ed["passed"] is True

tost = evaluate_tost_and_abstention(
    diff=0.01,
    se=0.04,
    lower_bound=-0.15,
    upper_bound=0.15,
    primary_sources=2,
)
assert tost["equivalent"] is True
assert tost["verdict"] == "VERIFIED"
```

## 2. CLI Commands with JSON Output

Run deterministic research checks inside automated pipelines using `--json`:

```bash
tqr science falsifiability --hypothesis "Intervention reduces error rate." --falsifier "Refuted if p >= 0.05." --observable "error rate" --threshold "p < 0.05" --json
tqr science causal --rr 3.0 --ci-low 1.8 --json
tqr science edition-check --text "Legacy draft cites ICD-10 and PRISMA 2009" --json
tqr science tost --diff 0.02 --se 0.05 --lower -0.2 --upper 0.2 --primary-sources 3 --json
```

Both `falsifiability` and `edition-check` exit with code `1` whenever verification fails, so CI gates stop immediately on unfalsifiable claims or superseded citations.

## 3. MCP JSON-RPC Calls

Send `tools/call` payloads to `tqr-mcp` (stdio) or `POST /mcp` on `<bind_host>:8010`:

```json
{
  "jsonrpc": "2.0",
  "id": 20,
  "method": "tools/call",
  "params": {
    "name": "science_evalue",
    "arguments": {
      "rr": 2.5,
      "ci_low": 1.6
    }
  }
}
```

Verify both Popperian refutation criteria and active edition freshness in one call using `science_verify`:

```json
{
  "jsonrpc": "2.0",
  "id": 21,
  "method": "tools/call",
  "params": {
    "name": "science_verify",
    "arguments": {
      "hypothesis": "Structured review improves recall.",
      "falsifier": "Refuted if recall delta stays below 5% or p >= 0.05.",
      "observable": "recall percentage",
      "threshold": "p < 0.05",
      "standard": "PRISMA 2020"
    }
  }
}
```

## 4. FastAPI HTTP Endpoints

With `tqr serve --port 8010` running on `<bind_host>:8010`, call the mounted pack endpoints directly:

- `GET /api/v1/packs/science/status`
- `POST /api/v1/packs/science/verify` with hypothesis, falsifier, and standard fields
- `POST /api/v1/packs/science/evalue` with `{"rr": 2.5, "ci_low": 1.6}`

Run [../examples/01_quickstart_demo.py](../examples/01_quickstart_demo.py) to execute every scientific engine end to end.
