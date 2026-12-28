---
type: Reference
title: Local-First Software + CRDTs (2026)
description: Why → Local-first is Kleppmann's research direction and the post-cloud architecture for collaborative tools. Most production Python services don't need CRDTs — but recognizing when.
tags:
- tqr
- coding
- python
- systems-and-data
status: stable
generated:
  by: process:tqr-import-pipeline
  at: '2026-11-14T21:20:00Z'
verified:
- by: human:maintainer
  at: '2026-11-14T21:20:00Z'
stale_after: '2027-05-14'
ccm_layer: L3
tqr_version: 2026.11.13
---

# Local-First Software + CRDTs (2026)

> **Scope:** Local-first principles, Automerge 3, Pycrdt, when CRDTs apply (and when they don't).

**Why →** Local-first is Kleppmann's research direction and the post-cloud architecture for collaborative tools. Most production Python services *don't* need CRDTs — but recognizing when they do is a Staff-Engineer-shaped skill, and the underlying ideas (causality, eventual consistency, conflict-free merges) sharpen distributed-systems thinking everywhere.

---

## The seven ideals (Ink & Switch)

1. **No spinners** — work happens locally, instantly.
2. **Your work is not trapped** — open formats, exportable.
3. **The network is optional** — works offline.
4. **Seamless collaboration with others.**
5. **The long now** — works in 10 years without the original company.
6. **Security and privacy by default** — end-to-end encryption.
7. **You retain ultimate ownership and control.**

Source: https://www.inkandswitch.com/local-first/

---

## When CRDTs apply

| Scenario | CRDT? |
|---|---|
| Collaborative document editor | **Yes** |
| Offline-first mobile/desktop app | **Yes** |
| Server-authoritative data (banking, inventory) | No |
| Read-mostly content (blog, catalog) | No |
| Single-writer state | No |
| Conda dependency graph | No (server-authoritative) |
| Offline conda env inspection UI | **Maybe** |

**For maintainer's pet project:** the graph itself is server-authoritative, so no CRDT. But if you build an offline-capable env-diff viewer (compare two conda envs while disconnected), CRDTs apply.

---

## Current state (May 2026)

| Project | Status | Python? |
|---|---|---|
| **Automerge 3** | Released; ~10× memory reduction vs 2.0 | Unofficial (C-FFI via cffi); official Python on roadmap |
| **Yjs / y-py** | y-py maintenance intermittent | Mostly replaced by Pycrdt |
| **Pycrdt** | Active (Jupyter team) | **Yes — primary Python CRDT lib** |
| **Eg-walker** | Kleppmann's collaborative text editing algo; EuroSys 2025 Best Artifact Award | Research; impl in Yrs/Automerge |

---

## Pycrdt — the Python CRDT library (2026)

```python
# pet-project/local_first/shared_doc.py
# Why: pycrdt is the active fork that Jupyter Real-Time Collaboration uses
from pycrdt import Doc, Text, Map, Array

doc = Doc()
text = Text()
doc["content"] = text

text += "Hello, "
text += "world!"
print(str(text))  # "Hello, world!"

# Serialize for sync
update = doc.get_update()

# Apply update from another peer
doc2 = Doc()
doc2.apply_update(update)
```

Pycrdt API mirrors Yjs closely; backed by the Rust `yrs` crate.

---

## Automerge 3 via C-FFI (until official Python lands)

```python
# pet-project/local_first/automerge_wrapper.py
# Why: cffi binding to the Automerge C library; not pretty but works
import cffi

ffi = cffi.FFI()
ffi.cdef("""
    typedef struct AMdoc AMdoc;
    AMdoc* AMcreate(void);
    void AMdestroy(AMdoc*);
""")
lib = ffi.dlopen("libautomerge.so")
doc = lib.AMcreate()
```

Wait for official Python bindings unless you really need Automerge 3's storage format.

---

## CRDT data types — what's available

| Type | Use for |
|---|---|
| **G-Counter** | Monotonic counter (likes, views) |
| **PN-Counter** | Increment + decrement counter |
| **G-Set** | Add-only set |
| **OR-Set** | Add/remove set with conflict-free remove |
| **LWW-Register** | Last-write-wins value |
| **RGA / Yjs Text** | Collaborative text |
| **JSON CRDT** | Nested map/array with text leaves (Automerge default) |

Most production CRDTs are **state-based** (CvRDTs) or **operation-based** (CmRDTs). Yjs/Automerge use operation-based with garbage collection.

---

## The hidden costs

1. **Memory overhead** — CRDTs store full history for conflict resolution. Automerge 3 reduced this 10× but still > plain JSON.
2. **No global ordering** — "who did what when" is partial order, not total. UI must show concurrent edits.
3. **Schema evolution is hard** — changing data types mid-flight needs migration logic per CRDT.
4. **Garbage collection** — old operations must be pruned. Naive impls leak.

---

## Architecture pattern (sync server + clients)

```
[Client A]  <--sync-->  [Sync Server]  <--sync-->  [Client B]
   |                         |                          |
[local DB]                [object store]            [local DB]
```

The sync server is **dumb**: just stores + relays binary CRDT updates. Auth/access control is the only logic.

For Python: `python-jsonrpc-server` or FastAPI WebSockets + `pycrdt`.

---

## When to evaluate CRDTs for your work

A real signal: you're considering "optimistic UI" + "offline mode" + "real-time collaboration" in the same product. If only one of those, CRDTs are overkill.

Cheaper alternatives:
- **Optimistic UI only** → vanilla cache + rollback on conflict.
- **Offline only** → outbox pattern + sync on reconnect.
- **Real-time only** → server-authoritative + WebSocket broadcast.

---

## Reading list

- **Ink & Switch local-first essay**: https://www.inkandswitch.com/local-first/
- **Martin Kleppmann's site**: https://martin.kleppmann.com/
- **CRDTs.tech**: comprehensive CRDT reference
- **Yjs docs**: https://docs.yjs.dev/
- **Automerge docs**: https://automerge.org/

---

## Closing sections

**Lesson →** CRDTs are powerful and expensive. Reach for them only when the product demand (offline + collaborative + optimistic) is real. For most server-authoritative work, a well-designed REST API and an outbox pattern outperform CRDTs in throughput and operational simplicity.

**For future →** When Automerge ships official Python bindings, revisit offline-mode use cases. Until then, Pycrdt is the practical choice.

**Automate it →** N/A — too niche for general utility.

**Watch out for →**
1. Treating CRDTs as a silver bullet for "distributed consistency." They give eventual consistency, not invariant preservation.
2. Forgetting GC. Long-lived docs leak memory without it.
3. Schema migrations across versions. Plan for them from day 1.
4. End-to-end encryption + CRDT sync is non-trivial. Server-side merging doesn't work if data is encrypted client-side. Inspect existing E2EE-CRDT research before designing.

**Post-mortem →** When users see "lost edits" in a CRDT app: usually a *display* bug (UI didn't re-render), not a merge bug. Inspect render logic before diving into CRDT algorithms.

**Utility improvement →** N/A — domain-specific.

**Docs →** This doc lives at `~/leadership/docs/reference/30-local-first-crdts.md`.
