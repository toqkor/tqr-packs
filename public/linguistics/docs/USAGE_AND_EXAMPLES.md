# Usage and Examples

This guide provides practical CLI, Python, MCP, and FastAPI recipes for `tqr-domain-linguistics`.

Validating orthography and terminology stability on each pull request keeps shared glossaries aligned across packs.

## Recipe 1: Run CLI Orthography, CNL, and Drift Checks

```bash
tqr orthography check --file README.md --json --strict
tqr orthography cnl --file docs/ONBOARDING_AND_QUICKSTART.md --max-words 20 --json
tqr orthography drift \
  --baseline "pack registry loads plugins and validates schema fields" \
  --target "pack registry loads plugins and checks schema fields" \
  --threshold 0.35 \
  --json
```

Pass `--strict` whenever CI pipelines require exit code `1` on violations or terminology drift.

## Recipe 2: Invoke Python Analyzers Directly

```python
from tqr_domain_linguistics.plugin import (
    check_cnl_ste100,
    check_orthography_and_typography,
    detect_markov_terminology_drift,
)

prose = "Validate every configuration schema before running tests. Keep messages direct."
ortho = check_orthography_and_typography(prose)
cnl = check_cnl_ste100(prose, max_sentence_words=20)
drift = detect_markov_terminology_drift(
    "pack registry loads plugins and checks schema fields",
    "pack registry loads plugins and validates schema fields",
    threshold=0.4,
)
print(ortho["passed"], cnl["score"], drift["js_divergence"])
```

If `ortho["passed"]` returns `false`, inspect `ortho["findings"]` for rule IDs (`ORTHO-001` through `ORTHO-006`) and review `ortho["normalized_text"]`.

## Recipe 3: Query Relocated Orthography REST Endpoints

Send JSON requests to `<bind_host>:8010/api/v1/packs/linguistics/orthography` or `/drift`:

```json
{
  "text": "Run deterministic checks before shipping public packs.",
  "max_sentence_words": 20
}
```

Inspect [examples/01_quickstart_demo.py](../examples/01_quickstart_demo.py) for an executable script performing zero host writes.
