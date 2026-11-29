---
lang: en
translation_of: "../../../../concepts/docs.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../../concepts/docs.md is authoritative; consult it before relying on
  any wording here.
glossary: ../GLOSSARY.md
---

# Docs — the document-management kernel (category / temperature / pagination / coldization / cleanup)

> **Non-authoritative translation** of
> [docs.md](../../../../concepts/docs.md). Terms follow
> [GLOSSARY.md](../GLOSSARY.md).

| Item | Value |
|---|---|
| Kubernetes analogy | — (storage tiering and read-surface pagination; akin to an etcd byte view + informer local cache) |
| Form | a mechanism concept: DocType registration fields + storage tiering + List read-surface contract + cleanup workflow node; no new authoritative object |
| Scope | Global (effective across all four scope levels) |
| Status | Finalized (2026-11-29 user rulings: fixed category/dynamic temperature; independent cold-layer sqlite with unified refs; two cleanup paths for R class; A-class ledgers cold-stored, never deleted) |

## 1. Definition

The document plane explodes in two directions, which must be treated separately:

1. **item-count explosion** (every apply/session/event produces documents) → pagination + coldization + cleanup;
2. **single-document size explosion** (large bodies, session traces, artifacts) → bodies/artifacts go to the storage-system file layer, with docs tables keeping only `ref + hash + summary` (R-DOC-7).

Using one mechanism to solve both problems is an anti-pattern: **pagination does not solve large bodies, coldization does not solve large files**.

The kernel gives every document/object two **orthogonal attributes**:

- **class: fixed by type**, registered in DocType (R-DOC-11);
- **temperature: dynamic by state**, computed by the engine per declared rules.

| Class | Full name | Writers | Authority and storage | Export | Cleanup |
|---|---|---|---|---|---|
| **D** | Declared (persistent/declaration) | humans via Apply (upstream systems also via Apply) | docs DB, authoritative | export to git at release nodes (export by default) | **never auto-cleaned**; deletion via Apply + human review, cascading ownerRef |
| **R** | Runtime (runtime/rebuildable) | engine / Agent / sessions | `rt_*` tables (independent sqlite), rebuildable | `exportDefault: false` | after terminal + idle, two paths: intermediate artifacts deleted directly / audit-worthy ones cold-stored |
| **A** | Audit (audit ledger) | engine self-produced | `event_log` / `apply_log` / `cleanup_log` / attribute-reconciliation ledger | not exported | **append-only, never deleted**; cold-stored on expiry, still visible in query surfaces |

Classification criteria:

- D answers "what the system should be / how it is implemented" — Goal/Desc/Rule/object YAML, ImplDoc/VerifyDoc and other persistent design documents;
- R answers "what just happened / was computed" — BugDoc, SessionLog, PlanDoc, DriftReport, Proposal, Memory, Ref;
  - **a Ref has the shape of a declaration object but a runtime lifecycle** (TTL + registered ad hoc at runtime), managed as R;
- A answers "who did what when" — ledger class, fact rather than projection; coldization is only physical tiering.

**Fixed class, dynamic temperature**: the class is written into the DocType registration entry; the Agent does not classify and may not change a class (changing a class = changing a registration, through Builtin-level admission); temperature is mechanically judged by the engine per the `retention` declaration. This is P6 (intent cannot be privately modified) extended into the lifecycle dimension.

Three temperature tiers:

| Temperature | Criterion | Read-surface behavior |
|---|---|---|
| hot | live (not terminal), or recently applied/read; L0/L1 (`importance ≥ 80`) always hot | enters the hot index and `CtxCache` |
| warm | terminal but still referenced by a live ownerRef / D-class `trace`, or within the queryable window | enters index summaries, body expanded on demand |
| cold | terminal + last apply/read older than `retention.idle` | only `ref + hash + summary` in DocIndex, body in the cold layer |

## 2. Boundary

**Is**: class registration, storage tiering, the List cursor contract, coldization judgment, cleanup orchestration, the cleanup ledger.

**Is not**:
- not document-content authority (D-class authority is still the sqlite `docs DB`, see R-DOC-7);
- not the index/retrieval body (DocIndex / `CtxCache` are derived artifacts, see [context.md](context.md));
- not a permission surface (cold-data reads pass through the same P7 permission domain; the cold layer is not a bypass);
- does not define intent for any concept (classification only decides where to store, how to read and when to clean — it changes no Spec).

## 3. Structure

### 3.1 DocType registration fields (Scheme `aspect: docs`, one file one Scheme, R-DOC-8)

