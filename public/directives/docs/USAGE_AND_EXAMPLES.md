# Usage and Examples

## Python SDK Recipes

### 1. Encode, Decode, and Extract In-Band Frames

```python
from tqr_domain_directives import decode_frame, encode_frame, extract_stream_frames

frame = encode_frame("AUDIT", {"target": "public/directives", "mode": "STRICT"})
parsed = decode_frame(frame)
assert parsed["valid"] is True

mixed_stdout = "\n".join([
    "normal log mentioning PASS and ERROR inside prose",
    "@@PASS target=tests/ count=48 ms=142",
    "@@RECEIPT target=tests/ sha256=e3b0c44298fc ok=true",
])
extracted = extract_stream_frames(mixed_stdout)
assert extracted["frame_count"] == 2
assert extracted["skipped_noise_lines"] == 1
```

### 2. Spill Verbose Tool Logs and Slice On Demand

```python
from tqr_domain_directives import slice_spilled_output, spill_output_to_frame

raw_log = "\n".join(f"line {i}: ok" for i in range(1, 201))
spilled = spill_output_to_frame(raw_log, verdict_token="FAIL", target="tests/", exit_code=1)
window = slice_spilled_output(raw_log, start_line=190, end_line=200)
print(spilled["verdict_frame"], spilled["spill_frame"], window["frame"])
```

### 3. Search the 80-Entry Phrasebook

```python
from tqr_domain_directives import search_phrasebook

res = search_phrasebook("rollback", scenario="drift_and_heal", limit=5)
for item in res["entries"]:
    print(item["id"], item["compact_frame"], f"saved={item['token_savings_pct']}%")
```

## CLI Recipes

```bash
tqr directives stats --json
tqr directives lookup --query WAIT_HUMAN --json
tqr directives phrasebook --scenario door_and_human_gate --json
tqr directives transduce --text "Detected 1 SHA-256 drift in packs.lock" --json
tqr directives prompt --max-chars 3200
```

## MCP JSON-RPC Examples

- `directives_lookup({"action": "stats"})`
- `directives_transduce({"action": "verify", "text": "@@TEST target=tests/\n@@PASS target=tests/ count=10"})`
- `directives_phrasebook({"scenario": "preflight_gate", "limit": 5})`
