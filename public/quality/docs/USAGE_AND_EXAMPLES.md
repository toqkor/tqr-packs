# Usage and Examples Cookbook (`tqr-domain-quality`)

Use these self-contained recipes to run `tqr-domain-quality` from Python, CLI, MCP JSON-RPC, and FastAPI HTTP clients without mutating host state.

## 1. Python API Calculations

Import all six engines directly from `tqr_domain_quality`:

```python
from tqr_domain_quality import (
    check_standard_edition,
    compute_coq_paf,
    compute_flow_metrics,
    compute_fmea_ap,
    compute_msa,
    compute_spc,
)

spc = compute_spc(usl=10.5, lsl=9.5, mean=10.0, std=0.1)
assert spc["capable"] is True

fmea = compute_fmea_ap(severity=9, occurrence=4, detection=5)
assert fmea["action_priority"] == "H"

msa = compute_msa(sigma_repeatability=0.04, sigma_reproducibility=0.03, sigma_part=0.85)
assert msa["status"] == "ACCEPTABLE"

coq = compute_coq_paf(25.0, 30.0, 20.0, 10.0, revenue=1000.0)
assert coq["copq_pct"] == 3.0

flow = compute_flow_metrics(arrival_rate=4.0, service_rate=5.0, wip=12.0)
assert flow["within_utilization_guard"] is True

iso = check_standard_edition("Policy follows ISO 9001:2015+Amd 1:2024.")
assert iso["passed"] is True
```

## 2. CLI Commands with JSON Output

Run deterministic checks inside CI scripts using `--json`:

```bash
tqr quality spc --usl 10.5 --lsl 9.5 --mean 10.0 --std 0.1 --json
tqr quality fmea --severity 7 --occurrence 3 --detection 4 --json
tqr quality msa --repeatability 0.04 --reproducibility 0.03 --part-variation 0.9 --tolerance 6.0 --json
tqr quality coq --prevention 20 --appraisal 30 --internal-failure 40 --external-failure 10 --revenue 1000 --json
tqr quality flow --arrival-rate 3.5 --service-rate 5.0 --wip 7.0 --json
tqr quality iso --text "Legacy draft cites OHSAS 18001" --json
```

Notice that `tqr quality iso` exits with code `1` whenever `StandardEditionGuard` flags a repealed edition, so shell pipelines fail closed automatically.

## 3. MCP JSON-RPC Calls

Send `tools/call` payloads to `tqr-mcp` (stdio) or `POST /mcp` on `<bind_host>:8010`:

```json
{
  "jsonrpc": "2.0",
  "id": 10,
  "method": "tools/call",
  "params": {
    "name": "quality_compute",
    "arguments": {
      "metric": "spc",
      "usl": 10.5,
      "lsl": 9.5,
      "mean": 10.0,
      "std": 0.1
    }
  }
}
```

Screen document excerpts for repealed ISO standards via `quality_edition_check`:

```json
{
  "jsonrpc": "2.0",
  "id": 11,
  "method": "tools/call",
  "params": {
    "name": "quality_edition_check",
    "arguments": {
      "text": "Audit scope cites ISO 9001:2008 and ISO 19011:2003."
    }
  }
}
```

## 4. FastAPI HTTP Endpoints

With `tqr serve --port 8010` running on `<bind_host>:8010`, call the mounted pack endpoints directly:

- `GET /api/v1/packs/quality/status`
- `POST /api/v1/packs/quality/spc` with `{"usl": 10.5, "lsl": 9.5, "mean": 10.0, "std": 0.1}`
- `POST /api/v1/packs/quality/iso` with `{"text": "ISO 9001:2015+Amd 1:2024"}`

Run [../examples/01_quickstart_demo.py](../examples/01_quickstart_demo.py) to execute all calculators end to end.