```yaml
apiVersion: doc.core/v1
kind: DocType
metadata: {name: SessionLog}
spec:
  appliesTo: {kinds: [ServiceInstance]}
  category: runtime          # declared | runtime | audit (fixed; change = new version)
  exportDefault: false       # D class = true; R/A = false; export takes only true classes
  retention:                 # declared only for R/A; omitted for D (never coldized)
    after: terminal          # only terminal items enter judgment
    idle: 30d                # elapsed time after the last apply/read
    policy: archive          # invalidate | archive | delete
    keepRef: true            # ref+hash+summary stays in DocIndex, guaranteeing expandability
  writers: [agent]
```

### 3.2 Storage tiering

```
docs          (kind, scope, name, rv, category=declared, content, …)      authoritative, single writer
rt_*          (kind, scope, name, rv, state=active|terminal|archived, …)  runtime projection, rebuildable
cold_*        (ref, hash, digest, archivedAt, blobPointer, …)             cold layer, independent sqlite
DocIndex      (ref, sha, chunk, summary, tags, importance, …)             derived, rebuildable
event_log / apply_log / cleanup_log / attribute-reconciliation ledger      append-only audit
```

**The cold layer is an independent sqlite** (aligned with [event.md](event.md) rule 21③: builtin-side persistence never enters the main-line consistency domain), sharing no write transaction with the docs DB; **the ref space is unified** — the same `(kind, scope, name)` or `ref + hash` works at every layer, `Expand(ref)` returns to the original on demand, reusing the chunk→original expansion mechanism of [context.md](context.md).

### 3.3 List read-surface contract

```
List(kind, scope, selector?, cursor?, limit, rv?, temperature?)
  → { items: [projections (no content)], nextCursor, highWaterRv, truncated }
```

- **keyset cursor**: an opaque token, internally `(sortKey, lastRv, scopePath, temperature)`; **no OFFSET** — under level-triggered operation new writes arrive at any time, so OFFSET would drift, duplicate or miss items.
- **watermark snapshot**: one reconciliation/export/index rebuild fixes one `highWaterRv`, with no drift across pagination; otherwise P3's "full reconciliation" would see a torn view.
- **projection without body**: the list emits only index fields; bodies go through `Get(ref)`, cold-layer bodies through `Expand(ref)`.
- the retrieval surface uses DocIndex candidates + `takeBudget` ([context.md](context.md) rule 4); pagination is not "read everything then slice N items".

## 4. Lifecycle

```
write: Apply → permission system → class routing (D→docs DB / R→rt_* / A→ledger)
read: List(cursor, rv, temperature) → DocIndex (candidates+summaries) → Get / Expand (cold layer on demand)
maintain: watermark incremental index → coldization judgment → cleanup workflow node → cleanup ledger
```

### 4.1 Coldization

