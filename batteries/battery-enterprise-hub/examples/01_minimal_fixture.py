"""Zero-mutation minimal fixture demonstrating battery-enterprise-hub governance status."""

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

from tqr_battery_enterprise_hub import (  # noqa: E402
    build_enterprise_hub_status,
    validate_council_signoff,
)


def main() -> int:
    status = build_enterprise_hub_status(section="all")
    signoff = validate_council_signoff(
        author="agent:builder",
        verifier="agent:verifier",
        decision="approved",
    )
    assert status["status"] == "ok"
    assert status["view_id"] == "pack-enterprise-hub-board"
    assert signoff["valid"] is True
    print(json.dumps({"status": status, "signoff": signoff}, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
