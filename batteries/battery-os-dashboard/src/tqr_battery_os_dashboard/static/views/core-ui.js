// TQR OS 2027 -- Shared Core UI Helpers (Theme-Safe Tokens, Anti-Race Controllers & Pure CSS Meters)

import { h } from "../os-dom.js";

const CAT_COLORS = [
  "var(--gh-blue)",
  "var(--gh-green-bright)",
  "var(--gh-purple)",
  "var(--gh-amber)",
  "var(--gh-cyan)",
  "var(--gh-gold)",
  "var(--gh-red)",
  "var(--gh-orange)",
];

const METER_TONES = {
  ok: "var(--os-ok)",
  accent: "var(--os-accent)",
  blue: "var(--os-accent)",
  purple: "var(--os-purple)",
  warn: "var(--os-warn)",
  err: "var(--os-err)",
  cyan: "var(--os-cyan)",
  track: "var(--os-track-fill)",
  muted: "var(--os-track-fill)",
};

const OK_STATUSES = new Set([
  "healthy",
  "optimal",
  "low",
  "high_roi",
  "ok",
  "pass",
  "passed",
  "verified",
  "synced",
  "online",
  "clean",
  "active",
  "valid",
  "guarded",
  "closed",
  "done",
  "a+",
  "a",
]);

const ACCENT_STATUSES = new Set([
  "remediated",
  "info",
  "executing",
  "in_progress",
  "proposed",
  "b",
]);

const PURPLE_STATUSES = new Set([
  "tracked",
  "warming_up",
  "dim",
]);

const WARN_STATUSES = new Set([
  "watch",
  "elevated",
  "moderate",
  "balanced",
  "warn",
  "warning",
  "pending",
  "drift",
  "fallback",
  "check",
  "paused",
  "blocked",
  "superseded",
  "c",
]);

export function createTabController(ctx) {
  let seq = 0;
  let disposed = false;

  ctx?.onCleanup?.(() => {
    disposed = true;
    seq += 1;
  });

  const isStale = (token) => disposed || token !== seq || Boolean(ctx?.isCancelled?.());

  return {
    next() {
      seq += 1;
      return seq;
    },
    current() {
      return seq;
    },
    isStale,
    isCurrent(token) {
      return !isStale(token);
    },
    cancel() {
      seq += 1;
    },
    run(fn) {
      const token = this.next();
      return fn(token, () => isStale(token));
    },
  };
}

export function errBox(label, err) {
  return h("div", {
    class: "os-card",
    role: "alert",
    style: { "border-left": "3px solid var(--os-err)" },
  }, [
    h("div", { class: "os-row" }, [
      h("span", { class: "os-pill os-pill-err", text: "API Error" }),
      h("strong", { text: String(label || "Request Error") }),
    ]),
    h("p", {
      class: "os-muted os-mono",
      style: { margin: "4px 0 0", "font-size": "12px", "overflow-wrap": "anywhere" },
      text: err?.message || String(err || "Request failed"),
    }),
  ]);
}

export function loadingCard(message = "Loading...") {
  return h("div", {
    class: "os-card os-row",
    role: "status",
    "aria-live": "polite",
    style: { gap: "8px" },
  }, [
    h("span", { class: "os-pill os-pill-accent", text: "LOADING" }),
    h("span", { class: "os-muted", text: String(message) }),
  ]);
}

export function emptyState(title, detail) {
  return h("div", { class: "os-card os-stack", style: { gap: "4px" } }, [
    h("p", { class: "os-card-title", style: { margin: "0" }, text: String(title || "Nothing to show") }),
    h("p", { class: "os-muted", style: { margin: "0" }, text: String(detail || "") }),
  ]);
}

export function statusPill(status, labelOverride = null) {
  const raw = String(status ?? "unknown").trim();
  const key = raw.toLowerCase();
  let cls = "os-pill os-pill-err";
  if (OK_STATUSES.has(key)) cls = "os-pill os-pill-ok";
  else if (ACCENT_STATUSES.has(key)) cls = "os-pill os-pill-accent";
  else if (PURPLE_STATUSES.has(key)) cls = "os-pill os-pill-purple";
  else if (WARN_STATUSES.has(key)) cls = "os-pill os-pill-warn";

  const label = labelOverride !== null && labelOverride !== undefined
    ? String(labelOverride)
    : raw.toUpperCase().replaceAll("_", " ");
  return h("span", { class: cls, text: label });
}

export function tagColor(key) {
  const s = String(key || "");
  let hash = 0;
  for (let i = 0; i < s.length; i += 1) {
    hash = ((hash << 5) - hash + s.charCodeAt(i)) | 0;
  }
  return CAT_COLORS[Math.abs(hash) % CAT_COLORS.length];
}

export function colorBadge(text, colorVar) {
  const c = colorVar || tagColor(text);
  return h("span", {
    class: "os-pill",
    style: {
      "border-color": `color-mix(in srgb, ${c} 44%, transparent)`,
      color: c,
      "background-color": `color-mix(in srgb, ${c} 12%, transparent)`,
      "font-weight": "600",
    },
    text: String(text || "\u2014"),
  });
}

export function segmentedMeter(segments, opts = {}) {
  const height = Number.isFinite(Number(opts.height)) ? Math.max(4, Number(opts.height)) : 10;
  const ariaLabel = String(opts.ariaLabel || "Distribution meter");
  const list = Array.isArray(segments) ? segments : [];
  const positive = list
    .map((seg) => ({
      value: Math.max(0, Number(seg?.value || 0)),
      bg: METER_TONES[seg?.tone] || seg?.color || "var(--os-accent)",
      label: seg?.label ? String(seg.label) : undefined,
    }))
    .filter((s) => s.value > 0);

  const total = positive.reduce((acc, s) => acc + s.value, 0);
  const bars = total > 0
    ? positive.map((s) => {
        const pct = Math.max(0, Math.min(100, (s.value / total) * 100));
        return h("div", {
          title: s.label,
          style: {
            width: `${pct.toFixed(2)}%`,
            height: "100%",
            background: s.bg,
            "min-width": "2px",
          },
        });
      })
    : [
        h("div", {
          style: {
            width: "100%",
            height: "100%",
            background: "var(--os-track-fill)",
          },
        }),
      ];

  return h("div", {
    role: "img",
    "aria-label": ariaLabel,
    style: {
      display: "flex",
      width: "100%",
      height: `${height}px`,
      "border-radius": "var(--os-radius-pill)",
      overflow: "hidden",
      background: "var(--os-track-bg)",
      gap: positive.length > 1 ? "1px" : "0",
    },
  }, bars);
}
