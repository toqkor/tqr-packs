"""Real runtime integration tests between the science public pack and bare tqr-core."""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import importlib.metadata
import ipaddress
import json
import sys
import tempfile
import tomllib
import unittest
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parents[1]
if len(REPO_ROOT.parents) >= 3:
    _CORE_SRC = REPO_ROOT.parents[2] / "tqr-core" / "src"
    if _CORE_SRC.is_dir() and str(_CORE_SRC) not in sys.path:
        sys.path.insert(0, str(_CORE_SRC))

from tqr.cli.main import CORE_COMMANDS, build_parser  # noqa: E402
from tqr.config import TqrConfig, load_config  # noqa: E402
from tqr.hooks.runner import MAX_HOOK_OUTPUT_CHARS, evaluate_hook_event  # noqa: E402
from tqr.installer.planner import adapt_workspace, render_identity_toml  # noqa: E402
from tqr.installer.presets import InstallerSelection  # noqa: E402
from tqr.mcp.server import create_mcp_server, verify_skills_lock  # noqa: E402
from tqr.plugins.manager import (  # noqa: E402
    activate_plugin,
    deactivate_plugin,
    install_plugin,
    uninstall_plugin,
    update_plugin,
)
from tqr.sdk.bridges import PackBridgeHub  # noqa: E402
from tqr.sdk.registry import PackRegistry  # noqa: E402

PACK_NAME = "science"
PACK_SLUG = "science"
_ISOLATED_EP_GROUPS = frozenset({"harness.packs.v1", "tqr.packs.v1"})


def _create_bare_core_config(tmp_root: Path) -> TqrConfig:
    """Build an isolated temp TqrConfig with zero pre-known packs or batteries."""
    home = tmp_root / "home"
    cfg_dir = home / ".config" / "tqr"
    data_dir = home / ".local" / "share" / "tqr"
    state_dir = home / ".local" / "state" / "tqr"
    cache_dir = home / ".cache" / "tqr"
    umbrella_dir = home / "src" / "tqr"
    core_dir = umbrella_dir / "tqr-core"
    genesis_dir = umbrella_dir / "tqr-genesis"
    packs_dir = umbrella_dir / "tqr-packs"
    legacy_ai = home / ".ai"

    for directory in (
        cfg_dir / "conf.d",
        cfg_dir / "profiles",
        cfg_dir / "secrets",
        data_dir / "plugins",
        data_dir / "skills",
        data_dir / "rules",
        data_dir / "workflows",
        data_dir / "indexes",
        data_dir / "vaults",
        state_dir / "generations",
        cache_dir,
        core_dir,
        genesis_dir,
        packs_dir,
        legacy_ai,
    ):
        directory.mkdir(parents=True, exist_ok=True)

    selection = InstallerSelection(
        slug="tqr",
        display_name="TQR",
        preset="custom",
        batteries=(),
        active_profile="default",
        legacy_ai_path=str(legacy_ai),
    )
    (cfg_dir / "identity.toml").write_text(
        render_identity_toml(selection),
        encoding="utf-8",
    )
    (cfg_dir / "secrets" / "credentials.env").write_text("# empty\n", encoding="utf-8")

    loopback = str(ipaddress.IPv4Address(0x7F000001))
    config_lines = [
        'schema_version = "1.0"',
        "",
        "[profile]",
        'active = "default"',
        'available = ["default", "minimal", "legacy-ai", "home-private", "work-clean"]',
        'mode = "modular"',
        f"legacy_ai_path = {json.dumps(str(legacy_ai))}",
        "preserve_legacy_ai = true",
        "legacy_ai_read_only_guard = true",
        "",
        "[paths]",
        f"umbrella_src_dir = {json.dumps(str(umbrella_dir))}",
        f"core_dir = {json.dumps(str(core_dir))}",
        f"genesis_dir = {json.dumps(str(genesis_dir))}",
        f"packs_dir = {json.dumps(str(packs_dir))}",
        f"config_dir = {json.dumps(str(cfg_dir))}",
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
        "[plugins]",
        "catalogs = []",
        "",
        "[server]",
        f"bind_host = {json.dumps(loopback)}",
        "port = 8010",
        f'base_url = "http://{loopback}:8010"',
        "legacy_coexistence_port = 8001",
        "auto_start_server = false",
        "",
        "[host_adapters]",
        'enabled = ["antigravity", "claude-code", "cursor"]',
        "modify_shell_path = false",
        f"max_hook_chars = {MAX_HOOK_OUTPUT_CHARS}",
        "",
        "[secrets]",
        'backend = "env_file_0600"',
        'dir = "secrets"',
        'secrets_refs = ["secrets/credentials.env"]',
    ]
    (cfg_dir / "config.toml").write_text("\n".join(config_lines) + "\n", encoding="utf-8")
    return load_config(config_dir=cfg_dir, profile="default")


