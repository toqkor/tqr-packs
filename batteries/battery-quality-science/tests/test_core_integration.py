"""Core runtime integration tests for battery-quality-science against bare tqr-core."""

from __future__ import annotations

import argparse
import asyncio
import contextlib
import hashlib
import importlib.metadata
import importlib.util
import json
import os
import sys
import tempfile
import tomllib
import unittest
from collections.abc import Iterator
from pathlib import Path
from typing import Any
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = REPO_ROOT / "src"
if SRC_DIR.is_dir() and str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))
if importlib.util.find_spec("tqr") is None:
    CORE_SRC = REPO_ROOT.parents[2] / "tqr-core" / "src"
    if CORE_SRC.is_dir() and str(CORE_SRC) not in sys.path:
        sys.path.insert(0, str(CORE_SRC))

from tqr.cli.main import CORE_COMMANDS, build_parser  # noqa: E402
from tqr.config import DEFAULT_LOOPBACK_HOST, TqrConfig, load_config  # noqa: E402
from tqr.hooks.runner import (  # noqa: E402
    AGY_LIFECYCLE_EVENTS,
    MAX_HOOK_OUTPUT_CHARS,
    evaluate_hook_event,
    format_hook_output,
)
from tqr.installer.planner import adapt_workspace  # noqa: E402
from tqr.mcp.server import create_mcp_server, verify_skills_lock  # noqa: E402
from tqr.plugins.manager import (  # noqa: E402
    activate_plugin,
    deactivate_plugin,
    install_plugin,
    uninstall_plugin,
    update_plugin,
)
from tqr.sdk.bridges import PackBridgeHub  # noqa: E402
from tqr.sdk.pack_manifest import load_pack_manifest  # noqa: E402
from tqr.sdk.registry import PackRegistry  # noqa: E402

try:
    import httpx as _httpx  # noqa: F401
    from fastapi.testclient import TestClient as _TestClient
    from tqr.server.app import create_app as _create_app

    HAS_FASTAPI = True
except ImportError:
    _TestClient = None  # type: ignore[assignment]
    _create_app = None  # type: ignore[assignment]
    HAS_FASTAPI = False

PACK_NAME = "battery-quality-science"
_REAL_ENTRY_POINTS = importlib.metadata.entry_points
_ISOLATED_EP_GROUPS: frozenset[str] = frozenset({"harness.packs.v1", "tqr.packs.v1"})
_READONLY_ACTION_CANDIDATES: tuple[str, ...] = (
    "status",
    "list",
    "info",
    "list_teams",
    "org_chart",
)


def _isolated_entry_points(*args: Any, **kwargs: Any) -> Any:
    """Suppress ambient host pack entry points while preserving unrelated Python metadata."""
    group = kwargs.get("group")
    if group in _ISOLATED_EP_GROUPS:
        return ()
    return _REAL_ENTRY_POINTS(*args, **kwargs)


def _make_isolated_env(tmp_root: Path) -> dict[str, str]:
    """Build environment overrides confining all XDG/DB paths strictly to tmp_root."""
    config_home = tmp_root / "xdg_config"
    data_home = tmp_root / "xdg_data"
    state_home = tmp_root / "xdg_state"
    cache_home = tmp_root / "xdg_cache"
    config_dir = tmp_root / "config"
    state_dir = tmp_root / "state"
    return {
        "XDG_CONFIG_HOME": str(config_home),
        "XDG_DATA_HOME": str(data_home),
        "XDG_STATE_HOME": str(state_home),
        "XDG_CACHE_HOME": str(cache_home),
        "TQR_CONFIG_DIR": str(config_dir),
        "HARNESS_CONFIG_DIR": str(config_dir),
        "TQR_PROFILE": "default",
        "HARNESS_PROFILE": "default",
        "TQR_TEAMS_DB": str(state_dir / "teams_coord.sqlite3"),
        "TQR_ENTERPRISE_DB": str(state_dir / "enterprise_gov.sqlite3"),
    }


