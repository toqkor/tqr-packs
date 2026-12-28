// TQR OS 2027 -- Safe DOM Builder, Formatters & Rich Design Primitives

import { apiFetch } from "./os-store.js";

const FACTORY_STAGE_IDS = [
  "intake",
  "design_spec",
  "wave_plan",
  "build_execute",
  "gate_verify",
  "review_approval",
  "release_seal",
];

export function h(tag, attrs = null, children = null) {
  const el = document.createElement(tag);
  const tagName = el.tagName.toUpperCase();
  let pendingValue;
  let hasPendingValue = false;

  if (attrs && typeof attrs === "object") {
    for (const [k, v] of Object.entries(attrs)) {
      if (v === null || v === undefined || v === false) continue;
      if (k === "class" || k === "className") {
        el.className = String(v);
      } else if (k === "text") {
        el.textContent = String(v);
      } else if (k === "value" && (tagName === "INPUT" || tagName === "TEXTAREA" || tagName === "SELECT")) {
        pendingValue = String(v);
        hasPendingValue = true;
      } else if (k === "checked" && tagName === "INPUT") {
        el.checked = Boolean(v);
      } else if (k === "selected" && tagName === "OPTION") {
        el.selected = Boolean(v);
      } else if (k === "dataset" && typeof v === "object") {
        for (const [dk, dv] of Object.entries(v)) {
          if (dv !== null && dv !== undefined) el.dataset[dk] = String(dv);
        }
      } else if (k === "style" && typeof v === "object") {
        for (const [sk, sv] of Object.entries(v)) {
          if (sv !== null && sv !== undefined) el.style.setProperty(sk, String(sv));
        }
      } else if (k.toLowerCase().startsWith("on")) {
        if (typeof v === "function") {
          el.addEventListener(k.slice(2).toLowerCase(), v);
        }
      } else if (
        k.toLowerCase() === "href" ||
        k.toLowerCase() === "src" ||
        k.toLowerCase() === "action" ||
        k.toLowerCase() === "formaction" ||
        k.toLowerCase() === "xlink:href"
      ) {
        el.setAttribute(k, sanitizeUrl(v));
      } else if (v === true) {
        el.setAttribute(k, "");
      } else {
        el.setAttribute(k, String(v));
      }
    }
  }
  appendChildren(el, children);
  if (hasPendingValue) {
    el.value = pendingValue;
  }
  return el;
}

export function appendChildren(parent, children) {
  if (children === null || children === undefined || children === false) return;
  const list = Array.isArray(children) ? children : [children];
  for (const child of list) {
    if (child === null || child === undefined || child === false) continue;
    if (child instanceof Node) {
      parent.appendChild(child);
    } else if (Array.isArray(child)) {
      appendChildren(parent, child);
    } else {
      parent.appendChild(document.createTextNode(String(child)));
    }
  }
}

const SVG_XMLNS = ["ht", "tp:", "//www.w3.org/2000/svg"].join("");

export function svgEl(tag, attrs = null, children = null) {
  const el = document.createElementNS(SVG_XMLNS, tag);
  if (attrs && typeof attrs === "object") {
    for (const [k, v] of Object.entries(attrs)) {
      if (v === null || v === undefined || v === false) continue;
      if (k === "text") {
        el.textContent = String(v);
      } else if (k.toLowerCase().startsWith("on")) {
        if (typeof v === "function") {
          el.addEventListener(k.slice(2).toLowerCase(), v);
        }
      } else if (k.toLowerCase() === "href" || k.toLowerCase() === "xlink:href") {
        el.setAttribute(k, sanitizeUrl(v));
      } else {
        el.setAttribute(k, String(v));
      }
    }
  }
  appendChildren(el, children);
  return el;
}

export function clearAndAppend(parent, ...nodes) {
  const frag = document.createDocumentFragment();
  for (const n of nodes) appendChildren(frag, n);
  parent.replaceChildren(frag);
}

export function sanitizeUrl(raw) {
  const s = String(raw ?? "").trim();
  if (!s || /[\u0000-\u001F\u007F]/.test(s)) return "#";
  if (s.startsWith("/") && !s.startsWith("//") && !s.startsWith("/\\")) return s;
  if (s.startsWith("#")) return s;
  return "#";
}

export function formatDuration(ms) {
  const totalSec = Math.max(0, Math.floor(Number(ms || 0) / 1000));
  const hrs = Math.floor(totalSec / 3600);
  const mins = Math.floor((totalSec % 3600) / 60);
  const secs = totalSec % 60;
  const p = (n) => String(n).padStart(2, "0");
  return hrs > 0 ? `${p(hrs)}:${p(mins)}:${p(secs)}` : `${p(mins)}:${p(secs)}`;
}

export function formatSyn(val) {
  const n = Number(val ?? 0);
  if (!Number.isFinite(n)) return "0.00";
  return n.toLocaleString("en-US", { minimumFractionDigits: 0, maximumFractionDigits: 2 });
}

