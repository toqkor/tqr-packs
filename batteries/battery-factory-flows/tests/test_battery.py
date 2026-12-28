"""Pytest suite for battery-factory-flows."""

from __future__ import annotations

import asyncio
import dataclasses
import importlib.util
import sys
import tempfile
from pathlib import Path

import pytest
import yaml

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
from tqr.sdk.bridges import collect_factory_lines, collect_workflows  # noqa: E402
from tqr.sdk.pack_manifest import load_pack_manifest  # noqa: E402
from tqr.sdk.registry import PackRegistry  # noqa: E402

from tqr_battery_factory_flows import (  # noqa: E402
    FactoryFlowsBatteryPlugin,
    build_factory_line_descriptor,
    validate_ofs_manifest,
)


def test_manifest_conveyor_yaml_and_okf_skill() -> None:
    info = load_pack_manifest(REPO_ROOT / "pack.toml")
    assert info.name == "battery-factory-flows"
    assert info.tier == "battery"
    assert info.protocol == "harness-pack/v1.1"
    assert info.allow_public_release is True
    assert info.max_hook_chars <= 8000

    conveyor = yaml.safe_load(
        (REPO_ROOT / "workflows/harness_pack_conveyor.yaml").read_text(encoding="utf-8")
    )
    assert conveyor["id"] == "battery_factory_conveyor"
    assert len(conveyor["waves"]) == 7

    for doc_rel in (
        "SKILL.md",
        "skills/battery-factory-flows/SKILL.md",
        "rules/battery-factory-flows.md",
        "ccm/README.md",
    ):
        okf = validate_okf_document((REPO_ROOT / doc_rel).read_text(encoding="utf-8"))
        assert okf.valid is True, f"{doc_rel}: {okf.errors}"
        assert okf.frontmatter.get("status") != "stable"

    rule_fm = validate_okf_document(
        (REPO_ROOT / "rules/battery-factory-flows.md").read_text(encoding="utf-8")
    ).frontmatter
    assert rule_fm.get("trigger") == "model_decision"
    assert isinstance(rule_fm.get("globs"), str) and len(rule_fm["globs"].strip()) >= 1
    assert bool(rule_fm.get("description"))


def test_pack_registry_lines_workflows_and_mcp_ofs_check() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        cfg_dir = Path(tmp) / "config"
        cfg = dataclasses.replace(
            load_config(config_dir=cfg_dir),
            packs_search_paths=[REPO_ROOT],
            enabled_batteries=["battery-factory-flows"],
        )
        registry = PackRegistry.discover(cfg)
        assert registry.load_errors == []
        assert registry.get_pack("battery-factory-flows") is not None

        lines = collect_factory_lines(registry)
        assert any(
            line["line_id"] == "harness-pack-conveyor-line"
            and line["pack"] == "battery-factory-flows"
            and line["factory_spec"] == "factory.yaml"
            for line in lines
        )

        workflows = collect_workflows(registry)
        assert any(wf["id"] == "battery_factory_conveyor" for wf in workflows)

        server = create_mcp_server(config=cfg, registry=registry)
        assert "battery_factory_ofs_check" in server.tool_names()

        factory_text = (REPO_ROOT / "factory.yaml").read_text(encoding="utf-8")
        resp = asyncio.run(
            server.handle_jsonrpc(
                {
                    "jsonrpc": "2.0",
                    "id": 51,
                    "method": "tools/call",
                    "params": {
                        "name": "battery_factory_ofs_check",
                        "arguments": {"yaml_text": factory_text},
                    },
                }
            )
        )
        assert isinstance(resp, dict)
        assert resp["result"]["isError"] is False
        assert resp["result"]["structuredContent"]["valid"] is True


def test_ofs_validator_catches_quarantine_bernstein_and_scorer_errors() -> None:
    bad_spec = {
        "apiVersion": "ofs/v1",
        "kind": "SoftwareFactory",
        "metadata": {
            "name": "broken-line",
            "mode": "single",
            "private_quarantined": True,
            "allow_public_release": True,
            "repos": ["broken-line"],
        },
        "workers": [
            {"id": "w1", "write_set": ["src/"]},
            {"id": "w2", "write_set": ["src/plugin.py"]},
        ],
        "stages": [
            {"id": "s1", "order": 2, "isolated_context": True},
            {"id": "s2", "order": 1, "isolated_context": True},
        ],
        "scorers": [
            {"id": "llm", "type": "llm-judge", "order": 1, "requires_deterministic_pass": False},
            {"id": "det", "type": "deterministic", "order": 2},
        ],
    }
    report = validate_ofs_manifest(bad_spec)
    assert report["valid"] is False
    assert len(report["bernstein_conflicts"]) == 1
    assert len(report["errors"]) >= 4

    line = build_factory_line_descriptor(
        "private-line",
        repos=("internal-repo",),
        private_quarantined=True,
        allow_public_release=True,
    )
    assert line["allow_public_release"] is False


