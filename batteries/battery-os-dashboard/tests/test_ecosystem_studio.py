"""Tests for Ecosystem Studio backend, jailed asset reader, MCP playground, and studio JS."""

from __future__ import annotations

import asyncio
import dataclasses
import importlib.util
import json
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path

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
from tqr.sdk.registry import PackRegistry  # noqa: E402

from tqr_battery_os_dashboard.ecosystem_studio import (  # noqa: E402
    AGY_BUDGET_TOKENS,
    MAX_ASSET_CHARS,
    RUST_KERNEL_EXPORTS,
    build_catalog_snapshot,
    build_ecosystem_snapshot,
    execute_mcp_tool_call,
    list_mcp_tools_snapshot,
    read_catalog_asset,
)
from tqr_battery_os_dashboard.plugin import (  # noqa: E402
    OsDashboardBatteryPlugin,
    load_static_asset,
)
from tqr_battery_os_dashboard.studio_js import get_os_studio_js  # noqa: E402


def _make_mock_request(tmp_dir: Path) -> types.SimpleNamespace:
    cfg_dir = tmp_dir / "config"
    data_dir = tmp_dir / "data"
    state_dir = tmp_dir / "state"
    data_dir.mkdir(parents=True, exist_ok=True)
    state_dir.mkdir(parents=True, exist_ok=True)

    (data_dir / "skills_overflow_catalog.json").write_text(
        json.dumps(
            {
                "overflow_count": 1,
                "skills": [
                    {
                        "id": "overflow-sample",
                        "name": "overflow-sample",
                        "pack": "overflow",
                        "description": "Sample overflow skill",
                        "bytes": 128,
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    exp_dir = data_dir / "experiences"
    exp_dir.mkdir(parents=True, exist_ok=True)
    (exp_dir / "EXP-999.md").write_text("# EXP-999\nSample kaizen lesson.\n", encoding="utf-8")

    cfg = dataclasses.replace(
        load_config(config_dir=cfg_dir),
        data_dir=data_dir,
        state_dir=state_dir,
        packs_search_paths=[REPO_ROOT],
        enabled_batteries=["battery-os-dashboard"],
    )
    registry = PackRegistry.discover(cfg)
    mcp_server = create_mcp_server(config=cfg, registry=registry)
    state = types.SimpleNamespace(
        config=cfg,
        registry=registry,
        mcp_server=mcp_server,
        storage=None,
        vault_service=None,
        gateway=None,
        mounted_pack_routers=[],
    )
    app = types.SimpleNamespace(state=state, routes=[])
    return types.SimpleNamespace(app=app)


class TestEcosystemStudio(unittest.TestCase):
    def test_ecosystem_snapshot_pillars_exports_and_inventory(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            req = _make_mock_request(Path(tmp))
            snap = build_ecosystem_snapshot(req)

            self.assertEqual(snap["pillars_count"], 22)
            self.assertEqual(len(snap["pillars"]), 22)
            self.assertEqual(len(RUST_KERNEL_EXPORTS), 12)
            self.assertEqual(snap["kernel"]["exports_count"], 12)
            self.assertEqual(snap["agy_budgets"]["budget_tokens"], AGY_BUDGET_TOKENS)
            self.assertEqual(len(snap["ccm_cascade"]["levels"]), 5)

            packs = snap["packs"]
            self.assertGreaterEqual(len(packs), 1)
            dash = next(p for p in packs if p["name"] == "battery-os-dashboard")
            for key in (
                "tier",
                "source",
                "version",
                "protocol",
                "private_quarantined",
                "mcp_tools",
                "skills_count",
                "agents_count",
                "rules_count",
                "workflows_count",
                "palace_wings",
                "data_vaults",
                "api_prefix",
                "workbench_views",
            ):
                self.assertIn(key, dash)
            self.assertEqual(dash["tier"], "battery")
            self.assertFalse(dash["private_quarantined"])
            self.assertIn("battery_os_dashboard_status", dash["mcp_tools"])

    def test_catalog_and_jailed_asset_reader(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            req = _make_mock_request(Path(tmp))
            cat = build_catalog_snapshot(req, kind="all", query="")
            self.assertGreaterEqual(cat["counts"]["skills"], 4)
            self.assertGreaterEqual(cat["counts"]["rules"], 2)
            self.assertGreaterEqual(cat["counts"]["skill_chains"], 2)

            skill_ids = {s["id"] for s in cat["skills"]}
            self.assertIn("battery-os-dashboard", skill_ids)
            self.assertIn("overflow-sample", skill_ids)

            r = cat["rules"][0]
            self.assertIn("rung", r)
            self.assertIn("rung_label", r)
            self.assertIn("bytes", r)

            skill_doc = read_catalog_asset(
                req, kind="skill", asset_id="battery-os-dashboard", pack="battery-os-dashboard"
            )
            self.assertTrue(skill_doc["ok"])
            self.assertLessEqual(skill_doc["chars"], MAX_ASSET_CHARS)

            exp_doc = read_catalog_asset(req, kind="exp", asset_id="EXP-999.md")
            self.assertTrue(exp_doc["ok"])
            self.assertIn("EXP-999", exp_doc["content"])

            with self.assertRaises(ValueError):
                read_catalog_asset(req, kind="skill", asset_id="../etc/passwd")
            with self.assertRaises(ValueError):
                read_catalog_asset(req, kind="unknown", asset_id="foo")

    def test_mcp_tools_list_and_call(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            req = _make_mock_request(Path(tmp))
            tools_snap = list_mcp_tools_snapshot(req)
            names = {t["name"] for t in tools_snap["tools"]}
            self.assertIn("battery_os_dashboard_status", names)

            res = asyncio.run(
                execute_mcp_tool_call(
                    req,
                    {
                        "name": "battery_os_dashboard_status",
                        "arguments": {"display_name": "Nova", "packs_count": 1},
                    },
                )
            )
            self.assertTrue(res["ok"])
            self.assertEqual(res["tool"], "battery_os_dashboard_status")

    def test_load_static_asset_mime_headers_and_path_jail(self) -> None:
        cases = (
            ("os-tokens.css", "text/css; charset=utf-8", b"--os-bg"),
            ("os-store.js", "application/javascript; charset=utf-8", b"__TQR_OS_STORE__"),
            ("os-dom.js", "application/javascript; charset=utf-8", b"clearAndAppend"),
            ("views/core-ui.js", "application/javascript; charset=utf-8", b"createTabController"),
        )
        for rel, expected_mime, marker in cases:
            code, body, mime, headers = load_static_asset(rel)
            self.assertEqual(code, 200, rel)
            self.assertEqual(mime, expected_mime, rel)
            self.assertGreater(len(body), 0, rel)
            if marker:
                self.assertIn(marker, body, rel)
            self.assertIn("ETag", headers)
            self.assertIn("Cache-Control", headers)
            self.assertEqual(headers.get("X-Content-Type-Options"), "nosniff")

        # Confirm zero binary font files remain in battery-os-dashboard and no @font-face rules remain.
        font_files = [
            p
            for ext in ("*.otf", "*.ttf", "*.woff", "*.woff2")
            for p in REPO_ROOT.rglob(ext)
            if ".git" not in p.parts
        ]
        self.assertEqual(font_files, [])
        css_text = (REPO_ROOT / "src" / "tqr_battery_os_dashboard" / "static" / "os-tokens.css").read_text(
            encoding="utf-8"
        )
        self.assertNotIn("@font-face", css_text)
        self.assertNotIn("/assets/fonts/", css_text)

        for bad_path in (
            "../plugin.py",
            "views/../../plugin.py",
            "/etc/passwd",
            "os-dom.js\x00.css",
            "fonts\\Inter-Regular.otf",
            "fonts/Inter-Regular.otf",
            "fonts/IBMPlexSans-Regular.ttf",
            "",
        ):
            code, _, _, headers = load_static_asset(bad_path)
            self.assertIn(code, (400, 403, 404), bad_path)
            self.assertEqual(headers.get("X-Content-Type-Options"), "nosniff")

        code_missing, _, _, _ = load_static_asset("does-not-exist.css")
        self.assertEqual(code_missing, 404)

        with tempfile.TemporaryDirectory() as tmp:
            st = Path(tmp) / "static"
            st.mkdir()
            secret = Path(tmp) / "outside.css"
            secret.write_text("body {}", encoding="utf-8")
            (st / "link.css").symlink_to(secret)
            (st / "raw.py").write_text("x = 1\n", encoding="utf-8")
            code_sym, _, _, _ = load_static_asset("link.css", static_dir=st)
            self.assertEqual(code_sym, 403)
            code_ext, _, _, _ = load_static_asset("raw.py", static_dir=st)
            self.assertEqual(code_ext, 403)
            for font_name in ("sample.otf", "sample.ttf", "sample.woff", "sample.woff2"):
                (st / font_name).write_bytes(b"FONT")
                code_font, _, _, headers = load_static_asset(font_name, static_dir=st)
                self.assertIn(code_font, (400, 403, 404), font_name)
                self.assertEqual(headers.get("X-Content-Type-Options"), "nosniff")

    def test_register_workbench_assets_hook(self) -> None:
        plugin = OsDashboardBatteryPlugin()
        assets = plugin.register_workbench_assets()
        self.assertEqual(assets["pack"], "battery-os-dashboard")
        self.assertEqual(
            assets["stylesheets"],
            [{"href": "/api/v1/packs/battery-os-dashboard/assets/os-tokens.css", "priority": 10}],
        )
        self.assertEqual(
            assets["module_scripts"],
            [{"src": "/api/v1/packs/battery-os-dashboard/ui/os-studio.js", "priority": 10}],
        )

    def test_studio_js_ascii_and_contracts(self) -> None:
        js = get_os_studio_js()
        self.assertTrue(js.isascii())
        for token in (
            "registerStudioRenderer",
            "registerCommandItems",
            "openDrawer",
            "escapeHtml",
            "sanitizeUrl",
            "/api/v1/openapi.json",
            "/api/v1/os/kaizen/adr",
            "/api/v1/agy/budgets",
            "/mcp-call",
            "renderUniversalPackConsole",
            "renderPluginsView",
            '["plugins"]',
            "renderObservabilityView",
            '["observability"]',
            "Observability & Self-Healing",
            "/api/v1/observability/overview",
            "/api/v1/observability/logs",
            "/api/v1/observability/logs/stream",
            "/api/v1/observability/logs/export",
            "/api/v1/observability/audit/verify",
            "/api/v1/observability/audit/export",
            "/api/v1/services",
            "/api/v1/services/repair",
            "renderEvolutionView",
            '["evolution"]',
            "Evolution & Homeostasis",
            "#view=evolution",
            "/api/v1/evolution/status",
            "/api/v1/evolution/epistasis",
            "/api/v1/evolution/lineage",
            "/api/v1/evolution/tinbergen/",
            "/api/v1/evolution/simulate",
            "/api/v1/evolution/export?format=",
            "X-TQR-Workbench",
            "Homeostasis Index",
            "Allostatic Load",
            "Ashby Variety Ratio",
            "May Stability Margin",
            "Epistatic Conflicts",
            "Quorum Status",
            "MUTUALISTIC",
            "COMMENSAL",
            "PARASITIC_OR_PATHOGENIC",
            "VERIFIED",
            "TAMPERED",
            "/api/v1/plugins",
            "/api/v1/plugins/catalog",
            "/api/v1/plugins/install",
            "/api/v1/plugins/update",
            "/api/v1/packs/battery-os-dashboard/assets/os-dom.js",
            "/api/v1/packs/battery-os-dashboard/assets/os-store.js",
            "/api/v1/packs/battery-os-dashboard/assets/views/core-ui.js",
            "createTabController",
            "os-priv-badge",
            "os-pub-badge",
            "os-quarantine-card",
            "setPrivateSurface",
            "priority: 10",
            "/api/v1/control-plane/hooks/simulate",
            "/api/v1/forge/repos",
            "/api/v1/palace/traverse",
            "/api/v1/vaults/search",
            "/api/v1/os/compute/route",
            "/api/v1/os/maintenance/summary",
            "bypassResolver",
        ):
            self.assertIn(token, js)
        store_js = (
            REPO_ROOT / "src" / "tqr_battery_os_dashboard" / "static" / "os-store.js"
        ).read_text(encoding="utf-8")
        self.assertTrue(store_js.isascii())
        self.assertIn("bypassResolver", store_js)

    @unittest.skipUnless(Path("/usr/bin/node").is_file(), "/usr/bin/node not installed")
    def test_os_store_bypass_resolver_and_404_fallback_via_node(self) -> None:
        store_path = (
            REPO_ROOT / "src" / "tqr_battery_os_dashboard" / "static" / "os-store.js"
        ).resolve()
        node_script = f"""
import assert from "node:assert/strict";
import {{ pathToFileURL }} from "node:url";

const storeMod = await import(pathToFileURL({json.dumps(str(store_path))}).href);
const {{ apiFetch, cachedApiFetch, registerApiResolver }} = storeMod;

registerApiResolver((rawUrl) => {{
  const url = String(rawUrl || "");
  if (!url.startsWith("/api/v1/")) return url;
  return "/api/v1/packs/overlay-mock/api" + url.slice("/api/v1".length);
}});

const calls = [];
globalThis.fetch = async (url, init = {{}}) => {{
  const headersObj = {{}};
  if (init.headers && typeof init.headers.forEach === "function") {{
    init.headers.forEach((v, k) => {{ headersObj[k.toLowerCase()] = v; }});
  }}
  calls.push({{ url: String(url), method: init.method || "GET", headers: headersObj }});

  if (url === "/api/v1/plugins") {{
    return {{
      status: 200,
      ok: true,
      headers: new Headers(),
      text: async () => JSON.stringify({{ source: "core", plugins: ["a"] }}),
    }};
  }}
  if (url === "/api/v1/observability/overview") {{
    return {{
      status: 200,
      ok: true,
      headers: new Headers(),
      text: async () => JSON.stringify({{ source: "core", status: "ok" }}),
    }};
  }}
  if (url === "/api/v1/packs/overlay-mock/api/os/custom-core-route") {{
    return {{
      status: 404,
      ok: false,
      headers: new Headers(),
      text: async () => JSON.stringify({{ detail: "Not Found" }}),
    }};
  }}
  if (url === "/api/v1/os/custom-core-route") {{
    if (headersObj["if-none-match"] === '"core-v1"') {{
      return {{
        status: 304,
        ok: false,
        headers: new Headers({{ ETag: '"core-v1"' }}),
        text: async () => "",
      }};
    }}
    return {{
      status: 200,
      ok: true,
      headers: new Headers({{ ETag: '"core-v1"' }}),
      text: async () => JSON.stringify({{ source: "core-fallback", count: 7 }}),
    }};
  }}
  if (url === "/api/v1/packs/overlay-mock/api/os/cached-core-route") {{
    return {{
      status: 404,
      ok: false,
      headers: new Headers(),
      text: async () => JSON.stringify({{ detail: "Not Found" }}),
    }};
  }}
  if (url === "/api/v1/os/cached-core-route") {{
    return {{
      status: 200,
      ok: true,
      headers: new Headers(),
      text: async () => JSON.stringify({{ cached: true }}),
    }};
  }}
  throw new Error("Unexpected fetch URL: " + url);
}};

// 1. bypassResolver: true skips registered overlay resolver in both apiFetch and cachedApiFetch
const p1 = await apiFetch("/api/v1/plugins", {{ bypassResolver: true }});
assert.deepEqual(p1, {{ source: "core", plugins: ["a"] }});
assert.equal(calls.length, 1);
assert.equal(calls[0].url, "/api/v1/plugins");

const o1 = await cachedApiFetch("/api/v1/observability/overview", {{ bypassResolver: true }});
const o2 = await cachedApiFetch("/api/v1/observability/overview", {{ bypassResolver: true }});
assert.deepEqual(o1, {{ source: "core", status: "ok" }});
assert.deepEqual(o2, o1);
assert.equal(calls.length, 2);
assert.equal(calls[1].url, "/api/v1/observability/overview");

// 2. 404 from overlay triggers fallback to raw /api/v1/... URL and stores ETag under core URL
const f1 = await apiFetch("/api/v1/os/custom-core-route");
assert.deepEqual(f1, {{ source: "core-fallback", count: 7 }});
assert.equal(calls.length, 4);
assert.equal(calls[2].url, "/api/v1/packs/overlay-mock/api/os/custom-core-route");
assert.equal(calls[3].url, "/api/v1/os/custom-core-route");

// 3. Subsequent GET sends core ETag on fallback only (not on overlay) and handles 304
const f2 = await apiFetch("/api/v1/os/custom-core-route");
assert.deepEqual(f2, {{ source: "core-fallback", count: 7 }});
assert.equal(calls.length, 6);
assert.equal(calls[4].url, "/api/v1/packs/overlay-mock/api/os/custom-core-route");
assert.equal(calls[4].headers["if-none-match"], undefined);
assert.equal(calls[5].url, "/api/v1/os/custom-core-route");
assert.equal(calls[5].headers["if-none-match"], '"core-v1"');

// 4. cachedApiFetch also handles 404 fallback and caches under effective core URL
const c1 = await cachedApiFetch("/api/v1/os/cached-core-route");
const c2 = await cachedApiFetch("/api/v1/os/cached-core-route");
assert.deepEqual(c1, {{ cached: true }});
assert.deepEqual(c2, {{ cached: true }});
assert.equal(calls.length, 8);
assert.equal(calls[6].url, "/api/v1/packs/overlay-mock/api/os/cached-core-route");
assert.equal(calls[7].url, "/api/v1/os/cached-core-route");
"""
        proc = subprocess.run(
            ["/usr/bin/node", "--input-type=module"],
            input=node_script,
            text=True,
            capture_output=True,
            check=False,
            timeout=15,
        )
        self.assertEqual(proc.returncode, 0, f"node failed:\nSTDOUT:{proc.stdout}\nSTDERR:{proc.stderr}")

    @unittest.skipUnless(
        importlib.util.find_spec("fastapi") is not None,
        "fastapi not installed in bare stdlib python3",
    )
    def test_fastapi_openapi_and_asset_query_aliases(self) -> None:
        from fastapi.testclient import TestClient
        from tqr.server.app import create_app

        with tempfile.TemporaryDirectory() as tmp:
            req = _make_mock_request(Path(tmp))
            app = create_app(config=req.app.state.config, registry=req.app.state.registry)
            client = TestClient(app)

            oas = client.get("/api/v1/openapi.json")
            self.assertEqual(oas.status_code, 200)
            paths = oas.json().get("paths", {})
            self.assertIn("/api/v1/packs/battery-os-dashboard/asset", paths)
            self.assertIn("/api/v1/packs/battery-os-dashboard/assets/{asset_path}", paths)

            for asset_rel, expected_ct in (
                ("os-tokens.css", "text/css"),
                ("os-store.js", "application/javascript"),
                ("os-dom.js", "application/javascript"),
                ("views/core-ui.js", "application/javascript"),
            ):
                resp = client.get(f"/api/v1/packs/battery-os-dashboard/assets/{asset_rel}")
                self.assertEqual(resp.status_code, 200, asset_rel)
                self.assertIn(expected_ct, resp.headers.get("content-type", ""), asset_rel)
                self.assertTrue(resp.headers.get("etag"), asset_rel)
                self.assertTrue(resp.headers.get("cache-control"), asset_rel)
                self.assertEqual(resp.headers.get("x-content-type-options"), "nosniff")

            for font_rel in ("fonts/Inter-Regular.otf", "fonts/IBMPlexSans-Regular.ttf"):
                font_resp = client.get(f"/api/v1/packs/battery-os-dashboard/assets/{font_rel}")
                self.assertIn(font_resp.status_code, (400, 403, 404), font_rel)

            css_resp = client.get("/api/v1/packs/battery-os-dashboard/assets/os-tokens.css")
            etag = css_resp.headers["etag"]
            not_mod = client.get(
                "/api/v1/packs/battery-os-dashboard/assets/os-tokens.css",
                headers={"If-None-Match": etag},
            )
            self.assertEqual(not_mod.status_code, 304)

            for bad in ("../plugin.py", "%2e%2e/plugin.py", "missing-file.js"):
                bad_resp = client.get(f"/api/v1/packs/battery-os-dashboard/assets/{bad}")
                self.assertIn(bad_resp.status_code, (400, 403, 404), bad)

            by_id = client.get("/api/v1/packs/battery-os-dashboard/asset?kind=exp&id=EXP-999")
            self.assertEqual(by_id.status_code, 200)
            self.assertTrue(by_id.json()["ok"])

            by_asset_id = client.get("/api/v1/packs/battery-os-dashboard/asset?kind=exp&asset_id=EXP-999")
            self.assertEqual(by_asset_id.status_code, 200)
            self.assertTrue(by_asset_id.json()["ok"])

            rules_resp = client.get("/api/v1/packs/battery-os-dashboard/catalog?kind=rules")
            self.assertEqual(rules_resp.status_code, 200)
            rules = rules_resp.json()["rules"]
            core_rules = [r for r in rules if r.get("id") == "00-tqr-core-router.md"]
            self.assertEqual(len(core_rules), 1)
            self.assertEqual(core_rules[0]["rung"], 1)


if __name__ == "__main__":
    unittest.main()
