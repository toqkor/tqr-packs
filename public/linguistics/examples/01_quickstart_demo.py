"""Quickstart demo for tqr-domain-linguistics with zero host mutations."""

from __future__ import annotations

import json
import sys
from pathlib import Path

_SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from tqr_domain_linguistics.plugin import (  # noqa: E402
    LinguisticsPackPlugin,
    check_cnl_ste100,
    check_orthography_and_typography,
    detect_markov_terminology_drift,
)


def main() -> int:
    clean_text = "Validate the configuration schema before starting the server. Keep logs clear."
    ortho = check_orthography_and_typography(clean_text)
    cnl = check_cnl_ste100(clean_text, max_sentence_words=20)
    if not ortho["passed"] or not cnl["passed"]:
        raise RuntimeError(f"Expected clean sample to pass: ortho={ortho}, cnl={cnl}")

    drift = detect_markov_terminology_drift(
        "harness pack protocol defines registry hooks and schema checks",
        "harness pack protocol defines registry hooks and schema validation",
        threshold=0.5,
    )
    if not drift["passed"]:
        raise RuntimeError(f"Expected low terminology drift: {drift}")

    plugin = LinguisticsPackPlugin()
    summary = {
        "pack": plugin.name,
        "orthography_passed": ortho["passed"],
        "cnl_score": cnl["score"],
        "js_divergence": drift["js_divergence"],
        "palace_tunnels": plugin.register_palace_wings()[0]["tunnels"],
    }
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
