"""Zero-mutation minimal fixture demonstrating battery-factory-flows OFS validation."""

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

from tqr_battery_factory_flows import (  # noqa: E402
    FactoryFlowsBatteryPlugin,
    validate_ofs_manifest,
)


def main() -> int:
    factory_text = (_REPO_ROOT / "factory.yaml").read_text(encoding="utf-8")
    validation = validate_ofs_manifest(factory_text)
    assert validation["valid"] is True, validation["errors"]

    plugin = FactoryFlowsBatteryPlugin()
    lines = plugin.register_factory_lines()
    workflows = plugin.register_workflows()
    assert len(lines) == 1
    assert workflows[0]["id"] == "battery_factory_conveyor"
    print(
        json.dumps(
            {"validation": validation, "lines": lines, "workflows": workflows},
            indent=2,
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
