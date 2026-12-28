"""Browser ES-module OS 2027 studio renderer served at GET /ui/os-studio.js."""

from __future__ import annotations

_OS_STUDIO_JS = r"""// TQR OS 2027 Public Studio (served by battery-os-dashboard)
import {
  h,
  clearAndAppend,
  iconBadge,
  renderStructuredData,
  humanizeToken,
  renderTabBar,
  formatTokens,
  formatRelativeTime,
  sanitizeUrl as domSanitizeUrl,
} from "/api/v1/packs/battery-os-dashboard/assets/os-dom.js";
import {
  apiFetch as storeApiFetch,
  cachedApiFetch,
  invalidateCache,
} from "/api/v1/packs/battery-os-dashboard/assets/os-store.js";
import {
  createTabController,
  statusPill,
  colorBadge,
  emptyState,
  errBox,
  loadingCard,
  segmentedMeter,
} from "/api/v1/packs/battery-os-dashboard/assets/views/core-ui.js";

const API_BASE = "/api/v1/packs/battery-os-dashboard";
const AGY_TOKEN_LIMIT = 20000;
const HOOK_CHAR_LIMIT = 8000;
let _openApiPromise = null;
let _ecosystemCache = null;

function getOS() {
  return window.TQR_OS || {};
}

function esc(val) {
  const os = getOS();
  if (typeof os.escapeHtml === "function") return os.escapeHtml(val);
  return String(val ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function safeUrl(url) {
  const os = getOS();
  if (typeof os.sanitizeUrl === "function") return os.sanitizeUrl(url);
  return domSanitizeUrl(url);
}

function notifyPrivateSurface(isPrivate, label) {
  const os = getOS();
  if (typeof os.setPrivateSurface === "function") {
    os.setPrivateSurface(Boolean(isPrivate), label ? String(label) : "");
  }
}

function toastMsg(msg, kind = "info") {
  const os = getOS();
  if (typeof os.toast === "function") os.toast(String(msg), kind);
}

async function requestJson(url, opts = {}) {
  const cleanUrl = safeUrl(url);
  const bypassResolver = opts.bypassResolver !== false;
  if (opts.cached && (!opts.method || String(opts.method).toUpperCase() === "GET")) {
    return cachedApiFetch(cleanUrl, {
      ttlMs: opts.ttlMs ?? 15000,
      signal: opts.signal,
      bypassResolver,
    });
  }
  return storeApiFetch(cleanUrl, { ...opts, bypassResolver });
}

async function fetchSoft(url, opts = {}) {
  try {
    return await requestJson(url, opts);
  } catch (err) {
    return {
      ok: false,
      _error: String(err && err.message ? err.message : err),
      status: err && err.status ? err.status : 0,
    };
  }
}

async function getEcosystem(force = false) {
  if (!_ecosystemCache || force) {
    if (force) invalidateCache(API_BASE + "/ecosystem");
    _ecosystemCache = await fetchSoft(API_BASE + "/ecosystem", { cached: !force, ttlMs: 15000 });
  }
  return _ecosystemCache;
}

async function getOpenApiSpec() {
  if (!_openApiPromise) {
    _openApiPromise = fetchSoft("/api/v1/openapi.json", { cached: true, ttlMs: 60000 });
  }
  return _openApiPromise;
}

function codeBlock(text, maxHeight = "360px") {
  return h("pre", {
    class: "os-mono",
    style: {
      margin: "0",
      padding: "var(--os-sp-3)",
      background: "var(--os-bg)",
      border: "1px solid var(--os-border)",
      "border-radius": "var(--os-radius-sm)",
      "font-size": "var(--os-text-xs)",
      "line-height": "1.5",
      "white-space": "pre-wrap",
      "word-break": "break-word",
      "max-height": maxHeight,
      overflow: "auto",
      color: "var(--os-text)",
    },
    text: String(text ?? ""),
  });
}

function kpiStrip(items) {
  return h(
    "div",
    {
      class: "os-grid",
      style: { "grid-template-columns": "repeat(auto-fit, minmax(160px, 1fr))" },
    },
    items.map((it) =>
      h("div", { class: "os-card os-stack", style: { gap: "4px", padding: "var(--os-sp-3)" } }, [
        h("div", { class: "os-row-between" }, [
          h("span", {
            class: "os-muted",
            style: { "font-size": "11px", "text-transform": "uppercase", "letter-spacing": "0.04em" },
            text: String(it.label || ""),
          }),
          it.badge || null,
        ]),
        h("div", { class: "os-kpi", text: String(it.value ?? "-") }),
        it.sub ? h("div", { class: "os-muted", style: { "font-size": "11px" }, text: String(it.sub) }) : null,
      ])
    )
  );
}

function progressMeter(current, max, labelText) {
  const num = Math.max(0, Number(current || 0));
  const cap = Math.max(1, Number(max || 1));
  const pct = Math.min(100, Math.round((num / cap) * 100));
  const tone = pct >= 90 ? "err" : pct >= 70 ? "warn" : "ok";
  return h("div", { class: "os-stack", style: { gap: "6px" } }, [
    h("div", { class: "os-row-between" }, [
      h("span", { class: "os-muted", text: String(labelText || "") }),
      h("span", { class: "os-mono", style: { "font-size": "var(--os-text-xs)" }, text: `${pct}% (${num.toLocaleString("en-US")} / ${cap.toLocaleString("en-US")})` }),
    ]),
    h("div", { class: "os-conf-bar" }, [
      h("div", {
        class: "os-conf-fill",
        dataset: { tone },
        style: { width: `${pct}%` },
      }),
    ]),
  ]);
}

function quarantineBadge(isPrivate) {
  return isPrivate
    ? h("span", { class: "os-priv-badge", text: "PRIVATE \u00b7 LOCAL" })
    : h("span", { class: "os-pub-badge", text: "PUBLIC" });
}

function isPackPrivate(packObj) {
  return Boolean(packObj && (packObj.private_quarantined === true || String(packObj.tier || "").toLowerCase() === "private"));
}

function openMarkdownDrawer(title, kind, assetId, pack) {
  const os = getOS();
  if (typeof os.openDrawer !== "function") return;
  os.openDrawer(String(title), loadingCard("Loading read-only asset..."));
  const qs = new URLSearchParams({ kind: String(kind), asset_id: String(assetId) });
  if (pack) qs.set("pack", String(pack));
  fetchSoft(API_BASE + "/asset?" + qs.toString()).then((res) => {
    if (!res || res.ok === false || !res.content) {
      os.openDrawer(
        String(title),
        errBox("Asset Unavailable", res && (res.error || res._error) ? (res.error || res._error) : "Not found")
      );
      return;
    }
    const metaRow = h("div", { class: "os-row-between", style: { "margin-bottom": "var(--os-sp-2)" } }, [
      h("div", { class: "os-row" }, [
        colorBadge(res.pack || "core"),
        h("span", { class: "os-pill os-mono", text: String(res.filename || assetId) }),
      ]),
      h("span", {
        class: "os-muted os-mono",
        style: { "font-size": "var(--os-text-xs)" },
        text: `${Number(res.chars || 0).toLocaleString("en-US")} chars${res.truncated ? " (truncated)" : ""}`,
      }),
    ]);
    os.openDrawer(
      String(title),
      h("div", { class: "os-stack" }, [metaRow, codeBlock(res.content, "calc(100vh - 180px)")])
    );
  });
}

function openPackDrawer(packObj) {
  const os = getOS();
  if (typeof os.openDrawer !== "function") return;
  const priv = isPackPrivate(packObj);
  const tools = Array.isArray(packObj.mcp_tools) ? packObj.mcp_tools : [];
  const wings = Array.isArray(packObj.palace_wings) ? packObj.palace_wings : [];
  const vaults = Array.isArray(packObj.data_vaults) ? packObj.data_vaults : [];
  const views = Array.isArray(packObj.workbench_views) ? packObj.workbench_views : [];

  const pillGroup = (label, items, tone) =>
    h("div", { class: "os-card os-stack", style: { gap: "6px" } }, [
      h("div", { class: "os-row-between" }, [
        h("strong", { text: label }),
        h("span", { class: "os-pill", text: String(items.length) }),
      ]),
      items.length
        ? h(
            "div",
            { class: "os-row" },
            items.map((x) => h("span", { class: `os-pill ${tone || ""} os-mono`, text: String(x) }))
          )
        : h("span", { class: "os-muted", text: "None registered" }),
    ]);

  const body = h("div", { class: "os-stack" }, [
    priv
      ? h("div", { class: "os-priv-ribbon" }, [
          h("span", { text: "PRIVATE QUARANTINED PACK \u00b7 LOCAL-ONLY BOUNDARY" }),
          h("span", { class: "os-priv-badge", text: "ZERO PUBLIC EGRESS" }),
        ])
      : null,
    h("div", { class: priv ? "os-card os-quarantine-card os-stack" : "os-card os-stack" }, [
      h("div", { class: "os-row-between" }, [
        h("div", { class: "os-row" }, [
          colorBadge(packObj.tier || "public"),
          quarantineBadge(priv),
        ]),
        h("span", { class: "os-pill os-mono", text: "v" + String(packObj.version || "0.0.0") }),
      ]),
      renderStructuredData({
        pack: packObj.name,
        tier: packObj.tier,
        protocol: packObj.protocol || "harness-pack/v1.1",
        api_prefix: packObj.api_prefix,
        skills_count: packObj.skills_count ?? 0,
        agents_count: packObj.agents_count ?? 0,
        rules_count: packObj.rules_count ?? 0,
        workflows_count: packObj.workflows_count ?? 0,
      }),
    ]),
    pillGroup("MCP Tools", tools, "os-pill-blue"),
    pillGroup("Palace Wings", wings, "os-pill-purple"),
    pillGroup("Data Vaults", vaults, "os-pill-cyan"),
    pillGroup("Workbench Views", views, "os-pill-ok"),
  ]);

  os.openDrawer("Pack 360\u00b0: " + String(packObj.name || ""), body);
}

function openAgentDrawer(agentObj) {
  const os = getOS();
  if (typeof os.openDrawer !== "function") return;
  const agentId = String(agentObj.agent_id || agentObj.id || agentObj.name || "agent");
  const packName = String(agentObj.pack || "");
  const specHost = h("div", { class: "os-stack" }, [loadingCard("Loading agent specification...")]);

  const drawerNode = h("div", { class: "os-stack" }, [
    h("div", { class: "os-card os-stack" }, [
      h("div", { class: "os-row-between" }, [
        h("div", { class: "os-row" }, [
          iconBadge("A", "purple"),
          h("strong", { text: agentId }),
        ]),
        h("div", { class: "os-row" }, [
          colorBadge(packName || "core"),
          agentObj.read_only ? h("span", { class: "os-pill os-pill-ok", text: "READ-ONLY" }) : h("span", { class: "os-pill os-pill-accent", text: "EXEC" }),
        ]),
      ]),
      renderStructuredData({
        agent_id: agentId,
        pack: packName,
        role: agentObj.role || "-",
        model_tier: agentObj.model_tier || "-",
        read_only: Boolean(agentObj.read_only),
        description: agentObj.description || "",
      }),
    ]),
    specHost,
  ]);
  os.openDrawer("Agent 360\u00b0: " + agentId, drawerNode);

  const qs = new URLSearchParams({ kind: "agent", asset_id: agentId });
  if (packName) qs.set("pack", packName);
  fetchSoft(API_BASE + "/asset?" + qs.toString()).then((res) => {
    if (res && res.ok && res.content) {
      clearAndAppend(
        specHost,
        h("div", { class: "os-card os-stack" }, [
          h("div", { class: "os-row-between" }, [
            h("strong", { text: "Agent Specification Markdown" }),
            h("span", { class: "os-muted os-mono", text: `${res.chars} chars` }),
          ]),
          codeBlock(res.content, "420px"),
        ])
      );
    } else {
      clearAndAppend(
        specHost,
        emptyState("Inline Persona Spec", "Registered via HarnessPack agent hook without separate Markdown file.")
      );
    }
  });
}

// =========================================================================
// 1. Framework & Ecosystem Studio (6 Tabs via createTabController)
// =========================================================================

async function renderFrameworkStudio(ctx) {
  notifyPrivateSurface(false);
  const { container, params } = ctx;
  const ctrl = createTabController(ctx);
  clearAndAppend(container, loadingCard("Loading TQR OS 2027 ecosystem snapshot..."));

  const eco = await getEcosystem();
  if (ctx?.isCancelled?.()) return;
  if (!eco || eco.ok === false) {
    clearAndAppend(container, errBox("Ecosystem Snapshot", eco && eco._error));
    return;
  }

  const validTabs = ["overview", "packs", "mcp", "skills", "rules", "hooks"];
  let activeTab = (params && params.get && params.get("tab")) || "overview";
  if (!validTabs.includes(activeTab)) activeTab = "overview";

  const summary = eco.summary || {};
  const kernel = eco.kernel || {};
  const agy = eco.agy_budgets || {};
  const pillars = Array.isArray(eco.pillars) ? eco.pillars : [];

  const root = h("div", { class: "os-stack" });
  const tabHost = h("div");
  const bodyHost = h("div", { class: "os-stack" });

  root.appendChild(
    kpiStrip([
      { label: "TQR Version", value: eco.version || "2.3.0", sub: "Profile: " + (eco.active_profile || "default") },
      {
        label: "Generation",
        value: eco.current_generation || "none",
        sub: eco.merkle_verified ? "Merkle Verified" : "Ready",
        badge: statusPill(eco.merkle_verified ? "verified" : "ready"),
      },
      { label: "Dual-Kernel", value: kernel.backend || "python", sub: `${kernel.exports_count || 12} Rust Exports` },
      { label: "Packs", value: summary.packs_total ?? 0, sub: `${summary.mcp_tools_total ?? 0} MCP Tools` },
      {
        label: "AGY Budget",
        value: formatTokens(agy.total_tokens ?? 0),
        sub: `Cap 20k | Overflow: ${agy.overflow_catalog_count ?? 0}`,
      },
      { label: "Pillars", value: `${pillars.length} / 22`, sub: `${summary.routes_total ?? 0} Routes` },
    ])
  );
  root.appendChild(tabHost);
  root.appendChild(bodyHost);
  clearAndAppend(container, root);

  const tabs = [
    { id: "overview", label: "22 Pillars & CCM/AGY" },
    { id: "packs", label: `4-Tier Pack Explorer (${(eco.packs || []).length})` },
    { id: "mcp", label: `MCP Playground (${summary.mcp_tools_total ?? 134} Tools)` },
    { id: "skills", label: "Skills & Chains" },
    { id: "rules", label: "Rules 4-Rung Ladder" },
    { id: "hooks", label: "Hook Simulator & AGY Telemetry" },
  ];

  async function renderTab(tabId) {
    activeTab = tabId;
    clearAndAppend(tabHost, renderTabBar(tabs, activeTab, (next) => renderTab(next)));
    await ctrl.run(async (_token, isStale) => {
      if (tabId === "overview") {
        drawOverviewTab(bodyHost, eco);
      } else if (tabId === "packs") {
        drawPacksTab(bodyHost, eco);
      } else if (tabId === "mcp") {
        await drawMcpTab(bodyHost, isStale);
      } else if (tabId === "skills") {
        await drawSkillsTab(bodyHost, isStale);
      } else if (tabId === "rules") {
        await drawRulesTab(bodyHost, isStale);
      } else if (tabId === "hooks") {
        await drawHooksTelemetryTab(bodyHost, isStale);
      }
    });
  }

  await renderTab(activeTab);
}

function drawOverviewTab(host, eco) {
  const agy = eco.agy_budgets || {};
  const ccm = (eco.ccm_cascade && eco.ccm_cascade.levels) || [];
  const kernel = eco.kernel || {};
  const exportsList = Array.isArray(kernel.exports) ? kernel.exports : [];
  const pillars = Array.isArray(eco.pillars) ? eco.pillars : [];

  const totalTok = Number(agy.total_tokens || 0);
  const rulesTok = Number(agy.rules_tokens || 0);
  const indexTok = Number(agy.index_tokens || 0);
  const headroom = Math.max(0, AGY_TOKEN_LIMIT - totalTok);

  const agyCard = h("div", { class: "os-card os-stack" }, [
    h("div", { class: "os-card-head" }, [
      h("div", { class: "os-row" }, [
        iconBadge("C", "blue"),
        h("h3", { class: "os-card-title", text: "AGY 20,000-Token Budget & L0..L4 CCM Cascade" }),
      ]),
      h("div", { class: "os-row" }, [
        h("span", { class: "os-pill os-pill-blue", text: "Rules: " + formatTokens(rulesTok) }),
        h("span", { class: "os-pill os-pill-purple", text: "Index: " + formatTokens(indexTok) }),
        h("span", { class: "os-pill os-pill-ok", text: "Headroom: " + formatTokens(headroom) }),
      ]),
    ]),
    progressMeter(totalTok, AGY_TOKEN_LIMIT, "AGY Context Budget Utilization"),
    segmentedMeter(
      [
        { value: rulesTok, tone: "blue", label: "Rules tokens: " + rulesTok },
        { value: indexTok, tone: "purple", label: "Index tokens: " + indexTok },
        { value: headroom, tone: "track", label: "Remaining budget: " + headroom },
      ],
      { height: 10, ariaLabel: "AGY 20k token allocation" }
    ),
    h(
      "div",
      {
        class: "os-grid",
        style: { "grid-template-columns": "repeat(auto-fit, minmax(175px, 1fr))" },
      },
      ccm.map((lv) =>
        h("div", { class: "os-kv-item os-stack", style: { gap: "4px" } }, [
          h("div", { class: "os-row-between" }, [
            h("strong", { text: `${lv.level} ${lv.name}` }),
            h("span", { class: "os-pill os-mono", text: `${lv.budget_chars} ch` }),
          ]),
          h("span", { class: "os-muted", style: { "font-size": "12px" }, text: String(lv.purpose || "") }),
        ])
      )
    ),
  ]);

  const kernelCard = exportsList.length
    ? h("div", { class: "os-card os-stack" }, [
        h("div", { class: "os-row-between" }, [
          h("h3", { class: "os-card-title", text: "Dual-Kernel Rust C-ABI Surface" }),
          statusPill(kernel.self_test_ok ? "ok" : "warn", `${kernel.backend || "python"} (${exportsList.length})`),
        ]),
        h(
          "div",
          { class: "os-row" },
          exportsList.map((fn) => h("span", { class: "os-pill os-pill-cyan os-mono", text: String(fn) }))
        ),
      ])
    : null;

  const pillarsCard = h("div", { class: "os-card os-stack" }, [
    h("div", { class: "os-card-head" }, [
      h("h3", { class: "os-card-title", text: "22 Canonical Pillars Parity" }),
      h("span", { class: "os-pill os-pill-ok", text: `${pillars.length} Pillars Tracked` }),
    ]),
    h(
      "div",
      { class: "os-repo-grid" },
      pillars.map((p) =>
        h(
          "a",
          {
            href: safeUrl(p.route || "#view=framework"),
            class: "os-repo-card",
            style: { "text-decoration": "none", color: "inherit" },
          },
          [
            h("div", { class: "os-row-between" }, [
              h("span", { class: "os-muted os-mono", style: { "font-size": "11px" }, text: `#${p.number} ${p.category}` }),
              statusPill(p.status || "ready"),
            ]),
            h("strong", { style: { color: "var(--os-heading)" }, text: String(p.name || p.id) }),
            h("span", { class: "os-muted os-mono", style: { "font-size": "12px" }, text: String(p.metric || "") }),
          ]
        )
      )
    ),
  ]);

  clearAndAppend(host, agyCard, kernelCard, pillarsCard);
}

function drawPacksTab(host, eco) {
  const packs = Array.isArray(eco.packs) ? eco.packs : [];
  let tierFilter = "all";
  let queryText = "";

  const pubCount = packs.filter((p) => !isPackPrivate(p)).length;
  const privCount = packs.length - pubCount;

  const tierSelect = h(
    "select",
    {
      class: "os-select",
      "aria-label": "Filter packs by tier",
      onChange: (e) => {
        tierFilter = e.target.value;
        renderGrid();
      },
    },
    [
      h("option", { value: "all", text: `All Tiers (${packs.length})` }),
      h("option", { value: "battery", text: "Battery" }),
      h("option", { value: "public", text: "Public" }),
      h("option", { value: "private", text: "Private (Local Quarantined)" }),
      h("option", { value: "plugin", text: "Plugin" }),
    ]
  );

  const searchInput = h("input", {
    class: "os-input",
    type: "search",
    placeholder: "Search packs by name, tool, or protocol...",
    "aria-label": "Search packs",
    style: { flex: "1", "min-width": "220px" },
    onInput: (e) => {
      queryText = e.target.value;
      renderGrid();
    },
  });

  const grid = h("div", { class: "os-repo-grid" });

  function renderGrid() {
    const needle = queryText.trim().toLowerCase();
    const filtered = packs.filter((p) => {
      const pTier = String(p.tier || "public").toLowerCase();
      const pSrc = String(p.source || "").toLowerCase();
      const tierOk =
        tierFilter === "all" ||
        pTier === tierFilter ||
        (tierFilter === "plugin" && (pTier === "plugin" || pSrc === "plugin"));
      if (!tierOk) return false;
      if (!needle) return true;
      const hay = [
        p.name,
        p.tier,
        p.protocol,
        ...(Array.isArray(p.mcp_tools) ? p.mcp_tools : []),
      ]
        .join(" ")
        .toLowerCase();
      return hay.includes(needle);
    });

    if (!filtered.length) {
      clearAndAppend(grid, emptyState("No matching packs", "Adjust tier filter or search query."));
      return;
    }

    clearAndAppend(
      grid,
      ...filtered.map((p) => {
        const priv = isPackPrivate(p);
        const card = h(
          "div",
          {
            class: priv ? "os-card os-quarantine-card os-stack" : "os-card os-stack",
            role: "button",
            tabindex: "0",
            style: { gap: "8px", cursor: "pointer" },
            onClick: () => openPackDrawer(p),
            onKeydown: (ev) => {
              if (ev.key === "Enter" || ev.key === " ") {
                ev.preventDefault();
                openPackDrawer(p);
              }
            },
          },
          [
            h("div", { class: "os-row-between" }, [
              h("div", { class: "os-row" }, [
                colorBadge(p.tier || "public"),
                quarantineBadge(priv),
              ]),
              h("span", { class: "os-muted os-mono", style: { "font-size": "11px" }, text: "v" + String(p.version || "0.0.0") }),
            ]),
            h("strong", { style: { color: "var(--os-heading)" }, text: String(p.name || "") }),
            h("div", { class: "os-row" }, [
              h("span", { class: "os-pill", text: `Tools: ${(p.mcp_tools || []).length}` }),
              h("span", { class: "os-pill", text: `Skills: ${p.skills_count ?? 0}` }),
              h("span", { class: "os-pill", text: `Rules: ${p.rules_count ?? 0}` }),
            ]),
            h("span", { class: "os-muted os-mono", style: { "font-size": "11px" }, text: String(p.api_prefix || "") }),
          ]
        );
        return card;
      })
    );
  }

  const toolbar = h("div", { class: "os-card os-row-between" }, [
    h("div", { class: "os-row", style: { flex: "1" } }, [tierSelect, searchInput]),
    h("div", { class: "os-row" }, [
      h("span", { class: "os-pub-badge", text: `PUBLIC: ${pubCount}` }),
      h("span", { class: "os-priv-badge", text: `PRIVATE \u00b7 LOCAL: ${privCount}` }),
    ]),
  ]);

  clearAndAppend(host, toolbar, grid);
  renderGrid();
}

async function drawMcpTab(host, isStale) {
  clearAndAppend(host, loadingCard("Loading live MCP JSON-RPC 2.0 tool catalog..."));
  const data = await fetchSoft(API_BASE + "/mcp-tools", { cached: true, ttlMs: 15000 });
  if (isStale()) return;
  if (!data || data.ok === false) {
    clearAndAppend(host, errBox("MCP Tools Catalog", data && data._error));
    return;
  }

  const tools = Array.isArray(data.tools) ? data.tools : [];
  if (!tools.length) {
    clearAndAppend(host, emptyState("No MCP Tools Discovered", "Mount starter batteries or domain packs to expose MCP tools."));
    return;
  }

  const sources = Array.from(new Set(tools.map((t) => String(t.source || "core")))).sort();
  let sourceFilter = "all";
  let needle = "";
  let selectedTool = tools[0];

  const filterSelect = h(
    "select",
    {
      class: "os-select",
      "aria-label": "Filter MCP tools by category",
      onChange: (e) => {
        sourceFilter = e.target.value;
        drawList();
      },
    },
    [
      h("option", { value: "all", text: `All Categories (${tools.length})` }),
      ...sources.map((s) => h("option", { value: s, text: s })),
    ]
  );

  const searchInput = h("input", {
    class: "os-input",
    type: "search",
    placeholder: `Filter ${tools.length} MCP tools...`,
    "aria-label": "Filter MCP tools",
    style: { width: "100%" },
    onInput: (e) => {
      needle = e.target.value;
      drawList();
    },
  });

  const listContainer = h("div", {
    class: "os-stack",
    style: { gap: "4px", "max-height": "520px", overflow: "auto" },
  });
  const formPane = h("div", { class: "os-card os-stack" });

  function drawForm(tool) {
    selectedTool = tool;
    const schema = tool.inputSchema || {};
    const props = schema.properties || {};
    const reqSet = new Set(Array.isArray(schema.required) ? schema.required : []);
    const keys = Object.keys(props);
    const inputs = {};
    const resultHost = h("div", { class: "os-stack" });

    const fieldNodes = keys.map((k) => {
      const prop = props[k] || {};
      const typ = String(prop.type || "string");
      const reqTag = reqSet.has(k) ? " *" : "";
      const labelText = `${k} (${typ})${reqTag}`;

      if (typ === "boolean") {
        const cb = h("input", { type: "checkbox", name: k, checked: Boolean(prop.default) });
        inputs[k] = { el: cb, type: typ };
        return h("label", { class: "os-row", style: { cursor: "pointer" } }, [
          cb,
          h("span", { text: labelText }),
        ]);
      }
      if (Array.isArray(prop.enum) && prop.enum.length) {
        const sel = h(
          "select",
          { class: "os-select", name: k },
          prop.enum.map((opt) => h("option", { value: String(opt), text: String(opt) }))
        );
        inputs[k] = { el: sel, type: typ };
        return h("label", { class: "os-stack", style: { gap: "4px" } }, [
          h("span", { class: "os-muted", text: labelText }),
          sel,
        ]);
      }
      if (typ === "object" || typ === "array") {
        const ta = h("textarea", {
          class: "os-textarea os-mono",
          name: k,
          rows: "3",
          placeholder: typ === "array" ? "[]" : "{}",
          style: { width: "100%" },
        });
        inputs[k] = { el: ta, type: typ };
        return h("label", { class: "os-stack", style: { gap: "4px" } }, [
          h("span", { class: "os-muted", text: labelText + " JSON" }),
          ta,
        ]);
      }
      const inp = h("input", {
        class: "os-input",
        name: k,
        type: typ === "integer" || typ === "number" ? "number" : "text",
        value: prop.default !== undefined ? String(prop.default) : "",
        placeholder: prop.description ? String(prop.description).slice(0, 80) : k,
        style: { width: "100%" },
      });
      inputs[k] = { el: inp, type: typ };
      return h("label", { class: "os-stack", style: { gap: "4px" } }, [
        h("span", { class: "os-muted", text: labelText }),
        inp,
      ]);
    });

    const runBtn = h("button", { type: "submit", class: "os-btn os-btn-primary", text: "Run MCP Tool" });

    const form = h(
      "form",
      {
        class: "os-stack",
        onSubmit: async (ev) => {
          ev.preventDefault();
          const args = {};
          for (const [k, info] of Object.entries(inputs)) {
            if (info.type === "boolean") {
              args[k] = Boolean(info.el.checked);
              continue;
            }
            const raw = String(info.el.value || "").trim();
            if (!raw) continue;
            if (info.type === "integer") args[k] = parseInt(raw, 10);
            else if (info.type === "number") args[k] = parseFloat(raw);
            else if (info.type === "object" || info.type === "array") {
              try {
                args[k] = JSON.parse(raw);
              } catch {
                args[k] = raw;
              }
            } else {
              args[k] = raw;
            }
          }
          runBtn.disabled = true;
          clearAndAppend(resultHost, loadingCard("Invoking " + tool.name + "..."));
          const res = await fetchSoft(API_BASE + "/mcp-call", {
            method: "POST",
            body: { name: tool.name, arguments: args },
          });
          runBtn.disabled = false;
          const ok = Boolean(res && res.ok);
          toastMsg("MCP tool " + tool.name + (ok ? " succeeded" : " failed"), ok ? "ok" : "error");
          clearAndAppend(
            resultHost,
            h("div", { class: "os-row-between" }, [
              h("strong", { text: "Execution Result" }),
              statusPill(ok ? "ok" : "failed"),
            ]),
            codeBlock(JSON.stringify(res, null, 2), "300px")
          );
        },
      },
      [
        ...fieldNodes,
        !fieldNodes.length ? h("p", { class: "os-muted", text: "This tool takes no required input parameters." }) : null,
        h("div", { class: "os-row" }, [runBtn]),
      ]
    );

    clearAndAppend(
      formPane,
      h("div", { class: "os-row-between" }, [
        h("h3", { class: "os-card-title os-mono", text: String(tool.name) }),
        colorBadge(tool.source || "core"),
      ]),
      h("p", { class: "os-muted", style: { margin: "0" }, text: String(tool.description || "No description provided.") }),
      form,
      resultHost
    );
  }

  function drawList() {
    const q = needle.trim().toLowerCase();
    const filtered = tools.filter((t) => {
      if (sourceFilter !== "all" && String(t.source || "core") !== sourceFilter) return false;
      if (!q) return true;
      return (String(t.name) + " " + String(t.description || "") + " " + String(t.source || "")).toLowerCase().includes(q);
    });
    if (!filtered.length) {
      clearAndAppend(listContainer, emptyState("No matching tools", "Try a broader query."));
      return;
    }
    const grouped = new Map();
    for (const t of filtered) {
      const cat = String(t.source || "core");
      if (!grouped.has(cat)) grouped.set(cat, []);
      grouped.get(cat).push(t);
    }
    const nodes = [];
    for (const [cat, items] of grouped.entries()) {
      nodes.push(
        h("div", { class: "os-row-between", style: { padding: "6px 4px 2px" } }, [
          h("span", { class: "os-muted", style: { "font-size": "11px", "font-weight": "700", "text-transform": "uppercase" }, text: cat }),
          h("span", { class: "os-pill", text: String(items.length) }),
        ])
      );
      for (const t of items) {
        const isSel = selectedTool && selectedTool.name === t.name;
        nodes.push(
          h("button", {
            type: "button",
            class: isSel ? "os-nav-btn active" : "os-nav-btn",
            style: { "min-height": "30px", "font-family": "var(--os-font-mono)", "font-size": "12px" },
            text: String(t.name),
            onClick: () => {
              drawForm(t);
              drawList();
            },
          })
        );
      }
    }
    clearAndAppend(listContainer, ...nodes);
  }

  const leftPane = h("div", { class: "os-card os-stack" }, [
    filterSelect,
    searchInput,
    listContainer,
  ]);

  const layout = h(
    "div",
    {
      class: "os-grid",
      style: { "grid-template-columns": "minmax(250px, 320px) minmax(0, 1fr)" },
    },
    [leftPane, formPane]
  );

  clearAndAppend(host, layout);
  drawForm(selectedTool);
  drawList();
}

async function drawSkillsTab(host, isStale) {
  clearAndAppend(host, loadingCard("Loading skills and skill-chaining lab..."));
  const cat = await fetchSoft(API_BASE + "/catalog?kind=all", { cached: true, ttlMs: 15000 });
  if (isStale()) return;
  if (!cat || cat.ok === false) {
    clearAndAppend(host, errBox("Skills Catalog", cat && cat._error));
    return;
  }

  const skills = Array.isArray(cat.skills) ? cat.skills : [];
  const chains = Array.isArray(cat.skill_chains) ? cat.skill_chains : [];
  const packNames = Array.from(new Set(skills.map((s) => String(s.pack || "core")))).sort();

  const chainsSection = h("div", { class: "os-card os-stack" }, [
    h("div", { class: "os-card-head" }, [
      h("h3", { class: "os-card-title", text: `Skill-Chaining Lab (${chains.length})` }),
      h("span", { class: "os-pill os-pill-purple", text: "Composed Pipelines" }),
    ]),
    chains.length
      ? h(
          "div",
          { class: "os-bus-grid" },
          chains.map((c) =>
            h("div", { class: "os-bus-card" }, [
              h("div", { class: "os-bus-card-head" }, [
                h("span", { class: "os-bus-card-title os-mono", text: String(c.chain_id || c.id || "") }),
                h("div", { class: "os-row" }, [
                  colorBadge(c.pack || "core"),
                  c.eloquence_gate ? h("span", { class: "os-pill os-pill-ok", text: "Eloquence Gate" }) : null,
                ]),
              ]),
              c.description ? h("p", { class: "os-bus-card-desc", text: String(c.description) }) : null,
              h(
                "div",
                { class: "os-row" },
                (Array.isArray(c.skills) ? c.skills : []).map((sk, idx) =>
                  h("span", {
                    class: "os-pill os-mono",
                    text: (idx > 0 ? "-> " : "") + String(sk),
                  })
                )
              ),
            ])
          )
        )
      : emptyState("No Skill Chains", "No composed chains registered."),
  ]);

  let skillQuery = "";
  let skillPack = "all";
  const grid = h("div", { class: "os-repo-grid" });

  function drawSkillCards() {
    const q = skillQuery.trim().toLowerCase();
    const filtered = skills.filter((s) => {
      if (skillPack !== "all" && String(s.pack || "core") !== skillPack) return false;
      if (!q) return true;
      return (String(s.name) + " " + String(s.pack) + " " + String(s.description || "")).toLowerCase().includes(q);
    });
    if (!filtered.length) {
      clearAndAppend(grid, emptyState("No skills matched", "Adjust search or pack filter."));
      return;
    }
    clearAndAppend(
      grid,
      ...filtered.slice(0, 160).map((s) =>
        h(
          "div",
          {
            class: "os-repo-card",
            role: "button",
            tabindex: "0",
            style: { cursor: "pointer" },
            onClick: () => openMarkdownDrawer("Skill: " + s.name, "skill", s.id, s.pack),
            onKeydown: (ev) => {
              if (ev.key === "Enter" || ev.key === " ") {
                ev.preventDefault();
                openMarkdownDrawer("Skill: " + s.name, "skill", s.id, s.pack);
              }
            },
          },
          [
            h("div", { class: "os-row-between" }, [
              colorBadge(s.pack || "core"),
              h("span", { class: "os-pill", text: String(s.source || "pack") }),
            ]),
            h("strong", { style: { color: "var(--os-heading)" }, text: String(s.name || s.id) }),
            s.description
              ? h("span", { class: "os-muted", style: { "font-size": "12px" }, text: String(s.description).slice(0, 120) })
              : null,
            h("span", { class: "os-muted os-mono", style: { "font-size": "11px" }, text: `${Number(s.bytes || 0).toLocaleString("en-US")} B` }),
          ]
        )
      )
    );
  }

  const skillsSection = h("div", { class: "os-card os-stack" }, [
    h("div", { class: "os-row-between" }, [
      h("h3", { class: "os-card-title", text: `Skills Catalog (${skills.length})` }),
      h("div", { class: "os-row" }, [
        h(
          "select",
          {
            class: "os-select",
            "aria-label": "Filter skills by pack",
            onChange: (e) => {
              skillPack = e.target.value;
              drawSkillCards();
            },
          },
          [
            h("option", { value: "all", text: `All Packs (${packNames.length})` }),
            ...packNames.map((pk) => h("option", { value: pk, text: pk })),
          ]
        ),
        h("input", {
          class: "os-input",
          type: "search",
          placeholder: `Search ${skills.length} skills...`,
          "aria-label": "Search skills",
          style: { "min-width": "220px" },
          onInput: (e) => {
            skillQuery = e.target.value;
            drawSkillCards();
          },
        }),
      ]),
    ]),
    grid,
  ]);

  clearAndAppend(host, chainsSection, skillsSection);
  drawSkillCards();
}

async function drawRulesTab(host, isStale) {
  clearAndAppend(host, loadingCard("Loading 4-Rung Rules Ladder..."));
  const cat = await fetchSoft(API_BASE + "/catalog?kind=rules", { cached: true, ttlMs: 15000 });
  if (isStale()) return;
  if (!cat || cat.ok === false) {
    clearAndAppend(host, errBox("Rules Catalog", cat && cat._error));
    return;
  }

  const rules = Array.isArray(cat.rules) ? cat.rules : [];
  const rungCounts = [1, 2, 3, 4].map((rg) => rules.filter((r) => Number(r.rung) === rg).length);

  const summaryCard = h("div", { class: "os-card os-stack" }, [
    h("div", { class: "os-row-between" }, [
      h("h3", { class: "os-card-title", text: `4-Rung Progressive Rules Ladder (${rules.length} Rules)` }),
      h("span", { class: "os-pill os-pill-ok", text: `Ceiling <= ${HOOK_CHAR_LIMIT} chars/rule` }),
    ]),
    segmentedMeter(
      [
        { value: rungCounts[0], tone: "err", label: "Rung 1 Always-On: " + rungCounts[0] },
        { value: rungCounts[1], tone: "blue", label: "Rung 2 Glob-Matched: " + rungCounts[1] },
        { value: rungCounts[2], tone: "purple", label: "Rung 3 Model-Decision: " + rungCounts[2] },
        { value: rungCounts[3], tone: "ok", label: "Rung 4 Manual: " + rungCounts[3] },
      ],
      { height: 10, ariaLabel: "Rules distribution across 4 rungs" }
    ),
  ]);

  const rungSections = [];
  for (const rung of [1, 2, 3, 4]) {
    const group = rules.filter((r) => Number(r.rung) === rung);
    if (!group.length) continue;
    const totalBytes = group.reduce((acc, r) => acc + Number(r.bytes || 0), 0);
    const maxRuleBytes = group.reduce((acc, r) => Math.max(acc, Number(r.bytes || 0)), 0);

    rungSections.push(
      h("div", { class: "os-card os-stack" }, [
        h("div", { class: "os-row-between" }, [
          h("h4", { class: "os-card-title", text: `${group[0].rung_label || "Rung " + rung} (${group.length})` }),
          h("span", { class: "os-pill os-mono", text: `${totalBytes.toLocaleString("en-US")} B total` }),
        ]),
        progressMeter(maxRuleBytes, HOOK_CHAR_LIMIT, "Largest rule file in rung vs 8,000-char ceiling"),
        h(
          "div",
          { class: "os-repo-grid" },
          group.map((r) =>
            h(
              "div",
              {
                class: "os-repo-card",
                role: "button",
                tabindex: "0",
                style: { cursor: "pointer" },
                onClick: () => openMarkdownDrawer("Rule: " + r.name, "rule", r.id, r.pack),
                onKeydown: (ev) => {
                  if (ev.key === "Enter" || ev.key === " ") {
                    ev.preventDefault();
                    openMarkdownDrawer("Rule: " + r.name, "rule", r.id, r.pack);
                  }
                },
              },
              [
                h("div", { class: "os-row-between" }, [
                  colorBadge(r.pack || "core"),
                  h("span", { class: "os-pill os-mono", text: `${Number(r.bytes || 0)} B` }),
                ]),
                h("strong", { style: { color: "var(--os-heading)" }, text: String(r.name || r.id) }),
                h("span", { class: "os-muted os-mono", style: { "font-size": "11px" }, text: `trigger: ${r.trigger || "manual"}${r.globs ? " | " + r.globs : ""}` }),
              ]
            )
          )
        ),
      ])
    );
  }

  clearAndAppend(host, summaryCard, ...(rungSections.length ? rungSections : [emptyState("No Rules Loaded", "No conditional rule files discovered.")]));
}

async function drawHooksTelemetryTab(host, isStale) {
  clearAndAppend(host, loadingCard("Loading Hook Simulator & AGY Telemetry..."));
  const [hooksMeta, budgets, sessions, hooksTel] = await Promise.all([
    fetchSoft("/api/v1/control-plane/hooks", { cached: true, ttlMs: 15000 }),
    fetchSoft("/api/v1/agy/budgets", { cached: true, ttlMs: 15000 }),
    fetchSoft("/api/v1/agy/sessions?limit=15", { cached: true, ttlMs: 15000 }),
    fetchSoft("/api/v1/agy/hooks-telemetry?limit=50", { cached: true, ttlMs: 15000 }),
  ]);
  if (isStale()) return;

  const events = Array.isArray(hooksMeta && hooksMeta.events) && hooksMeta.events.length
    ? hooksMeta.events
    : ["PreToolUse", "PostToolUse", "SessionStart", "PreInvocation", "UserPromptSubmit", "Stop"];

  const eventSel = h(
    "select",
    { class: "os-select", "aria-label": "Hook lifecycle event" },
    events.map((ev) => h("option", { value: String(ev), text: String(ev) }))
  );
  const maxCharsInp = h("input", {
    class: "os-input os-mono",
    type: "number",
    min: "256",
    max: String(HOOK_CHAR_LIMIT),
    value: String(HOOK_CHAR_LIMIT),
    style: { width: "110px" },
    "aria-label": "Max hook output characters",
  });
  const failClosedCb = h("input", { type: "checkbox" });
  const payloadTa = h("textarea", {
    class: "os-textarea os-mono",
    rows: "3",
    value: JSON.stringify({ tool: "bash", command: "git status", text: "status check" }, null, 2),
    style: { width: "100%" },
    "aria-label": "Hook event payload JSON",
  });
  const simOut = h("div", { class: "os-stack" });

  const simCard = h("div", { class: "os-card os-stack" }, [
    h("div", { class: "os-card-head" }, [
      h("div", { class: "os-row" }, [
        iconBadge("H", "amber"),
        h("h3", { class: "os-card-title", text: "Live Hook Governance Simulator (<= 8,000 chars)" }),
      ]),
      h("div", { class: "os-row" }, [
        h("span", { class: "os-pill os-pill-ok", text: `Ceiling: ${hooksMeta?.max_chars || HOOK_CHAR_LIMIT} chars` }),
        h("span", { class: "os-pill os-pill-purple", text: `Dynamic Gate-0 Rules: ${hooksMeta?.dynamic_rules_count ?? 0}` }),
      ]),
    ]),
    h(
      "form",
      {
        class: "os-stack",
        onSubmit: async (ev) => {
          ev.preventDefault();
          let payloadObj = {};
          try {
            payloadObj = JSON.parse(payloadTa.value || "{}");
          } catch {
            payloadObj = { text: payloadTa.value };
          }
          clearAndAppend(simOut, loadingCard("Evaluating hook lifecycle policy..."));
          const res = await fetchSoft("/api/v1/control-plane/hooks/simulate", {
            method: "POST",
            body: {
              event: eventSel.value,
              payload: payloadObj,
              max_chars: Math.max(256, Math.min(HOOK_CHAR_LIMIT, parseInt(maxCharsInp.value || "8000", 10))),
              fail_closed: Boolean(failClosedCb.checked),
            },
          });
          if (!res || res.ok === false) {
            clearAndAppend(simOut, errBox("Hook Simulation", res && res._error));
            return;
          }
          const within = Boolean(res.within_ceiling);
          toastMsg("Hook simulated (" + res.serialized_chars + " chars)", within ? "ok" : "warn");
          clearAndAppend(
            simOut,
            h("div", { class: "os-row-between" }, [
              statusPill(within ? "passed" : "warn", within ? "WITHIN 8K CEILING" : "CEILING EXCEEDED"),
              h("span", { class: "os-mono os-muted", text: `${res.serialized_chars} / ${HOOK_CHAR_LIMIT} chars` }),
            ]),
            progressMeter(res.serialized_chars || 0, HOOK_CHAR_LIMIT, "Serialized Hook Output Footprint"),
            renderStructuredData(res.result || res),
            codeBlock(JSON.stringify(res, null, 2), "220px")
          );
        },
      },
      [
        h("div", { class: "os-row" }, [
          eventSel,
          h("label", { class: "os-row" }, [h("span", { class: "os-muted", text: "Max Chars:" }), maxCharsInp]),
          h("label", { class: "os-row", style: { cursor: "pointer" } }, [failClosedCb, h("span", { text: "Fail-Closed" })]),
          h("button", { type: "submit", class: "os-btn os-btn-primary", text: "Simulate Hook" }),
        ]),
        payloadTa,
      ]
    ),
    simOut,
  ]);

  const agyCard = h("div", { class: "os-card os-stack" }, [
    h("div", { class: "os-card-head" }, [
      h("h3", { class: "os-card-title", text: "AGY Budgets, Sessions & Hooks Telemetry" }),
      h("button", {
        type: "button",
        class: "os-btn os-btn-sm",
        text: "Refresh Telemetry",
        onClick: () => {
          invalidateCache("/api/v1/agy/");
          drawHooksTelemetryTab(host, isStale);
        },
      }),
    ]),
    progressMeter(budgets?.total_tokens || 0, AGY_TOKEN_LIMIT, "AGY Context Budget (20k ceiling)"),
    kpiStrip([
      { label: "Total Events", value: hooksTel?.total_events ?? 0, sub: "Kernel: " + (hooksTel?.kernel_backend || "python") },
      { label: "Blocked", value: hooksTel?.blocked_count ?? 0, sub: `RPS: ${hooksTel?.rps ?? 0}` },
      { label: "p50 / p95 ms", value: `${hooksTel?.p50_ms ?? 0} / ${hooksTel?.p95_ms ?? 0}`, sub: `p99: ${hooksTel?.p99_ms ?? 0} ms` },
      { label: "Brain Sessions", value: sessions?.total ?? 0, sub: sessions?.oauth_token_untouched ? "OAuth Untouched" : "Read-Only" },
    ]),
    Array.isArray(sessions?.sessions) && sessions.sessions.length
      ? h("div", { class: "os-table-wrap" }, [
          h("table", { class: "os-table" }, [
            h("thead", null, h("tr", null, [
              h("th", { text: "Session Title" }),
              h("th", { text: "Artifacts" }),
              h("th", { text: "Size" }),
              h("th", { text: "Updated" }),
            ])),
            h(
              "tbody",
              null,
              sessions.sessions.slice(0, 8).map((s) =>
                h("tr", null, [
                  h("td", { text: String(s.title || s.conversation_id) }),
                  h("td", { class: "os-mono", text: String(s.artifacts_count ?? 0) }),
                  h("td", { class: "os-mono", text: `${Number(s.total_bytes || 0).toLocaleString("en-US")} B` }),
                  h("td", { class: "os-muted", text: formatRelativeTime(s.updated_at) }),
                ])
              )
            ),
          ]),
        ])
      : emptyState("No Recent Brain Sessions", "Read-only session directory is empty or unmounted."),
  ]);

  clearAndAppend(host, simCard, agyCard);
}

// =========================================================================
// 2. Forge Repos & Orgs Explorer
// =========================================================================

async function renderForgeReposStudio(ctx) {
  notifyPrivateSurface(false);
  const { container } = ctx;
  clearAndAppend(container, loadingCard("Loading Forge repositories and organizations..."));

  const [reposRes, orgsRes] = await Promise.all([
    fetchSoft("/api/v1/forge/repos", { cached: true, ttlMs: 10000 }),
    fetchSoft("/api/v1/forge/orgs", { cached: true, ttlMs: 10000 }),
  ]);
  if (ctx?.isCancelled?.()) return;

  const repos = Array.isArray(reposRes?.repos) ? reposRes.repos : [];
  const orgs = Array.isArray(orgsRes?.orgs) ? orgsRes.orgs : [];
  const orgSlugs = Array.from(new Set([...orgs.map((o) => String(o.slug || "")), ...repos.map((r) => String(r.org || ""))].filter(Boolean))).sort();

  let q = "";
  let orgFilter = "all";
  let onlyOfs = false;
  const tableHost = h("div");

  function drawRepoTable() {
    const needle = q.trim().toLowerCase();
    const filtered = repos.filter((r) => {
      if (orgFilter !== "all" && String(r.org || "") !== orgFilter) return false;
      if (onlyOfs && !r.has_factory_yaml) return false;
      if (!needle) return true;
      return (String(r.name || "") + " " + String(r.org || "") + " " + String(r.path || "")).toLowerCase().includes(needle);
    });
    if (!filtered.length) {
      clearAndAppend(tableHost, emptyState("No Repositories Matched", "Try clearing filters or registering a repository below."));
      return;
    }
    clearAndAppend(
      tableHost,
      h("div", { class: "os-table-wrap" }, [
        h("table", { class: "os-table" }, [
          h("thead", null, h("tr", null, [
            h("th", { text: "Repository" }),
            h("th", { text: "Organization" }),
            h("th", { text: "Git Status" }),
            h("th", { text: "OFS Spec" }),
            h("th", { text: "Path" }),
          ])),
          h(
            "tbody",
            null,
            filtered.map((r) =>
              h("tr", null, [
                h("td", null, h("strong", { class: "os-mono", text: String(r.name || "") })),
                h("td", null, colorBadge(r.org || "default")),
                h("td", null, r.has_git ? h("span", { class: "os-pill os-pill-ok", text: "Git Repo" }) : h("span", { class: "os-pill os-pill-warn", text: "No Git" })),
                h("td", null, r.has_factory_yaml ? h("span", { class: "os-pill os-pill-accent", text: "factory.yaml" }) : h("span", { class: "os-pill", text: "None" })),
                h("td", { class: "os-muted os-mono", style: { "font-size": "12px" }, text: String(r.path || "-") }),
              ])
            )
          ),
        ]),
      ])
    );
  }

  const repoNameInp = h("input", { class: "os-input", placeholder: "repo-name", required: true });
  const repoOrgInp = h("input", { class: "os-input", placeholder: "org-slug", value: orgSlugs[0] || "tqr-packs-public", required: true });
  const repoPathInp = h("input", { class: "os-input", placeholder: "/path/to/repo (optional)" });
  const repoGitCb = h("input", { type: "checkbox", checked: true });
  const repoOfsCb = h("input", { type: "checkbox", checked: true });

  const registerRepoCard = h("div", { class: "os-card os-stack" }, [
    h("h3", { class: "os-card-title", text: "Register Repository" }),
    h(
      "form",
      {
        class: "os-stack",
        onSubmit: async (ev) => {
          ev.preventDefault();
          const res = await fetchSoft("/api/v1/forge/repos", {
            method: "POST",
            body: {
              name: repoNameInp.value.trim(),
              org: repoOrgInp.value.trim(),
              path: repoPathInp.value.trim(),
              has_git: Boolean(repoGitCb.checked),
              has_factory_yaml: Boolean(repoOfsCb.checked),
            },
          });
          if (res && res.recorded) {
            toastMsg("Repository registered: " + repoNameInp.value.trim(), "ok");
            invalidateCache("/api/v1/forge/");
            await renderForgeReposStudio(ctx);
          } else {
            toastMsg("Register repo failed: " + (res?._error || "error"), "error");
          }
        },
      },
      [
        h("div", { class: "os-grid os-grid-2" }, [repoNameInp, repoOrgInp]),
        repoPathInp,
        h("div", { class: "os-row-between" }, [
          h("div", { class: "os-row" }, [
            h("label", { class: "os-row" }, [repoGitCb, h("span", { text: "Has .git" })]),
            h("label", { class: "os-row" }, [repoOfsCb, h("span", { text: "Has factory.yaml" })]),
          ]),
          h("button", { type: "submit", class: "os-btn os-btn-primary", text: "Save Repository" }),
        ]),
      ]
    ),
  ]);

  const orgSlugInp = h("input", { class: "os-input", placeholder: "org-slug", required: true });
  const orgVisSel = h("select", { class: "os-select" }, [
    h("option", { value: "public", text: "public" }),
    h("option", { value: "private", text: "private" }),
  ]);
  const orgRoleInp = h("input", { class: "os-input", value: "packs", placeholder: "role" });

  const registerOrgCard = h("div", { class: "os-card os-stack" }, [
    h("h3", { class: "os-card-title", text: "Register Organization" }),
    h(
      "form",
      {
        class: "os-stack",
        onSubmit: async (ev) => {
          ev.preventDefault();
          const res = await fetchSoft("/api/v1/forge/orgs", {
            method: "POST",
            body: {
              slug: orgSlugInp.value.trim(),
              visibility: orgVisSel.value,
              role: orgRoleInp.value.trim() || "custom",
            },
          });
          if (res && res.recorded) {
            toastMsg("Organization saved: " + orgSlugInp.value.trim(), "ok");
            invalidateCache("/api/v1/forge/");
            await renderForgeReposStudio(ctx);
          } else {
            toastMsg("Register org failed: " + (res?._error || "error"), "error");
          }
        },
      },
      [
        h("div", { class: "os-grid os-grid-3" }, [orgSlugInp, orgVisSel, orgRoleInp]),
        h("div", { class: "os-row" }, [
          h("button", { type: "submit", class: "os-btn os-btn-primary", text: "Save Organization" }),
        ]),
      ]
    ),
  ]);

  const root = h("div", { class: "os-stack" }, [
    kpiStrip([
      { label: "Repositories", value: repos.length },
      { label: "Organizations", value: orgs.length },
      { label: "Git Tracked", value: repos.filter((r) => r.has_git).length },
      { label: "OFS Certified", value: repos.filter((r) => r.has_factory_yaml).length },
    ]),
    orgs.length
      ? h("div", { class: "os-card os-stack" }, [
          h("h3", { class: "os-card-title", text: "Organizations" }),
          h(
            "div",
            { class: "os-row" },
            orgs.map((o) =>
              h("span", { class: "os-pill" }, [
                h("strong", { text: String(o.slug || "") }),
                " ",
                quarantineBadge(String(o.visibility || "").toLowerCase() === "private"),
              ])
            )
          ),
        ])
      : null,
    h("div", { class: "os-card os-stack" }, [
      h("div", { class: "os-row-between" }, [
        h("div", { class: "os-row", style: { flex: "1" } }, [
          h("input", {
            class: "os-input",
            type: "search",
            placeholder: "Filter repositories...",
            style: { flex: "1", "min-width": "200px" },
            onInput: (e) => {
              q = e.target.value;
              drawRepoTable();
            },
          }),
          h(
            "select",
            {
              class: "os-select",
              onChange: (e) => {
                orgFilter = e.target.value;
                drawRepoTable();
              },
            },
            [
              h("option", { value: "all", text: `All Orgs (${orgSlugs.length})` }),
              ...orgSlugs.map((slug) => h("option", { value: slug, text: slug })),
            ]
          ),
          h("label", { class: "os-row", style: { cursor: "pointer" } }, [
            h("input", {
              type: "checkbox",
              onChange: (e) => {
                onlyOfs = Boolean(e.target.checked);
                drawRepoTable();
              },
            }),
            h("span", { class: "os-muted", text: "OFS Only" }),
          ]),
        ]),
      ]),
      tableHost,
    ]),
    h("div", { class: "os-grid os-grid-2" }, [registerRepoCard, registerOrgCard]),
  ]);

  clearAndAppend(container, root);
  drawRepoTable();
}

// =========================================================================
// 3. AGY Bridge Studio
// =========================================================================

async function renderAgyBridgeStudio(ctx) {
  notifyPrivateSurface(false);
  const { container } = ctx;
  clearAndAppend(container, loadingCard("Loading AGY bidirectional bridge telemetry..."));

  const [status, budgets, sessions, hooksTel] = await Promise.all([
    fetchSoft("/api/v1/agy/status", { cached: true, ttlMs: 10000 }),
    fetchSoft("/api/v1/agy/budgets", { cached: true, ttlMs: 10000 }),
    fetchSoft("/api/v1/agy/sessions?limit=40", { cached: true, ttlMs: 10000 }),
    fetchSoft("/api/v1/agy/hooks-telemetry?limit=100", { cached: true, ttlMs: 10000 }),
  ]);
  if (ctx?.isCancelled?.()) return;

  const totalTok = Number(budgets?.total_tokens || 0);
  const rulesTok = Number(budgets?.rules_tokens || 0);
  const indexTok = Number(budgets?.index_tokens || 0);
  const headroom = Math.max(0, AGY_TOKEN_LIMIT - totalTok);
  const syncOut = h("div", { class: "os-stack" });

  const sessionRows = Array.isArray(sessions?.sessions) ? sessions.sessions : [];
  let sessionFilter = "";
  const sessionHost = h("div");

  function drawSessions() {
    const q = sessionFilter.trim().toLowerCase();
    const list = sessionRows.filter((s) => !q || (String(s.title || "") + " " + String(s.conversation_id || "")).toLowerCase().includes(q));
    if (!list.length) {
      clearAndAppend(sessionHost, emptyState("No Sessions Found", "No read-only brain sessions matched your filter."));
      return;
    }
    clearAndAppend(
      sessionHost,
      h("div", { class: "os-table-wrap" }, [
        h("table", { class: "os-table" }, [
          h("thead", null, h("tr", null, [
            h("th", { text: "Title" }),
            h("th", { text: "Conversation ID" }),
            h("th", { text: "Artifacts" }),
            h("th", { text: "Plan" }),
            h("th", { text: "Bytes" }),
            h("th", { text: "Updated" }),
          ])),
          h(
            "tbody",
            null,
            list.map((s) =>
              h("tr", null, [
                h("td", { text: String(s.title || s.conversation_id) }),
                h("td", { class: "os-mono os-muted", style: { "font-size": "11px" }, text: String(s.conversation_id || "") }),
                h("td", { class: "os-mono", text: String(s.artifacts_count ?? 0) }),
                h("td", null, s.has_plan_summary ? h("span", { class: "os-pill os-pill-ok", text: "Plan" }) : h("span", { class: "os-pill", text: "-" })),
                h("td", { class: "os-mono", text: Number(s.total_bytes || 0).toLocaleString("en-US") }),
                h("td", { class: "os-muted", text: formatRelativeTime(s.updated_at) }),
              ])
            )
          ),
        ]),
      ])
    );
  }

  const root = h("div", { class: "os-stack" }, [
    kpiStrip([
      {
        label: "AGY CLI",
        value: status?.agy_cli_available ? "Available" : "Offline",
        badge: statusPill(status?.agy_cli_available ? "online" : "warn"),
      },
      {
        label: "Plugin Staged",
        value: status?.plugin_staged ? "Staged" : "Pending",
        sub: `Packs: ${status?.packs_loaded ?? 0}`,
      },
      {
        label: "Hooks Ceiling",
        value: `${status?.hooks_chars ?? 0} ch`,
        badge: statusPill(status?.hooks_within_ceiling !== false ? "ok" : "warn"),
      },
      {
        label: "Brain Sessions",
        value: sessions?.total ?? status?.brain_sessions_count ?? 0,
        sub: "OAuth Untouched",
      },
      {
        label: "Token Usage",
        value: formatTokens(totalTok),
        sub: `Overflow: ${budgets?.overflow_catalog_count ?? 0}`,
      },
    ]),
    h("div", { class: "os-card os-stack" }, [
      h("div", { class: "os-card-head" }, [
        h("h3", { class: "os-card-title", text: "20,000-Token Budget Meter & Projection" }),
        h("button", {
          type: "button",
          class: "os-btn os-btn-primary os-btn-sm",
          text: "Run Dry-Run Sync",
          onClick: async () => {
            clearAndAppend(syncOut, loadingCard("Running dry-run tqr -> agy projection..."));
            const res = await fetchSoft("/api/v1/agy/sync", {
              method: "POST",
              body: { dry_run: true, apply_live_hosts: false },
            });
            if (res && res.ok) {
              toastMsg("AGY dry-run sync completed", "ok");
              clearAndAppend(syncOut, renderStructuredData(res));
            } else {
              clearAndAppend(syncOut, errBox("AGY Sync", res?._error));
            }
          },
        }),
      ]),
      progressMeter(totalTok, AGY_TOKEN_LIMIT, "Rules + Index Customization Tokens"),
      segmentedMeter(
        [
          { value: rulesTok, tone: "blue", label: "Rules: " + rulesTok },
          { value: indexTok, tone: "purple", label: "Index: " + indexTok },
          { value: headroom, tone: "track", label: "Headroom: " + headroom },
        ],
        { height: 12, ariaLabel: "AGY 20k token budget" }
      ),
      h("div", { class: "os-row" }, [
        h("span", { class: "os-pill os-pill-blue", text: "Rules: " + formatTokens(rulesTok) }),
        h("span", { class: "os-pill os-pill-purple", text: "Index: " + formatTokens(indexTok) }),
        h("span", { class: "os-pill os-pill-ok", text: "Headroom: " + formatTokens(headroom) }),
        h("span", { class: "os-pill", text: `MCP Name Limit <= ${budgets?.mcp_tool_name_limit || 64}` }),
      ]),
      syncOut,
    ]),
    h("div", { class: "os-card os-stack" }, [
      h("div", { class: "os-row-between" }, [
        h("h3", { class: "os-card-title", text: `Read-Only Brain Sessions (${sessionRows.length})` }),
        h("input", {
          class: "os-input",
          type: "search",
          placeholder: "Filter sessions...",
          onInput: (e) => {
            sessionFilter = e.target.value;
            drawSessions();
          },
        }),
      ]),
      sessionHost,
    ]),
    h("div", { class: "os-card os-stack" }, [
      h("div", { class: "os-card-head" }, [
        h("h3", { class: "os-card-title", text: "Hooks Telemetry Rollup" }),
        statusPill("ok", String(hooksTel?.kernel_backend || "python")),
      ]),
      renderStructuredData({
        total_events: hooksTel?.total_events ?? 0,
        blocked_count: hooksTel?.blocked_count ?? 0,
        rps: hooksTel?.rps ?? 0,
        p50_ms: hooksTel?.p50_ms ?? 0,
        p95_ms: hooksTel?.p95_ms ?? 0,
        p99_ms: hooksTel?.p99_ms ?? 0,
        by_event: hooksTel?.by_event || {},
      }),
    ]),
  ]);

  clearAndAppend(container, root);
  drawSessions();
}

// =========================================================================
// 4. Factory Conveyor, Kanban, Work Orders, Andon & OFS Validator
// =========================================================================

async function renderFactoryKanbanStudio(ctx) {
  notifyPrivateSurface(false);
  const { container, view } = ctx;
  const ctrl = createTabController(ctx);
  clearAndAppend(container, loadingCard("Loading 7-Stage Factory Conveyor, Kanban & Andon telemetry..."));

  const [conv, kb, procs, linesRes, ordersRes, andonRes] = await Promise.all([
    fetchSoft(API_BASE + "/conveyor", { cached: true, ttlMs: 10000 }),
    fetchSoft(API_BASE + "/kanban", { cached: true, ttlMs: 10000 }),
    fetchSoft(API_BASE + "/processes", { cached: true, ttlMs: 10000 }),
    fetchSoft("/api/v1/factory/lines", { cached: true, ttlMs: 10000 }),
    fetchSoft("/api/v1/factory/work-orders", { cached: true, ttlMs: 10000 }),
    fetchSoft("/api/v1/factory/andon", { cached: true, ttlMs: 10000 }),
  ]);
  if (ctx?.isCancelled?.()) return;

  const stages = Array.isArray(conv?.stages) ? conv.stages : ["intake", "spec", "qloom-wave", "implement", "holdout-qa", "doc-publish", "release"];
  const lanes = Array.isArray(kb?.kanban_lanes) ? kb.kanban_lanes : [];
  const procList = Array.isArray(procs?.processes) ? procs.processes : [];
  const lines = Array.isArray(linesRes?.lines) ? linesRes.lines : [];
  const orders = Array.isArray(ordersRes?.work_orders) ? ordersRes.work_orders : [];
  const holds = Array.isArray(andonRes?.holds) ? andonRes.holds : [];

  const reqTab = ctx.params && ctx.params.get ? ctx.params.get("tab") : "";
  let activeTab = ["kanban", "orders", "ofs"].includes(reqTab) ? reqTab : "kanban";
  const tabHost = h("div");
  const bodyHost = h("div", { class: "os-stack" });

  const tabs = [
    { id: "kanban", label: "Conveyor & 7-Lane Kanban" },
    { id: "orders", label: `Work Orders (${orders.length}) & Andon (${holds.length})` },
    { id: "ofs", label: `Factory Lines (${lines.length}) & OFS Validator` },
  ];

  const root = h("div", { class: "os-stack" }, [
    kpiStrip([
      { label: "Conveyor", value: "v" + (conv?.conveyor_version || "2.3.0"), sub: `${stages.length} Stages` },
      { label: "Factory Lines", value: lines.length },
      { label: "Processes", value: procList.length },
      { label: "Work Orders", value: orders.length },
      {
        label: "Active Andon Holds",
        value: andonRes?.active_count ?? holds.filter((x) => x.status === "active").length,
        badge: statusPill((andonRes?.active_count || 0) > 0 ? "warn" : "ok"),
      },
    ]),
    tabHost,
    bodyHost,
  ]);
  clearAndAppend(container, root);

  function renderSubTab(tabId) {
    activeTab = tabId;
    clearAndAppend(tabHost, renderTabBar(tabs, activeTab, (next) => renderSubTab(next)));
    ctrl.run(() => {
      if (tabId === "kanban") {
        const stepper = h("div", { class: "os-card os-stack" }, [
          h("div", { class: "os-card-head" }, [
            h("h3", { class: "os-card-title", text: "7-Stage Release Conveyor Pipeline" }),
            h("span", { class: "os-pill os-pill-ok", text: "Bernstein Disjoint" }),
          ]),
          h(
            "div",
            { class: "os-stepper" },
            stages.map((st, idx) =>
              h("div", { class: "os-step os-step-active" }, [
                h("span", { class: "os-step-num", text: `0${idx + 1}` }),
                h("strong", { text: humanizeToken(st) }),
              ])
            )
          ),
        ]);

        const laneGrid = h(
          "div",
          {
            class: "os-grid",
            style: { "grid-template-columns": "repeat(auto-fit, minmax(185px, 1fr))" },
          },
          lanes.map((ln) =>
            h("div", { class: "os-card os-stack", style: { gap: "8px", padding: "var(--os-sp-3)" } }, [
              h("div", { class: "os-row-between" }, [
                h("strong", { text: humanizeToken(ln.stage || ln.id) }),
                h("span", {
                  class: ln.over_wip ? "os-pill os-pill-err" : "os-pill os-pill-accent",
                  text: `${ln.count ?? (ln.items || []).length} / WIP ${ln.wip_limit ?? "-"}`,
                }),
              ]),
              ...(Array.isArray(ln.items) && ln.items.length
                ? ln.items.map((item) =>
                    h("div", { class: "os-kv-item os-stack", style: { gap: "4px" } }, [
                      h("strong", { style: { "font-size": "12px" }, text: String(item.name || item.process_id) }),
                      h("div", { class: "os-row-between" }, [
                        statusPill(item.status || "running"),
                        h("span", { class: "os-muted os-mono", style: { "font-size": "11px" }, text: String(item.owner || "") }),
                      ]),
                    ])
                  )
                : [h("span", { class: "os-muted", style: { "font-size": "12px" }, text: "Lane clear" })]),
            ])
          )
        );

        const procSel = h(
          "select",
          { class: "os-select" },
          (procList.length ? procList : [{ process_id: "proc-factory-conveyor", name: "Factory Conveyor" }]).map((p) =>
            h("option", { value: String(p.process_id), text: `${p.process_id} (${p.stage})` })
          )
        );
        const stageSel = h(
          "select",
          { class: "os-select" },
          stages.map((s) => h("option", { value: String(s), text: String(s) }))
        );
        const statusSel = h("select", { class: "os-select" }, [
          h("option", { value: "running", text: "running" }),
          h("option", { value: "ready", text: "ready" }),
          h("option", { value: "paused", text: "paused" }),
          h("option", { value: "completed", text: "completed" }),
        ]);

        const flowCard = h("div", { class: "os-card os-stack" }, [
          h("h3", { class: "os-card-title", text: "Advance Conveyor Process Flow" }),
          h(
            "form",
            {
              class: "os-row",
              onSubmit: async (ev) => {
                ev.preventDefault();
                const res = await fetchSoft(API_BASE + "/flows", {
                  method: "POST",
                  body: { process_id: procSel.value, stage: stageSel.value, status: statusSel.value },
                });
                if (res && res.status === "ok") {
                  toastMsg("Flow moved to " + stageSel.value, "ok");
                  invalidateCache(API_BASE);
                  await renderFactoryKanbanStudio(ctx);
                } else {
                  toastMsg("Flow update failed", "error");
                }
              },
            },
            [
              procSel,
              stageSel,
              statusSel,
              h("button", { type: "submit", class: "os-btn os-btn-primary", text: "Advance Flow" }),
            ]
          ),
        ]);

        clearAndAppend(bodyHost, stepper, laneGrid, flowCard);
      } else if (tabId === "orders") {
        const woTitle = h("input", { class: "os-input", placeholder: "Work order title", required: true });
        const woStage = h("select", { class: "os-select" }, stages.map((s) => h("option", { value: s, text: s })));
        const woOwner = h("input", { class: "os-input", value: "factory", placeholder: "Owner" });

        const woCard = h("div", { class: "os-card os-stack" }, [
          h("h3", { class: "os-card-title", text: `Work Orders (${orders.length})` }),
          h(
            "form",
            {
              class: "os-row",
              onSubmit: async (ev) => {
                ev.preventDefault();
                const res = await fetchSoft("/api/v1/factory/work-orders", {
                  method: "POST",
                  body: { title: woTitle.value.trim(), stage: woStage.value, status: "queued", owner: woOwner.value.trim() || "factory" },
                });
                if (res && res.recorded) {
                  toastMsg("Work order created", "ok");
                  invalidateCache("/api/v1/factory/");
                  await renderFactoryKanbanStudio(ctx);
                } else {
                  toastMsg("Work order failed: " + (res?._error || "error"), "error");
                }
              },
            },
            [woTitle, woStage, woOwner, h("button", { type: "submit", class: "os-btn os-btn-primary", text: "Create Work Order" })]
          ),
          orders.length
            ? h("div", { class: "os-table-wrap" }, [
                h("table", { class: "os-table" }, [
                  h("thead", null, h("tr", null, [
                    h("th", { text: "ID" }),
                    h("th", { text: "Title" }),
                    h("th", { text: "Stage" }),
                    h("th", { text: "Status" }),
                    h("th", { text: "Owner" }),
                  ])),
                  h(
                    "tbody",
                    null,
                    orders.map((o) =>
                      h("tr", null, [
                        h("td", { class: "os-mono", text: String(o.order_id || o.id || "") }),
                        h("td", { text: String(o.title || "") }),
                        h("td", null, colorBadge(o.stage || "intake")),
                        h("td", null, statusPill(o.status || "queued")),
                        h("td", { class: "os-muted", text: String(o.owner || "") }),
                      ])
                    )
                  ),
                ]),
              ])
            : emptyState("No Work Orders", "Create a work order above to track factory progress."),
        ]);

        const andonStage = h("select", { class: "os-select" }, stages.map((s) => h("option", { value: s, text: s })));
        const andonSev = h("select", { class: "os-select" }, ["low", "medium", "high", "critical"].map((s) => h("option", { value: s, text: s })));
        const andonReason = h("input", { class: "os-input", placeholder: "Andon hold reason...", style: { flex: "1", "min-width": "200px" }, required: true });

        const andonCard = h("div", { class: "os-card os-stack" }, [
          h("h3", { class: "os-card-title", text: `Andon Quarantine Holds (${holds.length})` }),
          h(
            "form",
            {
              class: "os-row",
              onSubmit: async (ev) => {
                ev.preventDefault();
                const res = await fetchSoft("/api/v1/factory/andon", {
                  method: "POST",
                  body: { stage: andonStage.value, severity: andonSev.value, reason: andonReason.value.trim(), status: "active" },
                });
                if (res && res.recorded) {
                  toastMsg("Andon hold recorded", "warn");
                  invalidateCache("/api/v1/factory/");
                  await renderFactoryKanbanStudio(ctx);
                } else {
                  toastMsg("Andon hold failed: " + (res?._error || "error"), "error");
                }
              },
            },
            [andonStage, andonSev, andonReason, h("button", { type: "submit", class: "os-btn os-btn-warn", text: "Pull Andon Cord" })]
          ),
          holds.length
            ? h("div", { class: "os-table-wrap" }, [
                h("table", { class: "os-table" }, [
                  h("thead", null, h("tr", null, [
                    h("th", { text: "Hold ID" }),
                    h("th", { text: "Stage" }),
                    h("th", { text: "Severity" }),
                    h("th", { text: "Status" }),
                    h("th", { text: "Reason" }),
                  ])),
                  h(
                    "tbody",
                    null,
                    holds.map((hd) =>
                      h("tr", null, [
                        h("td", { class: "os-mono", text: String(hd.hold_id || hd.id || "") }),
                        h("td", null, colorBadge(hd.stage || "")),
                        h("td", null, statusPill(hd.severity === "critical" || hd.severity === "high" ? "failed" : "warn", String(hd.severity || "high"))),
                        h("td", null, statusPill(hd.status === "resolved" ? "ok" : "warn", String(hd.status || "active"))),
                        h("td", { text: String(hd.reason || "") }),
                      ])
                    )
                  ),
                ]),
              ])
            : emptyState("Andon Line Clear", "Zero active quarantine holds."),
        ]);

        clearAndAppend(bodyHost, woCard, andonCard);
      } else {
        const sampleOfs = [
          "apiVersion: ofs/v1",
          "kind: SoftwareFactory",
          "metadata:",
          "  name: sample-service",
          "  wire_protocol: harness-pack/v1.1",
          "  private_quarantined: false",
          "  allow_public_release: true",
          "spec:",
          "  stages:",
          "    - intake",
          "    - spec",
          "    - implement",
          "    - holdout-qa",
          "    - release",
        ].join("\n");
        const yamlTa = h("textarea", { class: "os-textarea os-mono", rows: "10", value: sampleOfs, style: { width: "100%" } });
        const valOut = h("div", { class: "os-stack" });

        const ofsCard = h("div", { class: "os-card os-stack" }, [
          h("h3", { class: "os-card-title", text: "OFS factory.yaml Validator" }),
          yamlTa,
          h("div", { class: "os-row" }, [
            h("button", {
              type: "button",
              class: "os-btn os-btn-primary",
              text: "Validate OFS YAML",
              onClick: async () => {
                clearAndAppend(valOut, loadingCard("Validating Open Factory Spec..."));
                const res = await fetchSoft("/api/v1/factory/ofs/validate", {
                  method: "POST",
                  body: { yaml_text: yamlTa.value },
                });
                if (!res || (res.ok === false && res._error)) {
                  clearAndAppend(valOut, errBox("OFS Validation Error", res._error));
                  return;
                }
                const valid = Boolean(res.valid);
                toastMsg(valid ? "OFS YAML valid" : "OFS YAML has validation errors", valid ? "ok" : "warn");
                clearAndAppend(
                  valOut,
                  statusPill(valid ? "valid" : "failed", valid ? "OFS VALID" : "OFS INVALID"),
                  renderStructuredData(res)
                );
              },
            }),
          ]),
          valOut,
        ]);

        const linesCard = h("div", { class: "os-card os-stack" }, [
          h("h3", { class: "os-card-title", text: `Registered Factory Lines (${lines.length})` }),
          lines.length
            ? h("div", { class: "os-table-wrap" }, [
                h("table", { class: "os-table" }, [
                  h("thead", null, h("tr", null, [
                    h("th", { text: "Line Name" }),
                    h("th", { text: "Source / Pack" }),
                    h("th", { text: "OFS Version" }),
                    h("th", { text: "Boundary" }),
                  ])),
                  h(
                    "tbody",
                    null,
                    lines.map((ln) =>
                      h("tr", null, [
                        h("td", null, h("strong", { class: "os-mono", text: String(ln.name || ln.line_id || "") })),
                        h("td", null, colorBadge(ln.pack || ln.source || "core")),
                        h("td", { class: "os-mono", text: String(ln.ofs_version || ln.api_version || "ofs/v1") }),
                        h("td", null, quarantineBadge(Boolean(ln.private_quarantined))),
                      ])
                    )
                  ),
                ]),
              ])
            : emptyState("No Factory Lines", "No OFS production lines discovered."),
        ]);

        clearAndAppend(bodyHost, linesCard, ofsCard);
      }
    });
  }

  renderSubTab(activeTab);
}

// =========================================================================
// 5. Enterprise Hub (Governance Board, Issues & Hash-Chained Ledger)
// =========================================================================

async function renderEnterpriseHubStudio(ctx) {
  notifyPrivateSurface(false);
  const { container } = ctx;
  clearAndAppend(container, loadingCard("Loading Enterprise Hub governance, issues & ledger..."));

  const [hubStatus, issuesRes, ledgerRes] = await Promise.all([
    fetchSoft("/api/v1/packs/battery-enterprise-hub/status", { cached: true, ttlMs: 10000 }),
    fetchSoft("/api/v1/enterprise/issues", { cached: true, ttlMs: 10000 }),
    fetchSoft("/api/v1/enterprise/ledger?limit=100", { cached: true, ttlMs: 10000 }),
  ]);
  if (ctx?.isCancelled?.()) return;

  const issues = Array.isArray(issuesRes?.issues) ? issuesRes.issues : [];
  const entries = Array.isArray(ledgerRes?.entries) ? ledgerRes.entries : [];
  const boards = Array.isArray(hubStatus?.boards) ? hubStatus.boards : [];
  const councils = Array.isArray(hubStatus?.councils) ? hubStatus.councils : [];
  const inbox = Array.isArray(hubStatus?.inbox) ? hubStatus.inbox : [];

  const issueTitle = h("input", { class: "os-input", placeholder: "Governance issue title", style: { flex: "1", "min-width": "200px" }, required: true });
  const issuePrio = h("select", { class: "os-select" }, ["low", "medium", "high", "critical"].map((p) => h("option", { value: p, text: p })));
  const issueGuild = h("input", { class: "os-input", value: "engineering", placeholder: "guild" });

  const ledAcct = h("input", { class: "os-input", placeholder: "account (e.g. ops:compute)", required: true });
  const ledKind = h("select", { class: "os-select" }, ["credit", "debit", "adjustment", "genesis"].map((k) => h("option", { value: k, text: k })));
  const ledCents = h("input", { class: "os-input os-mono", type: "number", value: "1000", placeholder: "amount_cents" });
  const ledMemo = h("input", { class: "os-input", placeholder: "memo", style: { flex: "1" } });

  const root = h("div", { class: "os-stack" }, [
    kpiStrip([
      { label: "Boards", value: hubStatus?.boards_count ?? boards.length },
      { label: "Councils", value: hubStatus?.councils_count ?? councils.length },
      { label: "Inbox Pending", value: hubStatus?.inbox_pending ?? inbox.filter((i) => i.state === "pending").length },
      { label: "Issues", value: issues.length },
      { label: "Ledger Entries", value: entries.length },
      {
        label: "Author != Verifier",
        value: hubStatus?.author_verifier_enforced !== false ? "Enforced" : "Off",
        badge: statusPill("ok"),
      },
    ]),
    boards.length || councils.length || inbox.length
      ? h("div", { class: "os-grid os-grid-3" }, [
          h("div", { class: "os-card os-stack" }, [
            h("h3", { class: "os-card-title", text: "Governance Boards" }),
            ...boards.map((b) =>
              h("div", { class: "os-kv-item os-stack", style: { gap: "4px" } }, [
                h("div", { class: "os-row-between" }, [h("strong", { text: String(b.title || b.id) }), statusPill(b.status || "active")]),
                h("span", { class: "os-muted", style: { "font-size": "12px" }, text: `${humanizeToken(b.door_policy)} | Quorum ${b.quorum}` }),
              ])
            ),
          ]),
          h("div", { class: "os-card os-stack" }, [
            h("h3", { class: "os-card-title", text: "Veto Councils" }),
            ...councils.map((c) =>
              h("div", { class: "os-kv-item os-stack", style: { gap: "4px" } }, [
                h("div", { class: "os-row-between" }, [h("strong", { text: String(c.title || c.id) }), statusPill(c.status || "ready")]),
                h("span", { class: "os-muted", style: { "font-size": "12px" }, text: c.veto_authority ? "Veto Authority Active" : "Advisory" }),
              ])
            ),
          ]),
          h("div", { class: "os-card os-stack" }, [
            h("h3", { class: "os-card-title", text: "Approval Inbox" }),
            ...inbox.map((item) =>
              h("div", { class: "os-kv-item os-stack", style: { gap: "4px" } }, [
                h("strong", { style: { "font-size": "12px" }, text: String(item.title || item.id) }),
                h("div", { class: "os-row-between" }, [
                  statusPill(item.state || "open"),
                  h("span", { class: "os-pill", text: humanizeToken(item.door_type || "two_way_door") }),
                ]),
              ])
            ),
          ]),
        ])
      : null,
    h("div", { class: "os-card os-stack" }, [
      h("h3", { class: "os-card-title", text: `Enterprise Governance Issues (${issues.length})` }),
      h(
        "form",
        {
          class: "os-row",
          onSubmit: async (ev) => {
            ev.preventDefault();
            const res = await fetchSoft("/api/v1/enterprise/issues", {
              method: "POST",
              body: { title: issueTitle.value.trim(), priority: issuePrio.value, guild: issueGuild.value.trim() || "engineering", status: "open" },
            });
            if (res && res.recorded) {
              toastMsg("Enterprise issue created", "ok");
              invalidateCache("/api/v1/enterprise/");
              await renderEnterpriseHubStudio(ctx);
            } else {
              toastMsg("Issue creation failed: " + (res?._error || "error"), "error");
            }
          },
        },
        [issueTitle, issuePrio, issueGuild, h("button", { type: "submit", class: "os-btn os-btn-primary", text: "Create Issue" })]
      ),
      issues.length
        ? h("div", { class: "os-table-wrap" }, [
            h("table", { class: "os-table" }, [
              h("thead", null, h("tr", null, [
                h("th", { text: "ID" }),
                h("th", { text: "Title" }),
                h("th", { text: "Status" }),
                h("th", { text: "Priority" }),
                h("th", { text: "Guild" }),
              ])),
              h(
                "tbody",
                null,
                issues.map((it) =>
                  h("tr", null, [
                    h("td", { class: "os-mono", text: String(it.issue_id || it.id || "") }),
                    h("td", { text: String(it.title || "") }),
                    h("td", null, statusPill(it.status || "open")),
                    h("td", null, colorBadge(it.priority || "medium")),
                    h("td", { class: "os-muted", text: String(it.guild || "") }),
                  ])
                )
              ),
            ]),
          ])
        : emptyState("No Enterprise Issues", "Log a governance issue above."),
    ]),
    h("div", { class: "os-card os-stack" }, [
      h("h3", { class: "os-card-title", text: `Hash-Chained Ledger (${entries.length})` }),
      h(
        "form",
        {
          class: "os-row",
          onSubmit: async (ev) => {
            ev.preventDefault();
            const res = await fetchSoft("/api/v1/enterprise/ledger", {
              method: "POST",
              body: {
                account: ledAcct.value.trim(),
                kind: ledKind.value,
                amount_cents: parseInt(ledCents.value || "0", 10),
                currency: "USD",
                memo: ledMemo.value.trim(),
              },
            });
            if (res && res.recorded) {
              toastMsg("Ledger entry appended", "ok");
              invalidateCache("/api/v1/enterprise/");
              await renderEnterpriseHubStudio(ctx);
            } else {
              toastMsg("Ledger append failed: " + (res?._error || "error"), "error");
            }
          },
        },
        [ledAcct, ledKind, ledCents, ledMemo, h("button", { type: "submit", class: "os-btn os-btn-primary", text: "Append Entry" })]
      ),
      entries.length
        ? h("div", { class: "os-table-wrap" }, [
            h("table", { class: "os-table" }, [
              h("thead", null, h("tr", null, [
                h("th", { text: "Entry ID" }),
                h("th", { text: "Account" }),
                h("th", { text: "Kind" }),
                h("th", { text: "Amount" }),
                h("th", { text: "Memo" }),
                h("th", { text: "Chain Hash" }),
              ])),
              h(
                "tbody",
                null,
                entries.map((en) =>
                  h("tr", null, [
                    h("td", { class: "os-mono", text: String(en.entry_id || en.id || "") }),
                    h("td", { class: "os-mono", text: String(en.account || "") }),
                    h("td", null, colorBadge(en.kind || "credit")),
                    h("td", { class: "os-mono", text: `${(Number(en.amount_cents || 0) / 100).toFixed(2)} ${en.currency || "USD"}` }),
                    h("td", { text: String(en.memo || "-") }),
                    h("td", { class: "os-mono os-muted", style: { "font-size": "11px" }, text: String(en.entry_hash || en.hash || "-").slice(0, 14) }),
                  ])
                )
              ),
            ]),
          ])
        : emptyState("Empty Ledger", "Append a double-entry governance record above."),
    ]),
  ]);

  clearAndAppend(container, root);
}

// =========================================================================
// 6. Workforce & 156-Agent Roster (Bernstein Pods + Agent 360 Drawer)
// =========================================================================

async function renderWorkforceStudio(ctx) {
  notifyPrivateSurface(false);
  const { container } = ctx;
  clearAndAppend(container, loadingCard("Loading Bernstein pod topology and agent roster..."));

  const [summary, wfCap, cat] = await Promise.all([
    fetchSoft("/api/v1/os/workforce/summary", { cached: true, ttlMs: 15000 }),
    fetchSoft(API_BASE + "/workforce", { cached: true, ttlMs: 15000 }),
    fetchSoft(API_BASE + "/catalog?kind=agents", { cached: true, ttlMs: 15000 }),
  ]);
  if (ctx?.isCancelled?.()) return;

  const pods = Array.isArray(summary?.pods) ? summary.pods : [];
  const agents = Array.isArray(cat?.agents) ? cat.agents : [];
  const packs = Array.from(new Set(agents.map((a) => String(a.pack || "core")))).sort();

  let q = "";
  let packFilter = "all";
  const grid = h("div", { class: "os-repo-grid" });

  function drawAgents() {
    const needle = q.trim().toLowerCase();
    const list = agents.filter((a) => {
      if (packFilter !== "all" && String(a.pack || "core") !== packFilter) return false;
      if (!needle) return true;
      return (String(a.agent_id || "") + " " + String(a.pack || "") + " " + String(a.role || "") + " " + String(a.description || "")).toLowerCase().includes(needle);
    });
    if (!list.length) {
      clearAndAppend(grid, emptyState("No Agents Matched", "Adjust pack filter or search terms."));
      return;
    }
    clearAndAppend(
      grid,
      ...list.map((a) =>
        h(
          "div",
          {
            class: "os-repo-card",
            role: "button",
            tabindex: "0",
            style: { cursor: "pointer" },
            onClick: () => openAgentDrawer(a),
            onKeydown: (ev) => {
              if (ev.key === "Enter" || ev.key === " ") {
                ev.preventDefault();
                openAgentDrawer(a);
              }
            },
          },
          [
            h("div", { class: "os-row-between" }, [
              colorBadge(a.pack || "core"),
              a.read_only ? h("span", { class: "os-pill os-pill-ok", text: "RO" }) : h("span", { class: "os-pill os-pill-purple", text: String(a.model_tier || "std") }),
            ]),
            h("strong", { class: "os-mono", style: { color: "var(--os-heading)" }, text: String(a.agent_id || a.id || "") }),
            h("span", { class: "os-muted", style: { "font-size": "12px" }, text: String(a.role || a.description || "Agent persona").slice(0, 100) }),
          ]
        )
      )
    );
  }

  const root = h("div", { class: "os-stack" }, [
    kpiStrip([
      { label: "Orchestration", value: humanizeToken(summary?.orchestration_mode || "bernstein-disjoint") },
      { label: "Active Pods", value: summary?.pods_count ?? wfCap?.pods_total ?? 6 },
      { label: "Registered Agents", value: summary?.total_agents ?? agents.length },
      { label: "Capacity", value: wfCap?.agent_capacity_total ?? 156, sub: `Max Span: ${wfCap?.max_span_of_control ?? 7}` },
      { label: "MCP Tools", value: summary?.mcp_tools_available ?? 0 },
    ]),
    pods.length
      ? h("div", { class: "os-card os-stack" }, [
          h("h3", { class: "os-card-title", text: `Bernstein-Disjoint Pods (${pods.length})` }),
          h(
            "div",
            { class: "os-bus-grid" },
            pods.map((pod) => {
              const priv = String(pod.tier || "").toLowerCase() === "private";
              return h("div", { class: priv ? "os-bus-card os-quarantine-card" : "os-bus-card" }, [
                h("div", { class: "os-bus-card-head" }, [
                  h("span", { class: "os-bus-card-title os-mono", text: String(pod.pod_id || pod.pack) }),
                  quarantineBadge(priv),
                ]),
                h("div", { class: "os-row" }, [
                  colorBadge(pod.tier || "public"),
                  h("span", { class: "os-pill", text: `${pod.agent_count ?? 0} agents` }),
                  h("span", { class: "os-pill os-pill-ok", text: `${pod.read_only_count ?? 0} RO` }),
                ]),
              ]);
            })
          ),
        ])
      : null,
    h("div", { class: "os-card os-stack" }, [
      h("div", { class: "os-row-between" }, [
        h("h3", { class: "os-card-title", text: `Agent Roster (${agents.length})` }),
        h("div", { class: "os-row" }, [
          h(
            "select",
            {
              class: "os-select",
              onChange: (e) => {
                packFilter = e.target.value;
                drawAgents();
              },
            },
            [
              h("option", { value: "all", text: `All Packs (${packs.length})` }),
              ...packs.map((pk) => h("option", { value: pk, text: pk })),
            ]
          ),
          h("input", {
            class: "os-input",
            type: "search",
            placeholder: "Search agents by id or role...",
            style: { "min-width": "220px" },
            onInput: (e) => {
              q = e.target.value;
              drawAgents();
            },
          }),
        ]),
      ]),
      grid,
    ]),
  ]);

  clearAndAppend(container, root);
  drawAgents();
}

// =========================================================================
// 7. Knowledge Palace (Wings, Tunnels & Interactive PPR Traversal)
// =========================================================================

async function renderPalaceStudio(ctx) {
  notifyPrivateSurface(false);
  const { container } = ctx;
  clearAndAppend(container, loadingCard("Loading Knowledge Palace wings and tunnels..."));

  const [wingsRes, tunnelsRes] = await Promise.all([
    fetchSoft("/api/v1/palace/wings", { cached: true, ttlMs: 15000 }),
    fetchSoft("/api/v1/palace/tunnels", { cached: true, ttlMs: 15000 }),
  ]);
  if (ctx?.isCancelled?.()) return;

  const wings = Array.isArray(wingsRes?.wings) ? wingsRes.wings : [];
  const tunnels = Array.isArray(tunnelsRes?.tunnels) ? tunnelsRes.tunnels : [];
  const wingIds = wings.map((w) => String(w.wing || w.id || w.name || "")).filter(Boolean);

  const seedSel = h(
    "select",
    { class: "os-select", "aria-label": "Seed wing" },
    (wingIds.length ? wingIds : ["okf"]).map((wid) => h("option", { value: wid, text: wid }))
  );
  const alphaInp = h("input", { class: "os-input os-mono", type: "number", step: "0.05", min: "0.05", max: "0.95", value: "0.85", style: { width: "86px" } });
  const iterInp = h("input", { class: "os-input os-mono", type: "number", min: "1", max: "200", value: "25", style: { width: "80px" } });
  const topKInp = h("input", { class: "os-input os-mono", type: "number", min: "1", max: "50", value: "10", style: { width: "74px" } });
  const pprHost = h("div", { class: "os-stack" });

  async function runPpr() {
    clearAndAppend(pprHost, loadingCard("Computing Personalized PageRank from " + seedSel.value + "..."));
    const res = await fetchSoft("/api/v1/palace/traverse", {
      method: "POST",
      body: {
        seed_wing: seedSel.value,
        alpha: parseFloat(alphaInp.value || "0.85"),
        iterations: parseInt(iterInp.value || "25", 10),
        top_k: parseInt(topKInp.value || "10", 10),
      },
    });
    if (!res || res.ok === false) {
      clearAndAppend(pprHost, errBox("PPR Traversal", res?._error));
      return;
    }
    const ranked = Array.isArray(res.ranked_wings)
      ? res.ranked_wings
      : Array.isArray(res.ranked)
        ? res.ranked
        : Array.isArray(res.scores)
          ? res.scores
          : [];
    if (!ranked.length) {
      clearAndAppend(pprHost, renderStructuredData(res));
      return;
    }
    const maxScore = Math.max(0.0001, ...ranked.map((r) => Number(r.score || 0)));
    clearAndAppend(
      pprHost,
      h("div", { class: "os-table-wrap" }, [
        h("table", { class: "os-table" }, [
          h("thead", null, h("tr", null, [
            h("th", { text: "Rank" }),
            h("th", { text: "Wing" }),
            h("th", { text: "PPR Score" }),
            h("th", { text: "Affinity" }),
          ])),
          h(
            "tbody",
            null,
            ranked.map((r, idx) => {
              const sc = Number(r.score || 0);
              const pct = Math.min(100, Math.round((sc / maxScore) * 100));
              return h("tr", null, [
                h("td", { class: "os-mono", text: "#" + (idx + 1) }),
                h("td", null, colorBadge(r.wing || r.node || "")),
                h("td", { class: "os-mono", text: sc.toFixed(5) }),
                h("td", { style: { "min-width": "140px" } }, h("div", { class: "os-conf-bar" }, [
                  h("div", { class: "os-conf-fill", dataset: { tone: "purple" }, style: { width: `${pct}%` } }),
                ])),
              ]);
            })
          ),
        ]),
      ])
    );
  }

  const root = h("div", { class: "os-stack" }, [
    kpiStrip([
      { label: "Palace Wings", value: wings.length },
      { label: "Semantic Tunnels", value: tunnels.length },
      { label: "Graph Mode", value: wingsRes?.dynamic ? "Dynamic" : "Static" },
    ]),
    h("div", { class: "os-card os-stack" }, [
      h("h3", { class: "os-card-title", text: "Interactive Personalized PageRank (PPR) Traversal" }),
      h(
        "form",
        {
          class: "os-row",
          onSubmit: (ev) => {
            ev.preventDefault();
            runPpr();
          },
        },
        [
          h("label", { class: "os-row" }, [h("span", { class: "os-muted", text: "Seed:" }), seedSel]),
          h("label", { class: "os-row" }, [h("span", { class: "os-muted", text: "Alpha:" }), alphaInp]),
          h("label", { class: "os-row" }, [h("span", { class: "os-muted", text: "Iter:" }), iterInp]),
          h("label", { class: "os-row" }, [h("span", { class: "os-muted", text: "Top-K:" }), topKInp]),
          h("button", { type: "submit", class: "os-btn os-btn-primary", text: "Traverse PPR" }),
        ]
      ),
      pprHost,
    ]),
    h("div", { class: "os-card os-stack" }, [
      h("h3", { class: "os-card-title", text: `Registered Wings (${wings.length})` }),
      wings.length
        ? h(
            "div",
            { class: "os-repo-grid" },
            wings.map((w) => {
              const wid = String(w.wing || w.id || w.name || "");
              return h(
                "div",
                {
                  class: "os-repo-card",
                  role: "button",
                  tabindex: "0",
                  style: { cursor: "pointer" },
                  onClick: () => {
                    seedSel.value = wid;
                    runPpr();
                  },
                },
                [
                  h("div", { class: "os-row-between" }, [
                    colorBadge(wid),
                    h("span", { class: "os-pill", text: `${w.tunnel_count ?? (w.tunnels || []).length} tunnels` }),
                  ]),
                  h("span", { class: "os-muted", style: { "font-size": "12px" }, text: String(w.description || w.pack || "Click to seed PPR") }),
                ]
              );
            })
          )
        : emptyState("No Palace Wings", "Enable packs with register_palace_wings()."),
    ]),
    tunnels.length
      ? h("div", { class: "os-card os-stack" }, [
          h("h3", { class: "os-card-title", text: `Cross-Wing Tunnels (${tunnels.length})` }),
          h("div", { class: "os-table-wrap" }, [
            h("table", { class: "os-table" }, [
              h("thead", null, h("tr", null, [
                h("th", { text: "Tunnel" }),
                h("th", { text: "Bridge" }),
                h("th", { text: "Type" }),
                h("th", { text: "Weight" }),
                h("th", { text: "Boundary Object" }),
              ])),
              h(
                "tbody",
                null,
                tunnels.slice(0, 50).map((t) =>
                  h("tr", null, [
                    h("td", { class: "os-mono", text: String(t.id || "") }),
                    h("td", null, h("span", { class: "os-mono", text: `${t.domain_a || t.from} <-> ${t.domain_b || t.to}` })),
                    h("td", null, colorBadge(t.type || "bridge")),
                    h("td", { class: "os-mono", text: String(t.weight ?? 1) }),
                    h("td", { class: "os-muted", text: String(t.boundary_object || t.hall || "-") }),
                  ])
                )
              ),
            ]),
          ]),
        ])
      : null,
  ]);

  clearAndAppend(container, root);
}

// =========================================================================
// 8. Read-Only Vaults & Live FTS5 Search
// =========================================================================

async function renderVaultsStudio(ctx) {
  notifyPrivateSurface(false);
  const { container } = ctx;
  clearAndAppend(container, loadingCard("Loading read-only data vaults and FTS5 indexes..."));

  const data = await fetchSoft("/api/v1/vaults", { cached: true, ttlMs: 15000 });
  if (ctx?.isCancelled?.()) return;
  if (!data || data.ok === false) {
    clearAndAppend(container, errBox("Data Vaults", data?._error));
    return;
  }

  const vaults = Array.isArray(data.vaults) ? data.vaults : [];
  const indexes = Array.isArray(data.indexes) ? data.indexes : [];

  const qInp = h("input", {
    class: "os-input",
    type: "search",
    placeholder: "Search FTS5 vaults (e.g. governance, telemetry, architecture)...",
    style: { flex: "1", "min-width": "240px" },
  });
  const idxSel = h(
    "select",
    { class: "os-select", "aria-label": "Vault index filter" },
    [
      h("option", { value: "", text: `All Indexes (${indexes.length})` }),
      ...indexes.map((idx) => h("option", { value: String(idx.index_id), text: String(idx.index_id) })),
    ]
  );
  const searchOut = h("div", { class: "os-stack" });

  async function doSearch() {
    const query = qInp.value.trim();
    if (!query) {
      clearAndAppend(searchOut, emptyState("Enter a Query", "Search across immutable read-only FTS5 SQLite vaults."));
      return;
    }
    clearAndAppend(searchOut, loadingCard("Searching read-only FTS5 indexes..."));
    const qs = new URLSearchParams({ q: query, limit: "20" });
    if (idxSel.value) qs.set("index_id", idxSel.value);
    const res = await fetchSoft("/api/v1/vaults/search?" + qs.toString());
    if (!res || res.ok === false) {
      clearAndAppend(searchOut, errBox("Vault FTS5 Search", res?._error));
      return;
    }
    const hits = Array.isArray(res.hits) ? res.hits : Array.isArray(res.results) ? res.results : [];
    if (!hits.length) {
      clearAndAppend(searchOut, emptyState("No Hits Found", `No FTS5 records matched "${query}".`));
      return;
    }
    clearAndAppend(
      searchOut,
      h("span", { class: "os-pill os-pill-ok", text: `${hits.length} FTS5 matches` }),
      ...hits.slice(0, 20).map((hit) =>
        h("div", { class: "os-card os-stack", style: { gap: "6px" } }, [
          h("div", { class: "os-row-between" }, [
            h("div", { class: "os-row" }, [
              colorBadge(hit.index_id || hit.vault_id || "vault"),
              hit.table ? h("span", { class: "os-pill os-mono", text: String(hit.table) }) : null,
            ]),
            hit.score !== undefined ? h("span", { class: "os-muted os-mono", text: `score: ${Number(hit.score).toFixed(3)}` }) : null,
          ]),
          renderStructuredData(hit.fields || hit.row || hit),
        ])
      )
    );
  }

  const root = h("div", { class: "os-stack" }, [
    kpiStrip([
      { label: "RO Vaults", value: data.vault_count ?? vaults.length },
      { label: "SQLite Indexes", value: data.index_count ?? indexes.length },
      { label: "FTS5 Ready", value: data.fts5_index_count ?? 0 },
      { label: "SQLite Mode", value: "RO Immutable", badge: statusPill("ok", "mode=ro") },
    ]),
    h("div", { class: "os-card os-stack" }, [
      h("h3", { class: "os-card-title", text: "Live FTS5 Vault Search" }),
      h(
        "form",
        {
          class: "os-row",
          onSubmit: (ev) => {
            ev.preventDefault();
            doSearch();
          },
        },
        [qInp, idxSel, h("button", { type: "submit", class: "os-btn os-btn-primary", text: "Search FTS5" })]
      ),
      searchOut,
    ]),
    h("div", { class: "os-card os-stack" }, [
      h("h3", { class: "os-card-title", text: `Registered Read-Only Vaults (${vaults.length})` }),
      vaults.length
        ? h("div", { class: "os-table-wrap" }, [
            h("table", { class: "os-table" }, [
              h("thead", null, h("tr", null, [
                h("th", { text: "Vault ID" }),
                h("th", { text: "Pack" }),
                h("th", { text: "Boundary" }),
                h("th", { text: "Index" }),
                h("th", { text: "Mounted" }),
              ])),
              h(
                "tbody",
                null,
                vaults.map((v) =>
                  h("tr", null, [
                    h("td", null, h("strong", { class: "os-mono", text: String(v.vault_id || "") })),
                    h("td", null, colorBadge(v.pack || "core")),
                    h("td", null, quarantineBadge(String(v.tier || "").toLowerCase() === "private")),
                    h("td", { class: "os-mono os-muted", text: String(v.source_index || "-") }),
                    h("td", null, statusPill(v.exists ? "ok" : "ready", v.exists ? "MOUNTED" : "DECLARED")),
                  ])
                )
              ),
            ]),
          ])
        : emptyState("No Vaults Declared", "Mount domain packs to register read-only SQLite vaults."),
    ]),
  ]);

  clearAndAppend(container, root);
}

// =========================================================================
// 9. Kaizen Studio (EXP-* Reader, ADRs & Generations Timeline)
// =========================================================================

async function renderKaizenStudio(ctx) {
  notifyPrivateSurface(false);
  const { container } = ctx;
  clearAndAppend(container, loadingCard("Loading Kaizen ADRs, EXP reader & generations timeline..."));

  const [overview, adrRes, gensRes] = await Promise.all([
    fetchSoft("/api/v1/os/kaizen/overview", { cached: true, ttlMs: 10000 }),
    fetchSoft("/api/v1/os/kaizen/adr", { cached: true, ttlMs: 10000 }),
    fetchSoft("/api/v1/os/generations", { cached: true, ttlMs: 10000 }),
  ]);
  if (ctx?.isCancelled?.()) return;

  const adrs = Array.isArray(adrRes?.adrs) ? adrRes.adrs : [];
  const gens = Array.isArray(gensRes?.generations) ? gensRes.generations : [];

  const expIdInp = h("input", { class: "os-input os-mono", placeholder: "EXP-136.md", required: true });
  const expPackInp = h("input", { class: "os-input", placeholder: "pack (optional)" });

  const adrIdInp = h("input", { class: "os-input os-mono", placeholder: "ADR-042", required: true });
  const adrTitleInp = h("input", { class: "os-input", placeholder: "Decision title", style: { flex: "1", "min-width": "200px" }, required: true });
  const adrStatusSel = h("select", { class: "os-select" }, ["proposed", "accepted", "superseded", "rejected"].map((s) => h("option", { value: s, text: s })));
  const adrDecTa = h("textarea", { class: "os-textarea", rows: "2", placeholder: "Concise architectural decision and rationale...", style: { width: "100%" }, required: true });

  const root = h("div", { class: "os-stack" }, [
    kpiStrip([
      { label: "ADRs Recorded", value: overview?.adrs_count ?? adrs.length },
      { label: "Current Generation", value: gensRes?.current || overview?.current_generation || "none" },
      { label: "Generations Total", value: gensRes?.total ?? gens.length },
      { label: "WAL Entries", value: overview?.wal_entries ?? 0 },
      { label: "Hook Ceiling", value: `${overview?.hook_ceiling_chars ?? HOOK_CHAR_LIMIT} ch` },
    ]),
    h("div", { class: "os-card os-stack" }, [
      h("h3", { class: "os-card-title", text: "EXP-* Experience Lesson Reader" }),
      h(
        "form",
        {
          class: "os-row",
          onSubmit: (ev) => {
            ev.preventDefault();
            const eid = expIdInp.value.trim();
            if (eid) openMarkdownDrawer("Experience: " + eid, "exp", eid, expPackInp.value.trim());
          },
        },
        [expIdInp, expPackInp, h("button", { type: "submit", class: "os-btn os-btn-primary", text: "Open EXP Drawer" })]
      ),
    ]),
    h("div", { class: "os-card os-stack" }, [
      h("h3", { class: "os-card-title", text: `Architecture Decision Records (${adrs.length})` }),
      h(
        "form",
        {
          class: "os-stack",
          onSubmit: async (ev) => {
            ev.preventDefault();
            const res = await fetchSoft("/api/v1/os/kaizen/adr", {
              method: "POST",
              body: {
                adr_id: adrIdInp.value.trim(),
                title: adrTitleInp.value.trim(),
                status: adrStatusSel.value,
                decision: adrDecTa.value.trim(),
              },
            });
            if (res && res.recorded) {
              toastMsg("ADR recorded: " + adrIdInp.value.trim(), "ok");
              invalidateCache("/api/v1/os/kaizen/");
              await renderKaizenStudio(ctx);
            } else {
              toastMsg("ADR save failed: " + (res?._error || "error"), "error");
            }
          },
        },
        [
          h("div", { class: "os-row" }, [adrIdInp, adrTitleInp, adrStatusSel]),
          adrDecTa,
          h("div", { class: "os-row" }, [h("button", { type: "submit", class: "os-btn os-btn-primary", text: "Record ADR" })]),
        ]
      ),
      adrs.length
        ? h("div", { class: "os-table-wrap" }, [
            h("table", { class: "os-table" }, [
              h("thead", null, h("tr", null, [
                h("th", { text: "ADR ID" }),
                h("th", { text: "Title" }),
                h("th", { text: "Status" }),
                h("th", { text: "Decision" }),
              ])),
              h(
                "tbody",
                null,
                adrs.map((a) =>
                  h("tr", null, [
                    h("td", { class: "os-mono", text: String(a.adr_id || a.id || "") }),
                    h("td", null, h("strong", { text: String(a.title || "") })),
                    h("td", null, statusPill(a.status || "proposed")),
                    h("td", { class: "os-muted", text: String(a.decision || "").slice(0, 180) }),
                  ])
                )
              ),
            ]),
          ])
        : emptyState("No ADRs Recorded", "Create an Architecture Decision Record above."),
    ]),
    h("div", { class: "os-card os-stack" }, [
      h("h3", { class: "os-card-title", text: `Atomic Generations Timeline (${gens.length})` }),
      gens.length
        ? h("div", { class: "os-table-wrap" }, [
            h("table", { class: "os-table" }, [
              h("thead", null, h("tr", null, [
                h("th", { text: "Generation" }),
                h("th", { text: "State" }),
                h("th", { text: "Profile" }),
                h("th", { text: "Created" }),
                h("th", { text: "Merkle Root" }),
              ])),
              h(
                "tbody",
                null,
                gens.map((g) =>
                  h("tr", null, [
                    h("td", { class: "os-mono", text: String(g.id || "") }),
                    h("td", null, g.active ? statusPill("active") : h("span", { class: "os-pill", text: "HISTORICAL" })),
                    h("td", { text: String(g.manifest?.profile || "-") }),
                    h("td", { class: "os-muted", text: formatRelativeTime(g.manifest?.created_at) }),
                    h("td", { class: "os-mono os-muted", style: { "font-size": "11px" }, text: String(g.manifest?.merkle_root || "-").slice(0, 18) }),
                  ])
                )
              ),
            ]),
          ])
        : emptyState("No Committed Generations", "Generations appear after atomic configuration swaps."),
    ]),
  ]);

  clearAndAppend(container, root);
}

// =========================================================================
// 10. Event Spine & Telemetry Rollup
// =========================================================================

async function renderEventSpineStudio(ctx) {
  notifyPrivateSurface(false);
  const { container } = ctx;
  clearAndAppend(container, loadingCard("Loading Event Spine & Pulse telemetry..."));

  const [tel, evRes] = await Promise.all([
    fetchSoft("/api/v1/os/telemetry", { cached: true, ttlMs: 10000 }),
    fetchSoft("/api/v1/os/events?limit=100", { cached: true, ttlMs: 10000 }),
  ]);
  if (ctx?.isCancelled?.()) return;

  const rollup = tel?.events_rollup || {};
  const events = Array.isArray(evRes?.events) ? evRes.events : [];

  const topicInp = h("input", { class: "os-input os-mono", placeholder: "os.ops.check", required: true });
  const srcInp = h("input", { class: "os-input", value: "os-studio", placeholder: "source" });
  const sevSel = h("select", { class: "os-select" }, ["info", "debug", "warn", "error", "critical"].map((s) => h("option", { value: s, text: s })));
  const msgInp = h("input", { class: "os-input", placeholder: "note / message", style: { flex: "1" } });

  const root = h("div", { class: "os-stack" }, [
    kpiStrip([
      { label: "Kernel", value: tel?.kernel || "python" },
      { label: "Rollup Total", value: rollup.total ?? events.length },
      { label: "RPS", value: rollup.rps ?? 0 },
      { label: "p50 / p95 ms", value: `${rollup.p50_ms ?? 0} / ${rollup.p95_ms ?? 0}`, sub: `p99: ${rollup.p99_ms ?? 0} ms` },
      { label: "Errors", value: rollup.error_count ?? 0, badge: statusPill((rollup.error_count || 0) > 0 ? "warn" : "ok") },
    ]),
    h("div", { class: "os-card os-stack" }, [
      h("h3", { class: "os-card-title", text: "Append Event Spine Record" }),
      h(
        "form",
        {
          class: "os-row",
          onSubmit: async (ev) => {
            ev.preventDefault();
            const res = await fetchSoft("/api/v1/os/events", {
              method: "POST",
              body: {
                topic: topicInp.value.trim(),
                source: srcInp.value.trim() || "os-studio",
                severity: sevSel.value,
                payload: { message: msgInp.value.trim() || "manual event" },
              },
            });
            if (res && res.recorded) {
              toastMsg("Event recorded: " + topicInp.value.trim(), "ok");
              invalidateCache("/api/v1/os/");
              await renderEventSpineStudio(ctx);
            } else {
              toastMsg("Event publish failed: " + (res?._error || "error"), "error");
            }
          },
        },
        [topicInp, srcInp, sevSel, msgInp, h("button", { type: "submit", class: "os-btn os-btn-primary", text: "Emit Event" })]
      ),
    ]),
    h("div", { class: "os-card os-stack" }, [
      h("div", { class: "os-row-between" }, [
        h("h3", { class: "os-card-title", text: `Durable Event Spine (${events.length})` }),
        h("a", { class: "os-btn os-btn-sm", href: "/api/v1/events/stream", target: "_blank", rel: "noopener", text: "SSE Stream" }),
      ]),
      events.length
        ? h("div", { class: "os-table-wrap" }, [
            h("table", { class: "os-table" }, [
              h("thead", null, h("tr", null, [
                h("th", { text: "Topic" }),
                h("th", { text: "Source" }),
                h("th", { text: "Severity" }),
                h("th", { text: "Timestamp" }),
                h("th", { text: "Payload" }),
              ])),
              h(
                "tbody",
                null,
                events.slice(0, 60).map((e) =>
                  h("tr", null, [
                    h("td", null, colorBadge(e.topic || "event")),
                    h("td", { class: "os-mono", text: String(e.source || "") }),
                    h("td", null, statusPill(e.severity === "error" || e.severity === "critical" ? "failed" : e.severity === "warn" ? "warn" : "info", String(e.severity || "info"))),
                    h("td", { class: "os-muted", text: formatRelativeTime(e.created_at || e.ts) }),
                    h("td", { class: "os-mono os-muted", style: { "font-size": "11px" }, text: JSON.stringify(e.payload || {}).slice(0, 120) }),
                  ])
                )
              ),
            ]),
          ])
        : emptyState("No Spine Events", "Emit an event above or run OS actions to populate telemetry."),
    ]),
  ]);

  clearAndAppend(container, root);
}

// =========================================================================
// 11. Compute Router & Container Profiles
// =========================================================================

async function renderComputeStudio(ctx) {
  notifyPrivateSurface(false);
  const { container } = ctx;
  clearAndAppend(container, loadingCard("Loading compute hardware probe & container profiles..."));

  const [compute, containers] = await Promise.all([
    fetchSoft("/api/v1/os/compute", { cached: true, ttlMs: 15000 }),
    fetchSoft("/api/v1/os/containers", { cached: true, ttlMs: 15000 }),
  ]);
  if (ctx?.isCancelled?.()) return;

  const gpu = compute?.gpu || {};
  const colab = compute?.colab || {};
  const profiles = Array.isArray(containers?.profiles) ? containers.profiles : [];

  const workloadSel = h("select", { class: "os-select" }, [
    "general", "embed_small", "llm_small", "llm_large", "train", "batch_gpu",
  ].map((w) => h("option", { value: w, text: w })));
  const vramInp = h("input", { class: "os-input os-mono", type: "number", step: "0.5", min: "0", max: "256", value: "1.5", style: { width: "90px" } });
  const privSel = h("select", { class: "os-select" }, [
    "public", "internal", "private", "secret", "restricted",
  ].map((p) => h("option", { value: p, text: p })));
  const routeOut = h("div", { class: "os-stack" });

  const root = h("div", { class: "os-stack" }, [
    kpiStrip([
      { label: "Platform", value: String(compute?.platform || "linux"), sub: compute?.is_wsl ? "WSL2" : "Native" },
      { label: "CPUs", value: compute?.cpu_count ?? "-" },
      { label: "Disk Free", value: `${compute?.disk_free_gb ?? 0} GB` },
      { label: "Local GPU", value: gpu.available ? gpu.name : "CPU-First", sub: `VRAM: ${gpu.vram_total_gb ?? 0} GB` },
      { label: "OOM Guard", value: gpu.oom_cpu_first_guard ? "Active" : "Standard", badge: statusPill("ok") },
      { label: "Colab / gcloud", value: colab.ready ? "Ready" : "Local-Only" },
    ]),
    h("div", { class: "os-card os-stack" }, [
      h("h3", { class: "os-card-title", text: "Deterministic Compute Route Simulator" }),
      h(
        "form",
        {
          class: "os-row",
          onSubmit: async (ev) => {
            ev.preventDefault();
            clearAndAppend(routeOut, loadingCard("Computing hardware-aware route..."));
            const res = await fetchSoft("/api/v1/os/compute/route", {
              method: "POST",
              body: {
                workload: workloadSel.value,
                estimated_vram_gb: parseFloat(vramInp.value || "0"),
                privacy_level: privSel.value,
              },
            });
            if (!res || res.ok === false) {
              clearAndAppend(routeOut, errBox("Compute Route", res?._error));
              return;
            }
            clearAndAppend(routeOut, renderStructuredData(res));
          },
        },
        [
          h("label", { class: "os-row" }, [h("span", { class: "os-muted", text: "Workload:" }), workloadSel]),
          h("label", { class: "os-row" }, [h("span", { class: "os-muted", text: "VRAM GB:" }), vramInp]),
          h("label", { class: "os-row" }, [h("span", { class: "os-muted", text: "Privacy:" }), privSel]),
          h("button", { type: "submit", class: "os-btn os-btn-primary", text: "Simulate Route" }),
        ]
      ),
      routeOut,
    ]),
    h("div", { class: "os-card os-stack" }, [
      h("h3", { class: "os-card-title", text: `Sandbox Container Profiles (${profiles.length})` }),
      profiles.length
        ? h(
            "div",
            { class: "os-bus-grid" },
            profiles.map((pf) =>
              h("div", { class: "os-bus-card" }, [
                h("div", { class: "os-bus-card-head" }, [
                  h("span", { class: "os-bus-card-title os-mono", text: String(pf.name || pf.id) }),
                  statusPill(pf.network === "none" ? "ok" : "warn", "net: " + String(pf.network || "none")),
                ]),
                h("p", { class: "os-bus-card-desc", text: String(pf.description || "") }),
                h("div", { class: "os-row" }, [
                  h("span", { class: "os-pill os-mono", text: String(pf.base_image || "") }),
                  h("span", { class: "os-pill", text: `RAM ${pf.memory_limit || "-"}` }),
                  h("span", { class: "os-pill", text: `CPU ${pf.cpus ?? "-"}` }),
                ]),
              ])
            )
          )
        : emptyState("No Container Profiles", "No sandbox profiles returned."),
    ]),
  ]);

  clearAndAppend(container, root);
}

// =========================================================================
// 12. Gateway & Profiles
// =========================================================================

async function renderGatewayStudio(ctx) {
  notifyPrivateSurface(false);
  const { container } = ctx;
  clearAndAppend(container, loadingCard("Loading PackGateway codecs & multi-machine profiles..."));

  const [gw, profs] = await Promise.all([
    fetchSoft("/api/v1/os/gateway", { cached: true, ttlMs: 15000 }),
    fetchSoft("/api/v1/os/profiles", { cached: true, ttlMs: 15000 }),
  ]);
  if (ctx?.isCancelled?.()) return;

  const codecs = Array.isArray(gw?.codecs) ? gw.codecs : [];
  const profileItems = Array.isArray(profs?.profiles) ? profs.profiles : [];

  const root = h("div", { class: "os-stack" }, [
    kpiStrip([
      { label: "Gateway Mode", value: gw?.opaque_gateway ? "Opaque" : "Direct", badge: statusPill("ok") },
      { label: "Context Codecs", value: gw?.codecs_count ?? codecs.length },
      { label: "Packs Loaded", value: gw?.packs_loaded ?? 0 },
      { label: "MCP Tools", value: gw?.mcp_tools_count ?? 0 },
      { label: "Active Profile", value: profs?.active || "default" },
    ]),
    h("div", { class: "os-card os-stack" }, [
      h("h3", { class: "os-card-title", text: `Mounted Context Codecs (${codecs.length})` }),
      codecs.length
        ? h("div", { class: "os-table-wrap" }, [
            h("table", { class: "os-table" }, [
              h("thead", null, h("tr", null, [
                h("th", { text: "Codec ID" }),
                h("th", { text: "Name" }),
                h("th", { text: "Pack" }),
                h("th", { text: "Extensions" }),
              ])),
              h(
                "tbody",
                null,
                codecs.map((c) =>
                  h("tr", null, [
                    h("td", { class: "os-mono", text: String(c.codec_id || "") }),
                    h("td", { text: String(c.name || "") }),
                    h("td", null, colorBadge(c.pack || "pack")),
                    h("td", { class: "os-mono os-muted", text: Array.isArray(c.extensions) ? c.extensions.join(", ") : "-" }),
                  ])
                )
              ),
            ]),
          ])
        : emptyState("No Context Codecs Mounted", "Enable protocol packs to expose context codecs."),
    ]),
    h("div", { class: "os-card os-stack" }, [
      h("h3", { class: "os-card-title", text: `Multi-Machine Profiles (${profileItems.length})` }),
      h(
        "div",
        { class: "os-repo-grid" },
        profileItems.map((pf) =>
          h("div", { class: pf.private_packs_enabled ? "os-repo-card os-quarantine-card" : "os-repo-card" }, [
            h("div", { class: "os-row-between" }, [
              h("strong", { class: "os-mono", text: String(pf.name || "") }),
              pf.active ? statusPill("active") : h("span", { class: "os-pill", text: "AVAILABLE" }),
            ]),
            h("div", { class: "os-row" }, [
              quarantineBadge(Boolean(pf.private_packs_enabled)),
              h("span", { class: "os-pill", text: pf.file_present ? "TOML Present" : "Built-in" }),
            ]),
          ])
        )
      ),
    ]),
  ]);

  clearAndAppend(container, root);
}

// =========================================================================
// 13. Maintenance Summary
// =========================================================================

async function renderMaintenanceStudio(ctx) {
  notifyPrivateSurface(false);
  const { container } = ctx;
  clearAndAppend(container, loadingCard("Loading OS maintenance summary..."));

  const data = await fetchSoft("/api/v1/os/maintenance/summary", { cached: true, ttlMs: 15000 });
  if (ctx?.isCancelled?.()) return;
  if (!data || data.ok === false) {
    clearAndAppend(container, errBox("Maintenance Summary", data?._error));
    return;
  }

  const packStates = Array.isArray(data.pack_states) ? data.pack_states : [];
  const extPlugins = Array.isArray(data.external_plugins) ? data.external_plugins : [];

  const root = h("div", { class: "os-stack" }, [
    kpiStrip([
      { label: "Maintenance Pack", value: data.maintenance_pack_loaded ? "Loaded" : "Standby", sub: data.maintenance_pack_version || "-" },
      { label: "Umbrella Repos", value: data.umbrella_repos_total ?? 0 },
      { label: "Packs Loaded", value: data.packs_loaded ?? 0 },
      { label: "External Plugins", value: data.external_plugins_count ?? extPlugins.length },
      { label: "Generation", value: data.current_generation || "none", sub: `${data.generations_total ?? 0} total` },
      { label: "Skills Lock", value: data.skills_lock_present ? "Present" : "Absent", badge: statusPill(data.skills_lock_present ? "ok" : "warn") },
    ]),
    h("div", { class: "os-card os-stack" }, [
      h("h3", { class: "os-card-title", text: "Control Plane Details" }),
      renderStructuredData({
        service: data.service,
        slug: data.slug,
        maintenance_api_prefix: data.maintenance_api_prefix || "-",
        external_plugins_dir: data.external_plugins_dir || "-",
      }),
    ]),
    packStates.length
      ? h("div", { class: "os-card os-stack" }, [
          h("h3", { class: "os-card-title", text: `Pack States (${packStates.length})` }),
          renderStructuredData(packStates),
        ])
      : null,
  ]);

  clearAndAppend(container, root);
}

// =========================================================================
// 13b. Modular Plugins & Catalog Workspace
// =========================================================================

async function renderPluginsView(ctx) {
  notifyPrivateSurface(false);
  const { container, params } = ctx;
  clearAndAppend(container, loadingCard("Loading plugin registry & catalog..."));

  const [pluginsRes, catalogRes] = await Promise.all([
    fetchSoft("/api/v1/plugins"),
    fetchSoft("/api/v1/plugins/catalog"),
  ]);
  if (ctx?.isCancelled?.()) return;

  const pluginsErr = pluginsRes && pluginsRes.ok === false && pluginsRes._error;
  const catalogErr = catalogRes && catalogRes.ok === false && catalogRes._error;
  if (pluginsErr && catalogErr) {
    clearAndAppend(container, errBox("Plugins API Unavailable", pluginsRes._error || catalogRes._error));
    return;
  }

  const rawInstalled = Array.isArray(pluginsRes?.plugins)
    ? pluginsRes.plugins
    : Array.isArray(pluginsRes?.items)
      ? pluginsRes.items
      : [];
  const rawCatalog = Array.isArray(catalogRes?.plugins)
    ? catalogRes.plugins
    : Array.isArray(catalogRes?.catalog)
      ? catalogRes.catalog
      : Array.isArray(catalogRes?.items)
        ? catalogRes.items
        : [];

  const mergedMap = new Map();
  for (const c of rawCatalog) {
    if (!c || typeof c !== "object") continue;
    const name = String(c.name || c.id || "").trim();
    if (!name) continue;
    const tier = String(c.tier || "public").toLowerCase();
    const priv = Boolean(c.private_quarantined === true || tier === "private");
    mergedMap.set(name, {
      name,
      tier,
      version: String(c.version || "0.0.0"),
      catalogVersion: String(c.version || ""),
      description: String(c.description || ""),
      status: "not_installed",
      installed: false,
      active: false,
      updateAvailable: false,
      privateQuarantined: priv,
      installMode: "",
      sourceUri: String(c.relative_path || c.source_uri || ""),
      presets: Array.isArray(c.presets) ? c.presets.map(String) : [],
      raw: c,
    });
  }

  for (const p of rawInstalled) {
    if (!p || typeof p !== "object") continue;
    const name = String(p.name || p.id || "").trim();
    if (!name) continue;
    const prev = mergedMap.get(name) || {};
    const tier = String(p.tier || prev.tier || "public").toLowerCase();
    const rawStatus = String(
      p.status || p.state || (p.active ? "active" : p.installed === false ? "not_installed" : "active")
    ).toLowerCase();
    const installed = p.installed !== undefined ? Boolean(p.installed) : rawStatus !== "not_installed";
    const active = rawStatus === "active" || rawStatus === "enabled";
    const priv = Boolean(p.private_quarantined === true || prev.privateQuarantined === true || tier === "private");
    mergedMap.set(name, {
      name,
      tier,
      version: String(p.version || prev.version || "0.0.0"),
      catalogVersion: String(p.catalog_version || prev.catalogVersion || ""),
      description: String(p.description || prev.description || ""),
      status: installed ? rawStatus : "not_installed",
      installed,
      active,
      updateAvailable: Boolean(p.update_available),
      privateQuarantined: priv,
      installMode: String(p.install_mode || p.source || ""),
      sourceUri: String(p.source_uri || prev.sourceUri || ""),
      presets: Array.isArray(p.presets) ? p.presets.map(String) : prev.presets || [],
      raw: { ...prev.raw, ...p },
    });
  }

  const allPlugins = Array.from(mergedMap.values()).sort((a, b) => {
    if (a.active !== b.active) return a.active ? -1 : 1;
    if (a.installed !== b.installed) return a.installed ? -1 : 1;
    return a.name.localeCompare(b.name);
  });

  const counts = {
    all: allPlugins.length,
    battery: allPlugins.filter((p) => p.tier === "battery").length,
    public: allPlugins.filter((p) => !p.privateQuarantined && p.tier !== "battery").length,
    private: allPlugins.filter((p) => p.privateQuarantined).length,
    active: allPlugins.filter((p) => p.active).length,
    installed: allPlugins.filter((p) => p.installed).length,
    updates: allPlugins.filter((p) => p.updateAvailable).length,
  };

  const validTiers = ["all", "battery", "public", "private"];
  let tierFilter = (params && params.get && params.get("tier")) || "all";
  if (!validTiers.includes(tierFilter)) tierFilter = "all";
  let statusFilter = "all";
  let queryText = "";
  let busyKey = "";

  const tierTabs = [
    { id: "all", label: `All (${counts.all})` },
    { id: "battery", label: `Starter Batteries (${counts.battery})` },
    { id: "public", label: `Public Packs (${counts.public})` },
    { id: "private", label: `Private Local (${counts.private})` },
  ];

  const tabHost = h("div");
  const gridHost = h("div", { class: "os-repo-grid" });
  const feedbackHost = h("div");

  function isMutationOk(res) {
    if (!res || res.ok === false || res._error || res.error) return false;
    if (typeof res.status === "number" && res.status >= 400) return false;
    return true;
  }

  async function runPluginAction(actionKey, label, endpoint, payload) {
    if (busyKey) return;
    busyKey = actionKey;
    clearAndAppend(feedbackHost, loadingCard(`${label}...`));
    const res = await fetchSoft(endpoint, { method: "POST", body: payload || {} });
    busyKey = "";
    if (ctx?.isCancelled?.()) return;
    const ok = isMutationOk(res);
    const detail = res && (res.detail || res.message || res.error || res._error)
      ? String(res.detail || res.message || res.error || res._error)
      : ok
        ? `${label} completed.`
        : `${label} failed.`;
    toastMsg(ok ? `${label} succeeded` : `${label} failed: ${detail}`, ok ? "ok" : "error");
    clearAndAppend(
      feedbackHost,
      h("div", { class: "os-card os-row-between", role: "status", "aria-live": "polite" }, [
        h("div", { class: "os-row" }, [
          statusPill(ok ? "ok" : "failed"),
          h("span", { text: detail }),
        ]),
        h("button", {
          type: "button",
          class: "os-btn os-btn-ghost os-btn-sm",
          text: "Dismiss",
          onClick: () => clearAndAppend(feedbackHost),
        }),
      ])
    );
    if (ok) {
      invalidateCache("/api/v1/plugins");
      invalidateCache(API_BASE + "/ecosystem");
      await renderPluginsView(ctx);
    }
  }

  function makeConfirmAction(label, btnClass, confirmPrompt, onConfirm) {
    const slot = h("span", { class: "os-row", style: { gap: "4px" } });
    function showTrigger() {
      clearAndAppend(
        slot,
        h("button", {
          type: "button",
          class: `os-btn os-btn-sm ${btnClass || ""}`.trim(),
          text: label,
          onClick: () => showConfirm(),
        })
      );
    }
    function showConfirm() {
      clearAndAppend(
        slot,
        h("button", {
          type: "button",
          class: "os-btn os-btn-primary os-btn-sm",
          title: confirmPrompt,
          text: `Confirm ${label}`,
          onClick: () => {
            showTrigger();
            onConfirm();
          },
        }),
        h("button", {
          type: "button",
          class: "os-btn os-btn-ghost os-btn-sm",
          text: "Cancel",
          onClick: () => showTrigger(),
        })
      );
    }
    showTrigger();
    return slot;
  }

  const searchInput = h("input", {
    class: "os-input",
    type: "search",
    placeholder: "Search plugins by name, tier, preset, or description...",
    "aria-label": "Search plugins",
    style: { flex: "1", "min-width": "220px" },
    onInput: (e) => {
      queryText = e.target.value;
      renderGrid();
    },
  });

  const statusSelect = h(
    "select",
    {
      class: "os-select",
      "aria-label": "Filter plugins by status",
      onChange: (e) => {
        statusFilter = e.target.value;
        renderGrid();
      },
    },
    [
      h("option", { value: "all", text: "All Statuses" }),
      h("option", { value: "active", text: `Active (${counts.active})` }),
      h("option", { value: "inactive", text: "Installed / Inactive" }),
      h("option", { value: "not_installed", text: "Catalog (Not Installed)" }),
      h("option", { value: "updates", text: `Updates Available (${counts.updates})` }),
    ]
  );

  const sourceInput = h("input", {
    class: "os-input os-mono",
    type: "text",
    placeholder: "Install slug, local directory, .tar.gz/.zip archive, or git URL...",
    "aria-label": "Plugin source URI or slug",
    style: { flex: "1", "min-width": "240px" },
  });

  const installForm = h(
    "form",
    {
      class: "os-card os-row",
      onSubmit: async (ev) => {
        ev.preventDefault();
        const src = String(sourceInput.value || "").trim();
        if (!src) {
          toastMsg("Enter a plugin slug, local path, archive, or git URL.", "warn");
          return;
        }
        await runPluginAction("install:" + src, "Install " + src, "/api/v1/plugins/install", {
          source: src,
          activate: true,
        });
      },
    },
    [
      h("strong", { style: { "font-size": "var(--os-text-sm)" }, text: "Install Plugin:" }),
      sourceInput,
      h("button", { type: "submit", class: "os-btn os-btn-primary os-btn-sm", text: "Install" }),
    ]
  );

  function renderTabs() {
    clearAndAppend(
      tabHost,
      renderTabBar(tierTabs, tierFilter, (nextTier) => {
        tierFilter = nextTier;
        renderTabs();
        renderGrid();
      })
    );
  }

  function renderGrid() {
    const needle = queryText.trim().toLowerCase();
    const filtered = allPlugins.filter((p) => {
      if (tierFilter === "battery" && p.tier !== "battery") return false;
      if (tierFilter === "public" && (p.privateQuarantined || p.tier === "battery")) return false;
      if (tierFilter === "private" && !p.privateQuarantined) return false;

      if (statusFilter === "active" && !p.active) return false;
      if (statusFilter === "inactive" && (!p.installed || p.active)) return false;
      if (statusFilter === "not_installed" && p.installed) return false;
      if (statusFilter === "updates" && !p.updateAvailable) return false;

      if (!needle) return true;
      const hay = [p.name, p.tier, p.status, p.description, p.installMode, ...p.presets]
        .join(" ")
        .toLowerCase();
      return hay.includes(needle);
    });

    if (!filtered.length) {
      clearAndAppend(
        gridHost,
        emptyState("No Plugins Matched", "Adjust the tier tab, status filter, or search query.")
      );
      return;
    }

    clearAndAppend(
      gridHost,
      ...filtered.map((p) => {
        const actions = [];
        if (!p.installed) {
          actions.push(
            makeConfirmAction(
              "Install",
              "os-btn-primary",
              `Install and activate ${p.name}`,
              () =>
                runPluginAction("install:" + p.name, "Install " + p.name, "/api/v1/plugins/install", {
                  source: p.name,
                  name: p.name,
                  activate: true,
                })
            )
          );
        } else {
          if (p.active) {
            actions.push(
              makeConfirmAction(
                "Deactivate",
                "os-btn-warn",
                `Deactivate ${p.name}`,
                () =>
                  runPluginAction(
                    "deactivate:" + p.name,
                    "Deactivate " + p.name,
                    `/api/v1/plugins/${encodeURIComponent(p.name)}/deactivate`,
                    {}
                  )
              )
            );
          } else {
            actions.push(
              makeConfirmAction(
                "Activate",
                "os-btn-ok",
                `Activate ${p.name}`,
                () =>
                  runPluginAction(
                    "activate:" + p.name,
                    "Activate " + p.name,
                    `/api/v1/plugins/${encodeURIComponent(p.name)}/activate`,
                    {}
                  )
              )
            );
          }
          actions.push(
            makeConfirmAction(
              "Update",
              p.updateAvailable ? "os-btn-primary" : "",
              `Update ${p.name}`,
              () =>
                runPluginAction("update:" + p.name, "Update " + p.name, "/api/v1/plugins/update", {
                  name: p.name,
                })
            )
          );
        }

        actions.push(
          h("button", {
            type: "button",
            class: "os-btn os-btn-ghost os-btn-sm",
            text: "Inspect",
            onClick: () => {
              const os = getOS();
              if (typeof os.openDrawer === "function") {
                os.openDrawer(
                  "Plugin: " + p.name,
                  h("div", { class: "os-stack" }, [
                    h("div", { class: "os-row" }, [
                      colorBadge(p.tier),
                      quarantineBadge(p.privateQuarantined),
                      statusPill(p.status),
                    ]),
                    renderStructuredData(p.raw),
                  ])
                );
              }
            },
          })
        );

        return h(
          "div",
          {
            class: p.privateQuarantined ? "os-card os-quarantine-card os-stack" : "os-card os-stack",
            style: { gap: "8px" },
          },
          [
            h("div", { class: "os-row-between" }, [
              h("div", { class: "os-row" }, [
                colorBadge(p.tier),
                quarantineBadge(p.privateQuarantined),
              ]),
              h("div", { class: "os-row" }, [
                p.updateAvailable ? h("span", { class: "os-pill os-pill-warn", text: "UPDATE" }) : null,
                h("span", { class: "os-muted os-mono", style: { "font-size": "11px" }, text: "v" + p.version }),
              ]),
            ]),
            h("div", { class: "os-row-between" }, [
              h("strong", { style: { color: "var(--os-heading)" }, text: p.name }),
              statusPill(p.status),
            ]),
            p.description
              ? h("p", {
                  class: "os-muted",
                  style: { margin: "0", "font-size": "12px", "line-height": "1.45" },
                  text: p.description.slice(0, 180),
                })
              : null,
            p.presets.length || p.installMode
              ? h("div", { class: "os-row" }, [
                  p.installMode ? h("span", { class: "os-pill os-mono", text: p.installMode }) : null,
                  ...p.presets.map((pr) => h("span", { class: "os-pill os-pill-blue", text: pr })),
                ])
              : null,
            h("div", { class: "os-row", style: { "margin-top": "auto", "padding-top": "4px" } }, actions),
          ]
        );
      })
    );
  }

  const topActions = [
    h("span", { class: "os-pub-badge", text: `PUBLIC: ${counts.battery + counts.public}` }),
    h("span", { class: "os-priv-badge", text: `PRIVATE \u00b7 LOCAL: ${counts.private}` }),
  ];
  if (counts.updates > 0) {
    topActions.push(
      makeConfirmAction("Update All", "os-btn-primary", "Update all plugins with available updates", () =>
        runPluginAction("update:all", "Update All Plugins", "/api/v1/plugins/update", {
          all: true,
          all_plugins: true,
        })
      )
    );
  }
  topActions.push(
    h("button", {
      type: "button",
      class: "os-btn os-btn-sm",
      text: "Refresh",
      onClick: async () => {
        invalidateCache("/api/v1/plugins");
        await renderPluginsView(ctx);
      },
    })
  );

  const toolbar = h("div", { class: "os-card os-row-between" }, [
    h("div", { class: "os-row", style: { flex: "1" } }, [searchInput, statusSelect]),
    h("div", { class: "os-row" }, topActions),
  ]);

  const root = h("div", { class: "os-stack" }, [
    kpiStrip([
      { label: "Total Plugins", value: counts.all, sub: `${counts.installed} Installed` },
      { label: "Active", value: counts.active, badge: statusPill("ok", "LIVE") },
      { label: "Starter Batteries", value: counts.battery, sub: "Public Catalog" },
      { label: "Public Packs", value: counts.public, sub: "Domain Extensions" },
      { label: "Private Local", value: counts.private, sub: "Quarantined" },
      {
        label: "Updates",
        value: counts.updates,
        badge: statusPill(counts.updates > 0 ? "warn" : "ok", counts.updates > 0 ? "READY" : "CURRENT"),
      },
    ]),
    tabHost,
    toolbar,
    installForm,
    feedbackHost,
    gridHost,
  ]);

  clearAndAppend(container, root);
  renderTabs();
  renderGrid();
}

// =========================================================================
// 14. Observability, Audit Hash-Chain & 6-State Service Supervisor
// =========================================================================

const OBS_SERVICE_STATES = [
  { id: "all", label: "All", tone: "var(--os-accent)" },
  { id: "active", label: "Active", tone: "var(--os-ok)" },
  { id: "enabled", label: "Enabled", tone: "var(--gh-blue)" },
  { id: "available", label: "Available", tone: "var(--gh-cyan)" },
  { id: "deactivated", label: "Deactivated", tone: "var(--os-text-muted)" },
  { id: "broken", label: "Broken", tone: "var(--os-err)" },
];

const OBS_LOG_LEVELS = [
  { id: "DEBUG", label: "DEBUG", color: "var(--os-text-muted)" },
  { id: "INFO", label: "INFO", color: "var(--gh-blue)" },
  { id: "AUDIT", label: "AUDIT", color: "var(--gh-purple)" },
  { id: "WARN", label: "WARN", color: "var(--gh-amber)" },
  { id: "ERROR", label: "ERROR", color: "var(--gh-red)" },
  { id: "CRITICAL", label: "CRITICAL", color: "var(--gh-pink)" },
  { id: "HEAL", label: "HEAL", color: "var(--gh-cyan)" },
];

const OBS_EXPORT_FORMATS = [
  { id: "csv", label: "CSV", ext: "csv" },
  { id: "json", label: "JSON", ext: "json" },
  { id: "jsonl", label: "JSONL", ext: "jsonl" },
  { id: "tsv", label: "TSV", ext: "tsv" },
  { id: "txt", label: "TXT", ext: "txt" },
  { id: "md", label: "Markdown", ext: "md" },
  { id: "html", label: "HTML", ext: "html" },
];

function obsStateTone(state) {
  const key = String(state || "available").toLowerCase();
  if (key === "active" || key === "repaired") return "var(--os-ok)";
  if (key === "enabled") return "var(--gh-blue)";
  if (key === "available") return "var(--gh-cyan)";
  if (key === "deactivated") return "var(--os-text-muted)";
  if (key === "broken") return "var(--os-err)";
  return "var(--os-warn)";
}

function obsLevelColor(level) {
  const up = String(level || "INFO").toUpperCase();
  if (up === "WARNING") return "var(--gh-amber)";
  const match = OBS_LOG_LEVELS.find((it) => it.id === up);
  return match ? match.color : "var(--gh-blue)";
}

function obsLevelPill(level) {
  const up = String(level || "INFO").toUpperCase();
  const display = up === "WARNING" ? "WARN" : up;
  const col = obsLevelColor(display);
  return h("span", {
    class: "os-pill os-mono",
    style: {
      "border-color": `color-mix(in srgb, ${col} 50%, transparent)`,
      color: col,
      "background-color": `color-mix(in srgb, ${col} 14%, transparent)`,
      "font-weight": "700",
      "font-size": "11px",
    },
    text: display,
  });
}

function obsStateBadge(state) {
  const key = String(state || "available").toLowerCase();
  const col = obsStateTone(key);
  return h("span", {
    class: "os-pill os-mono",
    style: {
      "border-color": `color-mix(in srgb, ${col} 52%, transparent)`,
      color: col,
      "background-color": `color-mix(in srgb, ${col} 15%, transparent)`,
      "font-weight": "700",
      "font-size": "11px",
    },
    text: key.toUpperCase(),
  });
}

function normalizeObsService(raw) {
  if (!raw || typeof raw !== "object") return null;
  const serviceId = String(raw.service_id || raw.id || "").trim();
  if (!serviceId) return null;
  const rawState = String(raw.state || raw.status || (raw.healthy ? "active" : "available")).toLowerCase();
  const validStates = new Set(["active", "enabled", "available", "deactivated", "broken", "repaired"]);
  const state = validStates.has(rawState) ? rawState : raw.healthy ? "active" : "broken";
  return {
    service_id: serviceId,
    label: String(raw.label || raw.name || serviceId),
    kind: String(raw.kind || "service"),
    source: String(raw.source || raw.pack || "core"),
    endpoint_or_path: String(raw.endpoint_or_path || raw.endpoint || raw.path || ""),
    repairable: raw.repairable !== false,
    state,
    healthy: Boolean(raw.healthy ?? (state === "active" || state === "repaired")),
    enabled: Boolean(raw.enabled ?? state !== "deactivated"),
    latency_ms: Number(raw.latency_ms ?? 0),
    last_error: String(raw.last_error || raw.error || ""),
    checked_at: String(raw.last_checked_utc || raw.checked_at || raw.updated_at || ""),
    details: raw.details && typeof raw.details === "object" ? raw.details : {},
    raw,
  };
}

function normalizeObsLog(raw) {
  if (!raw || typeof raw !== "object") return null;
  const lvlRaw = String(raw.level || raw.severity || "INFO").toUpperCase();
  const servicePart = String(raw.service || raw.service_id || raw.source || "core");
  const compPart = String(raw.component || "").trim();
  return {
    id: raw.id ?? raw.seq ?? raw.event_id ?? "",
    ts: String(raw.ts_utc || raw.ts || raw.timestamp || raw.created_at || ""),
    level: lvlRaw === "WARNING" ? "WARN" : lvlRaw,
    service: servicePart,
    component: compPart,
    event: String(raw.event_code || raw.event || raw.topic || raw.action || ""),
    duration_ms: raw.duration_ms !== undefined && raw.duration_ms !== null ? Number(raw.duration_ms) : null,
    message: String(raw.message || raw.detail || raw.summary || ""),
    trace_id: String(raw.trace_id || raw.correlation_id || ""),
    details: raw.context || raw.details || raw.payload || raw.metadata || null,
    raw,
  };
}

async function renderObservabilityView(ctx) {
  notifyPrivateSurface(false);
  const { container, params } = ctx;
  clearAndAppend(container, loadingCard("Loading Observability, Hash-Chained Audit & 6-State Service Supervisor..."));

  let sseSource = null;
  let streamActive = false;
  function closeStream() {
    if (sseSource) {
      try {
        sseSource.close();
      } catch {
        // ignore stream close error
      }
      sseSource = null;
    }
    streamActive = false;
  }
  ctx?.onCleanup?.(() => {
    closeStream();
  });

  const [overviewRes, servicesRes, auditRes, logsRes] = await Promise.all([
    fetchSoft("/api/v1/observability/overview"),
    fetchSoft("/api/v1/services"),
    fetchSoft("/api/v1/observability/audit/verify"),
    fetchSoft("/api/v1/observability/logs?limit=100"),
  ]);
  if (ctx?.isCancelled?.()) return;

  const rawServices = Array.isArray(servicesRes?.services)
    ? servicesRes.services
    : Array.isArray(servicesRes?.items)
      ? servicesRes.items
      : Array.isArray(overviewRes?.services?.services)
        ? overviewRes.services.services
        : Array.isArray(overviewRes?.services)
          ? overviewRes.services
          : [];
  let services = rawServices.map(normalizeObsService).filter(Boolean);

  const rawLogs = Array.isArray(logsRes?.logs)
    ? logsRes.logs
    : Array.isArray(logsRes?.entries)
      ? logsRes.entries
      : Array.isArray(logsRes?.records)
        ? logsRes.records
        : Array.isArray(logsRes?.items)
          ? logsRes.items
          : [];
  let logs = rawLogs.map(normalizeObsLog).filter(Boolean);

  const ovAudit = overviewRes?.audit_chain || overviewRes?.audit || {};
  let auditState = {
    verified: Boolean(
      auditRes && auditRes.ok !== false
        ? (auditRes.valid ?? auditRes.verified ?? auditRes.chain_valid ?? true)
        : (ovAudit.valid ?? ovAudit.verified ?? overviewRes?.audit_verified ?? true)
    ),
    tampered: Boolean(
      auditRes?.tampered === true ||
        auditRes?.valid === false ||
        auditRes?.verified === false ||
        ovAudit.tampered === true ||
        ovAudit.valid === false
    ),
    entries: Number(
      auditRes?.total ??
        auditRes?.entries_checked ??
        auditRes?.count ??
        ovAudit.total ??
        ovAudit.count ??
        0
    ),
    headHash: String(
      auditRes?.tip_hash ||
        auditRes?.head_hash ||
        auditRes?.latest_hash ||
        ovAudit.tip_hash ||
        ovAudit.head_hash ||
        ""
    ),
    brokenSeq: auditRes?.broken_seq ?? ovAudit.broken_seq ?? null,
    detail: String(auditRes?.detail || (Array.isArray(auditRes?.errors) && auditRes.errors[0]) || auditRes?.error || auditRes?._error || ""),
  };

  let totalLogCount = Number(
    logsRes?.total ??
      logsRes?.count ??
      overviewRes?.log_stats?.total ??
      overviewRes?.logs?.total ??
      overviewRes?.log_count ??
      logs.length
  );

  let stateFilter = String((params && params.get && params.get("state")) || "all").toLowerCase();
  if (!OBS_SERVICE_STATES.some((s) => s.id === stateFilter)) stateFilter = "all";
  let levelFilter = "ALL";
  let serviceLogFilter = "";
  let ftsQuery = "";
  let busyService = "";

  const kpiHost = h("div");
  const filterPillsHost = h("div", { class: "os-row", style: { "flex-wrap": "wrap", gap: "6px" } });
  const feedbackHost = h("div");
  const servicesGridHost = h("div", { class: "os-repo-grid" });
  const levelPillsHost = h("div", { class: "os-row", style: { "flex-wrap": "wrap", gap: "6px" } });
  const exportBarHost = h("div", { class: "os-stack", style: { gap: "8px" } });
  const streamBadgeHost = h("span");
  const logTableHost = h("div", { class: "os-stack" });

  function computeServiceCounts() {
    const counts = {
      total: services.length,
      active: 0,
      enabled: 0,
      available: 0,
      deactivated: 0,
      broken: 0,
      repaired: 0,
    };
    for (const s of services) {
      if (Object.prototype.hasOwnProperty.call(counts, s.state)) {
        counts[s.state] += 1;
      }
    }
    return counts;
  }

  function renderKpis() {
    const c = computeServiceCounts();
    const chainOk = auditState.verified && !auditState.tampered;
    const chainLabel = chainOk ? "VERIFIED" : "TAMPERED";
    clearAndAppend(
      kpiHost,
      kpiStrip([
        { label: "Total Services", value: c.total, sub: "Registered Monitors" },
        { label: "Active", value: c.active, badge: obsStateBadge("active") },
        { label: "Enabled", value: c.enabled, badge: obsStateBadge("enabled") },
        { label: "Available", value: c.available, badge: obsStateBadge("available") },
        { label: "Deactivated", value: c.deactivated, badge: obsStateBadge("deactivated") },
        {
          label: "Broken",
          value: c.broken,
          badge: statusPill(c.broken > 0 ? "failed" : "ok", c.broken > 0 ? "ALERT" : "CLEAR"),
        },
        {
          label: "Audit Hash-Chain",
          value: chainLabel,
          sub: auditState.headHash
            ? `${auditState.entries} entries | ${auditState.headHash.slice(0, 12)}`
            : `${auditState.entries} entries checked`,
          badge: statusPill(chainOk ? "verified" : "failed", chainLabel),
        },
        {
          label: "Log Count",
          value: totalLogCount.toLocaleString("en-US"),
          sub: streamActive ? "SSE Live Stream ON" : "WAL + FTS5 Store",
        },
      ])
    );
  }

  function showActionReceipt(title, ok, payload) {
    const detail =
      payload && (payload.detail || payload.message || payload.error || payload._error)
        ? String(payload.detail || payload.message || payload.error || payload._error)
        : ok
          ? `${title} completed.`
          : `${title} failed.`;
    clearAndAppend(
      feedbackHost,
      h("div", { class: "os-card os-stack", role: "status", "aria-live": "polite", style: { gap: "6px" } }, [
        h("div", { class: "os-row-between" }, [
          h("div", { class: "os-row" }, [
            statusPill(ok ? "ok" : "failed"),
            h("strong", { text: String(title) }),
            payload && payload.dry_run ? h("span", { class: "os-pill os-pill-blue", text: "DRY-RUN" }) : null,
          ]),
          h("button", {
            type: "button",
            class: "os-btn os-btn-ghost os-btn-sm",
            text: "Dismiss",
            onClick: () => clearAndAppend(feedbackHost),
          }),
        ]),
        h("p", { class: "os-mono os-muted", style: { margin: "0", "font-size": "12px" }, text: detail }),
      ])
    );
  }

  async function refreshServicesData() {
    invalidateCache("/api/v1/services");
    invalidateCache("/api/v1/observability/overview");
    const [freshSvc, freshOv] = await Promise.all([
      fetchSoft("/api/v1/services"),
      fetchSoft("/api/v1/observability/overview"),
    ]);
    if (ctx?.isCancelled?.()) return;
    const list = Array.isArray(freshSvc?.services)
      ? freshSvc.services
      : Array.isArray(freshSvc?.items)
        ? freshSvc.items
        : Array.isArray(freshOv?.services?.services)
          ? freshOv.services.services
          : Array.isArray(freshOv?.services)
            ? freshOv.services
            : null;
    if (list) {
      services = list.map(normalizeObsService).filter(Boolean);
    }
    const freshLogTotal =
      freshOv?.log_stats?.total ?? freshOv?.logs?.total ?? freshOv?.log_count;
    if (freshOv && freshOv.ok !== false && freshLogTotal !== undefined) {
      totalLogCount = Number(freshLogTotal);
    }
    renderKpis();
    renderServiceFilters();
    renderServicesGrid();
    syncServiceSelectOptions();
  }

  async function verifyAuditChainNow() {
    clearAndAppend(feedbackHost, loadingCard("Verifying SHA-256 audit hash-chain..."));
    const res = await fetchSoft("/api/v1/observability/audit/verify");
    if (ctx?.isCancelled?.()) return;
    const ok = Boolean(res && res.ok !== false && res.tampered !== true && res.valid !== false && res.verified !== false);
    auditState = {
      verified: ok,
      tampered: !ok,
      entries: Number(res?.total ?? res?.entries_checked ?? res?.count ?? auditState.entries),
      headHash: String(res?.tip_hash || res?.head_hash || res?.latest_hash || auditState.headHash),
      brokenSeq: res?.broken_seq ?? null,
      detail: String(res?.detail || (Array.isArray(res?.errors) && res.errors[0]) || res?.error || res?._error || (ok ? "Hash-chain intact." : "Hash-chain verification failed.")),
    };
    renderKpis();
    toastMsg(ok ? "Audit hash-chain VERIFIED" : "Audit hash-chain TAMPERED", ok ? "ok" : "error");
    showActionReceipt("Audit Chain Verification", ok, res);
  }

  async function handleServiceCheck(svc) {
    if (busyService) return;
    busyService = svc.service_id;
    clearAndAppend(feedbackHost, loadingCard("Probing " + svc.service_id + "..."));
    const res = await fetchSoft("/api/v1/services");
    busyService = "";
    if (ctx?.isCancelled?.()) return;
    const list = Array.isArray(res?.services) ? res.services.map(normalizeObsService).filter(Boolean) : null;
    if (list) {
      services = list;
      renderKpis();
      renderServiceFilters();
      renderServicesGrid();
      syncServiceSelectOptions();
    }
    const refreshed = services.find((item) => item.service_id === svc.service_id) || svc;
    const ok = Boolean(res && res.ok !== false && !res._error && refreshed.state !== "broken");
    toastMsg(`Probe ${svc.service_id}: ${refreshed.state.toUpperCase()}`, ok ? "ok" : "warn");
    showActionReceipt(`Check ${svc.service_id}`, ok, {
      detail: `state=${refreshed.state} healthy=${refreshed.healthy} latency=${refreshed.latency_ms}ms${refreshed.last_error ? " error=" + refreshed.last_error : ""}`,
    });
  }

  async function handleServiceRepair(svc, dryRun) {
    if (busyService) return;
    busyService = svc.service_id;
    const label = dryRun ? `Dry-Run Repair ${svc.service_id}` : `Repair Now ${svc.service_id}`;
    clearAndAppend(feedbackHost, loadingCard(label + "..."));
    const res = await fetchSoft("/api/v1/services/repair", {
      method: "POST",
      body: { service_id: svc.service_id, dry_run: Boolean(dryRun) },
    });
    busyService = "";
    if (ctx?.isCancelled?.()) return;
    const ok = Boolean(res && res.ok !== false && !res._error && !res.error);
    toastMsg(`${label}: ${ok ? "succeeded" : "failed"}`, ok ? "ok" : "error");
    showActionReceipt(label, ok, res);
    await refreshServicesData();
    await fetchFilteredLogs();
  }

  function makeRepairConfirm(svc) {
    const slot = h("span", { class: "os-row", style: { gap: "4px" } });
    function showBtn() {
      clearAndAppend(
        slot,
        h("button", {
          type: "button",
          class: "os-btn os-btn-primary os-btn-sm",
          disabled: !svc.repairable,
          text: "Repair Now",
          onClick: () => showConfirm(),
        })
      );
    }
    function showConfirm() {
      clearAndAppend(
        slot,
        h("button", {
          type: "button",
          class: "os-btn os-btn-primary os-btn-sm",
          text: "Confirm Repair",
          onClick: () => {
            showBtn();
            handleServiceRepair(svc, false);
          },
        }),
        h("button", {
          type: "button",
          class: "os-btn os-btn-ghost os-btn-sm",
          text: "Cancel",
          onClick: () => showBtn(),
        })
      );
    }
    showBtn();
    return slot;
  }

  function renderServiceFilters() {
    const c = computeServiceCounts();
    clearAndAppend(
      filterPillsHost,
      ...OBS_SERVICE_STATES.map((st) => {
        const count = st.id === "all" ? c.total : c[st.id] ?? 0;
        const active = stateFilter === st.id;
        return h("button", {
          type: "button",
          class: active ? "os-btn os-btn-primary os-btn-sm" : "os-btn os-btn-sm",
          "aria-pressed": active ? "true" : "false",
          text: `${st.label} (${count})`,
          onClick: () => {
            stateFilter = st.id;
            renderServiceFilters();
            renderServicesGrid();
          },
        });
      })
    );
  }

  function renderServicesGrid() {
    const filtered = services.filter((s) => stateFilter === "all" || s.state === stateFilter);
    if (!filtered.length) {
      clearAndAppend(
        servicesGridHost,
        emptyState(
          "No Services in State",
          stateFilter === "all"
            ? "No monitored services registered yet."
            : `No services currently in "${stateFilter}" state.`
        )
      );
      return;
    }

    clearAndAppend(
      servicesGridHost,
      ...filtered.map((svc) =>
        h("div", { class: "os-card os-stack", style: { gap: "8px" } }, [
          h("div", { class: "os-row-between" }, [
            h("div", { class: "os-row" }, [
              obsStateBadge(svc.state),
              colorBadge(svc.kind),
              h("span", { class: "os-pill os-mono", text: svc.source }),
            ]),
            h("span", {
              class: "os-muted os-mono",
              style: { "font-size": "11px" },
              text: `${Number(svc.latency_ms || 0).toFixed(1)} ms`,
            }),
          ]),
          h("div", { class: "os-stack", style: { gap: "2px" } }, [
            h("strong", { style: { color: "var(--os-heading)" }, text: svc.label }),
            h("span", { class: "os-muted os-mono", style: { "font-size": "11px" }, text: svc.service_id }),
            svc.endpoint_or_path
              ? h("span", {
                  class: "os-muted os-mono",
                  style: { "font-size": "11px", "overflow-wrap": "anywhere" },
                  text: svc.endpoint_or_path,
                })
              : null,
          ]),
          svc.last_error
            ? h(
                "div",
                {
                  class: "os-mono",
                  style: {
                    padding: "6px 8px",
                    "border-radius": "var(--os-radius-sm)",
                    background: "var(--os-err-bg)",
                    color: "var(--os-err)",
                    "font-size": "11px",
                    "overflow-wrap": "anywhere",
                  },
                  text: svc.last_error,
                }
              )
            : null,
          h("div", { class: "os-row", style: { "margin-top": "auto", "padding-top": "4px", "flex-wrap": "wrap" } }, [
            h("button", {
              type: "button",
              class: "os-btn os-btn-sm",
              text: "Check",
              onClick: () => handleServiceCheck(svc),
            }),
            h("button", {
              type: "button",
              class: "os-btn os-btn-sm",
              disabled: !svc.repairable,
              text: "Dry-Run Repair",
              onClick: () => handleServiceRepair(svc, true),
            }),
            makeRepairConfirm(svc),
            h("button", {
              type: "button",
              class: "os-btn os-btn-ghost os-btn-sm",
              text: "Inspect",
              onClick: () => {
                const os = getOS();
                if (typeof os.openDrawer === "function") {
                  os.openDrawer(
                    "Service: " + svc.service_id,
                    h("div", { class: "os-stack" }, [
                      h("div", { class: "os-row" }, [obsStateBadge(svc.state), colorBadge(svc.kind)]),
                      renderStructuredData(svc.raw),
                    ])
                  );
                }
              },
            }),
          ]),
        ])
      )
    );
  }

  function buildLogQueryParams(extra = {}) {
    const qs = new URLSearchParams();
    if (ftsQuery.trim()) {
      qs.set("query", ftsQuery.trim());
      qs.set("q", ftsQuery.trim());
    }
    if (levelFilter && levelFilter !== "ALL") qs.set("level", levelFilter);
    if (serviceLogFilter) qs.set("service", serviceLogFilter);
    for (const [k, v] of Object.entries(extra)) {
      if (v !== null && v !== undefined && String(v) !== "") qs.set(k, String(v));
    }
    return qs;
  }

  function renderExportBar() {
    const logLinks = OBS_EXPORT_FORMATS.map((fmt) => {
      const qs = buildLogQueryParams({ format: fmt.id });
      return h("a", {
        class: "os-btn os-btn-sm os-mono",
        href: safeUrl("/api/v1/observability/logs/export?" + qs.toString()),
        download: `tqr-logs.${fmt.ext}`,
        target: "_blank",
        rel: "noopener",
        text: fmt.label,
      });
    });

    const auditLinks = OBS_EXPORT_FORMATS.map((fmt) => {
      const qs = new URLSearchParams({ format: fmt.id });
      return h("a", {
        class: "os-btn os-btn-ghost os-btn-sm os-mono",
        href: safeUrl("/api/v1/observability/audit/export?" + qs.toString()),
        download: `tqr-audit.${fmt.ext}`,
        target: "_blank",
        rel: "noopener",
        text: fmt.label,
      });
    });

    clearAndAppend(
      exportBarHost,
      h("div", { class: "os-row", style: { "flex-wrap": "wrap", gap: "6px", "align-items": "center" } }, [
        h("span", { class: "os-muted", style: { "font-size": "12px", "font-weight": "600" }, text: "Export Logs:" }),
        ...logLinks,
      ]),
      h("div", { class: "os-row", style: { "flex-wrap": "wrap", gap: "6px", "align-items": "center" } }, [
        h("span", { class: "os-muted", style: { "font-size": "12px", "font-weight": "600" }, text: "Export Audit Chain:" }),
        ...auditLinks,
      ])
    );
  }

  function renderLevelPills() {
    const allActive = levelFilter === "ALL";
    const pills = [
      h("button", {
        type: "button",
        class: allActive ? "os-btn os-btn-primary os-btn-sm" : "os-btn os-btn-sm",
        "aria-pressed": allActive ? "true" : "false",
        text: "ALL LEVELS",
        onClick: () => {
          levelFilter = "ALL";
          renderLevelPills();
          renderExportBar();
          fetchFilteredLogs();
        },
      }),
      ...OBS_LOG_LEVELS.map((lv) => {
        const active = levelFilter === lv.id;
        return h("button", {
          type: "button",
          class: "os-btn os-btn-sm os-mono",
          "aria-pressed": active ? "true" : "false",
          style: {
            "border-color": active ? lv.color : `color-mix(in srgb, ${lv.color} 45%, transparent)`,
            color: lv.color,
            "background-color": active
              ? `color-mix(in srgb, ${lv.color} 24%, transparent)`
              : `color-mix(in srgb, ${lv.color} 10%, transparent)`,
            "font-weight": active ? "700" : "600",
          },
          text: lv.label,
          onClick: () => {
            levelFilter = lv.id;
            renderLevelPills();
            renderExportBar();
            fetchFilteredLogs();
          },
        });
      }),
    ];
    clearAndAppend(levelPillsHost, ...pills);
  }

  function renderLogsTable() {
    const needle = ftsQuery.trim().toLowerCase();
    const visible = logs.filter((entry) => {
      if (levelFilter !== "ALL" && entry.level !== levelFilter) return false;
      if (serviceLogFilter && entry.service !== serviceLogFilter) return false;
      if (!needle) return true;
      const hay = [entry.level, entry.service, entry.event, entry.message, entry.trace_id].join(" ").toLowerCase();
      return hay.includes(needle);
    });

    if (!visible.length) {
      clearAndAppend(
        logTableHost,
        emptyState("No Log Entries Matched", "Adjust the FTS5 search query, level pill, or service filter.")
      );
      return;
    }

    clearAndAppend(
      logTableHost,
      h("div", { class: "os-table-wrap" }, [
        h("table", { class: "os-table" }, [
          h("thead", null, h("tr", null, [
            h("th", { text: "Level" }),
            h("th", { text: "Service" }),
            h("th", { text: "Event" }),
            h("th", { text: "Message" }),
            h("th", { text: "Timestamp" }),
          ])),
          h(
            "tbody",
            null,
            visible.slice(0, 150).map((entry) =>
              h("tr", null, [
                h("td", null, obsLevelPill(entry.level)),
                h("td", { class: "os-mono", style: { "font-size": "12px" }, text: entry.service }),
                h("td", { class: "os-mono os-muted", style: { "font-size": "11px" }, text: entry.event || "-" }),
                h("td", { style: { "max-width": "520px", "overflow-wrap": "anywhere" }, text: entry.message || "-" }),
                h("td", { class: "os-muted os-mono", style: { "font-size": "11px", "white-space": "nowrap" }, text: formatRelativeTime(entry.ts) }),
              ])
            )
          ),
        ]),
      ])
    );
  }

  async function fetchFilteredLogs() {
    const qs = buildLogQueryParams({ limit: "100" });
    const res = await fetchSoft("/api/v1/observability/logs?" + qs.toString());
    if (ctx?.isCancelled?.()) return;
    const arr = Array.isArray(res?.logs)
      ? res.logs
      : Array.isArray(res?.entries)
        ? res.entries
        : Array.isArray(res?.items)
          ? res.items
          : [];
    logs = arr.map(normalizeObsLog).filter(Boolean);
    if (res && res.total !== undefined) {
      totalLogCount = Number(res.total);
      renderKpis();
    }
    renderLogsTable();
  }

  function renderStreamBadge() {
    clearAndAppend(
      streamBadgeHost,
      statusPill(streamActive ? "active" : "deactivated", streamActive ? "SSE LIVE" : "SSE PAUSED")
    );
  }

  function pushLiveLogEvent(rawData) {
    if (!rawData) return;
    let parsed = null;
    try {
      parsed = JSON.parse(String(rawData));
    } catch {
      parsed = { level: "INFO", service: "stream", message: String(rawData), ts: new Date().toISOString() };
    }
    const norm = normalizeObsLog(parsed);
    if (!norm) return;
    logs = [norm, ...logs].slice(0, 250);
    totalLogCount += 1;
    renderKpis();
    renderLogsTable();
  }

  function toggleLiveStream() {
    if (streamActive) {
      closeStream();
      renderStreamBadge();
      renderKpis();
      toastMsg("Live SSE log stream paused", "info");
      return;
    }
    if (typeof EventSource !== "function") {
      toastMsg("EventSource is not supported in this browser", "warn");
      return;
    }
    const qs = buildLogQueryParams();
    const url = safeUrl("/api/v1/observability/logs/stream" + (qs.toString() ? "?" + qs.toString() : ""));
    try {
      sseSource = new EventSource(url);
      streamActive = true;
      renderStreamBadge();
      renderKpis();
      sseSource.onmessage = (ev) => pushLiveLogEvent(ev.data);
      sseSource.addEventListener("log", (ev) => pushLiveLogEvent(ev.data));
      sseSource.onerror = () => {
        if (sseSource && sseSource.readyState === 2) {
          closeStream();
          renderStreamBadge();
          renderKpis();
        }
      };
      toastMsg("Live SSE log stream connected", "ok");
    } catch (err) {
      closeStream();
      renderStreamBadge();
      toastMsg("Unable to open SSE stream: " + String(err), "error");
    }
  }

  const ftsInput = h("input", {
    class: "os-input",
    type: "search",
    placeholder: "FTS5 search logs (message, service, event, error)...",
    "aria-label": "FTS5 log search",
    style: { flex: "1", "min-width": "220px" },
    onInput: (e) => {
      ftsQuery = e.target.value;
      renderExportBar();
      renderLogsTable();
    },
  });

  const serviceSelect = h("select", {
    class: "os-select",
    "aria-label": "Filter logs by service",
    onChange: (e) => {
      serviceLogFilter = e.target.value;
      renderExportBar();
      fetchFilteredLogs();
    },
  });

  function syncServiceSelectOptions() {
    const names = new Set();
    for (const s of services) names.add(s.service_id);
    for (const l of logs) if (l.service) names.add(l.service);
    const sorted = Array.from(names).sort();
    clearAndAppend(
      serviceSelect,
      h("option", { value: "", text: `All Services (${sorted.length})` }),
      ...sorted.map((id) => h("option", { value: id, text: id, selected: id === serviceLogFilter }))
    );
  }

  const streamToggleBtn = h("button", {
    type: "button",
    class: "os-btn os-btn-sm",
    text: "Toggle Live SSE Stream",
    onClick: () => toggleLiveStream(),
  });

  const supervisorSection = h("div", { class: "os-card os-stack" }, [
    h("div", { class: "os-row-between", style: { "flex-wrap": "wrap", gap: "8px" } }, [
      h("div", { class: "os-row" }, [
        iconBadge("S", "cyan"),
        h("h3", { class: "os-card-title", text: "6-State Service Supervisor & Self-Healing" }),
      ]),
      h("div", { class: "os-row" }, [
        h("button", {
          type: "button",
          class: "os-btn os-btn-sm",
          text: "Verify Audit Chain",
          onClick: () => verifyAuditChainNow(),
        }),
        h("button", {
          type: "button",
          class: "os-btn os-btn-primary os-btn-sm",
          text: "Refresh Services",
          onClick: () => refreshServicesData(),
        }),
      ]),
    ]),
    filterPillsHost,
    feedbackHost,
    servicesGridHost,
  ]);

  const logsSection = h("div", { class: "os-card os-stack" }, [
    h("div", { class: "os-row-between", style: { "flex-wrap": "wrap", gap: "8px" } }, [
      h("div", { class: "os-row" }, [
        iconBadge("L", "purple"),
        h("h3", { class: "os-card-title", text: "Colorful Live Log Monitor & Multi-Format Exporter" }),
        streamBadgeHost,
      ]),
      h("div", { class: "os-row" }, [
        streamToggleBtn,
        h("button", {
          type: "button",
          class: "os-btn os-btn-sm",
          text: "Reload Logs",
          onClick: () => fetchFilteredLogs(),
        }),
      ]),
    ]),
    levelPillsHost,
    h(
      "form",
      {
        class: "os-row",
        style: { "flex-wrap": "wrap" },
        onSubmit: (ev) => {
          ev.preventDefault();
          fetchFilteredLogs();
        },
      },
      [
        ftsInput,
        serviceSelect,
        h("button", { type: "submit", class: "os-btn os-btn-primary os-btn-sm", text: "Search FTS5" }),
        h("button", {
          type: "button",
          class: "os-btn os-btn-ghost os-btn-sm",
          text: "Clear",
          onClick: () => {
            ftsQuery = "";
            ftsInput.value = "";
            levelFilter = "ALL";
            serviceLogFilter = "";
            serviceSelect.value = "";
            renderLevelPills();
            renderExportBar();
            fetchFilteredLogs();
          },
        }),
      ]
    ),
    exportBarHost,
    logTableHost,
  ]);

  clearAndAppend(container, h("div", { class: "os-stack" }, [kpiHost, supervisorSection, logsSection]));
  syncServiceSelectOptions();
  renderKpis();
  renderServiceFilters();
  renderServicesGrid();
  renderLevelPills();
  renderExportBar();
  renderStreamBadge();
  renderLogsTable();
}

// =========================================================================
// 15. Bio-Cybernetic Evolution, Homeostasis & Epistasis Studio
// =========================================================================

const EVO_EXPORT_FORMATS = [
  { id: "json", label: "JSON", ext: "json" },
  { id: "jsonl", label: "JSONL", ext: "jsonl" },
  { id: "csv", label: "CSV", ext: "csv" },
  { id: "tsv", label: "TSV", ext: "tsv" },
  { id: "txt", label: "TXT", ext: "txt" },
  { id: "md", label: "Markdown", ext: "md" },
  { id: "html", label: "HTML", ext: "html" },
];

function evoStatusTone(status) {
  const key = String(status || "HOMEOSTATIC").toUpperCase();
  if (key === "HOMEOSTATIC" || key === "MUTUALISTIC" || key === "NEUTRAL" || key === "ADAPTIVE_ADDITIVE") {
    return "var(--os-ok)";
  }
  if (key === "COMMENSAL") return "var(--gh-cyan)";
  if (key === "ALLOSTATIC_STRESS" || key === "PLEIOTROPIC_SHIFT") return "var(--os-warn)";
  if (key === "DISEQUILIBRIUM" || key === "PARASITIC_OR_PATHOGENIC" || key === "DELETERIOUS_SALTATION") {
    return "var(--os-err)";
  }
  return "var(--gh-blue)";
}

function evoColoredBadge(label, toneOverride = null) {
  const clean = String(label || "UNKNOWN").toUpperCase();
  const col = toneOverride || evoStatusTone(clean);
  return h("span", {
    class: "os-pill os-mono",
    style: {
      "border-color": `color-mix(in srgb, ${col} 52%, transparent)`,
      color: col,
      "background-color": `color-mix(in srgb, ${col} 15%, transparent)`,
      "font-weight": "700",
      "font-size": "11px",
    },
    text: clean,
  });
}

function normalizeEvoSetpoints(rawSetpoints) {
  if (Array.isArray(rawSetpoints)) {
    return rawSetpoints
      .filter((item) => item && typeof item === "object")
      .map((item) => ({
        name: String(item.name || item.metric || item.id || "setpoint"),
        value: Number(item.value ?? item.actual ?? item.current ?? 0),
        target: Number(item.target ?? item.setpoint ?? 1),
        tolerance: Number(item.tolerance ?? 0.2),
        loss: Number(item.loss ?? item.taguchi_loss ?? 0),
        status: String(item.status || (Number(item.loss ?? 0) <= 0.1 ? "ok" : "warn")),
      }));
  }
  if (rawSetpoints && typeof rawSetpoints === "object") {
    return Object.entries(rawSetpoints).map(([name, val]) => {
      if (val && typeof val === "object") {
        return {
          name: String(val.name || name),
          value: Number(val.value ?? val.actual ?? val.current ?? 0),
          target: Number(val.target ?? val.setpoint ?? 1),
          tolerance: Number(val.tolerance ?? 0.2),
          loss: Number(val.loss ?? val.taguchi_loss ?? 0),
          status: String(val.status || (Number(val.loss ?? 0) <= 0.1 ? "ok" : "warn")),
        };
      }
      return {
        name: String(name),
        value: Number(val ?? 0),
        target: 1,
        tolerance: 0.2,
        loss: 0,
        status: "ok",
      };
    });
  }
  return [];
}

function normalizeEvoSymbionts(statusData) {
  const candidates =
    statusData?.symbionts ||
    statusData?.ecology ||
    statusData?.castes ||
    [];
  if (Array.isArray(candidates)) {
    return candidates
      .filter((item) => item && typeof item === "object")
      .map((item) => {
        const surfaces =
          Number(item.hookimpls_count ?? 0) +
          Number(item.cli_commands_count ?? 0) +
          Number(item.mcp_tools_count ?? 0) +
          Number(item.fastapi_routes_count ?? 0) +
          Number(item.workbench_views_count ?? 0);
        return {
          component_id: String(item.component_id || item.name || item.id || item.pack || "unknown"),
          caste: String(item.caste || "forager_specialist"),
          symbiosis: String(item.symbiosis || item.ecology || "MUTUALISTIC").toUpperCase(),
          tier: String(item.tier || "public"),
          version: String(item.version || ""),
          pleiotropy: Number(item.pleiotropy_index ?? item.pleiotropy ?? surfaces),
        };
      });
  }
  if (candidates && typeof candidates === "object") {
    return Object.entries(candidates).map(([compId, item]) => {
      if (item && typeof item === "object") {
        return {
          component_id: String(item.component_id || compId),
          caste: String(item.caste || "forager_specialist"),
          symbiosis: String(item.symbiosis || item.ecology || "MUTUALISTIC").toUpperCase(),
          tier: String(item.tier || "public"),
          version: String(item.version || ""),
          pleiotropy: Number(item.pleiotropy_index ?? item.pleiotropy ?? 0),
        };
      }
      return {
        component_id: String(compId),
        caste: String(item || "forager_specialist"),
        symbiosis: "MUTUALISTIC",
        tier: "public",
        version: "",
        pleiotropy: 0,
      };
    });
  }
  return [];
}

function renderTinbergenPanel(host, target, data) {
  if (!data || data.ok === false || data._error) {
    clearAndAppend(
      host,
      errBox("Tinbergen 4-Questions Lookup", data && (data._error || data.error || "Unable to inspect target"))
    );
    return;
  }
  if (data.found === false) {
    clearAndAppend(
      host,
      emptyState(
        "Target Not Found: " + String(target || ""),
        "Specify core or an installed symbiont pack slug."
      )
    );
    return;
  }

  const quadrants = [
    { key: "mechanism", num: "1", title: "Mechanism (Causation)", color: "blue" },
    { key: "ontogeny", num: "2", title: "Ontogeny (Development)", color: "purple" },
    { key: "adaptive_value", num: "3", title: "Adaptive Value (Function)", color: "green" },
    { key: "phylogeny", num: "4", title: "Phylogeny (Evolutionary Lineage)", color: "cyan" },
  ];

  clearAndAppend(
    host,
    h("div", { class: "os-row-between", style: { "margin-bottom": "4px" } }, [
      h("div", { class: "os-row" }, [
        h("strong", { text: "Target: " + String(data.target || target || "core") }),
        statusPill("verified", "4Q READY"),
      ]),
      h("span", { class: "os-muted os-mono", style: { "font-size": "11px" }, text: "Tinbergen (1963) Ethological Frame" }),
    ]),
    h(
      "div",
      {
        class: "os-grid",
        style: { "grid-template-columns": "repeat(auto-fit, minmax(260px, 1fr))" },
      },
      quadrants.map((q) => {
        const val = data[q.key];
        let bodyNode;
        if (val && typeof val === "object") {
          bodyNode = renderStructuredData(val);
        } else {
          bodyNode = h("p", {
            class: "os-muted",
            style: { margin: "0", "font-size": "12px", "overflow-wrap": "anywhere" },
            text: String(val ?? "No data reported."),
          });
        }
        return h("div", { class: "os-card os-stack", style: { gap: "6px" } }, [
          h("div", { class: "os-row" }, [
            iconBadge(q.num, q.color),
            h("strong", { text: q.title }),
          ]),
          bodyNode,
        ]);
      })
    )
  );
}

async function renderEvolutionView(ctx) {
  notifyPrivateSurface(false);
  const { container, params } = ctx;
  clearAndAppend(
    container,
    loadingCard("Loading Bio-Cybernetic Evolution, Homeostasis, Epistasis & Tinbergen 4Q...")
  );

  const initialTarget = String((params && params.get && params.get("target")) || "core").trim() || "core";

  const [statusRes, epistasisRes, lineageRes, tinbergenRes] = await Promise.all([
    fetchSoft("/api/v1/evolution/status"),
    fetchSoft("/api/v1/evolution/epistasis"),
    fetchSoft("/api/v1/evolution/lineage"),
    fetchSoft("/api/v1/evolution/tinbergen/" + encodeURIComponent(initialTarget)),
  ]);
  if (ctx?.isCancelled?.()) return;

  let statusData = statusRes && statusRes.ok !== false && !statusRes._error ? statusRes : {};
  let epistasisData = epistasisRes && epistasisRes.ok !== false && !epistasisRes._error ? epistasisRes : {};
  let lineageData = lineageRes && lineageRes.ok !== false && !lineageRes._error ? lineageRes : {};
  let selectedTarget = initialTarget;

  const kpiHost = h("div");
  const setpointsHost = h("div", { class: "os-stack" });
  const symbiontsHost = h("div", { class: "os-stack" });
  const epistasisHost = h("div", { class: "os-stack" });
  const tinbergenHost = h("div", { class: "os-stack" });
  const simResultHost = h("div", { class: "os-stack" });
  const lineageHost = h("div", { class: "os-stack" });

  function getLineageRows() {
    if (Array.isArray(lineageData?.lineage)) return lineageData.lineage;
    if (Array.isArray(lineageData?.entries)) return lineageData.entries;
    if (Array.isArray(lineageData?.items)) return lineageData.items;
    if (Array.isArray(lineageData)) return lineageData;
    return [];
  }

  function renderAllSections() {
    const homeoIdx = Number(statusData.homeostasis_index ?? 0);
    const allostaticLoad = Number(statusData.allostatic_load ?? 0);
    const taguchiScore = Number(statusData.taguchi_robustness_score ?? 0);
    const homeoStatus = String(statusData.status || "HOMEOSTATIC").toUpperCase();

    const ashbyObj = statusData.ashby && typeof statusData.ashby === "object" ? statusData.ashby : statusData;
    const ashbyRatio = Number(ashbyObj.ashby_ratio ?? ashbyObj.variety_ratio ?? 0);
    const regVar = Number(ashbyObj.regulator_variety ?? ashbyObj.regulator_states ?? 0);
    const distVar = Number(ashbyObj.disturbance_variety ?? ashbyObj.disturbance_states ?? 0);
    const ashbyOk = Boolean(ashbyObj.variety_sufficient ?? ashbyObj.sufficient ?? ashbyRatio >= 1.0);

    const mayObj = statusData.may && typeof statusData.may === "object" ? statusData.may : statusData;
    const dampingMargin = Number(mayObj.damping_margin ?? mayObj.stability_margin ?? 0);
    const mayStable = Boolean(mayObj.dynamically_stable ?? mayObj.stable ?? dampingMargin > 0);
    const symbCount = Number(mayObj.symbiont_count ?? statusData.symbiont_count ?? 0);
    const couplingDensity = Number(mayObj.coupling_density ?? mayObj.connectance ?? 0);

    const epiConflictCount = Number(
      epistasisData.conflict_count ??
        statusData.epistasis?.conflict_count ??
        (Array.isArray(epistasisData.epistatic_conflicts) ? epistasisData.epistatic_conflicts.length : 0)
    );
    const epiLethalCount = Number(
      epistasisData.synthetic_lethal_count ?? statusData.epistasis?.synthetic_lethal_count ?? 0
    );
    const epiPolicingCount = Number(
      epistasisData.policing_violation_count ??
        statusData.epistasis?.policing_violation_count ??
        (Array.isArray(epistasisData.policing_violations) ? epistasisData.policing_violations.length : 0)
    );
    const totalConflicts = epiConflictCount + epiPolicingCount;

    const quorumMet = Boolean(statusData.quorum_met ?? true);

    // 1. 6-card Bio-Cybernetic KPI Strip
    clearAndAppend(
      kpiHost,
      kpiStrip([
        {
          label: "Homeostasis Index",
          value: Number.isFinite(homeoIdx) ? homeoIdx.toFixed(3) : "-",
          sub: `Taguchi Robustness: ${Number.isFinite(taguchiScore) ? taguchiScore.toFixed(1) : "-"}/100`,
          badge: evoColoredBadge(homeoStatus),
        },
        {
          label: "Allostatic Load",
          value: Number.isFinite(allostaticLoad) ? allostaticLoad.toFixed(3) : "-",
          sub: "Cumulative Deviation Stress",
          badge: statusPill(allostaticLoad <= 0.15 ? "ok" : allostaticLoad <= 0.4 ? "warn" : "failed"),
        },
        {
          label: "Ashby Variety Ratio",
          value: Number.isFinite(ashbyRatio) ? ashbyRatio.toFixed(2) + "x" : "-",
          sub: `Regulator ${regVar} vs Disturbance ${distVar}`,
          badge: statusPill(ashbyOk ? "ok" : "failed", ashbyOk ? "SUFFICIENT" : "DEFICIT"),
        },
        {
          label: "May Stability Margin",
          value: Number.isFinite(dampingMargin) ? dampingMargin.toFixed(3) : "-",
          sub: `N=${symbCount} | C=${Number.isFinite(couplingDensity) ? couplingDensity.toFixed(2) : "0.00"}`,
          badge: statusPill(mayStable ? "ok" : "failed", mayStable ? "STABLE" : "UNSTABLE"),
        },
        {
          label: "Epistatic Conflicts",
          value: totalConflicts,
          sub: `Lethal: ${epiLethalCount} | Policing: ${epiPolicingCount}`,
          badge: statusPill(
            epiLethalCount > 0 ? "failed" : totalConflicts > 0 ? "warn" : "ok",
            epiLethalCount > 0 ? "LETHAL" : totalConflicts > 0 ? "CONFLICT" : "CLEAR"
          ),
        },
        {
          label: "Quorum Status",
          value: quorumMet ? "QUORUM MET" : "DEGRADED",
          sub: "5-Gate Stigmergic Quorum",
          badge: statusPill(quorumMet ? "verified" : "failed", quorumMet ? "MET" : "DEGRADED"),
        },
      ])
    );

    // 2. Physiological Setpoints & Taguchi Loss Bars
    const setpoints = normalizeEvoSetpoints(statusData.setpoints);
    if (!setpoints.length) {
      clearAndAppend(
        setpointsHost,
        emptyState("No Physiological Setpoints", "Run /api/v1/evolution/status to populate setpoint telemetry.")
      );
    } else {
      clearAndAppend(
        setpointsHost,
        h("div", { class: "os-row-between" }, [
          h("span", { class: "os-muted", style: { "font-size": "12px" }, text: "Taguchi Quadratic Loss L(y) = k * ((y - m) / delta)^2" }),
          h("span", {
            class: "os-pill os-pill-ok os-mono",
            text: `Robustness: ${Number.isFinite(taguchiScore) ? taguchiScore.toFixed(1) : "0.0"} / 100`,
          }),
        ]),
        h(
          "div",
          {
            class: "os-grid",
            style: { "grid-template-columns": "repeat(auto-fit, minmax(240px, 1fr))" },
          },
          setpoints.map((sp) => {
            const pct = Math.max(0, Math.min(100, Math.round(sp.loss * 100)));
            const tone = sp.loss <= 0.1 ? "ok" : sp.loss <= 0.35 ? "warn" : "err";
            return h("div", { class: "os-kv-item os-stack", style: { gap: "6px" } }, [
              h("div", { class: "os-row-between" }, [
                h("strong", { style: { "font-size": "12px" }, text: humanizeToken(sp.name) }),
                statusPill(tone, `L=${sp.loss.toFixed(3)}`),
              ]),
              h("div", { class: "os-row-between os-mono os-muted", style: { "font-size": "11px" } }, [
                h("span", { text: `Actual: ${sp.value.toFixed(3)}` }),
                h("span", { text: `Target: ${sp.target.toFixed(3)}` }),
              ]),
              h("div", { class: "os-conf-bar" }, [
                h("div", {
                  class: "os-conf-fill",
                  dataset: { tone },
                  style: { width: `${Math.max(4, pct)}%` },
                }),
              ]),
            ]);
          })
        )
      );
    }

    // 3. Eusocial Caste & Symbiont Ecology Badges
    const symbionts = normalizeEvoSymbionts(statusData);
    if (!symbionts.length) {
      clearAndAppend(
        symbiontsHost,
        emptyState("No Active Symbionts", "Only core kernel detected or telemetry unavailable.")
      );
    } else {
      const symCounts = { MUTUALISTIC: 0, COMMENSAL: 0, PARASITIC_OR_PATHOGENIC: 0 };
      for (const s of symbionts) {
        if (Object.prototype.hasOwnProperty.call(symCounts, s.symbiosis)) {
          symCounts[s.symbiosis] += 1;
        }
      }
      clearAndAppend(
        symbiontsHost,
        h("div", { class: "os-row", style: { "flex-wrap": "wrap", gap: "6px" } }, [
          evoColoredBadge(`MUTUALISTIC: ${symCounts.MUTUALISTIC}`, "var(--os-ok)"),
          evoColoredBadge(`COMMENSAL: ${symCounts.COMMENSAL}`, "var(--gh-cyan)"),
          evoColoredBadge(`PARASITIC_OR_PATHOGENIC: ${symCounts.PARASITIC_OR_PATHOGENIC}`, "var(--os-err)"),
        ]),
        h(
          "div",
          { class: "os-repo-grid" },
          symbionts.map((sym) =>
            h("div", { class: "os-card os-stack", style: { gap: "6px" } }, [
              h("div", { class: "os-row-between" }, [
                h("strong", { class: "os-mono", text: sym.component_id }),
                evoColoredBadge(sym.symbiosis),
              ]),
              h("div", { class: "os-row", style: { "flex-wrap": "wrap", gap: "4px" } }, [
                colorBadge(sym.caste),
                h("span", { class: "os-pill os-mono", text: sym.tier }),
                sym.version ? h("span", { class: "os-muted os-mono", style: { "font-size": "11px" }, text: "v" + sym.version }) : null,
              ]),
              h("div", { class: "os-row-between", style: { "margin-top": "auto" } }, [
                h("span", { class: "os-muted os-mono", style: { "font-size": "11px" }, text: `Pleiotropy: ${sym.pleiotropy}` }),
                h("button", {
                  type: "button",
                  class: "os-btn os-btn-ghost os-btn-sm",
                  text: "Inspect 4Q",
                  onClick: () => loadTinbergenTarget(sym.component_id),
                }),
              ]),
            ])
          )
        )
      );
    }

    // 4. Epistasis & Worker-Policing Table
    const conflicts = Array.isArray(epistasisData.epistatic_conflicts)
      ? epistasisData.epistatic_conflicts
      : [];
    const policing = Array.isArray(epistasisData.policing_violations)
      ? epistasisData.policing_violations
      : [];
    const combinedRows = [
      ...policing.map((item) => ({
        category: "WORKER_POLICING",
        kind: String(item.kind || item.conflict_kind || item.code || "POLICING"),
        severity: String(item.severity || "SYNTHETIC_LETHAL").toUpperCase(),
        actors: [
          item.component || item.component_id || item.candidate_id || "",
          item.partner || item.partner_id || "",
          item.symbol ? "[" + String(item.symbol) + "]" : "",
        ]
          .filter(Boolean)
          .join(" -> "),
        detail: [item.detail || item.message || "", item.recipe ? "Recipe: " + String(item.recipe) : ""]
          .filter(Boolean)
          .join(" | "),
      })),
      ...conflicts.map((item) => ({
        category: "PAIRWISE_EPISTASIS",
        kind: String(item.kind || item.conflict_kind || item.code || "EPISTASIS"),
        severity: String(item.severity || "ERROR").toUpperCase(),
        actors: [
          item.component_a || item.component || item.candidate_id || "",
          item.component_b || item.partner || item.partner_id || "",
          item.symbol ? "[" + String(item.symbol) + "]" : "",
        ]
          .filter(Boolean)
          .join(" <-> "),
        detail: [item.detail || item.message || "", item.recipe ? "Recipe: " + String(item.recipe) : ""]
          .filter(Boolean)
          .join(" | "),
      })),
    ];

    if (!combinedRows.length) {
      clearAndAppend(
        epistasisHost,
        emptyState(
          "Zero Epistatic Conflicts & Policing Violations",
          `Checked ${Number(epistasisData.matrix_pairs_checked ?? 0)} symbiont pair(s) cleanly.`
        )
      );
    } else {
      clearAndAppend(
        epistasisHost,
        h("div", { class: "os-table-wrap" }, [
          h("table", { class: "os-table" }, [
            h("thead", null, h("tr", null, [
              h("th", { text: "Category" }),
              h("th", { text: "Kind" }),
              h("th", { text: "Severity" }),
              h("th", { text: "Components" }),
              h("th", { text: "Detail / Canalization Recipe" }),
            ])),
            h(
              "tbody",
              null,
              combinedRows.map((row) =>
                h("tr", null, [
                  h("td", { class: "os-mono", style: { "font-size": "11px" }, text: row.category }),
                  h("td", { class: "os-mono", style: { "font-size": "11px" }, text: row.kind }),
                  h("td", null, statusPill(row.severity === "WARN" ? "warn" : "failed", row.severity)),
                  h("td", { class: "os-mono", style: { "font-size": "12px" }, text: row.actors || "-" }),
                  h("td", { style: { "max-width": "420px", "overflow-wrap": "anywhere" }, text: row.detail || "-" }),
                ])
              )
            ),
          ]),
        ])
      );
    }

    // 7. Phylogenetic Lineage Table
    const lineageRows = getLineageRows();
    if (!lineageRows.length) {
      clearAndAppend(
        lineageHost,
        emptyState("No Phylogenetic Lineage Recorded", "Install or update a pack to record genotype lineage history.")
      );
    } else {
      clearAndAppend(
        lineageHost,
        h("div", { class: "os-table-wrap" }, [
          h("table", { class: "os-table" }, [
            h("thead", null, h("tr", null, [
              h("th", { text: "Component" }),
              h("th", { text: "Version" }),
              h("th", { text: "Mutation Class" }),
              h("th", { text: "Shock" }),
              h("th", { text: "Pleiotropy" }),
              h("th", { text: "Canalization" }),
              h("th", { text: "Genotype SHA-256" }),
              h("th", { text: "Recorded" }),
            ])),
            h(
              "tbody",
              null,
              lineageRows.slice(0, 100).map((row) =>
                h("tr", null, [
                  h("td", { class: "os-mono", text: String(row.component_id || "-") }),
                  h("td", { class: "os-mono", text: String(row.version || "-") }),
                  h("td", null, evoColoredBadge(row.mutation_class || "NEUTRAL")),
                  h("td", { class: "os-mono", text: Number(row.shock_index ?? 0).toFixed(3) }),
                  h("td", { class: "os-mono", text: String(row.pleiotropy_index ?? 0) }),
                  h("td", { class: "os-mono", text: Number(row.canalization_score ?? 0).toFixed(3) }),
                  h("td", {
                    class: "os-mono os-muted",
                    style: { "font-size": "11px" },
                    text: String(row.genotype_sha256 || "").slice(0, 12) || "-",
                  }),
                  h("td", {
                    class: "os-muted os-mono",
                    style: { "font-size": "11px", "white-space": "nowrap" },
                    text: formatRelativeTime(row.created_at || row.ts_utc || ""),
                  }),
                ])
              )
            ),
          ]),
        ])
      );
    }

    syncTinbergenOptions(symbionts);
  }

  // Tinbergen 4-Questions Controls
  const tinbergenSelect = h("select", {
    class: "os-select",
    "aria-label": "Select Tinbergen inspection target",
    onChange: (ev) => {
      const val = String(ev.target.value || "core").trim();
      tinbergenInput.value = val;
      loadTinbergenTarget(val);
    },
  });

  const tinbergenInput = h("input", {
    class: "os-input os-mono",
    type: "text",
    value: selectedTarget,
    placeholder: "core or symbiont slug...",
    "aria-label": "Tinbergen target slug",
    style: { flex: "1", "min-width": "180px" },
  });

  function syncTinbergenOptions(symbionts) {
    const names = ["core"];
    for (const s of symbionts) {
      if (s.component_id && !names.includes(s.component_id)) {
        names.push(s.component_id);
      }
    }
    if (selectedTarget && !names.includes(selectedTarget)) {
      names.push(selectedTarget);
    }
    clearAndAppend(
      tinbergenSelect,
      ...names.map((name) =>
        h("option", { value: name, text: name, selected: name === selectedTarget })
      )
    );
  }

  async function loadTinbergenTarget(targetName) {
    const clean = String(targetName || "core").trim() || "core";
    selectedTarget = clean;
    tinbergenInput.value = clean;
    clearAndAppend(tinbergenHost, loadingCard("Inspecting Tinbergen 4Q for " + clean + "..."));
    const res = await fetchSoft("/api/v1/evolution/tinbergen/" + encodeURIComponent(clean));
    if (ctx?.isCancelled?.()) return;
    renderTinbergenPanel(tinbergenHost, clean, res);
  }

  // Mutation Shock Simulator Form (POST /api/v1/evolution/simulate with X-TQR-Workbench: 1)
  const simTargetInput = h("input", {
    class: "os-input os-mono",
    type: "text",
    placeholder: "Candidate pack slug or local pack directory path...",
    "aria-label": "Candidate target for shock simulation",
    style: { flex: "2", "min-width": "240px" },
  });

  const simMaxShockInput = h("input", {
    class: "os-input os-mono",
    type: "number",
    step: "0.05",
    min: "0",
    max: "1",
    value: "0.25",
    "aria-label": "Max shock index threshold",
    style: { width: "110px" },
  });

  const simAllowSaltCb = h("input", {
    type: "checkbox",
    "aria-label": "Allow saltation override",
  });

  const simSubmitBtn = h("button", {
    type: "submit",
    class: "os-btn os-btn-primary os-btn-sm",
    text: "Simulate Mutation Shock",
  });

  async function runShockSimulation(ev) {
    ev.preventDefault();
    const candidate = String(simTargetInput.value || "").trim();
    if (!candidate) {
      toastMsg("Enter a candidate pack slug or path to simulate", "warn");
      return;
    }
    const maxShock = Number(simMaxShockInput.value || 0.25);
    const allowSalt = Boolean(simAllowSaltCb.checked);
    simSubmitBtn.disabled = true;
    clearAndAppend(simResultHost, loadingCard("Simulating mutation shock for " + candidate + "..."));
    const res = await fetchSoft("/api/v1/evolution/simulate", {
      method: "POST",
      headers: { "X-TQR-Workbench": "1" },
      body: {
        target: candidate,
        source: candidate,
        max_shock_index: Number.isFinite(maxShock) ? maxShock : 0.25,
        allow_saltation: allowSalt,
      },
    });
    simSubmitBtn.disabled = false;
    if (ctx?.isCancelled?.()) return;
    if (!res || res.ok === false || res._error) {
      toastMsg("Shock simulation failed", "error");
      clearAndAppend(
        simResultHost,
        errBox("Mutation Shock Simulator", res && (res._error || res.error || "Simulation error"))
      );
      return;
    }
    const allowed = Boolean(res.allowed);
    const mut = res.mutation && typeof res.mutation === "object" ? res.mutation : {};
    const recipes = Array.isArray(res.canalization_recipes) ? res.canalization_recipes : [];
    toastMsg(
      "Simulation " + String(res.candidate_id || candidate) + ": " + (allowed ? "ALLOWED" : "DAMPED / BLOCKED"),
      allowed ? "ok" : "warn"
    );
    clearAndAppend(
      simResultHost,
      h("div", { class: "os-card os-stack", style: { gap: "8px" } }, [
        h("div", { class: "os-row-between", style: { "flex-wrap": "wrap", gap: "6px" } }, [
          h("div", { class: "os-row" }, [
            statusPill(allowed ? "ok" : "failed", allowed ? "ALLOWED" : "BLOCKED"),
            h("strong", { class: "os-mono", text: String(res.candidate_id || candidate) }),
            mut.mutation_class ? evoColoredBadge(mut.mutation_class) : null,
          ]),
          res.blocked_reason
            ? h("span", { class: "os-mono", style: { color: "var(--os-err)", "font-size": "12px" }, text: String(res.blocked_reason) })
            : h("span", { class: "os-muted os-mono", style: { "font-size": "12px" }, text: "Safe for gradual co-evolution" }),
        ]),
        renderStructuredData({
          mutation_class: mut.mutation_class || "-",
          shock_index: mut.shock_index ?? "-",
          pleiotropy_index: mut.pleiotropy_index ?? "-",
          canalization_score: mut.canalization_score ?? "-",
          fisher_survival_prob: mut.fisher_survival_prob ?? "-",
          epistasis_passed: res.epistasis?.passed ?? true,
          synthetic_lethal_count: res.epistasis?.synthetic_lethal_count ?? 0,
        }),
        recipes.length
          ? h("div", { class: "os-stack", style: { gap: "4px" } }, [
              h("strong", { style: { "font-size": "12px" }, text: `Canalization Recipes (${recipes.length})` }),
              h(
                "ul",
                { style: { margin: "0", "padding-left": "18px", "font-size": "12px" } },
                recipes.map((rcp) =>
                  h("li", {
                    class: "os-mono",
                    text: typeof rcp === "string" ? rcp : String(rcp.recipe || rcp.step || JSON.stringify(rcp)),
                  })
                )
              ),
            ])
          : null,
      ])
    );
  }

  async function refreshEvolutionAll() {
    invalidateCache("/api/v1/evolution/");
    const [freshSt, freshEpi, freshLin] = await Promise.all([
      fetchSoft("/api/v1/evolution/status"),
      fetchSoft("/api/v1/evolution/epistasis"),
      fetchSoft("/api/v1/evolution/lineage"),
    ]);
    if (ctx?.isCancelled?.()) return;
    if (freshSt && freshSt.ok !== false && !freshSt._error) statusData = freshSt;
    if (freshEpi && freshEpi.ok !== false && !freshEpi._error) epistasisData = freshEpi;
    if (freshLin && freshLin.ok !== false && !freshLin._error) lineageData = freshLin;
    renderAllSections();
    toastMsg("Evolution telemetry refreshed", "info");
  }

  // 8. 1-Click Multi-Format Report Export Buttons
  const exportBar = h("div", { class: "os-card os-row-between", style: { "flex-wrap": "wrap", gap: "8px" } }, [
    h("div", { class: "os-row", style: { "flex-wrap": "wrap", gap: "6px", "align-items": "center" } }, [
      iconBadge("E", "green"),
      h("strong", { text: "Export Evolution & Homeostasis Report:" }),
      ...EVO_EXPORT_FORMATS.map((fmt) =>
        h("a", {
          class: "os-btn os-btn-sm os-mono",
          href: safeUrl("/api/v1/evolution/export?format=" + encodeURIComponent(fmt.id)),
          download: "tqr-evolution." + fmt.ext,
          target: "_blank",
          rel: "noopener",
          text: fmt.label,
        })
      ),
    ]),
    h("button", {
      type: "button",
      class: "os-btn os-btn-primary os-btn-sm",
      text: "Refresh Homeostasis",
      onClick: () => refreshEvolutionAll(),
    }),
  ]);

  const setpointsCard = h("div", { class: "os-card os-stack" }, [
    h("div", { class: "os-row" }, [
      iconBadge("T", "blue"),
      h("h3", { class: "os-card-title", text: "Physiological Setpoints & Taguchi Loss Bars" }),
    ]),
    setpointsHost,
  ]);

  const symbiontsCard = h("div", { class: "os-card os-stack" }, [
    h("div", { class: "os-row" }, [
      iconBadge("C", "green"),
      h("h3", { class: "os-card-title", text: "Eusocial Caste & Symbiont Ecology" }),
    ]),
    symbiontsHost,
  ]);

  const epistasisCard = h("div", { class: "os-card os-stack" }, [
    h("div", { class: "os-row" }, [
      iconBadge("X", "purple"),
      h("h3", { class: "os-card-title", text: "Epistasis Matrix & Worker-Policing Audit" }),
    ]),
    epistasisHost,
  ]);

  const tinbergenCard = h("div", { class: "os-card os-stack" }, [
    h("div", { class: "os-row-between", style: { "flex-wrap": "wrap", gap: "8px" } }, [
      h("div", { class: "os-row" }, [
        iconBadge("4", "cyan"),
        h("h3", { class: "os-card-title", text: "Interactive Tinbergen 4-Questions Inspector" }),
      ]),
      h("span", { class: "os-muted os-mono", style: { "font-size": "11px" }, text: "GET /api/v1/evolution/tinbergen/{target}" }),
    ]),
    h(
      "form",
      {
        class: "os-row",
        style: { "flex-wrap": "wrap", gap: "8px" },
        onSubmit: (ev) => {
          ev.preventDefault();
          loadTinbergenTarget(tinbergenInput.value);
        },
      },
      [
        tinbergenSelect,
        tinbergenInput,
        h("button", { type: "submit", class: "os-btn os-btn-primary os-btn-sm", text: "Inspect Target" }),
      ]
    ),
    tinbergenHost,
  ]);

  const simulatorCard = h("div", { class: "os-card os-stack" }, [
    h("div", { class: "os-row-between", style: { "flex-wrap": "wrap", gap: "8px" } }, [
      h("div", { class: "os-row" }, [
        iconBadge("S", "purple"),
        h("h3", { class: "os-card-title", text: "Mutation Shock Simulator (Fisher & Canalization)" }),
      ]),
      h("span", { class: "os-muted os-mono", style: { "font-size": "11px" }, text: "POST /api/v1/evolution/simulate" }),
    ]),
    h(
      "form",
      {
        class: "os-row",
        style: { "flex-wrap": "wrap", gap: "8px", "align-items": "center" },
        onSubmit: runShockSimulation,
      },
      [
        simTargetInput,
        h("label", { class: "os-row", style: { gap: "4px" } }, [
          h("span", { class: "os-muted", style: { "font-size": "12px" }, text: "Max Shock:" }),
          simMaxShockInput,
        ]),
        h("label", { class: "os-row", style: { gap: "4px", cursor: "pointer" } }, [
          simAllowSaltCb,
          h("span", { class: "os-muted", style: { "font-size": "12px" }, text: "Allow Saltation" }),
        ]),
        simSubmitBtn,
      ]
    ),
    simResultHost,
  ]);

  const lineageCard = h("div", { class: "os-card os-stack" }, [
    h("div", { class: "os-row" }, [
      iconBadge("P", "blue"),
      h("h3", { class: "os-card-title", text: "Phylogenetic Lineage Ledger" }),
    ]),
    lineageHost,
  ]);

  clearAndAppend(
    container,
    h("div", { class: "os-stack" }, [
      kpiHost,
      exportBar,
      setpointsCard,
      symbiontsCard,
      epistasisCard,
      tinbergenCard,
      simulatorCard,
      lineageCard,
    ])
  );

  renderAllSections();
  renderTinbergenPanel(tinbergenHost, selectedTarget, tinbergenRes);
}

// =========================================================================
// 16. Universal OpenAPI Pack Console ("*")
// =========================================================================

async function renderUniversalPackConsole(ctx) {
  const { view, container } = ctx;
  const packName = (view && (view.pack || view.source)) || "";
  const isPriv = Boolean(view && view.private_quarantined);
  notifyPrivateSurface(isPriv, (view && view.label) || packName);
  clearAndAppend(container, loadingCard("Discovering OpenAPI 3.1 operations..."));

  const spec = await getOpenApiSpec();
  if (ctx?.isCancelled?.()) return;

  const paths = (spec && spec.paths) || {};
  const prefix = packName && packName !== "core" ? "/api/v1/packs/" + packName + "/" : "";
  const ops = [];
  for (const p of Object.keys(paths)) {
    if (prefix && !p.startsWith(prefix)) continue;
    if (!prefix && view && view.endpoint && p !== view.endpoint) continue;
    const item = paths[p] || {};
    for (const m of ["get", "post"]) {
      if (item[m]) ops.push({ path: p, method: m.toUpperCase(), spec: item[m] });
    }
  }

  if (!ops.length && view && view.endpoint) {
    const data = await fetchSoft(view.endpoint);
    clearAndAppend(
      container,
      h("div", { class: isPriv ? "os-card os-quarantine-card os-stack" : "os-card os-stack" }, [
        h("div", { class: "os-card-head" }, [
          h("h3", { class: "os-card-title", text: String(view.label || view.id || "Pack View") }),
          quarantineBadge(isPriv),
        ]),
        renderStructuredData(data),
        codeBlock(JSON.stringify(data, null, 2), "380px"),
      ])
    );
    return;
  }

  if (!ops.length) {
    clearAndAppend(container, emptyState("No OpenAPI Operations", "No operations matched this pack prefix."));
    return;
  }

  const getOps = ops.filter((o) => o.method === "GET");
  const postOps = ops.filter((o) => o.method === "POST");
  const getsHost = h("div", { class: "os-stack" });
  const postsHost = h("div", { class: "os-stack" });

  const headerCard = h("div", { class: isPriv ? "os-card os-quarantine-card os-row-between" : "os-card os-row-between" }, [
    h("div", { class: "os-row" }, [
      h("h3", { class: "os-card-title", text: String((view && view.label) || packName || "Pack Console") }),
      quarantineBadge(isPriv),
    ]),
    h("div", { class: "os-row" }, [
      h("span", { class: "os-pill os-pill-blue", text: `${getOps.length} GET` }),
      h("span", { class: "os-pill os-pill-purple", text: `${postOps.length} POST` }),
    ]),
  ]);

  clearAndAppend(container, h("div", { class: "os-stack" }, [headerCard, getsHost, postsHost]));

  for (const op of getOps.slice(0, 6)) {
    if (op.path.includes("{")) continue;
    const res = await fetchSoft(op.path);
    if (ctx?.isCancelled?.()) return;
    getsHost.appendChild(
      h("div", { class: isPriv ? "os-card os-quarantine-card os-stack" : "os-card os-stack" }, [
        h("div", { class: "os-row-between" }, [
          h("span", { class: "os-pill os-pill-blue os-mono", text: "GET " + op.path }),
          statusPill(res && res.ok !== false ? "ok" : "warn"),
        ]),
        renderStructuredData(res),
      ])
    );
  }

  for (const op of postOps) {
    if (op.path.includes("{")) continue;
    const bodyTa = h("textarea", { class: "os-textarea os-mono", rows: "3", value: "{}", style: { width: "100%" } });
    const outHost = h("div", { class: "os-stack" });
    postsHost.appendChild(
      h("div", { class: isPriv ? "os-card os-quarantine-card os-stack" : "os-card os-stack" }, [
        h("span", { class: "os-pill os-pill-purple os-mono", text: "POST " + op.path }),
        h(
          "form",
          {
            class: "os-stack",
            onSubmit: async (ev) => {
              ev.preventDefault();
              let parsed = {};
              try {
                parsed = JSON.parse(bodyTa.value || "{}");
              } catch {
                parsed = {};
              }
              const res = await fetchSoft(op.path, { method: "POST", body: parsed });
              toastMsg("POST " + op.path + " completed", "info");
              clearAndAppend(outHost, codeBlock(JSON.stringify(res, null, 2), "220px"));
            },
          },
          [
            bodyTa,
            h("div", { class: "os-row" }, [h("button", { type: "submit", class: "os-btn os-btn-primary os-btn-sm", text: "Send POST" })]),
          ]
        ),
        outHost,
      ])
    );
  }
}

// =========================================================================
// Studio Boot & Registration (priority: 10 so private overlays take precedence)
// =========================================================================

function bootOsStudio() {
  const os = getOS();
  if (typeof os.registerStudioRenderer !== "function") return;
  const opts = { priority: 10 };

  os.registerStudioRenderer(["framework", "pack-os-dashboard", "pack-battery-os-dashboard"], renderFrameworkStudio, opts);
  os.registerStudioRenderer(["forge-repos"], renderForgeReposStudio, opts);
  os.registerStudioRenderer(["agy-bridge"], renderAgyBridgeStudio, opts);
  os.registerStudioRenderer(["factory", "pack-os-conveyor-v23", "pack-os-kanban-board"], renderFactoryKanbanStudio, opts);
  os.registerStudioRenderer(["enterprise-hub", "pack-enterprise-hub-board"], renderEnterpriseHubStudio, opts);
  os.registerStudioRenderer(["workforce", "pack-enterprise-workforce-hub"], renderWorkforceStudio, opts);
  os.registerStudioRenderer(["studio-palace"], renderPalaceStudio, opts);
  os.registerStudioRenderer(["studio-vaults", "vaults"], renderVaultsStudio, opts);
  os.registerStudioRenderer(["studio-kaizen"], renderKaizenStudio, opts);
  os.registerStudioRenderer(["event-spine", "events"], renderEventSpineStudio, opts);
  os.registerStudioRenderer(["os-compute", "compute"], renderComputeStudio, opts);
  os.registerStudioRenderer(["os-gateway", "gateway"], renderGatewayStudio, opts);
  os.registerStudioRenderer(["tqr-maintenance"], renderMaintenanceStudio, opts);
  os.registerStudioRenderer(["plugins"], renderPluginsView, opts);
  os.registerStudioRenderer(["observability"], renderObservabilityView, opts);
  os.registerStudioRenderer(["evolution"], renderEvolutionView, opts);
  os.registerStudioRenderer("*", renderUniversalPackConsole, opts);

  if (typeof os.registerCommandItems === "function") {
    os.registerCommandItems([
      { id: "cmd-eco-evolution", label: "Evolution & Homeostasis", route: "#view=evolution" },
      { id: "cmd-eco-observability", label: "Observability & Self-Healing", route: "#view=observability" },
      { id: "cmd-eco-plugins", label: "OS 2027: Plugins & Catalog", route: "#view=plugins" },
      { id: "cmd-eco-pillars", label: "OS 2027: 22 Pillars & CCM/AGY", route: "#view=framework?tab=overview" },
      { id: "cmd-eco-packs", label: "OS 2027: 4-Tier Pack Explorer", route: "#view=framework?tab=packs" },
      { id: "cmd-eco-mcp", label: "OS 2027: MCP Playground", route: "#view=framework?tab=mcp" },
      { id: "cmd-eco-skills", label: "OS 2027: Skills & Chains", route: "#view=framework?tab=skills" },
      { id: "cmd-eco-rules", label: "OS 2027: Rules 4-Rung Ladder", route: "#view=framework?tab=rules" },
      { id: "cmd-eco-hooks", label: "OS 2027: Hook Simulator & AGY Telemetry", route: "#view=framework?tab=hooks" },
      { id: "cmd-eco-forge", label: "Forge Repos & Orgs", route: "#forge/repos" },
      { id: "cmd-eco-agy", label: "AGY 20k Token Bridge", route: "#view=agy-bridge" },
      { id: "cmd-eco-conveyor", label: "Forge Conveyor v2.3", route: "#view=pack-os-conveyor-v23" },
      { id: "cmd-eco-kanban", label: "OS Kanban & Work Orders", route: "#view=pack-os-kanban-board" },
      { id: "cmd-eco-enterprise", label: "Enterprise Hub & Ledger", route: "#view=enterprise-hub" },
      { id: "cmd-eco-workforce", label: "Workforce & Agents 360", route: "#view=workforce" },
      { id: "cmd-eco-palace", label: "MemPalace PPR & Wings", route: "#view=studio?tab=palace" },
      { id: "cmd-eco-vaults", label: "Read-Only Vaults & FTS5", route: "#view=vaults" },
      { id: "cmd-eco-kaizen", label: "Kaizen EXP & ADRs", route: "#view=studio?tab=kaizen" },
      { id: "cmd-eco-events", label: "Event Spine & Telemetry", route: "#view=events" },
      { id: "cmd-eco-compute", label: "Compute Router & Containers", route: "#view=compute" },
      { id: "cmd-eco-gateway", label: "Gateway Codecs & Profiles", route: "#view=gateway" },
    ]);
  }
  if (typeof os.rerender === "function") {
    os.rerender();
  }
}

bootOsStudio();
"""


def get_os_studio_js() -> str:
    """Return the 100% ASCII ES-module OS 2027 studio bundle for /ui/os-studio.js."""
    return _OS_STUDIO_JS
