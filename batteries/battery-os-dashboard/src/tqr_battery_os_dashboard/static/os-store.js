// TQR OS 2027 -- Shared Singleton ETag-Aware Fetch, SWR Cache, API Resolver & Crash-Safe Drafts

const DB_NAME = "tqr_os_v1";
const DB_VERSION = 1;
const LS_PREFIX = "tqr_os_v1_";

function getSingleton() {
  const g = typeof window !== "undefined" ? window : globalThis;
  if (!g.__TQR_OS_STORE__) {
    g.__TQR_OS_STORE__ = {
      etagCache: new Map(),
      swrCache: new Map(),
      listeners: new Set(),
      resolvers: [],
      dbPromise: null,
      state: {
        workspace: "mission",
        subTab: "",
        theme: "dark",
        actAsRole: "operator:local",
        lastSavedAt: "",
        sseStatus: "connecting",
        pendingApprovals: 0,
        activeRunsCount: 0,
        reposTotal: 0,
        reposDirty: 0,
        healthStatus: "HEALTHY",
        toastQueue: [],
      },
    };
  }
  return g.__TQR_OS_STORE__;
}

export function getState() {
  return getSingleton().state;
}

export function setState(patch) {
  const store = getSingleton();
  Object.assign(store.state, patch);
  for (const fn of store.listeners) {
    try {
      fn(store.state);
    } catch (_) {
      /* isolate subscriber errors */
    }
  }
}

export function subscribe(fn) {
  const store = getSingleton();
  store.listeners.add(fn);
  return () => store.listeners.delete(fn);
}

export function registerApiResolver(fn) {
  if (typeof fn !== "function") return () => {};
  const store = getSingleton();
  if (!store.resolvers.includes(fn)) {
    store.resolvers.push(fn);
  }
  return () => {
    const idx = store.resolvers.indexOf(fn);
    if (idx >= 0) store.resolvers.splice(idx, 1);
  };
}

export function resolveApiUrl(rawUrl) {
  const store = getSingleton();
  let current = String(rawUrl || "");
  for (const fn of store.resolvers) {
    try {
      const next = fn(current);
      if (typeof next === "string" && next) {
        current = next;
      }
    } catch (_) {
      /* keep current url */
    }
  }
  return current;
}

function openDb() {
  const store = getSingleton();
  if (store.dbPromise) return store.dbPromise;
  if (typeof indexedDB === "undefined") {
    store.dbPromise = Promise.resolve(null);
    return store.dbPromise;
  }
  store.dbPromise = new Promise((resolve) => {
    try {
      const req = indexedDB.open(DB_NAME, DB_VERSION);
      req.onupgradeneeded = () => {
        const db = req.result;
        if (!db.objectStoreNames.contains("drafts")) db.createObjectStore("drafts", { keyPath: "key" });
        if (!db.objectStoreNames.contains("view_state")) db.createObjectStore("view_state", { keyPath: "key" });
        if (!db.objectStoreNames.contains("pending_ops")) db.createObjectStore("pending_ops", { keyPath: "idempotency_key" });
      };
      req.onsuccess = () => resolve(req.result);
      req.onerror = () => resolve(null);
    } catch (_) {
      resolve(null);
    }
  });
  return store.dbPromise;
}

export async function saveDraft(key, value) {
  const record = { key, value, updated_at: new Date().toISOString() };
  try {
    const db = await openDb();
    if (db) {
      await new Promise((resolve, reject) => {
        const tx = db.transaction("drafts", "readwrite");
        tx.objectStore("drafts").put(record);
        tx.oncomplete = () => resolve();
        tx.onerror = () => reject(tx.error);
      });
    } else {
      localStorage.setItem(LS_PREFIX + "draft:" + key, JSON.stringify(record));
    }
    setState({ lastSavedAt: record.updated_at });
  } catch (_) {
    try {
      localStorage.setItem(LS_PREFIX + "draft:" + key, JSON.stringify(record));
    } catch (_2) {
      /* ignore quota */
    }
  }
}

export async function loadDraft(key) {
  try {
    const db = await openDb();
    if (db) {
      const found = await new Promise((resolve) => {
        const tx = db.transaction("drafts", "readonly");
        const req = tx.objectStore("drafts").get(key);
        req.onsuccess = () => resolve(req.result || null);
        req.onerror = () => resolve(null);
      });
      if (found) return found;
    }
  } catch (_) {
    /* fallback below */
  }
  try {
    const raw = localStorage.getItem(LS_PREFIX + "draft:" + key);
    return raw ? JSON.parse(raw) : null;
  } catch (_) {
    return null;
  }
}

export async function listDrafts() {
  try {
    const db = await openDb();
    if (db) {
      return await new Promise((resolve) => {
        const tx = db.transaction("drafts", "readonly");
        const req = tx.objectStore("drafts").getAll();
        req.onsuccess = () => resolve(Array.isArray(req.result) ? req.result : []);
        req.onerror = () => resolve([]);
      });
    }
  } catch (_) {
    /* fallback below */
  }
  const out = [];
  try {
    for (let i = 0; i < localStorage.length; i += 1) {
      const k = localStorage.key(i);
      if (k && k.startsWith(LS_PREFIX + "draft:")) {
        const raw = localStorage.getItem(k);
        if (raw) out.push(JSON.parse(raw));
      }
    }
  } catch (_) {
    /* ignore */
  }
  return out;
}