1. Applies only to **terminal items** of R/A classes; D class is never coldized (the L0/L1 constitutional floor of 95 cannot be physically buried).
2. The coldization action = move to the cold layer + keep a summary + mark `archived`; **no watermark change = zero action** (idempotent, same as R-DOC-7's release export node).
3. **coldization ≠ deleting the pointer**: an object still pointed at by a live ownerRef / D-class `trace` must remain resolvable in the cold layer, otherwise [R-DOC-9](../rule/rule_doc.md)'s stale-link detection would misjudge an orphan.
4. A-class ledgers on expiry are **cold-stored only, never deleted**; query surfaces remain visible, with physical tiering transparent to upper layers (event.md rule 4's 30d / critical 1y retention is the criterion source).

### 4.2 Cleanup: two paths for R, no deletion for A

| Path | Objects | Disposition |
|---|---|---|
| intermediate artifacts | BugDoc, feasibility tables (R-DOC-10) | after verification OK, delete the entry/whole document directly; history via git, no permanent ledger |
| audit-worthy | SessionLog, Proposal, DriftReport, approval records | `archive` cold storage; disposition after retention per `retention.policy` |
| audit ledgers | all A class (`event_log` / `apply_log` / `cleanup_log` / attribute-reconciliation ledger) | cold-stored, never deleted |

Three cleanup semantics are strictly separate:

1. `invalidate`: mark invalid, leaving a shell (so "it once existed" is queryable);
2. `archive`: move to the cold layer, recoverable;
3. `delete`: real deletion, cascading child objects by ownerRef.

Pre-deletion gates: ① still has live references or is pointed at by a D-class `trace` → refuse deletion; ② pass the permission domain (P7); ③ high-risk classes produce a dry-run list for human confirmation.

**Orchestration**: cleanup is a **workflow node**, executing by reading the DocType's `retention` declaration, **never hard-coding type judgments in Go code** — copying R-DOC-7's ruling that turned export into a release workflow node. Each action lands in `cleanup_log` (object, reason, rv, policy, triggering run), with failures traced in run history, never silent.

## 5. Relationships with other concepts

| Concept | Relationship |
|---|---|
| DocType / Scheme | class and retention strategies registered in DocType (`aspect: docs` volume); objects with unregistered classes are refused admission |
| Apply / permission system | single write path + class routing; D-class deletion via Apply + human review; cold-layer reads likewise trimmed by P7 |
| R-DOC-7 export | export and cleanup share the same paradigm: workflow node + watermark idempotency; export takes only `exportDefault: true` |
| Context / DocIndex | the index is derived; cold items keep only summary+ref+hash, with expansion through the same retrieval mechanism |
| Event / AttentionReport | A-class ledgers are separated from live backlogs (event.md rule 20): historical counts may not be used as backlog counts |
| Revision | `resourceVersion` is both the optimistic lock and the watermark source for pagination cursors; the ledger remains after deletion |
| storage-system | large bodies/artifacts go to the file layer, docs keep only ref+hash; the cold-layer sqlite is also part of the file layer |
| Engineering | pluggable persistence advice for `rt_*` runtime projections is shaped in this kernel; ledgers untouched |

## 6. Design rules

1. **fixed class, dynamic temperature**: the class is registered by DocType, the Agent does not classify or change classes; temperature is mechanically judged by `retention`.
2. **treat two explosions separately**: item count via pagination+coldization+cleanup; single-document size via the file layer + ref/hash/summary.
3. **keyset cursor + watermark snapshot**: no OFFSET for pagination; one reconciliation/export fixes `highWaterRv`, producing no torn view.
4. **no body in lists**: List emits only projections; `Get(ref)` / `Expand(ref)` fetch the full text on demand.
5. **independent cold-layer sqlite, unified refs**: isolated from the docs main-line consistency domain; coldization idempotent (no watermark change = zero action), no dangling references.
6. **cleanup is a workflow node**: `invalidate` / `archive` / `delete` three separate semantics, reading declarations without hard-coded types; actions land in `cleanup_log`, failures visible.
7. **two cleanup paths for R, cold-store A without deletion**: intermediate artifacts deleted directly; audit-worthy runtime artifacts cold-stored; audit ledgers never deleted.
8. **five invariants**: P2 runtime does not enter the authoritative write path; P3 full reconciliation still works after coldization/pagination; P4 maintenance operations idempotent; P6 R/A do not change D's Spec; P7 cold-data reads pass through the same permission domain.
9. **single writer + cross-process generation notification**: when multiple cored processes share a DB, the write surface has a single owner; change notification uses DB polling-generation supplementation to prevent pagination snapshots and coldization watermarks from colliding.
10. **landing order**: ① registration fields + lint → ② DB split + cursor → ③ coldization + Expand → ④ cleanup node + cleanup ledger → ⑤ index increment by watermark, cold data not entering the hot index; each step independently verifiable.
- Terminal-state convention: this document shows only final results; change history lives only in git ([rule.md](../rule/rule.md)).

## 7. Feasibility analysis

| Risk | Level | Note | Mitigation |
|---|---|---|---|
| pagination watermark drift | ⚠️ medium | new writes during pagination → duplicate/missed reconciliation items | keyset cursor + fixed `highWaterRv` snapshot |
| coldization misjudging a live item | ⚠️ medium | a terminal item with a live reference is moved away, `trace` detection misjudges an orphan | `after: terminal` + live ownerRef/trace gate + retained ref+hash summary |
| cleanup mis-deletion | ⚠️ medium | deleting something still referenced or an audit-worthy runtime artifact | reference gate + permission gate + dry-run + three separate semantics (prefer invalidate/archive) |
| cold-layer bloat | ⚠️ low | cold storage is append-only and eventually fills the disk | A-class retention 30d/critical 1y; R-class two cleanup paths; cold-layer volume observation |
| cross-process write contention | ⚠️ medium | with multiple cored processes sharing a DB, coldization watermarks and pagination snapshots collide | single-writer ownership + DB polling-generation notification (follow up in open-questions#storage) |
| large bodies bypassing pagination | ⚠️ low | the list does not fetch bodies but a single document is huge | bodies/artifacts go to the storage-system file layer, docs keep only ref+hash+summary |

**Conclusion: feasible. Fixed classes move semantic judgment out of runtime, and pagination/coldization/cleanup are all mechanically driven by watermarks, compatible with the P2–P7 invariants.**

## 8. Open questions

See [open-questions.md#docs](../../../../open-questions.md) (cold-layer physical form, Expand cache strategy, single-writer landing point).

## 9. Review annotation area

| Marker | Location | Note |
|---|---|---|
| | | |
