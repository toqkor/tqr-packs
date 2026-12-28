"""Pytest suite for battery-os-dashboard."""

from __future__ import annotations

import asyncio
import dataclasses
import importlib.util
import json
import sys
import tempfile
from pathlib import Path

from fastapi.testclient import TestClient

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))
if importlib.util.find_spec("tqr") is None:
    CORE_SRC = REPO_ROOT.parents[2] / "tqr-core" / "src"
    if CORE_SRC.is_dir() and str(CORE_SRC) not in sys.path:
        sys.path.insert(0, str(CORE_SRC))

from tqr.config import load_config  # noqa: E402
from tqr.mcp.server import create_mcp_server  # noqa: E402
from tqr.protocols.okf import validate_okf_document  # noqa: E402
from tqr.sdk.pack_manifest import load_pack_manifest  # noqa: E402
from tqr.sdk.registry import PackRegistry  # noqa: E402
from tqr.server.app import create_app  # noqa: E402
from tqr.server.workbench_ui import collect_workbench_views  # noqa: E402

from tqr_battery_os_dashboard import (  # noqa: E402
    OsDashboardBatteryPlugin,
    build_dashboard_status,
    build_telemetry_widgets,
    collect_live_os_telemetry,
    sanitize_display_name,
)


def test_manifest_and_okf_skill() -> None:
    info = load_pack_manifest(REPO_ROOT / "pack.toml")
    assert info.name == "battery-os-dashboard"
    assert info.tier == "battery"
    assert info.protocol == "harness-pack/v1.1"
    assert info.allow_public_release is True
    assert info.max_hook_chars <= 8000

    for doc_rel in (
        "SKILL.md",
        "skills/battery-os-dashboard/SKILL.md",
        "rules/battery-os-dashboard.md",
        "ccm/README.md",
    ):
        okf = validate_okf_document((REPO_ROOT / doc_rel).read_text(encoding="utf-8"))
        assert okf.valid is True, f"{doc_rel}: {okf.errors}"
        assert okf.frontmatter.get("status") != "stable"

    rule_fm = validate_okf_document(
        (REPO_ROOT / "rules/battery-os-dashboard.md").read_text(encoding="utf-8")
    ).frontmatter
    assert rule_fm.get("trigger") == "model_decision"
    assert isinstance(rule_fm.get("globs"), str) and len(rule_fm["globs"].strip()) >= 1
    assert bool(rule_fm.get("description"))


def test_pack_registry_fastapi_routes_and_mcp() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        cfg_dir = Path(tmp) / "config"
        cfg = dataclasses.replace(
            load_config(config_dir=cfg_dir),
            packs_search_paths=[REPO_ROOT],
            enabled_batteries=["battery-os-dashboard"],
        )
        registry = PackRegistry.discover(cfg)
        assert registry.load_errors == []
        assert registry.get_pack("battery-os-dashboard") is not None

        views = collect_workbench_views(cfg, registry)
        view_map = {v.id: v for v in views}
        assert "pack-battery-os-dashboard" in view_map
        assert view_map["pack-battery-os-dashboard"].route == "#view=pack-battery-os-dashboard"
        assert (
            view_map["pack-battery-os-dashboard"].endpoint
            == "/api/v1/packs/battery-os-dashboard/status"
        )

        app = create_app(config=cfg, registry=registry)
        client = TestClient(app)

        resp_status = client.get(
            "/api/v1/packs/battery-os-dashboard/status",
            params={"display_name": "Nova", "packs_count": 3},
        )
        assert resp_status.status_code == 200
        body = resp_status.json()
        assert body["status"] == "ok"
        assert body["display_name"] == "Nova"
        assert body["widget_count"] == 4

        resp_widgets = client.get("/api/v1/packs/battery-os-dashboard/widgets")
        assert resp_widgets.status_code == 200
        assert resp_widgets.json()["total"] == 4

        resp_tel = client.get("/api/v1/packs/battery-os-dashboard/telemetry")
        assert resp_tel.status_code == 200
        assert resp_tel.json()["loopback_only"] is True

        resp_conv = client.get("/api/v1/packs/battery-os-dashboard/conveyor")
        assert resp_conv.status_code == 200
        assert resp_conv.json()["conveyor_version"] == "2.3.0"
        assert resp_conv.json()["stage_count"] == 7

        resp_kb = client.get("/api/v1/packs/battery-os-dashboard/kanban")
        assert resp_kb.status_code == 200
        assert resp_kb.json()["column_count"] == 7

        resp_wf = client.get("/api/v1/packs/battery-os-dashboard/workforce")
        assert resp_wf.status_code == 200
        assert resp_wf.json()["pods_total"] == 6
        assert resp_wf.json()["agent_capacity_total"] == 156

        mcp = create_mcp_server(config=cfg, registry=registry)
        assert "battery_os_dashboard_status" in mcp.tool_names()
        mcp_resp = asyncio.run(
            mcp.handle_jsonrpc(
                {
                    "jsonrpc": "2.0",
                    "id": 21,
                    "method": "tools/call",
                    "params": {
                        "name": "battery_os_dashboard_status",
                        "arguments": {"display_name": "Nova", "packs_count": 2},
                    },
                }
            )
        )
        assert isinstance(mcp_resp, dict)
        assert mcp_resp["result"]["isError"] is False
        assert mcp_resp["result"]["structuredContent"]["display_name"] == "Nova"


