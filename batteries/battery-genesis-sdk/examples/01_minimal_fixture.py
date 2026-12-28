"""Zero-mutation minimal fixture demonstrating battery-genesis-sdk scaffolding and conformance."""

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

from tqr_battery_genesis_sdk import scaffold_pack_preview  # noqa: E402


def main() -> int:
    preview = scaffold_pack_preview(
        "telemetry-audit",
        tier="public",
        version="1.0.0",
        description="Deterministic telemetry audit pack.",
    )
    assert preview["dry_run"] is True
    assert preview["mutated_disk"] is False
    assert preview["conformance"]["valid"] is True
    assert preview["module_package"] == "tqr_domain_telemetry_audit"
    print(json.dumps(preview, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
