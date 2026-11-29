---
lang: en
translation_of: "../../../../concepts/apply.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../../concepts/apply.md is authoritative; consult it before relying on
  any wording here.
glossary: ../GLOSSARY.md
---

# Apply — the only write path to the document plane, and inter-system calls

> **Non-authoritative translation** of
> [apply.md](../../../../concepts/apply.md). Terms follow
> [GLOSSARY.md](../GLOSSARY.md).

| Item | Value |
|---|---|
| Kubernetes analogy | kubectl apply (document-level) — **no longer compared to SSA field ownership (deleted)** |
| Form | a write interface (verb) exposed by Core, not a storage object |
| Scope | Global |
| Status | Finalized (terminal-state convention, rule/rule.md) |

## 1. Definition

Apply is **the only write path to the document plane**: every document update must go through Apply — **because documents are version-managed**. This "only" applies to the **document plane**; it **does not affect the base-layer Agents doing work** — Agents execute tasks through ConnectorOps (permission validation is at the ops), leaving trails via PlanDoc/SessionLog rather than per-write approvals (clarification).

**Editing and publishing are separated (draft cache)**: document edits are by default **made and reviewed on the Agent's behalf** — changes first land in a **draft cache** (v1 = uncommitted workspace changes / pending-review area), not touching the document plane and emitting no events; **the human confirms and then calls the apply command**, and the draft diff is persisted via optimistic lock (Revision+1, git commit). **Apply always emits a DocApplied event** — apply is the confirmation action, the event is its receipt. Status/record-type writes (Status write-back / SessionLog / DriftReport) are direct machine writes (fieldManager allowlist) without draft confirmation; self-writes emit no DocApplied (preventing self-wakeup loops).

Inter-system calls remain document-plane semantics: system A affecting system B = A Applies a proposal to B's documents, and B's Workflow sees it and converges on its own. There are no point-to-point RPCs.

## 2. Boundary

**Is**: the document write interface (including the persist command for the draft cache) + optimistic lock (document-level) + audit + event production.

**Is not**:
- not an approval gate for Agent work (/: Agent work is not constrained by Apply);
- not a field-level merger (SSA/managedFields removed: git has no field-level ownership concept, so it is not done; document diff is semantic work, delegated to the LLM);
- not an Event (Apply changes state, Event only notifies);
- carries no proposal SLA/timeout machinery.

## 3. Semantics

```
apply(obj, opts)
  opts: {dryRun: bool, force: bool, fieldManager: "agent/ci-repair-agent"}

Prerequisite: changes made/reviewed on the Agent's behalf first enter the draft cache (no document-plane touch, no events)
Flow: take the diff between draft and current → permission-system admission → document-level comparison (whole document)
  → no diff: no-op (prompt that apply is unnecessary, no event)
  → diff: optimistic-lock commit (Revision) → generation+1 (if spec changed) → DocApplied Event (always emitted)
Conflict (two concurrent tasks conflicted, intercepted at the Apply gate, 2026-11-26 user ruling):
  → after the first task Applies (resourceVersion advanced, or the first related task still running/verifying), the second task cannot pass the Apply gate (409 Conflict)
  → the second task first decides whether its changes/write set materially conflict with the first:
    ├─ no conflict (non-overlapping edit locations and semantically compatible) → re-read the new baseline, merge, then Apply
    └─ conflict → strictly forbidden to silently overwrite or step on each other with background retries! Suspend immediately and ask the superior Agent or human (ApprovalNeeded / TaskConflict):
         [option 1: pause-first (pause the first task, the second takes over and proceeds)]
         [option 2: abort-current (abandon the current second task, keep the first)]
```

## 4. Lifecycle

The interface is permanent; semantics evolve with Scheme. **Ownership granularity = document-level, the minimum is the whole document, never fields**; field-level semantics are expressed in the Scheme layer.

## 5. Relationships with other concepts

- Revision provides optimistic locking and history (audit = dual track of git log + ops DB).
- the permission system executes inside Apply (admission is part of the write path).
- four kinds of writers: humans write Spec, Agents write back Status/SessionLog, Workflow writes DriftReport, cross-system proposals (default into the other party's pending-review area, unless the permission system allows).
- Notification: the announcement exit for DocApplied/ApprovalNeeded (no SLA machinery).

## 6. Design rules

1. **apply always emits DocApplied + fieldManager allowlist exempts self**: apply lands the real diff between draft and document plane; persisting emits the event; an empty draft = no-op (no persist, no event). Its own fieldManager write-backs (e.g. DocApplied triggered by Workflow writing Status) are exempt in the allowlist — preventing self-wakeup loops.
2. Every document write must carry a fieldManager (ownerless writes are rejected, audit is traceable).
3. dryRun must have zero side effects and return a plan identical to real execution.
4. cross-system proposals default to the other party's **pending-review area**; timeout/reminders are not this system's mechanism — Notification announcement suffices.
5. Write-permission separation between Status and Spec is unchanged (P2/P6).
6. **the draft cache is the home of editing**: all Spec/intent-class changes made/reviewed on the Agent's behalf first enter the draft, never edit the effective document in place (the runtime form of P6); drafts are inspectable/discardable and cleared after apply; a draft is not on the document plane (no Revision/events; it only counts at the moment of persistence).
7. **concurrent conflicting tasks are intercepted at the Apply gate and directly ask "pause the first or abort the current task" (2026-11-26 user ruling)**: two conflicting concurrent tasks are blocked at the `Apply` gate by the optimistic-lock `resourceVersion` / write-set ownership (guaranteeing eventual consistency). After the first task Applies, the second judges at the gate whether a material conflict exists: if so, **blind overwrite or looping step-on-each-other is forbidden**; it must directly raise an inquiry (`pause-first` to pause the first task vs `abort-current` to abandon the current second task), arbitrated by a superior Agent or human.
- Terminal-state convention: this document shows only final results; change history lives only in git ([rule.md](../rule/rule.md)).

## 7. Feasibility analysis

| Risk | Level | Note | Mitigation |
|---|---|---|---|
| coarser concurrent-write conflicts (document-level) | ⚠️ low | accepted: documents are coarse-grained anyway, few writers | optimistic lock + re-read; content that truly needs parallelism should be split into several documents |
| LLM semantic-diff hallucination | ⚠️ medium | merge suggestions may be wrong | the factual basis is always the git text diff; the LLM only interprets and proposes merges, and landing requires human arbitration (or a high-risk block by the permission system) |

**Conclusion: feasible, and simpler than the previous version (the hardest SSA subset was removed).**

## 8. Open questions

See open-questions.md#apply

## 9. Review annotation area

| Marker | Location | Note |
|---|---|---|
| | | |