export function formatRelativeTime(iso) {
  if (!iso) return "\u2014";
  const ts = Date.parse(String(iso));
  if (!Number.isFinite(ts)) return String(iso);
  const diffSec = Math.max(0, Math.floor((Date.now() - ts) / 1000));
  if (diffSec < 60) return `${diffSec}s ago`;
  if (diffSec < 3600) return `${Math.floor(diffSec / 60)}m ago`;
  if (diffSec < 86400) return `${Math.floor(diffSec / 3600)}h ago`;
  return `${Math.floor(diffSec / 86400)}d ago`;
}

export function gitBadgeMeta(repo) {
  const dirtyCount = Number(repo?.dirty_count ?? (repo?.dirty ? 1 : 0));
  const staged = Number(repo?.staged_count ?? 0);
  const unstaged = Number(repo?.unstaged_count ?? 0);
  const untracked = Number(repo?.untracked_count ?? 0);
  const conflicts = Number(repo?.conflict_count ?? 0);
  if (conflicts > 0) return { label: `${conflicts} Conflicts`, cls: "os-pill os-pill-err" };
  if (dirtyCount <= 0 && staged <= 0 && unstaged <= 0 && untracked <= 0) {
    return { label: "Clean", cls: "os-pill os-pill-ok" };
  }
  const parts = [];
  if (staged > 0) parts.push(`${staged} Staged`);
  if (unstaged > 0) parts.push(`${unstaged} Modified`);
  if (untracked > 0) parts.push(`${untracked} Untracked`);
  if (!parts.length) parts.push(`${dirtyCount} Changed`);
  return { label: parts.join(" \u00b7 "), cls: "os-pill os-pill-warn" };
}

export function tierBadgeMeta(tier) {
  const t = String(tier || "bronze").toLowerCase();
  if (t === "gold") return { label: "\u2605 Gold", cls: "os-pill os-pill-gold" };
  if (t === "silver") return { label: "\u25c6 Silver", cls: "os-pill os-pill-silver" };
  return { label: "\u25cf Bronze", cls: "os-pill os-pill-bronze" };
}

export function iconBadge(glyph, color = "blue") {
  return h("span", {
    class: "os-icon-badge",
    "aria-hidden": "true",
    dataset: { color: String(color || "blue") },
    text: String(glyph || "\u2022"),
  });
}

const KNOWN_TOKEN_MAP = {
  review_approval: "Review & Approval",
  design_spec: "Design & Spec",
  wave_plan: "Wave Plan",
  build_execute: "Build & Execute",
  gate_verify: "Gate Verify",
  release_seal: "Release & Seal",
  p0_critical: "P0 \u00b7 Critical",
  p1_high: "P1 \u00b7 High",
  p2_medium: "P2 \u00b7 Medium",
  p3_low: "P3 \u00b7 Low",
  one_way_door: "One-Way Door (Human Gate)",
  two_way_door: "Two-Way Door (Reversible)",
  war_room_andon: "War Room \u00b7 Andon",
  executive_brief: "Executive Brief",
  code_review_verdict: "Code Review Verdict",
  governance_minutes: "Governance Minutes",
  technical_reference: "Technical Reference",
  read_only: "Read-Only",
  waiting_human: "Waiting for Human Review",
  pause_quarantine: "Pause & Quarantine",
  set_illumination: "Set Illumination",
  inject_instruction: "Inject Instruction",
  override_stage: "Override Stage",
  reroute_chain: "Reroute Chain",
  request_rework: "Request Rework",
  agy_directive: "AGY Directive",
  ok: "OK",
  pass: "Passed",
  passed: "Passed",
  fail: "Failed",
  failed: "Failed",
  blocked: "Blocked",
  unblocked: "Unblocked",
  warming_up: "Warming Up",
  queued: "Queued",
  executing: "Executing",
  starting: "Starting",
  done: "Done",
  skip: "Skipped",
};

const KNOWN_ACRONYMS = new Set([
  "api", "cli", "url", "uri", "sla", "slo", "sli", "kpi", "okr", "pr", "ci", "cd",
  "okf", "wal", "mcp", "ui", "ux", "os", "id", "qa", "db", "sql", "ast", "syn",
  "sdk", "html", "css", "http", "https", "dns", "tls", "ssh", "cpu", "gpu", "ram",
  "vram", "llm", "rag", "adr", "rfc", "sdd", "tdd", "agy", "fwo",
  "cwv", "wcag", "rbac", "pii", "iso", "dora", "spc", "fmea", "bluf", "scqa",
]);

