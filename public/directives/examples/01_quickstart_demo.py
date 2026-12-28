#!/usr/bin/env python3
"""Zero-mutation quickstart demo for tqr-domain-directives."""

from __future__ import annotations

import json
import sys
from pathlib import Path

PACK_SRC = Path(__file__).resolve().parents[1] / "src"
if str(PACK_SRC) not in sys.path:
    sys.path.insert(0, str(PACK_SRC))

from tqr_domain_directives import (  # noqa: E402
    VerbWireCasStore,
    audit_lexicon_integrity,
    decode_frame,
    encode_frame,
    normalize_directive_text,
    run_verbwire_command,
    search_phrasebook,
    spill_output_to_frame,
    transduce_prose,
    verify_dialogue,
)


def main() -> int:
    """Run deterministic pure-stdlib demonstrations without writing files."""
    integrity = audit_lexicon_integrity()
    frame = encode_frame("PASS", {"target": "tests/", "count": 64, "ms": 180})
    decoded = decode_frame(frame)
    transduced = transduce_prose(
        "All 64 tests under tests/ passed in 180 ms with zero failures."
    )
    dialogue = verify_dialogue(
        [
            "@@TEST target=tests/ mode=SANDBOXED",
            "@@PASS target=tests/ count=64 ms=180",
            "@@RECEIPT target=tests/ sha256=e3b0c44298fc ok=true",
        ]
    )
    normalized = normalize_directive_text("@@PASS   ms=180 target=tests/ count=64\n")
    spilled = spill_output_to_frame(
        "\n".join(f"log line {i}: ok" for i in range(1, 81)),
        verdict_token="PASS",
        target="tests/",
        exit_code=0,
        duration_ms=180,
    )
    cas = VerbWireCasStore()
    vw_run = run_verbwire_command([sys.executable, "--version"], cas_store=cas)
    phrasebook = search_phrasebook("drift", scenario="drift_and_heal", limit=2)

    summary = {
        "lexicon_valid": integrity["valid"],
        "total_directives": integrity["total_directives"],
        "single_word_ratio": integrity["single_word_ratio"],
        "encoded_frame": frame,
        "decoded_valid": decoded["valid"],
        "transduced_wire": transduced["wire_text"],
        "token_savings_pct": transduced["token_savings_pct"],
        "dialogue_valid": dialogue["valid"],
        "normalized_idempotent": normalize_directive_text(normalized) == normalized,
        "spill_savings_pct": spilled["token_savings_pct"],
        "verbwire_ok": vw_run.ok,
        "verbwire_wire": vw_run.wire_text,
        "phrasebook_hits": phrasebook["count"],
    }
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0 if integrity["valid"] and dialogue["valid"] and vw_run.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
