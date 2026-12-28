"""Minimal zero-mutation fixture demonstrating QUIPU 2.1, QLOOM 2.0, and ContextCodec verification."""

from __future__ import annotations

import json
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_SRC_DIR = _REPO_ROOT / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from tqr_battery_triad_protocols.plugin import (  # noqa: E402
    BatteryTriadProtocolsPlugin,
    create_quipu_receipt,
    validate_context_codec_envelope,
    verify_qloom_weave,
    verify_quipu_chain,
)


def main() -> int:
    """Exercise all three protocol layers deterministically with zero disk mutations."""
    rec1 = create_quipu_receipt("stage-plan", {"status": "ok"})
    rec2 = create_quipu_receipt("stage-verify", {"tests": 5}, prev_hash=rec1["record_hash"])
    chain_report = verify_quipu_chain([rec1, rec2])
    assert chain_report["valid"] is True

    codec_report = validate_context_codec_envelope(
        "@codec id=generic-cnl version=1.0 profile=strict\n"
        "audit:gate0:B(core,deterministic)->pass\n"
    )
    assert codec_report["valid"] is True
    assert codec_report["atom_count"] == 1

    weave_report = verify_qloom_weave(
        [
            {"task_id": "t1", "depends_on": [], "write_set": ["src/a.py"], "read_set": ["docs/"]},
            {"task_id": "t2", "depends_on": [], "write_set": ["src/b.py"], "read_set": ["docs/"]},
            {"task_id": "t3", "depends_on": ["t1", "t2"], "write_set": ["tests/"], "read_set": ["src/"]},
        ]
    )
    assert weave_report["valid"] is True
    assert weave_report["waves"] == [["t1", "t2"], ["t3"]]

    plugin = BatteryTriadProtocolsPlugin()
    summary = {
        "battery": plugin.name,
        "quipu_valid": chain_report["valid"],
        "codec_valid": codec_report["valid"],
        "qloom_valid": weave_report["valid"],
        "waves": len(weave_report["waves"]),
    }
    print(json.dumps(summary, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