export async function deleteDraft(key) {
  try {
    const db = await openDb();
    if (db) {
      await new Promise((resolve) => {
        const tx = db.transaction("drafts", "readwrite");
        tx.objectStore("drafts").delete(key);
        tx.oncomplete = () => resolve();
        tx.onerror = () => resolve();
      });
    }
  } catch (_) {
    /* ignore */
  }
  try {
    localStorage.removeItem(LS_PREFIX + "draft:" + key);
  } catch (_) {
    /* ignore */
  }
}

export function saveViewPref(key, value) {
  try {
    localStorage.setItem(LS_PREFIX + "pref:" + key, JSON.stringify(value));
  } catch (_) {
    /* ignore */
  }
}

export function loadViewPref(key, fallback = null) {
  try {
    const raw = localStorage.getItem(LS_PREFIX + "pref:" + key);
    return raw ? JSON.parse(raw) : fallback;
  } catch (_) {
    return fallback;
  }
}

export function invalidateCache(prefix = "") {
  const store = getSingleton();
  if (!prefix) {
    store.etagCache.clear();
    store.swrCache.clear();
    return;
  }
  const p = String(prefix);
  const rp = resolveApiUrl(p);
  for (const key of Array.from(store.etagCache.keys())) {
    if (key.startsWith(p) || key.startsWith(rp)) store.etagCache.delete(key);
  }
  for (const key of Array.from(store.swrCache.keys())) {
    if (key.startsWith(p) || key.startsWith(rp)) store.swrCache.delete(key);
  }
}

function buildFetchInit(method, headersObj, bodyValue, signal, cacheEntry, noCache) {
  const headers = new Headers(headersObj || {});
  if (bodyValue !== undefined && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }
  if (cacheEntry?.etag && !noCache) {
    headers.set("If-None-Match", cacheEntry.etag);
  }
  const fetchInit = {
    method,
    headers,
    body: bodyValue !== undefined ? JSON.stringify(bodyValue) : undefined,
    credentials: "same-origin",
  };
  if (signal) {
    fetchInit.signal = signal;
  }
  return fetchInit;
}

export async function apiFetch(url, options = {}) {
  const store = getSingleton();
  const rawUrl = String(url || "");
  const resolvedUrl = options.bypassResolver ? rawUrl : resolveApiUrl(rawUrl);
  const method = String(options.method || "GET").toUpperCase();
  const isMutation = method === "POST" || method === "PUT" || method === "DELETE" || method === "PATCH";
  let effectiveUrl = resolvedUrl;
  let cacheEntry = method === "GET" ? store.etagCache.get(effectiveUrl) : null;
  let res = await fetch(
    effectiveUrl,
    buildFetchInit(method, options.headers, options.body, options.signal, cacheEntry, options.noCache)
  );
  if (
    res.status === 404 &&
    !options.bypassResolver &&
    resolvedUrl !== rawUrl &&
    rawUrl.startsWith("/api/v1/")
  ) {
    effectiveUrl = rawUrl;
    cacheEntry = method === "GET" ? store.etagCache.get(rawUrl) : null;
    res = await fetch(
      rawUrl,
      buildFetchInit(method, options.headers, options.body, options.signal, cacheEntry, options.noCache)
    );
  }
  if (res.status === 304 && cacheEntry) {
    store.swrCache.set(effectiveUrl, { data: cacheEntry.data, ts: Date.now() });
    return cacheEntry.data;
  }
  const text = await res.text();
  let data = null;
  try {
    data = text ? JSON.parse(text) : null;
  } catch (_) {
    data = { raw: text };
  }
  if (!res.ok) {
    const msg = data?.detail || data?.error || `HTTP ${res.status}`;
    const err = new Error(String(msg));
    err.status = res.status;
    err.payload = data;
    throw err;
  }
  if (isMutation) {
    store.etagCache.clear();
    store.swrCache.clear();
  } else if (method === "GET") {
    const etag = res.headers.get("ETag");
    if (etag) store.etagCache.set(effectiveUrl, { etag, data });
    store.swrCache.set(effectiveUrl, { data, ts: Date.now() });
  }
  return data;
}

export async function cachedApiFetch(url, options = {}) {
  const store = getSingleton();
  const rawUrl = String(url || "");
  const bypassResolver = Boolean(options.bypassResolver);
  const resolvedUrl = bypassResolver ? rawUrl : resolveApiUrl(rawUrl);
  const ttlMs = Number.isFinite(options.ttlMs) ? Number(options.ttlMs) : 15000;
  const onBackgroundUpdate =
    typeof options.onBackgroundUpdate === "function" ? options.onBackgroundUpdate : null;
  const fetchOpts = { bypassResolver };
  if (options.signal) {
    fetchOpts.signal = options.signal;
  }
  const entry =
    store.swrCache.get(resolvedUrl) ||
    (!bypassResolver && resolvedUrl !== rawUrl ? store.swrCache.get(rawUrl) : null);
  if (entry) {
    const age = Date.now() - entry.ts;
    if (age >= ttlMs) {
      apiFetch(rawUrl, fetchOpts)
        .then((fresh) => {
          if (onBackgroundUpdate) onBackgroundUpdate(fresh);
        })
        .catch(() => {
          /* keep stale data silently */
        });
    }
    return entry.data;
  }
  return apiFetch(rawUrl, fetchOpts);
}