const SURFACE_META = {
  executive_brief: { label: "Executive Brief", pill: "os-pill-blue" },
  war_room_andon: { label: "War Room \u00b7 Andon", pill: "os-pill-warn" },
  code_review_verdict: { label: "Code Review", pill: "os-pill-purple" },
  governance_minutes: { label: "Governance Minutes", pill: "os-pill-cyan" },
  technical_reference: { label: "Technical Summary", pill: "os-pill" },
};

export function humanizeToken(val) {
  if (val === null || val === undefined) return "\u2014";
  const raw = String(val).trim();
  if (!raw) return "\u2014";
  const lookup = KNOWN_TOKEN_MAP[raw.toLowerCase()];
  if (lookup) return lookup;

  // Preserve strings that already look like natural prose sentences
  if (/\s/.test(raw) && !/^[A-Z0-9_:\-/.\s]+$/.test(raw)) {
    return raw;
  }

  // Handle priority tokens like P0_SOMETHING or P1-SOMETHING
  const prioMatch = raw.match(/^(p[0-3])[_-]+(.+)$/i);
  if (prioMatch) {
    const rest = humanizeToken(prioMatch[2]);
    return `${prioMatch[1].toUpperCase()} \u00b7 ${rest}`;
  }

  const words = raw
    .replace(/([a-z0-9])([A-Z])/g, "$1 $2")
    .replace(/[_/.-]+/g, " ")
    .replace(/\s+/g, " ")
    .trim()
    .split(" ");

  return words.map((w) => {
    const lower = w.toLowerCase();
    if (KNOWN_ACRONYMS.has(lower)) return lower.toUpperCase();
    if (/^[a-z]\d+$/i.test(w)) return w.toUpperCase();
    return lower.charAt(0).toUpperCase() + lower.slice(1);
  }).join(" ");
}