@contextmanager
def _isolated_bare_workspace() -> Iterator[TqrConfig]:
    """Provide an isolated bare temp TqrConfig with pack entry points quarantined."""
    orig_entry_points = importlib.metadata.entry_points

    def _filtered_entry_points(*args: Any, **kwargs: Any) -> Any:
        group = kwargs.get("group")
        if group in _ISOLATED_EP_GROUPS:
            return ()
        return orig_entry_points(*args, **kwargs)

    with (
        tempfile.TemporaryDirectory(prefix=f"tqr-int-{PACK_SLUG}-") as tmp_dir,
        patch.object(importlib.metadata, "entry_points", side_effect=_filtered_entry_points),
    ):
        yield _create_bare_core_config(Path(tmp_dir))


class TestCoreIntegration(unittest.TestCase):
    """Verify full plugin lifecycle and live core surface handshake with bare tqr-core."""

    def _install_active_pack(self, cfg: TqrConfig) -> tuple[TqrConfig, PackRegistry]:
        install_res = install_plugin(cfg, str(REPO_ROOT), link=True, activate=True)
        self.assertTrue(install_res.get("ok"), install_res)
        reload_cfg = load_config(config_dir=cfg.config_dir, profile=cfg.active_profile)
        reg = PackRegistry.discover(reload_cfg)
        self.assertEqual(reg.load_errors, [])
        self.assertIsNotNone(reg.get_pack(PACK_NAME))
        return reload_cfg, reg

    def test_plugin_manager_lifecycle(self) -> None:
        manifest_path = REPO_ROOT / "pack.toml"
        expected_sha = hashlib.sha256(manifest_path.read_bytes()).hexdigest()

        with _isolated_bare_workspace() as cfg:
            self.assertEqual(cfg.enabled_batteries, [])
            self.assertEqual(cfg.packs_search_paths, [])
            bare_reg = PackRegistry.discover(cfg)
            self.assertEqual(bare_reg.load_errors, [])
            self.assertEqual(bare_reg.list_packs(), [])
            self.assertIsNone(bare_reg.get_pack(PACK_NAME))

            # 1. Install (linked + active) and verify packs.lock SHA-256 + discovery
            install_res = install_plugin(cfg, str(REPO_ROOT), link=True, activate=True)
            self.assertTrue(install_res.get("ok"), install_res)

            lock_path = cfg.config_dir / "packs.lock"
            self.assertTrue(lock_path.is_file())
            lock_doc = tomllib.loads(lock_path.read_text(encoding="utf-8"))
            lock_entries = [
                item
                for item in lock_doc.get("packs", [])
                if isinstance(item, dict) and item.get("name") == PACK_NAME
            ]
            self.assertEqual(len(lock_entries), 1)
            self.assertEqual(lock_entries[0].get("manifest_sha256"), expected_sha)

            reload_cfg = load_config(config_dir=cfg.config_dir, profile=cfg.active_profile)
            reg_installed = PackRegistry.discover(reload_cfg)
            self.assertEqual(reg_installed.load_errors, [])
            pack_info = reg_installed.get_pack(PACK_NAME)
            self.assertIsNotNone(pack_info)
            assert pack_info is not None
            self.assertEqual(pack_info.name, PACK_NAME)

            # 2. Deactivate
            deact_res = deactivate_plugin(reload_cfg, PACK_NAME)
            self.assertTrue(deact_res.get("ok"), deact_res)
            reload_cfg = load_config(config_dir=cfg.config_dir, profile=cfg.active_profile)
            reg_deactivated = PackRegistry.discover(reload_cfg)
            self.assertEqual(reg_deactivated.load_errors, [])
            self.assertIsNone(reg_deactivated.get_pack(PACK_NAME))

            # 3. Re-activate
            act_res = activate_plugin(reload_cfg, PACK_NAME)
            self.assertTrue(act_res.get("ok"), act_res)
            reload_cfg = load_config(config_dir=cfg.config_dir, profile=cfg.active_profile)
            reg_reactivated = PackRegistry.discover(reload_cfg)
            self.assertEqual(reg_reactivated.load_errors, [])
            self.assertIsNotNone(reg_reactivated.get_pack(PACK_NAME))

            # 4. Update
            upd_res = update_plugin(reload_cfg, PACK_NAME)
            self.assertTrue(upd_res.get("ok"), upd_res)

            # 5. Uninstall (source workspace must remain completely untouched)
            uninst_res = uninstall_plugin(reload_cfg, PACK_NAME)
            self.assertTrue(uninst_res.get("ok"), uninst_res)
            reload_cfg = load_config(config_dir=cfg.config_dir, profile=cfg.active_profile)
            reg_uninstalled = PackRegistry.discover(reload_cfg)
            self.assertEqual(reg_uninstalled.load_errors, [])
            self.assertIsNone(reg_uninstalled.get_pack(PACK_NAME))
            self.assertTrue(manifest_path.is_file())

    def test_live_core_cli_mcp_hooks_bridges_and_adapt(self) -> None:
        with _isolated_bare_workspace() as bare_cfg:
            cfg, reg = self._install_active_pack(bare_cfg)
            hub = PackBridgeHub(reg)

            # CLI handshake: zero subcommand collisions
            probe_parser = argparse.ArgumentParser(prog="probe")
            probe_sub = probe_parser.add_subparsers(dest="command")
            pack_cli_cmds = hub.cli_commands(probe_sub)
            self.assertEqual(len(pack_cli_cmds), len(set(pack_cli_cmds)))
            self.assertTrue(
                set(pack_cli_cmds).isdisjoint(set(CORE_COMMANDS)),
                f"CLI command collision with core: {set(pack_cli_cmds) & set(CORE_COMMANDS)}",
            )

            parser, resolved_cfg, resolved_reg = build_parser(cfg, reg)
            self.assertIsInstance(parser, argparse.ArgumentParser)
            self.assertEqual(resolved_cfg.config_dir, cfg.config_dir)
            self.assertIsNotNone(resolved_reg.get_pack(PACK_NAME))
            sub_action = next(
                action
                for action in parser._actions
                if isinstance(action, argparse._SubParsersAction)
            )
            self.assertTrue(set(CORE_COMMANDS).issubset(set(sub_action.choices.keys())))
            self.assertTrue(set(pack_cli_cmds).issubset(set(sub_action.choices.keys())))
            parsed_core = parser.parse_args(["pack", "list", "--json"])
            self.assertEqual(parsed_core.command, "pack")

            # MCP handshake: initialize, tools/list, resources/list
            mcp = create_mcp_server(cfg, reg)
            init_resp = asyncio.run(
                mcp.handle_jsonrpc(
                    {
                        "jsonrpc": "2.0",
                        "id": 1,
                        "method": "initialize",
                        "params": {"protocolVersion": "2025-03-26"},
                    }
                )
            )
            self.assertIsInstance(init_resp, dict)
            assert isinstance(init_resp, dict)
            self.assertNotIn("error", init_resp)
            self.assertIn("serverInfo", init_resp["result"])

            tools_resp = asyncio.run(
                mcp.handle_jsonrpc({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
            )
            self.assertIsInstance(tools_resp, dict)
            assert isinstance(tools_resp, dict)
            self.assertNotIn("error", tools_resp)
            tools = tools_resp["result"]["tools"]
            self.assertGreater(len(tools), 0)
            tool_names = [t["name"] for t in tools]
            self.assertEqual(len(tool_names), len(set(tool_names)))

            pack_tool_names = {
                str(item["name"])
                for item in hub.mcp_tools()
                if isinstance(item, dict) and item.get("name")
            }
            self.assertTrue(pack_tool_names.issubset(set(tool_names)))

            for tool in tools:
                t_name = tool["name"]
                self.assertIsInstance(t_name, str)
                self.assertGreater(len(t_name), 0)
                self.assertLessEqual(
                    len(t_name),
                    48,
                    f"MCP tool name exceeds 48-char limit: {t_name!r}",
                )
                schema = tool.get("inputSchema")
                self.assertIsInstance(schema, dict)
                assert isinstance(schema, dict)
                self.assertEqual(schema.get("type"), "object")
                self.assertIsInstance(schema.get("properties"), dict)

            res_resp = asyncio.run(
                mcp.handle_jsonrpc({"jsonrpc": "2.0", "id": 3, "method": "resources/list"})
            )
            self.assertIsInstance(res_resp, dict)
            assert isinstance(res_resp, dict)
            self.assertNotIn("error", res_resp)
            resources = res_resp["result"]["resources"]
            self.assertGreater(len(resources), 0)
            for resource in resources:
                self.assertIsInstance(resource.get("uri"), str)
                self.assertTrue(bool(resource["uri"]))

            # Hooks handshake: all 6 agy lifecycle events <= 8000 chars + zero false denies
            hook_cases: list[tuple[str, dict[str, Any], bool]] = [
                (
                    "SessionStart",
                    {
                        "hookEventName": "SessionStart",
                        "conversationId": "conv-pack-int-1",
                        "workspacePaths": [str(REPO_ROOT)],
                    },
                    False,
                ),
                (
                    "PreInvocation",
                    {
                        "hookEventName": "PreInvocation",
                        "conversationId": "conv-pack-int-1",
                        "invocationNum": 0,
                        "lastUserInput": "Inspect pack manifest and run verification suite.",
                    },
                    False,
                ),
                (
                    "PreToolUse",
                    {
                        "hookEventName": "PreToolUse",
                        "conversationId": "conv-pack-int-1",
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
                        "hookEventName": "PreToolUse",
                        "conversationId": "conv-pack-int-1",
                        "toolCall": {
                            "name": "swarm",
                            "args": {
                                "action": "add",
                                "name": "verifier",
                                "brief": "Verify integration test suite cleanly.",
                            },
                        },
                    },
                    True,
                ),
                (
                    "PostToolUse",
                    {
                        "hookEventName": "PostToolUse",
                        "conversationId": "conv-pack-int-1",
                        "toolCall": {
                            "name": "read_file",
                            "args": {"Path": str(REPO_ROOT / "pack.toml")},
                        },
                    },
                    False,
                ),
                (
                    "PostInvocation",
                    {
                        "hookEventName": "PostInvocation",
                        "conversationId": "conv-pack-int-1",
                        "invocationNum": 0,
                    },
                    False,
                ),
                (
                    "Stop",
                    {
                        "hookEventName": "Stop",
                        "conversationId": "conv-pack-int-1",
                        "terminationReason": "NO_TOOL_CALL",
                        "fullyIdle": True,
                        "continuationActive": False,
                    },
                    False,
                ),
            ]
            for event_name, payload, must_allow in hook_cases:
                hook_out = evaluate_hook_event(
                    event_name,
                    payload,
                    config=cfg,
                    registry=reg,
                )
                serialized = json.dumps(hook_out, ensure_ascii=True, separators=(",", ":"))
                self.assertLessEqual(len(serialized), MAX_HOOK_OUTPUT_CHARS)
                parsed_json = json.loads(serialized)
                self.assertIsInstance(parsed_json, dict)
                if must_allow:
                    self.assertEqual(hook_out.get("decision"), "allow", hook_out)
                    self.assertFalse(hook_out.get("blocked"), hook_out)
                    self.assertTrue(hook_out.get("continue"), hook_out)

            # Bridges handshake: all 10 PackBridgeHub surfaces
            bridge_calls = (
                ("palace_wings", hub.palace_wings),
                ("factory_lines", hub.factory_lines),
                ("workflows", hub.workflows),
                ("agents", hub.agents),
                ("skill_chains", hub.skill_chains),
                ("command_advisor", hub.command_advisor),
                ("org_topology", hub.org_topology),
                ("workbench_assets", hub.workbench_assets),
                ("audit_extensions", hub.audit_extensions),
                ("plugin_lifecycle", hub.plugin_lifecycle),
            )
            for bridge_name, fn in bridge_calls:
                bridge_items = fn()
                self.assertIsInstance(bridge_items, list, f"Bridge {bridge_name} did not return list")
            self.assertEqual(hub.summary()["load_errors"], [])

            # Host adapt handshake: 0 errors, valid skills-lock.json, <= 8000-char hooks
            adapt_res = adapt_workspace(cfg, reg, dry_run=False)
            self.assertTrue(adapt_res.get("committed"), adapt_res)
            self.assertLessEqual(int(adapt_res.get("hooks_chars", 0)), MAX_HOOK_OUTPUT_CHARS)
            self.assertTrue(Path(str(adapt_res["skills_lock_path"])).is_file())
            lock_check = verify_skills_lock(cfg.data_dir)
            self.assertTrue(lock_check.get("ok"), lock_check)
            self.assertEqual(lock_check.get("errors"), [])
            for host_item in adapt_res.get("hosts", []):
                self.assertTrue(host_item.get("within_ceiling"), host_item)

    def test_fastapi_and_workbench_surface(self) -> None:
        try:
            import fastapi  # noqa: F401
            from fastapi.testclient import TestClient
        except ImportError:
            self.skipTest("fastapi is not installed in bare stdlib environment")
            return

        from tqr.server.app import create_app

        with _isolated_bare_workspace() as bare_cfg:
            cfg, reg = self._install_active_pack(bare_cfg)
            app = create_app(cfg, registry=reg)
            with TestClient(app) as client:
                health_res = client.get("/health")
                self.assertEqual(health_res.status_code, 200)
                health_body = health_res.json()
                self.assertEqual(health_body.get("status"), "ok")
                self.assertGreaterEqual(int(health_body.get("packs_loaded", 0)), 1)

                os_res = client.get("/os")
                self.assertEqual(os_res.status_code, 200)
                self.assertIn("<html", os_res.text.lower())

                openapi_res = client.get("/api/v1/openapi.json")
                self.assertEqual(openapi_res.status_code, 200)
                openapi_doc = openapi_res.json()
                paths = openapi_doc.get("paths")
                self.assertIsInstance(paths, dict)
                assert isinstance(paths, dict)

                status_candidates = list(
                    dict.fromkeys(
                        [
                            f"/api/v1/packs/{PACK_SLUG}/status",
                            f"/api/v1/packs/{PACK_NAME}/status",
                        ]
                    )
                )
                matched_status_paths = [p for p in status_candidates if p in paths]
                self.assertGreaterEqual(
                    len(matched_status_paths),
                    1,
                    f"Expected pack status endpoint in OpenAPI paths: {status_candidates}",
                )
                for status_path in matched_status_paths:
                    status_res = client.get(status_path)
                    self.assertEqual(status_res.status_code, 200, status_res.text)
                    status_json = status_res.json()
                    self.assertEqual(status_json.get("status"), "ok")

                evo_models_path = f"/api/v1/packs/{PACK_SLUG}/evolution-models"
                self.assertIn(evo_models_path, paths)
                evo_list = client.get(evo_models_path)
                self.assertEqual(evo_list.status_code, 200, evo_list.text)
                self.assertEqual(len(evo_list.json().get("models", [])), 6)

                evo_run = client.post(
                    f"/api/v1/packs/{PACK_SLUG}/evolution-model",
                    json={"model": "fisher", "mutation_radius": 0.1, "pleiotropy_dims": 4},
                )
                self.assertEqual(evo_run.status_code, 200, evo_run.text)
                self.assertGreater(evo_run.json().get("p_beneficial", 0.0), 0.3)

    def test_register_evolution_policies_discovery_and_invocation(self) -> None:
        with _isolated_bare_workspace() as bare_cfg:
            _cfg, reg = self._install_active_pack(bare_cfg)
            hub = PackBridgeHub(reg)

            policies: list[dict[str, Any]] = []
            if hasattr(hub, "evolution_policies"):
                policies = list(hub.evolution_policies())
            else:
                pack_info = reg.get_pack(PACK_NAME)
                self.assertIsNotNone(pack_info)
                for plug in reg.pm.get_plugins():
                    if getattr(plug, "name", "") == PACK_NAME and hasattr(plug, "register_evolution_policies"):
                        policies.extend(plug.register_evolution_policies())

            matched = [p for p in policies if p.get("policy_id") == "science:fisher-may-ashby"]
            self.assertEqual(len(matched), 1, f"Expected science:fisher-may-ashby policy, got {policies!r}")
            policy = matched[0]
            self.assertEqual(policy.get("source"), PACK_NAME)
            self.assertEqual(policy.get("discipline"), "genetics-biology-ethology-cybernetics")
            evaluate_fn = policy.get("evaluate_fn")
            self.assertTrue(callable(evaluate_fn))

            healthy = evaluate_fn(
                {
                    "mutation_radius": 0.1,
                    "pleiotropy_dims": 4,
                    "symbiont_count": 8,
                    "coupling_density": 0.15,
                    "interaction_strength": 0.2,
                    "regulator_variety": 12,
                    "disturbance_variety": 4,
                }
            )
            self.assertTrue(healthy["passed"])
            self.assertEqual(healthy["findings"], [])
            self.assertGreater(healthy["score"], 0.6)

            unhealthy = evaluate_fn(
                {
                    "mutation_radius": 1.2,
                    "pleiotropy_dims": 16,
                    "symbiont_count": 25,
                    "coupling_density": 0.9,
                    "interaction_strength": 0.6,
                    "regulator_variety": 2,
                    "disturbance_variety": 10,
                }
            )
            self.assertFalse(unhealthy["passed"])
            self.assertEqual(len(unhealthy["findings"]), 3)


if __name__ == "__main__":
    unittest.main()