def test_stdlib_yaml_fallback_parses_canonical_ofs_manifests(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify pure-stdlib YAML parser handles workers, stages, scorers without PyYAML."""
    monkeypatch.setitem(sys.modules, "yaml", None)

    for manifest_path in (
        REPO_ROOT / "factory.yaml",
        REPO_ROOT.parents[2] / "tqr-core" / "factory.yaml",
    ):
        assert manifest_path.is_file(), f"Missing manifest {manifest_path}"
        yaml_text = manifest_path.read_text(encoding="utf-8")
        report = validate_ofs_manifest(yaml_text)
        assert report["valid"] is True, f"{manifest_path.name} failed stdlib parse: {report}"
        assert report["errors"] == []
        assert report["warnings"] == []
        assert report["bernstein_conflicts"] == []

    bad_yaml = "\n".join(
        [
            "apiVersion: ofs/v1",
            "kind: SoftwareFactory",
            "metadata:",
            "  name: bad-stdlib-line",
            "  mode: single",
            "  private_quarantined: true",
            "  allow_public_release: true",
            "  repos:",
            "    - bad-stdlib-line",
            "workers:",
            "  - id: w1",
            "    write_set:",
            "      - src/",
            "  - id: w2",
            "    write_set:",
            "      - src/plugin.py",
            "stages:",
            "  - id: s1",
            "    order: 2",
            "    isolated_context: true",
            "  - id: s2",
            "    order: 1",
            "    isolated_context: true",
            "scorers:",
            "  - id: llm",
            "    type: llm-judge",
            "    order: 1",
            "    requires_deterministic_pass: false",
            "  - id: det",
            "    type: deterministic",
            "    order: 2",
        ]
    )
    bad_report = validate_ofs_manifest(bad_yaml)
    assert bad_report["valid"] is False
    assert len(bad_report["bernstein_conflicts"]) == 1
    assert len(bad_report["errors"]) >= 4


def test_host_assets_respect_8000_char_ceiling() -> None:
    plugin = FactoryFlowsBatteryPlugin()
    assets = plugin.register_host_assets()
    assert assets["pack"] == "battery-factory-flows"
    assert "battery" not in assets
    for key in ("skills", "rules", "agents", "workflows", "hooks"):
        assert isinstance(assets[key], list)

    for rel in ("skills/battery-factory-flows/SKILL.md", "rules/battery-factory-flows.md"):
        content = (REPO_ROOT / rel).read_text(encoding="utf-8")
        assert 0 < len(content) <= 8000


def test_7stage_conveyor_v23_kanban_and_workbench_routes() -> None:
    from fastapi.testclient import TestClient
    from tqr.server.app import create_app
    from tqr.server.workbench_ui import collect_workbench_views

    with tempfile.TemporaryDirectory() as tmp:
        cfg_dir = Path(tmp) / "config"
        cfg = dataclasses.replace(
            load_config(config_dir=cfg_dir),
            packs_search_paths=[REPO_ROOT],
            enabled_batteries=["battery-factory-flows"],
        )
        registry = PackRegistry.discover(cfg)
        assert registry.load_errors == []

        views = {v.id: v for v in collect_workbench_views(cfg, registry)}
        assert "pack-factory-7stage" in views
        assert "pack-factory-forge-v23" in views
        assert "pack-factory-kanban" in views

        app = create_app(config=cfg, registry=registry)
        client = TestClient(app)

        st = client.get("/api/v1/packs/battery-factory-flows/status")
        assert st.status_code == 200
        assert st.json()["conveyor_version"] == "2.3.0"
        assert st.json()["stage_count"] == 7

        conv = client.get("/api/v1/packs/battery-factory-flows/conveyor")
        assert conv.status_code == 200
        assert conv.json()["action_count"] == 12

        kb = client.get("/api/v1/packs/battery-factory-flows/kanban")
        assert kb.status_code == 200
        assert kb.json()["column_count"] == 7
        assert kb.json()["author_verifier_strict"] is True

        wo = client.get("/api/v1/packs/battery-factory-flows/work-orders")
        assert wo.status_code == 200
        assert wo.json()["total"] >= 2


def test_v250_board_workflow_contract_and_authority() -> None:
    from tqr_battery_factory_flows import (
        parse_and_validate_workflow_md,
        validate_board_authority_envelope,
    )

    good_wf = (
        "---\n"
        "tracker:\n"
        "  kind: issue_tracker\n"
        "  project_slug: tqr-core\n"
        "polling:\n"
        "  interval_ms: 5000\n"
        "workspace:\n"
        "  root: /tmp/board-worker-ws\n"
        "agent:\n"
        "  max_concurrent_agents: 4\n"
        "  max_turns: 20\n"
        "  daily_budget_usd: '25.00'\n"
        "---\n"
        "Solve {{ issue.identifier }}: {{ issue.title }}\n"
    )
    res_wf = parse_and_validate_workflow_md(good_wf)
    assert res_wf["valid"] is True
    assert res_wf["daily_budget_usd"] == "25.00"

    bad_env = validate_board_authority_envelope(
        {
            "ticket_id": "T-1",
            "session_id": "T-1",
            "stage": "triage",
            "requested_actions": ["merge_pr"],
            "host_brokered_proxy": False,
            "worker_env_keys": ["GITHUB_TOKEN"],
            "daily_budget_usd": 10.5,
            "spent_today_usd": "12.00",
        }
    )
    assert bad_env["valid"] is False
    assert "BOARD_TICKET_SESSION_CONFLATION" in bad_env["violations"]
    assert "BOARD_CREDENTIAL_LEAK_IN_WORKER_ENV:GITHUB_TOKEN" in bad_env["violations"]
    assert "FINOPS_BINARY_FLOAT_REJECTED:daily_budget_usd" in bad_env["violations"]

    good_env = validate_board_authority_envelope(
        {
            "ticket_id": "T-2",
            "session_id": "sess-99",
            "stage": "implement",
            "pr_urls": ["https://example.org/org/repo/pull/1", "https://example.org/org/repo2/pull/2"],
            "requested_actions": ["edit_files", "open_pr"],
            "host_brokered_proxy": True,
            "worker_env_keys": ["PATH", "HOME"],
            "daily_budget_usd": "50.00",
            "spent_today_usd": "12.25",
        }
    )
    assert good_env["valid"] is True
    assert good_env["pr_count"] == 2
    assert good_env["budget_remaining_usd"] == "37.75"