def _make_isolated_config(tmp_root: Path) -> TqrConfig:
    """Create a bare isolated TqrConfig with zero pre-known batteries or search paths."""
    config_dir = tmp_root / "config"
    data_dir = tmp_root / "data"
    state_dir = tmp_root / "state"
    cache_dir = tmp_root / "cache"
    umbrella_dir = tmp_root / "umbrella"
    legacy_ai_dir = tmp_root / "legacy-ai"
    for directory in (config_dir, data_dir, state_dir, cache_dir, umbrella_dir):
        directory.mkdir(parents=True, exist_ok=True)

    config_toml = "\n".join(
        [
            'schema_version = "1.0"',
            "",
            "[profile]",
            'active = "default"',
            'available = ["default", "minimal", "legacy-ai", "home-private", "work-clean"]',
            'mode = "modular"',
            f"legacy_ai_path = {json.dumps(str(legacy_ai_dir))}",
            "preserve_legacy_ai = true",
            "legacy_ai_read_only_guard = true",
            "",
            "[paths]",
            f"umbrella_src_dir = {json.dumps(str(umbrella_dir))}",
            f"core_dir = {json.dumps(str(umbrella_dir / 'tqr-core'))}",
            f"genesis_dir = {json.dumps(str(umbrella_dir / 'tqr-genesis'))}",
            f"packs_dir = {json.dumps(str(umbrella_dir / 'tqr-packs'))}",
            f"config_dir = {json.dumps(str(config_dir))}",
            f"data_dir = {json.dumps(str(data_dir))}",
            f"state_dir = {json.dumps(str(state_dir))}",
            f"cache_dir = {json.dumps(str(cache_dir))}",
            f"plugins_dir = {json.dumps(str(data_dir / 'plugins'))}",
            f"skills_dir = {json.dumps(str(data_dir / 'skills'))}",
            f"rules_dir = {json.dumps(str(data_dir / 'rules'))}",
            f"workflows_dir = {json.dumps(str(data_dir / 'workflows'))}",
            f"indexes_dir = {json.dumps(str(data_dir / 'indexes'))}",
            f"vaults_dir = {json.dumps(str(data_dir / 'vaults'))}",
            "packs_search_paths = []",
            f"default_pack_install_dir = {json.dumps(str(data_dir / 'installed-packs'))}",
            "",
            "[batteries]",
            'preset = "custom"',
            "enabled = []",
            "catalog = []",
            "",
            "[server]",
            f"bind_host = {json.dumps(DEFAULT_LOOPBACK_HOST)}",
            "port = 8010",
            f"base_url = {json.dumps(f'http://{DEFAULT_LOOPBACK_HOST}:8010')}",
            "legacy_coexistence_port = 8001",
            "auto_start_server = false",
            "",
            "[host_adapters]",
            'enabled = ["antigravity"]',
            "modify_shell_path = false",
            "max_hook_chars = 8000",
            "",
            "[secrets]",
            'backend = "env_file_0600"',
            'dir = "secrets"',
            'secrets_refs = ["secrets/credentials.env"]',
            "",
            "[plugins]",
            "catalogs = []",
            "",
        ]
    )
    (config_dir / "config.toml").write_text(config_toml, encoding="utf-8")
    return load_config(config_dir=config_dir, profile="default")


@contextlib.contextmanager
def _isolated_bare_core(prefix: str) -> Iterator[tuple[Path, TqrConfig]]:
    """Yield (tmp_root, bare_cfg) with isolated XDG env and suppressed host pack entry points."""
    with tempfile.TemporaryDirectory(prefix=prefix) as tmp_str:
        tmp_root = Path(tmp_str)
        with (
            mock.patch.dict(os.environ, _make_isolated_env(tmp_root)),
            mock.patch.object(importlib.metadata, "entry_points", side_effect=_isolated_entry_points),
        ):
            yield tmp_root, _make_isolated_config(tmp_root)


