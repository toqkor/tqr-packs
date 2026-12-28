"""Zero-mutation minimal fixture demonstrating battery-doc-publishing checks."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_SRC_DIR = _REPO_ROOT / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))
if importlib.util.find_spec("tqr") is None:
    _CORE_SRC = _REPO_ROOT.parents[2] / "tqr-core" / "src"
    if _CORE_SRC.is_dir() and str(_CORE_SRC) not in sys.path:
        sys.path.insert(0, str(_CORE_SRC))

from tqr_battery_doc_publishing import evaluate_doc_publication  # noqa: E402

SAMPLE_ADR = """# ADR-001: Separate Zero-Domain Core from Packs

Status: accepted

## Context and Architecture Rationale

Monolithic agent repositories mix private data with public runtime code, because teams add domain scripts directly to the core tree.

## Alternatives

* Keep every extension inside one repository.
* Mount external packs dynamically over harness-pack/v1.

## Trade-offs

Dynamic loading adds manifest validation overhead, however it prevents private token leaks.

## Decision

Adopt harness-pack/v1 dynamic pack discovery across all repositories.

## Consequences and Verification

Teams run publish-audit and pytest on each pack independently.
"""


def main() -> int:
    report = evaluate_doc_publication(
        SAMPLE_ADR,
        require_adr=True,
        expected_register="explanation",
    )
    assert report["passed"] is True
    assert report["adr_rubric"]["score"] == 100.0
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
