---
lang: en
translation_of: "../../../../concepts/revision.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../../concepts/revision.md is authoritative; consult it before relying on
  any wording here.
glossary: ../GLOSSARY.md
---

# Revision — versions, concurrency and audit

> **Non-authoritative translation** of
> [revision.md](../../../../concepts/revision.md). Terms follow
> [GLOSSARY.md](../GLOSSARY.md).

| Item | Value |
|---|---|
| Kubernetes analogy | resourceVersion (optimistic lock) + audit log |
| Form | `metadata.resourceVersion` + the sqlite docs DB (content authority) + the ops DB `apply_log` stream + git export snapshots (output/public) |
| Scope | follows the host |
| Status | Finalized (terminal-state convention, rule/rule.md) |

## 1. Definition

With multiple writers (humans, several Agents, cross-system proposals) coexisting, three things are needed:

1. **optimistic concurrency** (prevent lost updates): a document-level `resourceVersion` optimistic lock;
2. **change history and audit**: the sqlite docs DB (current content + rv, default authority) + the ops DB `apply_log` (operation stream) + periodic git export snapshots (public/output; **not a per-write ledger**);
3. **diff and merge**: **a document diff is semantic work and must be done by the LLM** — the machine only judges "same/different" (text level), while "what differs, whether it conflicts, how to merge" is proposed by the LLM's semantic diff with human arbitration as the backstop.

## 2. Boundary

**Is**: write-path concurrency correctness + history and audit + the trigger point of semantic diff.

**Is not**:
- **no more field ownership/managedFields/three-way merge** (deleted: no field-level ownership);
- not generation (generation counts Spec semantic changes; resourceVersion counts every write);
- not a backup/release version.

## 3. Mechanism

```
resourceVersion: Core increments it on every successful write; Apply submits with the version it read,
  mismatch = Conflict → re-read → (if merging is needed) LLM semantic-diff proposal → human arbitration/force
document-level diff: machine = whole-document text comparison (same → no-op / different → commit);
  LLM = semantic interpretation (classify differences: intent change? format noise? conflict?) + merge proposal
audit: ops DB apply_log (fieldManager/rv/result) + sqlite current content; periodic git export = a public snapshot (not a per-write ledger)
```

## 4. Lifecycle

Created with the object, evolving with every Apply; after a real deletion the `apply_log` remains in the ledger, and the git export snapshot retains the old content (per-write body history see rule 6).

## 5. Relationships with other concepts

- Apply's step 3 is carried by it; SessionLog/PlanDoc are also in its audit scope.
- the Conflict rate remains a health indicator (a signal of Agents stepping on each other).
- Status/Spec write-permission separation is carried by the permission system (no longer managedFields).

## 6. Design rules

1. Every write must carry a fieldManager; ownerless writes are rejected.
2. Conflict retry limits share a budget with Workflow.backoff (preventing livelock).
3. **git export commit messages are structured**: `<fieldManager> <action> <reason-ref>` (the reason-ref points at a DriftReport/PlanDoc/Event); the write path itself lands in sqlite+apply_log, not attached to the commit.
4. History is immutable (no force-push; git export only appends/overwrites public snapshots).
5. **The LLM's semantic-diff output is always a proposal**: the factual basis is the text diff of the sqlite current content/export snapshot; merging and landing requires human arbitration or explicit permission-system approval — the LLM never changes history directly.
6. **sqlite by default, git only exports**: the docs DB is the content authority; the git layout = periodic export/public and does not participate in the write path. A per-write body history = the pending `doc_history` (the current sqlite backend's `GET /v1/rev-content` returns 503 as an honest degradation, never faking a per-write history).
- Terminal-state convention: this document shows only final results; change history lives only in git ([rule.md](../rule/rule.md)).

## 7. Feasibility analysis

| Risk | Level | Note | Mitigation |
|---|---|---|---|
| LLM diff hallucination/missed judgment | ⚠️ medium | semantic classification may be wrong | text diff as the factual base; the LLM only interprets+proposes; high-risk merges human-arbitrated |
| coarse document-level lock granularity | ⚠️ low | large documents conflict under concurrency | few writers + split documents; Conflict-rate observation |
| sqlite optimistic-lock throughput | ⚠️ low | the single-writer queue already serializes | same conclusion; WAL+busy_timeout |
| sqlite has no per-write body history | ⚠️ medium | rev-content/editor history degraded | apply_log has the operation stream; doc_history is the next segment; git export is snapshot-only, never faking per-write history |

**Conclusion: feasible. Removing SSA lowered complexity significantly; the LLM semantic-diff risk is boxed in by the "proposal system".**

## 8. Open questions

See open-questions.md#revision

## 9. Review annotation area

| Marker | Location | Note |
|---|---|---|
| | | |