def _select_readonly_mcp_args(
    input_schema: dict[str, Any],
    state_dir: Path,
    tool_name: str,
) -> dict[str, Any] | None:
    """Return safe read-only arguments when a tool needs zero params or supports status/list/info."""
    raw_required = input_schema.get("required")
    required: list[str] = (
        [str(item) for item in raw_required if isinstance(item, str)]
        if isinstance(raw_required, list)
        else []
    )
    raw_props = input_schema.get("properties")
    props: dict[str, Any] = raw_props if isinstance(raw_props, dict) else {}

    args: dict[str, Any] = {}
    if "db_path" in props:
        args["db_path"] = str(state_dir / f"{tool_name}.sqlite3")

    action_prop = props.get("action")
    action_enum = (
        action_prop.get("enum")
        if isinstance(action_prop, dict) and isinstance(action_prop.get("enum"), list)
        else None
    )
    chosen_action: str | None = None
    if action_enum is not None:
        for candidate in _READONLY_ACTION_CANDIDATES:
            if candidate in action_enum:
                chosen_action = candidate
                break

    if not required:
        if chosen_action is not None:
            args["action"] = chosen_action
        return args

    if required == ["action"] and chosen_action is not None:
        args["action"] = chosen_action
        return args

    return None


class TestCoreIntegration(unittest.TestCase):
    """Runtime integration tests proving bare tqr-core + battery-quality-science interoperability."""

    def test_plugin_manager_lifecycle(self) -> None:
        """Verify install, lock SHA-256, deactivate, activate, update, and linked uninstall."""
        manifest = load_pack_manifest(REPO_ROOT / "pack.toml")
        self.assertEqual(manifest.name, PACK_NAME)
        expected_sha = hashlib.sha256((REPO_ROOT / "pack.toml").read_bytes()).hexdigest()

        with _isolated_bare_core("tqr-bat-int-") as (_tmp_root, cfg):
            self.assertEqual(cfg.enabled_batteries, [])
            self.assertEqual(cfg.packs_search_paths, [])
            bare_reg = PackRegistry.discover(cfg)
            self.assertEqual(bare_reg.load_errors, [])
            self.assertEqual(bare_reg.list_packs(), [])
            self.assertIsNone(bare_reg.get_pack(PACK_NAME))

            # 1. Install linked and active
            inst = install_plugin(cfg, str(REPO_ROOT), link=True, activate=True)
            self.assertTrue(inst.get("ok"), f"install_plugin failed: {inst}")

            lock_path = cfg.config_dir / "packs.lock"
            self.assertTrue(lock_path.is_file(), "packs.lock was not created")
            lock_doc = tomllib.loads(lock_path.read_text(encoding="utf-8"))
            lock_entries = [
                entry
                for entry in lock_doc.get("packs", [])
                if isinstance(entry, dict) and entry.get("name") == PACK_NAME
            ]
            self.assertEqual(len(lock_entries), 1)
            self.assertEqual(lock_entries[0].get("manifest_sha256"), expected_sha)

            reload_cfg = load_config(config_dir=cfg.config_dir, profile="default")
            reg = PackRegistry.discover(reload_cfg)
            self.assertEqual(reg.load_errors, [])
            self.assertIsNotNone(reg.get_pack(PACK_NAME))
            self.assertEqual([p.name for p in reg.list_packs()], [PACK_NAME])

            # 2. Deactivate
            deact = deactivate_plugin(reload_cfg, PACK_NAME)
            self.assertTrue(deact.get("ok"), f"deactivate_plugin failed: {deact}")
            reload_deact = load_config(config_dir=cfg.config_dir, profile="default")
            reg_deact = PackRegistry.discover(reload_deact)
            self.assertEqual(reg_deact.load_errors, [])
            self.assertIsNone(reg_deact.get_pack(PACK_NAME))

            # 3. Activate
            act = activate_plugin(reload_deact, PACK_NAME)
            self.assertTrue(act.get("ok"), f"activate_plugin failed: {act}")
            reload_act = load_config(config_dir=cfg.config_dir, profile="default")
            reg_act = PackRegistry.discover(reload_act)
            self.assertEqual(reg_act.load_errors, [])
            self.assertIsNotNone(reg_act.get_pack(PACK_NAME))

            # 4. Update
            upd = update_plugin(reload_act, PACK_NAME)
            self.assertTrue(upd.get("ok"), f"update_plugin failed: {upd}")

            # 5. Uninstall (must preserve linked source repo untouched)
            uninst = uninstall_plugin(reload_act, PACK_NAME)
            self.assertTrue(uninst.get("ok"), f"uninstall_plugin failed: {uninst}")
            reload_uninst = load_config(config_dir=cfg.config_dir, profile="default")
            reg_uninst = PackRegistry.discover(reload_uninst)
            self.assertEqual(reg_uninst.load_errors, [])
            self.assertIsNone(reg_uninst.get_pack(PACK_NAME))
            self.assertTrue((REPO_ROOT / "pack.toml").is_file())

    def test_live_core_surfaces_handshake(self) -> None:
        """Verify CLI, MCP, 6-event Hooks, PackBridgeHub, and adapt_workspace with battery active."""
        with _isolated_bare_core("tqr-bat-surf-") as (_tmp_root, cfg):
            inst = install_plugin(cfg, str(REPO_ROOT), link=True, activate=True)
            self.assertTrue(inst.get("ok"), f"install_plugin failed: {inst}")

            active_cfg = load_config(config_dir=cfg.config_dir, profile="default")
            active_reg = PackRegistry.discover(active_cfg)
            self.assertEqual(active_reg.load_errors, [])
            self.assertIsNotNone(active_reg.get_pack(PACK_NAME))

            # CLI surface: build_parser succeeds with zero subcommand collisions.
            parser, parsed_cfg, parsed_reg = build_parser(active_cfg, active_reg)
            self.assertIs(parsed_cfg, active_cfg)
            self.assertIs(parsed_reg, active_reg)
            sub_action = next(
                action
                for action in parser._actions
                if isinstance(action, argparse._SubParsersAction)
            )
            self.assertTrue(set(CORE_COMMANDS).issubset(set(sub_action.choices.keys())))

            probe_parser = argparse.ArgumentParser(prog="collision-probe")
            probe_sub = probe_parser.add_subparsers(dest="cmd")
            pack_cli_cmds = PackBridgeHub(active_reg).cli_commands(probe_sub)
            self.assertEqual(set(pack_cli_cmds) & set(CORE_COMMANDS), set())
            self.assertEqual(len(pack_cli_cmds), len(set(pack_cli_cmds)))

            # MCP surface: initialize, tools/list, resources/list, schema bounds, read-only call.
            mcp = create_mcp_server(active_cfg, active_reg)
            init_resp = asyncio.run(
                mcp.handle_jsonrpc(
                    {"jsonrpc": "2.0", "id": 0, "method": "initialize", "params": {}}
                )
            )
            self.assertIsInstance(init_resp, dict)
            assert isinstance(init_resp, dict)
            self.assertIn("serverInfo", init_resp["result"])

            tools_resp = asyncio.run(
                mcp.handle_jsonrpc(
                    {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}
                )
            )
            self.assertIsInstance(tools_resp, dict)
            assert isinstance(tools_resp, dict)
            listed_tools = tools_resp["result"]["tools"]
            self.assertIsInstance(listed_tools, list)
            listed_by_name = {
                str(item["name"]): item for item in listed_tools if isinstance(item, dict)
            }

            res_resp = asyncio.run(
                mcp.handle_jsonrpc(
                    {"jsonrpc": "2.0", "id": 2, "method": "resources/list", "params": {}}
                )
            )
            self.assertIsInstance(res_resp, dict)
            assert isinstance(res_resp, dict)
            self.assertIsInstance(res_resp["result"]["resources"], list)

            hub = PackBridgeHub(active_reg)
            battery_tool_names = [
                str(t["name"]) for t in hub.mcp_tools() if isinstance(t, dict) and t.get("name")
            ]
            for idx, tool_name in enumerate(battery_tool_names, start=10):
                self.assertIn(tool_name, listed_by_name)
                self.assertLessEqual(
                    len(tool_name),
                    48,
                    f"MCP tool name exceeds 48-char ceiling: {tool_name}",
                )
                descriptor = listed_by_name[tool_name]
                schema = descriptor.get("inputSchema")
                self.assertIsInstance(schema, dict)
                self.assertEqual(schema.get("type"), "object")
                self.assertIsInstance(schema.get("properties"), dict)

                call_args = _select_readonly_mcp_args(schema, active_cfg.state_dir, tool_name)
                if call_args is not None:
                    call_resp = asyncio.run(
                        mcp.handle_jsonrpc(
                            {
                                "jsonrpc": "2.0",
                                "id": idx,
                                "method": "tools/call",
                                "params": {"name": tool_name, "arguments": call_args},
                            }
                        )
                    )
                    self.assertIsInstance(call_resp, dict)
                    assert isinstance(call_resp, dict)
                    self.assertEqual(call_resp.get("jsonrpc"), "2.0")
                    self.assertIn("result", call_resp)
                    self.assertIsInstance(call_resp["result"], dict)
                    self.assertFalse(
                        call_resp["result"].get("isError", True),
                        f"MCP tool {tool_name} returned isError=True: {call_resp}",
                    )

            status_resp = asyncio.run(
                mcp.handle_jsonrpc(
                    {
                        "jsonrpc": "2.0",
                        "id": 99,
                        "method": "tools/call",
                        "params": {"name": "harness_status", "arguments": {}},
                    }
                )
            )
            self.assertIsInstance(status_resp, dict)
            assert isinstance(status_resp, dict)
            self.assertFalse(status_resp["result"]["isError"])

            # Hooks surface: all 6 agy lifecycle events <= 8000 chars, valid JSON, no false deny.
            hook_cases: list[tuple[str, dict[str, Any], bool]] = [
                (
                    "SessionStart",
                    {"conversationId": "int-conv-1", "workspacePaths": [str(REPO_ROOT)]},
                    False,
                ),
                (
                    "PreInvocation",
                    {
                        "conversationId": "int-conv-1",
                        "invocationNum": 0,
                        "lastUserInput": "Check starter battery integration and verify status.",
                    },
                    False,
                ),
                (
                    "PreToolUse",
                    {
                        "conversationId": "int-conv-1",
                        "toolCall": {
                            "name": "read_file",
                            "args": {
                                "Path": str(REPO_ROOT / "pack.toml"),
                                "StartLine": 1,
                                "EndLine": 40,
                            },
                        },
                    },
                    True,
                ),
                (
                    "PreToolUse",
                    {
                        "conversationId": "int-conv-1",
                        "toolCall": {
                            "name": "swarm",
                            "args": {"action": "status"},
                        },
                    },
                    True,
                ),
                (
                    "PostToolUse",
                    {
                        "conversationId": "int-conv-1",
                        "toolCall": {
                            "name": "read_file",
                            "args": {"Path": str(REPO_ROOT / "pack.toml")},
                        },
                    },
                    False,
                ),
                (
                    "PostInvocation",
                    {"conversationId": "int-conv-1", "invocationNum": 0},
                    False,
                ),
                (
                    "Stop",
                    {
                        "conversationId": "int-conv-1",
                        "continuationActive": False,
                        "terminationReason": "NO_TOOL_CALL",
                        "fullyIdle": True,
                    },
                    False,
                ),
            ]
            self.assertEqual({ev for ev, _, _ in hook_cases}, set(AGY_LIFECYCLE_EVENTS))
            for event_name, payload, must_allow in hook_cases:
                hook_res = evaluate_hook_event(
                    event_name,
                    payload,
                    config=active_cfg,
                    registry=active_reg,
                )
                self.assertIsInstance(hook_res, dict)
                serialized = format_hook_output(hook_res, max_chars=MAX_HOOK_OUTPUT_CHARS)
                self.assertLessEqual(len(serialized), MAX_HOOK_OUTPUT_CHARS)
                parsed_hook = json.loads(serialized)
                self.assertIsInstance(parsed_hook, dict)
                if must_allow:
                    self.assertNotEqual(
                        hook_res.get("decision"),
                        "deny",
                        f"{event_name} falsely denied {payload}: {hook_res}",
                    )
                    self.assertFalse(hook_res.get("blocked"))
                    self.assertTrue(hook_res.get("continue"))

            # Bridges and Host Adapt surface.
            for bridge_name in (
                "palace_wings",
                "factory_lines",
                "workflows",
                "agents",
                "skill_chains",
                "command_advisor",
                "org_topology",
                "workbench_assets",
                "audit_extensions",
                "plugin_lifecycle",
            ):
                result = getattr(hub, bridge_name)()
                self.assertIsInstance(
                    result, list, f"PackBridgeHub.{bridge_name}() must return list"
                )

            adapt_res = adapt_workspace(active_cfg, active_reg, dry_run=False)
            self.assertTrue(adapt_res.get("committed"))
            self.assertEqual(adapt_res.get("errors", []), [])
            self.assertLessEqual(int(adapt_res.get("hooks_chars", 0)), MAX_HOOK_OUTPUT_CHARS)
            self.assertTrue(Path(str(adapt_res["skills_lock_path"])).is_file())
            lock_check = verify_skills_lock(active_cfg.data_dir)
            self.assertTrue(lock_check.get("ok"), f"skills-lock check failed: {lock_check}")

    @unittest.skipUnless(HAS_FASTAPI, "fastapi is not installed in bare stdlib environment")
    def test_fastapi_and_workbench_integration(self) -> None:
        """Verify FastAPI /health, /os, /api/v1/openapi.json, and mounted battery GET routes."""
        assert _create_app is not None and _TestClient is not None
        with _isolated_bare_core("tqr-bat-api-") as (_tmp_root, cfg):
            inst = install_plugin(cfg, str(REPO_ROOT), link=True, activate=True)
            self.assertTrue(inst.get("ok"), f"install_plugin failed: {inst}")

            active_cfg = load_config(config_dir=cfg.config_dir, profile="default")
            active_reg = PackRegistry.discover(active_cfg)
            self.assertEqual(active_reg.load_errors, [])
            self.assertIsNotNone(active_reg.get_pack(PACK_NAME))

            app = _create_app(config=active_cfg, registry=active_reg)
            with _TestClient(app) as client:
                resp_health = client.get("/health")
                self.assertEqual(resp_health.status_code, 200)
                self.assertEqual(resp_health.json().get("status"), "ok")

                resp_os = client.get("/os")
                self.assertEqual(resp_os.status_code, 200)
                os_html = resp_os.text

                for asset_entry in PackBridgeHub(active_reg).workbench_assets():
                    if not isinstance(asset_entry, dict):
                        continue
                    if str(asset_entry.get("pack") or asset_entry.get("source") or "") != PACK_NAME:
                        continue
                    for sheet in asset_entry.get("stylesheets", []):
                        href = sheet.get("href") if isinstance(sheet, dict) else sheet
                        if isinstance(href, str) and href:
                            self.assertIn(f'href="{href}"', os_html)
                            self.assertEqual(client.get(href).status_code, 200)
                    for script in asset_entry.get("module_scripts", []):
                        src = script.get("src") if isinstance(script, dict) else script
                        if isinstance(src, str) and src:
                            self.assertIn(f'src="{src}"', os_html)
                            self.assertEqual(client.get(src).status_code, 200)

                resp_openapi = client.get("/api/v1/openapi.json")
                self.assertEqual(resp_openapi.status_code, 200)
                openapi_doc = resp_openapi.json()
                self.assertIsInstance(openapi_doc.get("paths"), dict)
                self.assertNotIn("ForwardRef", json.dumps(openapi_doc))

                pack_prefix = f"/api/v1/packs/{PACK_NAME}/"
                for route in app.routes:
                    path = getattr(route, "path", "")
                    methods = getattr(route, "methods", None) or set()
                    if not isinstance(path, str) or not path.startswith(pack_prefix):
                        continue
                    if "GET" not in methods or "{" in path:
                        continue
                    dependant = getattr(route, "dependant", None)
                    query_params = (
                        getattr(dependant, "query_params", [])
                        if dependant is not None
                        else []
                    )
                    if any(bool(getattr(qp, "required", False)) for qp in query_params):
                        continue
                    params: dict[str, str] = {}
                    if any(getattr(qp, "name", "") == "db_path" for qp in query_params):
                        params["db_path"] = str(active_cfg.state_dir / "fastapi_probe.sqlite3")
                    route_resp = client.get(path, params=params or None)
                    self.assertEqual(
                        route_resp.status_code,
                        200,
                        f"GET {path} returned {route_resp.status_code}: {route_resp.text[:200]}",
                    )


if __name__ == "__main__":
    unittest.main()