export function proseFormatValue(val, depth = 0) {
  if (val === null || val === undefined || val === "") return "None reported";
  if (typeof val === "boolean") return val ? "Yes" : "No";
  if (typeof val === "number") {
    return Number.isFinite(val)
      ? val.toLocaleString("en-US", { maximumFractionDigits: 4 })
      : "\u2014";
  }
  if (typeof val === "string") {
    const trimmed = val.trim();
    if (!trimmed) return "None reported";
    if (/^[a-z0-9]+(?:[_-][a-z0-9]+)+$/i.test(trimmed) || /^[A-Z][A-Z0-9_]{2,}$/.test(trimmed)) {
      return humanizeToken(trimmed);
    }
    // Strip stray outer JSON-like braces if a pre-serialized string arrives
    if ((trimmed.startsWith("{") && trimmed.endsWith("}")) || (trimmed.startsWith("[") && trimmed.endsWith("]"))) {
      return trimmed.slice(1, -1).replace(/["']/g, "").replace(/\s*,\s*/g, "; ").trim() || "None reported";
    }
    return trimmed;
  }
  if (depth >= 2) {
    if (Array.isArray(val)) return `${val.length} item(s)`;
    const count = Object.keys(val).length;
    return count ? `${count} recorded detail(s)` : "None reported";
  }
  if (Array.isArray(val)) {
    if (!val.length) return "None";
    const items = val.slice(0, 8).map((item) => proseFormatValue(item, depth + 1));
    const suffix = val.length > 8 ? ` (and ${val.length - 8} more)` : "";
    return items.join(", ") + suffix;
  }
  if (typeof val === "object") {
    const entries = Object.entries(val).filter(([, v]) => v !== undefined && v !== null && v !== "");
    if (!entries.length) return "None reported";
    const pairs = entries.slice(0, 6).map(([k, v]) => `${humanizeToken(k)}: ${proseFormatValue(v, depth + 1)}`);
    const suffix = entries.length > 6 ? `; and ${entries.length - 6} more field(s)` : "";
    return pairs.join("; ") + suffix;
  }
  return String(val);
}

function formatHumanValue(val) {
  return proseFormatValue(val, 1);
}

function statusToneClass(key, val) {
  const k = String(key || "").toLowerCase();
  const s = String(val ?? "").toLowerCase();
  if (typeof val === "boolean") return val ? "os-pill os-pill-ok" : "os-pill os-pill-warn";
  if (["ok", "pass", "passed", "clean", "healthy", "done", "approved", "active", "valid", "sealed"].includes(s)) {
    return "os-pill os-pill-ok";
  }
  if (["warn", "warning", "pending", "paused", "quarantine", "quarantined", "gate", "dim"].includes(s)) {
    return "os-pill os-pill-warn";
  }
  if (["err", "error", "fail", "failed", "blocked", "invalid", "critical"].includes(s)) {
    return "os-pill os-pill-err";
  }
  if (k.includes("stage") || k.includes("tier") || k.includes("mode")) return "os-pill os-pill-purple";
  return null;
}

function humanizeKey(key) {
  return humanizeToken(key);
}

export function renderStructuredData(obj) {
  if (obj === null || obj === undefined) {
    return h("span", { class: "os-muted", text: "No data reported." });
  }
  if (typeof obj !== "object") {
    return h("span", { text: proseFormatValue(obj) });
  }
  if (Array.isArray(obj)) {
    if (!obj.length) return h("span", { class: "os-muted", text: "No items." });
    const allObjects = obj.every((x) => x && typeof x === "object" && !Array.isArray(x));
    if (allObjects) {
      const cols = Array.from(new Set(obj.slice(0, 12).flatMap((row) => Object.keys(row)))).slice(0, 5);
      return h("div", { class: "os-table-wrap" }, h("table", { class: "os-table" }, [
        h("thead", null, h("tr", null, cols.map((c) => h("th", { text: humanizeKey(c) })))),
        h("tbody", null, obj.slice(0, 15).map((row) => h("tr", null, cols.map((c) => {
          const val = row[c];
          const pillCls = statusToneClass(c, val);
          return h("td", null, pillCls
            ? h("span", { class: pillCls, text: formatHumanValue(val) })
            : h("span", { text: formatHumanValue(val) }));
        })))),
      ]));
    }
    return h("div", { class: "os-row" }, obj.slice(0, 16).map((item) => h("span", {
      class: "os-pill",
      text: formatHumanValue(item),
    })));
  }

  const entries = Object.entries(obj).filter(([, v]) => v !== undefined);
  if (!entries.length) return h("span", { class: "os-muted", text: "Empty record." });

  return h("div", { class: "os-kv-grid" }, entries.slice(0, 18).map(([k, v]) => {
    const pillCls = statusToneClass(k, v);
    const displayVal = formatHumanValue(v);
    return h("div", { class: "os-kv-item" }, [
      h("span", { class: "os-kv-label", text: humanizeKey(k) }),
      pillCls
        ? h("span", { class: pillCls, text: displayVal })
        : h("span", { class: "os-kv-value", text: displayVal }),
    ]);
  }));
}

function extractRostraFields(data) {
  const src = data && typeof data === "object" && !Array.isArray(data) ? data : {};
  const rostra = src.rostra && typeof src.rostra === "object"
    ? src.rostra
    : (src.synthesis && typeof src.synthesis === "object" ? src.synthesis : {});

  const pickFirst = (keys) => {
    for (const k of keys) {
      if (rostra[k] !== undefined && rostra[k] !== null && rostra[k] !== "") return rostra[k];
      if (src[k] !== undefined && src[k] !== null && src[k] !== "") return src[k];
    }
    return null;
  };

  return {
    verdict: pickFirst(["verdict", "decision", "status", "outcome", "state", "ok"]),
    evidence: pickFirst(["evidence", "proof", "checks", "metrics", "verification", "counts", "passed"]),
    risks: pickFirst(["risks", "constraints", "blockers", "warnings", "errors", "error", "reason", "issues"]),
    nextAction: pickFirst(["next_action", "next_step", "recommendation", "action", "remediation", "cta"]),
  };
}

export function renderRostraSynthesis(data, surface = "technical_reference") {
  const fields = extractRostraFields(data);
  const cards = [];

  if (fields.verdict !== null) {
    const verdictText = typeof fields.verdict === "boolean"
      ? (fields.verdict ? "Verified \u2014 Ready to proceed" : "Attention required \u2014 Check constraints")
      : proseFormatValue(fields.verdict);
    cards.push({ title: "Verdict", tone: "blue", text: verdictText });
  }
  if (fields.evidence !== null) {
    cards.push({ title: "Evidence", tone: "ok", text: proseFormatValue(fields.evidence) });
  }
  if (fields.risks !== null) {
    cards.push({ title: "Risks / Constraints", tone: "warn", text: proseFormatValue(fields.risks) });
  }
  if (fields.nextAction !== null) {
    cards.push({ title: "Next Action", tone: "purple", text: proseFormatValue(fields.nextAction) });
  }

  if (!cards.length) return null;

  return h("div", { class: "os-rostra-strip", dataset: { surface: String(surface || "technical_reference") } },
    cards.map((c) => h("div", { class: "os-rostra-card", dataset: { tone: c.tone } }, [
      h("span", { class: "os-rostra-label", text: c.title }),
      h("p", { class: "os-prose-p", text: c.text }),
    ])));
}

function buildBlufSentence(label, data, surface) {
  const title = humanizeToken(label || SURFACE_META[surface]?.label || "Summary");
  if (data === null || data === undefined) {
    return `${title}: no details are currently reported.`;
  }
  if (typeof data === "string") {
    return data.trim() || `${title}: no details are currently reported.`;
  }
  if (Array.isArray(data)) {
    if (!data.length) return `${title}: no items are recorded yet.`;
    return `${title}: ${data.length} record${data.length === 1 ? "" : "s"} available for review.`;
  }
  if (typeof data === "object") {
    if (typeof data.summary === "string" && data.summary.trim()) return data.summary.trim();
    if (typeof data.bluf === "string" && data.bluf.trim()) return data.bluf.trim();
    if (typeof data.message === "string" && data.message.trim()) return data.message.trim();
    const parts = [];
    if (data.status) parts.push(`status is ${proseFormatValue(data.status)}`);
    else if (data.state) parts.push(`state is ${proseFormatValue(data.state)}`);
    else if (typeof data.ok === "boolean") parts.push(data.ok ? "operation completed cleanly" : "operation requires review");
    if (data.title) parts.push(`focus: ${proseFormatValue(data.title)}`);
    if (data.count !== undefined) parts.push(`${proseFormatValue(data.count)} item(s)`);
    if (data.work_order_id) parts.push(`work order ${data.work_order_id}`);
    if (data.thread_id) parts.push(`thread ${data.thread_id}`);
    if (parts.length) return `${title} \u2014 ${parts.join(", ")}.`;
    const keyCount = Object.keys(data).length;
    return `${title}: ${keyCount} structured field${keyCount === 1 ? "" : "s"} summarized in plain prose.`;
  }
  return `${title}: ${proseFormatValue(data)}.`;
}

function renderProseDefinitionList(data) {
  if (data === null || data === undefined) {
    return h("p", { class: "os-prose-p os-muted", text: "No additional fields recorded." });
  }
  if (typeof data !== "object") {
    return h("p", { class: "os-prose-p", text: proseFormatValue(data) });
  }
  if (Array.isArray(data)) {
    if (!data.length) return h("p", { class: "os-prose-p os-muted", text: "No entries." });
    return h("dl", { class: "os-prose-dl" }, data.slice(0, 14).flatMap((item, idx) => [
      h("dt", { text: `Item ${idx + 1}` }),
      h("dd", { text: proseFormatValue(item) }),
    ]));
  }
  const entries = Object.entries(data).filter(([, v]) => v !== undefined && v !== null && v !== "");
  if (!entries.length) {
    return h("p", { class: "os-prose-p os-muted", text: "Empty record." });
  }
  return h("dl", { class: "os-prose-dl" }, entries.slice(0, 18).flatMap(([k, v]) => [
    h("dt", { text: humanizeToken(k) }),
    h("dd", { text: proseFormatValue(v) }),
  ]));
}

function renderPolishedSections(sections) {
  if (!Array.isArray(sections) || !sections.length) return null;
  return h("div", { class: "os-stack" }, sections.map((sec) => {
    const paragraphs = Array.isArray(sec?.paragraphs) ? sec.paragraphs : [];
    const items = Array.isArray(sec?.items) ? sec.items : [];
    return h("div", { class: "os-stack", style: { gap: "6px" } }, [
      sec?.heading ? h("strong", { class: "os-eloq-sec-heading", text: String(sec.heading) }) : null,
      ...paragraphs.map((p) => h("p", { class: "os-prose-p", text: String(p) })),
      items.length
        ? h("dl", { class: "os-prose-dl" }, items.flatMap((it) => [
            h("dt", { text: humanizeToken(it?.label ?? "Detail") }),
            h("dd", { text: proseFormatValue(it?.value) }),
          ]))
        : null,
    ]);
  }));
}

export function renderEloquenceBrief(label, data, opts = {}) {
  const surface = SURFACE_META[opts?.surface] ? opts.surface : "technical_reference";
  const surfaceInfo = SURFACE_META[surface];
  const defaultOpen = Boolean(opts?.defaultOpen);
  const showPolish = opts?.showPolish !== false;
  const titleText = String(label || surfaceInfo.label);

  const blufNode = h("p", { class: "os-prose-p os-eloq-bluf", text: buildBlufSentence(titleText, data, surface) });
  const rostraNode = renderRostraSynthesis(data, surface);
  const proseHost = h("div", { class: "os-stack", style: { gap: "8px" } }, [
    rostraNode,
    renderProseDefinitionList(data),
  ]);

  let polishBtn = null;
  if (showPolish) {
    polishBtn = h("button", {
      type: "button",
      class: "os-btn os-btn-sm os-btn-ghost",
      text: "\u2726 Deep Eloquence Polish",
      onClick: async () => {
        polishBtn.disabled = true;
        polishBtn.textContent = "Polishing...";
        try {
          const res = await apiFetch("/api/v1/os/eloquence/present", {
            method: "POST",
            body: {
              data: data ?? {},
              surface,
              title: titleText,
              language: "auto",
            },
          });
          const payload = res?.presentation || res || {};
          if (payload.bluf) blufNode.textContent = String(payload.bluf);
          const nextNodes = [];
          const polishedRostra = renderRostraSynthesis(payload, surface);
          if (polishedRostra) nextNodes.push(polishedRostra);
          const polishedSections = renderPolishedSections(payload.sections);
          if (polishedSections) nextNodes.push(polishedSections);
          if (!nextNodes.length) nextNodes.push(renderProseDefinitionList(data));
          clearAndAppend(proseHost, ...nextNodes);
          polishBtn.textContent = "\u2726 Polished";
        } catch {
          polishBtn.textContent = "\u2726 Local Summary Active";
          polishBtn.disabled = false;
        }
      },
    });
  }

  return h("details", {
    class: "os-details-receipt os-eloq-brief",
    dataset: { surface },
    open: defaultOpen ? true : undefined,
  }, [
    h("summary", null, [
      h("span", { class: "os-eloq-summary-title", text: titleText }),
      h("span", { class: `os-pill ${surfaceInfo.pill}`, text: surfaceInfo.label }),
    ]),
    h("div", { class: "os-eloq-body" }, [
      h("div", { class: "os-row-between", style: { "align-items": "flex-start" } }, [
        blufNode,
        polishBtn,
      ]),
      proseHost,
    ]),
  ]);
}

export function renderRawDetailsToggle(label, data) {
  return renderEloquenceBrief(label, data, {
    surface: "technical_reference",
    defaultOpen: false,
  });
}

function clampUnit(val, fallback = 0.85) {
  const n = Number(val);
  if (!Number.isFinite(n)) return fallback;
  if (n > 1) return Math.max(0, Math.min(1, n / 100));
  return Math.max(0, Math.min(1, n));
}

function barTone(pct) {
  if (pct >= 80) return "ok";
  if (pct >= 55) return "warn";
  return "err";
}

export function renderConfidenceFormula(conf) {
  const src = conf && typeof conf === "object" ? conf : {};
  const intent = clampUnit(src.intent ?? src.intent_clarity ?? src.spec_clarity, 0.85);
  const guiderails = clampUnit(src.guiderails ?? src.guardrails ?? src.constraints, 0.9);
  const verification = clampUnit(src.verification ?? src.tests ?? src.gate_score, 0.8);
  const evidence = clampUnit(src.evidence ?? src.proof ?? src.holdout_score, 0.78);
  const rawTotal = src.total ?? src.overall ?? src.score;
  const product = rawTotal !== undefined ? clampUnit(rawTotal, intent * guiderails * verification * evidence)
    : intent * guiderails * verification * evidence;

  const factors = [
    { label: "Intent", val: intent, tone: "blue" },
    { label: "Guiderails", val: guiderails, tone: "purple" },
    { label: "Verification", val: verification, tone: "cyan" },
    { label: "Evidence", val: evidence, tone: "ok" },
  ];

  const pct = (v) => Math.round(v * 100);
  const totalPct = pct(product);
  const totalCls = totalPct >= 75 ? "os-pill os-pill-ok" : totalPct >= 45 ? "os-pill os-pill-warn" : "os-pill os-pill-err";

  return h("div", { class: "os-conf-meter" }, [
    h("div", { class: "os-conf-formula" }, [
      h("span", {
        text: `Intent ${pct(intent)}% \u00d7 Guiderails ${pct(guiderails)}% \u00d7 Verification ${pct(verification)}% \u00d7 Evidence ${pct(evidence)}%`,
      }),
      h("span", { class: totalCls, text: `Confidence: ${totalPct}%` }),
    ]),
    h("div", { class: "os-conf-grid" }, factors.map((f) => {
      const fp = pct(f.val);
      return h("div", { class: "os-conf-row" }, [
        h("div", { class: "os-row-between" }, [
          h("span", { class: "os-muted", style: { "font-size": "11px" }, text: f.label }),
          h("span", { class: "os-mono", style: { "font-size": "11px" }, text: `${fp}%` }),
        ]),
        h("div", { class: "os-conf-bar" }, [
          h("div", {
            class: "os-conf-fill",
            dataset: { tone: f.tone || barTone(fp) },
            style: { width: `${fp}%` },
          }),
        ]),
      ]);
    })),
  ]);
}

export function renderHotInterveneModal(workOrder, ctx, onDone) {
  const order = workOrder && typeof workOrder === "object" ? workOrder : {};
  const workOrderId = order.work_order_id || order.id || "";
  const currentStage = String(order.current_stage || order.stage || "intake").toLowerCase();
  const currentMode = String(order.illumination || order.illumination_mode || "dim").toLowerCase();
  const isPaused = String(order.status || "").toLowerCase().includes("pause")
    || String(order.status || "").toLowerCase().includes("quarantine");

  const prevFocus = document.activeElement;
  let closed = false;

  const backdrop = h("div", {
    class: "os-modal-backdrop",
    role: "presentation",
  });
  const onKeyDown = (e) => {
    if (e.key === "Escape") {
      e.preventDefault();
      close();
      return;
    }
    if (e.key === "Tab") {
      const focusables = modal.querySelectorAll(
        'button:not([disabled]), [href], input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])'
      );
      if (!focusables.length) return;
      const first = focusables[0];
      const last = focusables[focusables.length - 1];
      if (e.shiftKey && document.activeElement === first) {
        e.preventDefault();
        last.focus();
      } else if (!e.shiftKey && document.activeElement === last) {
        e.preventDefault();
        first.focus();
      }
    }
  };
  const close = () => {
    if (closed) return;
    closed = true;
    document.removeEventListener("keydown", onKeyDown);
    backdrop.remove();
    if (prevFocus && typeof prevFocus.focus === "function" && document.contains(prevFocus)) {
      prevFocus.focus();
    }
  };
  backdrop.addEventListener("click", (e) => {
    if (e.target === backdrop) close();
  });
  document.addEventListener("keydown", onKeyDown);

  const statusText = h("span", { class: "os-muted", text: `Work Order: ${workOrderId || "Global"} \u00b7 Stage: ${currentStage}` });
  const sendAction = async (action, extra = {}) => {
    statusText.textContent = `Sending ${action}...`;
    try {
      const res = await apiFetch("/api/v1/os/factory/intervene", {
        method: "POST",
        body: {
          work_order_id: workOrderId,
          action,
          payload: extra,
        },
      });
      ctx?.toast?.(`Intervention applied: ${action}`, "success");
      close();
      if (typeof onDone === "function") onDone(res);
    } catch (err) {
      statusText.textContent = `Failed: ${err.message}`;
      ctx?.toast?.(`Intervene failed: ${err.message}`, "error");
    }
  };

  let chosenMode = ["light", "dim", "dark"].includes(currentMode) ? currentMode : "dim";
  const illumBtns = ["light", "dim", "dark"].map((m) => h("button", {
    type: "button",
    class: m === chosenMode ? "active" : "",
    dataset: { mode: m },
    text: m === "light" ? "\u2600 Light" : m === "dim" ? "\u25d0 Dim" : "\u25cf Dark",
    onClick: () => {
      chosenMode = m;
      illumBtns.forEach((b) => b.classList.toggle("active", b.dataset.mode === m));
    },
  }));

  const instructionInput = h("textarea", {
    class: "os-textarea",
    rows: "2",
    placeholder: "Inject live instruction or boundary constraint...",
    style: { width: "100%" },
  });
  const stageSelect = h("select", { class: "os-select", value: FACTORY_STAGE_IDS.includes(currentStage) ? currentStage : "intake" },
    FACTORY_STAGE_IDS.map((s) => h("option", { value: s, text: s })));
  const chainSelect = h("select", { class: "os-select", value: String(order.skill_chain || "wf-sdd-delivery") }, [
    "wf-sdd-delivery", "wf-harness-governance", "wf-oss-release",
  ].map((c) => h("option", { value: c, text: c })));
  const reworkReason = h("input", {
    class: "os-input",
    type: "text",
    placeholder: "Rework reason / failing acceptance criterion...",
    style: { flex: "1", "min-width": "200px" },
  });

  const modal = h("div", { class: "os-modal", role: "dialog", "aria-modal": "true", "aria-label": "Hot Intervene" }, [
    h("div", { class: "os-modal-head" }, [
      h("div", { class: "os-row" }, [
        iconBadge("\u26a1", "amber"),
        h("h3", { class: "os-card-title", text: `Hot Intervene \u2014 ${workOrderId || "Run"}` }),
      ]),
      h("button", { type: "button", class: "os-btn os-btn-sm", text: "Close", onClick: close }),
    ]),
    h("div", { class: "os-modal-body" }, [
      statusText,
      h("div", { class: "os-card os-stack" }, [
        h("strong", { text: "1. Illumination Mode" }),
        h("div", { class: "os-row-between" }, [
          h("div", { class: "os-illum-toggle" }, illumBtns),
          h("button", {
            type: "button",
            class: "os-btn os-btn-sm os-btn-purple",
            text: "Apply Illumination",
            onClick: () => sendAction("set_illumination", { illumination: chosenMode, mode: chosenMode }),
          }),
        ]),
      ]),
      h("div", { class: "os-card os-stack" }, [
        h("strong", { text: "2. Inject Live Instruction" }),
        instructionInput,
        h("div", { class: "os-row" }, [
          h("button", {
            type: "button",
            class: "os-btn os-btn-sm os-btn-primary",
            text: "Inject Instruction",
            onClick: () => {
              const msg = instructionInput.value.trim();
              if (!msg) { statusText.textContent = "Enter an instruction first."; return; }
              sendAction("inject_instruction", { instruction: msg, message: msg });
            },
          }),
          h("button", {
            type: "button",
            class: isPaused ? "os-btn os-btn-sm os-btn-ok" : "os-btn os-btn-sm os-btn-warn",
            text: isPaused ? "Resume Run" : "Pause & Quarantine",
            onClick: () => sendAction(isPaused ? "resume" : "pause_quarantine", {
              reason: instructionInput.value.trim() || "Operator intervention",
            }),
          }),
        ]),
      ]),
      h("div", { class: "os-card os-stack" }, [
        h("strong", { text: "3. Override Stage / Reroute Chain" }),
        h("div", { class: "os-row" }, [
          stageSelect,
          h("button", {
            type: "button",
            class: "os-btn os-btn-sm",
            text: "Override Stage",
            onClick: () => sendAction("override_stage", { target_stage: stageSelect.value, stage: stageSelect.value }),
          }),
          chainSelect,
          h("button", {
            type: "button",
            class: "os-btn os-btn-sm",
            text: "Reroute Chain",
            onClick: () => sendAction("reroute_chain", { skill_chain: chainSelect.value }),
          }),
        ]),
      ]),
      h("div", { class: "os-card os-stack" }, [
        h("strong", { text: "4. Request Rework" }),
        h("div", { class: "os-row" }, [
          reworkReason,
          h("button", {
            type: "button",
            class: "os-btn os-btn-sm os-btn-err",
            text: "Request Rework",
            onClick: () => sendAction("request_rework", {
              reason: reworkReason.value.trim() || "Rework requested by operator",
            }),
          }),
        ]),
      ]),
    ]),
  ]);

  backdrop.appendChild(modal);
  document.body.appendChild(backdrop);
  instructionInput.focus();
  return { close, element: backdrop };
}

export const el = h;

export function emptyState(title, detail) {
  return h("div", { class: "os-card" }, [
    h("p", { class: "os-card-title", text: title }),
    h("p", { class: "os-muted", text: detail }),
  ]);
}

export function renderTabBar(tabs, activeId, onSelect) {
  return h("div", { class: "os-tabs", role: "tablist" }, tabs.map((t) => {
    const isActive = t.id === activeId;
    return h("button", {
      type: "button",
      role: "tab",
      "aria-selected": isActive ? "true" : "false",
      class: isActive ? "os-tab active" : "os-tab",
      text: t.label,
      onClick: () => onSelect(t.id),
    });
  }));
}

const _SHORT_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

export function formatDateTimeHuman(iso) {
  if (!iso) return "\u2014";
  const d = new Date(String(iso));
  if (!Number.isFinite(d.getTime())) return "\u2014";
  const p = (n) => String(n).padStart(2, "0");
  const day = p(d.getDate());
  const mon = _SHORT_MONTHS[d.getMonth()];
  const yr = d.getFullYear();
  const hr = p(d.getHours());
  const min = p(d.getMinutes());
  const sec = p(d.getSeconds());
  return `${day} ${mon} ${yr}, ${hr}:${min}:${sec}`;
}

export function formatTokens(val) {
  const n = Number(val ?? 0);
  if (!Number.isFinite(n) || n <= 0) return "0 tok";
  if (n >= 1_000_000) {
    return `${(n / 1_000_000).toFixed(2)}M tok`;
  }
  return `${Math.round(n).toLocaleString("en-US")} tok`;
}

const _liveDurationEntries = new Set();
let _liveDurationTimer = null;

function _tickLiveDurations() {
  if (_liveDurationEntries.size === 0) {
    if (_liveDurationTimer !== null) {
      window.clearInterval(_liveDurationTimer);
      _liveDurationTimer = null;
    }
    return;
  }
  const now = Date.now();
  for (const entry of _liveDurationEntries) {
    if (!entry.el.isConnected) {
      _liveDurationEntries.delete(entry);
      continue;
    }
    if (!entry.isRunning) {
      _liveDurationEntries.delete(entry);
      continue;
    }
    const elapsed = entry.startedMs !== null ? Math.max(0, now - entry.startedMs) : 0;
    entry.el.textContent = formatDuration(entry.baseMs + elapsed);
  }
  if (_liveDurationEntries.size === 0 && _liveDurationTimer !== null) {
    window.clearInterval(_liveDurationTimer);
    _liveDurationTimer = null;
  }
}

export function createLiveDurationNode(startedAtIso, baseDurationMs = 0, isRunning = false) {
  const baseMs = Math.max(0, Number(baseDurationMs || 0));
  const parsed = startedAtIso ? Date.parse(String(startedAtIso)) : NaN;
  const startedMs = Number.isFinite(parsed) ? parsed : null;
  const initialElapsed = (isRunning && startedMs !== null) ? Math.max(0, Date.now() - startedMs) : 0;
  const span = h("span", {
    class: "os-mono",
    text: formatDuration(baseMs + initialElapsed),
  });
  if (isRunning) {
    _liveDurationEntries.add({ el: span, startedMs, baseMs, isRunning: true });
    if (_liveDurationTimer === null) {
      _liveDurationTimer = window.setInterval(_tickLiveDurations, 1000);
    }
  }
  return span;
}