def test_live_telemetry_aggregator_defaults_and_populated_state(tmp_path: Path) -> None:
    # 1. Absent directories return safe deterministic defaults without mutating disk.
    missing_cfg = tmp_path / "absent-config"
    missing_state = tmp_path / "absent-state"
    empty_tel = collect_live_os_telemetry(
        config_dir=missing_cfg,
        state_dir=missing_state,
        packs_search_paths=[tmp_path / "absent-packs"],
    )
    assert empty_tel["read_only"] is True
    assert empty_tel["health"] == "ready_defaults"
    assert empty_tel["config"]["config_present"] is False
    assert empty_tel["generations"]["generation_count"] == 0
    assert empty_tel["generations"]["atomic_swap"] is False
    assert empty_tel["packs"]["packs_discovered"] == 0
    assert empty_tel["kernel"]["self_test_ok"] is True
    assert not missing_cfg.exists() and not missing_state.exists()

    # 2. Populated XDG config, generation + WAL, and pack search paths return live metrics.
    cfg_dir = tmp_path / "config"
    state_dir = tmp_path / "state"
    cfg_dir.mkdir()
    gen_dir = state_dir / "generations" / "gen-0001"
    gen_dir.mkdir(parents=True)
    (cfg_dir / "identity.toml").write_text(
        'schema_version = "1.0"\n[framework]\nslug = "tqr"\ndisplay_name = "Helios"\npack_protocol = "harness-pack/v1.1"\n',
        encoding="utf-8",
    )
    (cfg_dir / "config.toml").write_text(
        'schema_version = "1.0"\n'
        '[profile]\nactive = "default"\nmode = "modular"\npreserve_legacy_ai = true\n'
        f'[paths]\nstate_dir = "{state_dir.as_posix()}"\npacks_search_paths = ["{REPO_ROOT.as_posix()}"]\n'
        '[batteries]\nenabled = ["battery-os-dashboard"]\n'
        "[host_adapters]\nmax_hook_chars = 7500\n",
        encoding="utf-8",
    )
    from tqr.lifecycle.transactions import compute_merkle_root

    empty_root = compute_merkle_root([])
    (gen_dir / "manifest.json").write_text(
        json.dumps({"generation_id": "gen-0001", "config_files": [], "merkle_root": empty_root}),
        encoding="utf-8",
    )
    (state_dir / "current").symlink_to("generations/gen-0001")
    (state_dir / "wal.jsonl").write_text(
        json.dumps({"tx_id": "tx-1", "action": "COMMIT_GENERATION", "entry_hash": "a" * 64}) + "\n",
        encoding="utf-8",
    )

    status = build_dashboard_status(config_dir=cfg_dir, state_dir=state_dir)
    assert status["read_only"] is True
    assert status["health"] == "healthy"
    assert status["display_name"] == "Helios"
    assert status["hook_ceiling_chars"] == 7500
    assert status["packs_count"] >= 1
    gen_widget = next(w for w in status["widgets"] if w["id"] == "os-generation-timeline")
    assert gen_widget["metrics"]["current_generation"] == "gen-0001"
    assert gen_widget["metrics"]["atomic_swap"] is True
    assert gen_widget["metrics"]["merkle_verified"] is True
    assert gen_widget["metrics"]["wal_entries"] == 1


def test_html_sanitization_and_assets_ceiling() -> None:
    escaped = sanitize_display_name("<b>Unsafe</b>")
    assert "<" not in escaped and ">" not in escaped
    widgets = build_telemetry_widgets(display_name="Orion", hook_ceiling_chars=99999)
    assert widgets[3]["metrics"]["max_hook_chars"] == 8000

    plugin = OsDashboardBatteryPlugin()
    assets = plugin.register_host_assets()
    assert assets["pack"] == "battery-os-dashboard"
    assert "battery" not in assets
    for key in ("skills", "rules", "agents", "workflows", "hooks"):
        assert isinstance(assets[key], list)
    lines = plugin.register_factory_lines()
    assert lines[0]["line_id"] == "battery-os-dashboard-line"
    assert lines[0]["pack"] == "battery-os-dashboard"
    assert lines[0]["factory_spec"] == "factory.yaml"

    for rel in ("skills/battery-os-dashboard/SKILL.md", "rules/battery-os-dashboard.md"):
        content = (REPO_ROOT / rel).read_text(encoding="utf-8")
        assert 0 < len(content) <= 8000
