---
lang: en
translation_of: "../../../../concepts/session.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../../concepts/session.md is authoritative; consult it before relying on
  any wording here.
glossary: ../GLOSSARY.md
---

# Session — the three-part session (background assembly → pre-update execution → attribute reconciliation)

> **Non-authoritative translation** of
> [session.md](../../../../concepts/session.md). Terms follow
> [GLOSSARY.md](../GLOSSARY.md).

| Item | Value |
|---|---|
| Kubernetes analogy | — (akin to the interactive surface of `kubectl exec`: a session only assembles context and changes declarations, never touches running entities directly) |
| Form | Mechanism concept (the Session lands in a dsh host session; artifacts: SessionLog/ContextNotes/draft) |
| Scope | Global / System |
| Status | Finalized (2026-11-27 user ruling: "this is not a new three-part — it has always been this three-part" — this document is the authoritative description of the three-part Session as implemented, not a redesign; mechanism layer Relevance/CtxCache/Importance in concepts/context.md) |

## 1. Definition (2026-11-27 user ruling: the three-part has always been these three parts; this document is authoritative)

One logical intent/task is completed by a **three-part Session** (not a new design — the finalized implementation of the existing three parts):

| Part | Name | In one line | Trigger / end |
|---|---|---|---|
| **Part 1** | **background assembly** | LLM describes the command → tag analysis and cache hits → three-way injection → builtin RAG → similar sessions → developer_system repo discovery → layered organization → **background** output (≤5k characters, per-block clickable provenance) | begins when the intent arrives; ends when the background is ready |
| **Part 2** | **pre-update execution** | repeated `ask` inquiries; **the only possible action is a document pre-update (draft)** — **no commands**, all commands are executed by workflow agent nodes | ends when the user applies the pre-update |
| **Part 3** | **attribute reconciliation** | the LLM decides which documents' ref/tag/importance/metainfo attributes need changes, **updated automatically by default** | triggered by the apply event; closed loop when reconciliation finishes |

**Two iron rules**:
1. **Sessions have no commands**: the chat-side session (attached to a human) **has no command-execution capability at all** — all command execution is carried by **workflow agent nodes** (headless agents, two forms in agent.md). The only artifact a session produces is a **document pre-update (draft)**.
2. **Attributes automatic, content human-reviewed**: **attribute-class** items in part 3 (ref/tag/importance/metainfo) are **updated automatically by default after apply** (LLM judgment, no per-item review); **document content-class** changes always go through part-2 draft → user apply human review, never automatic.

## 2. Boundary

**Is**: the background-assembly surface (context acquisition and organization); the pre-update surface (draft generation + ask loop); the attribute-reconciliation surface (automatic metadata maintenance after apply).

**Is not**:
- not a command executor (sessions have zero execution; execution = workflow agent nodes);
- not a direct editor of document content (content changes have only one path: draft → apply);
- not the memory system itself (memory = document-domain Memory DocType + CtxCache, concepts/context.md).

## 3. Part 1 · Background assembly

**Tool-surface iron rule (2026-11-29 user clarification: "a session only has continuous read-only reading; it cannot modify the system")**:
- **zero session execution ≠ zero session tools**: a chat session injects a **global read-only tool set** — query the ServiceDesc shelf (what capabilities each system offers, what it can do), `context.find/pack/expand` to read documents, read Status/events/run state — **all read-class**;
- **execution-class capabilities (git clone, running builds, changing code, writing to external systems) exist only in workflow headless agent nodes** — the session tool surface contains no write/execution-type ops, mechanically enforced by the profile permission tier (chat profile has no execution permission), not by prompt self-discipline;
- if a user asks in a session "what can a service do" → answer via read-only tools querying the ServiceDesc/Interface shelf, never execute on the user's behalf.

**Pipeline (the order is the declaration)**:

```
Intent input
  ① LLM description: rewrite/describe the command clearly → organize context needs
  ② tag analysis: analyze this command's tags and tag relevance → first check CtxCache for a satisfying cached context
    (hit = slice and use directly; TagCtxShard/ComboCache mechanism unchanged, context.md)
  ③ three-way injection:
    - tool usage (basic command conventions / default query Skill)
    - service descriptions and their tags (ServiceDesc shelf)
    - global index and its tags (DocIndex top-level catalog)
  ④ LLM description, obtain organized corresponding context
  ⑤ builtin RAG queries relevant documents (context.find/pack/expand) — core constraint: prefer system-provided context discovery, do not guess from memory
  ⑥ find similar sessions (import session descriptions — SessionLog/ContextNotes recent related sessions)
  ⑦ locate the corresponding code repository via developer_system → find the repo (impl/docs reference chain)
  ⑧ organize layer by layer, extract the base context
  ⑨ produce [Background]
```

**Background block format ruling**:
- **at most 5k characters by default** (budget configurable in the ContextPolicy domain);
- **each block has an explicit identifier: which resource, which file** (`[ServiceDesc/systems/x/system.yaml]`, `[Doc rule/rule_eng.md]`, `[Repo developer_system→<repo>#<path>]`…);
- **clickable to the corresponding context**: each block in the console session ctx surface is clickable, jumping to the full context of the corresponding resource/document/file (provenance is not decoration, it is a daily operation).

## 4. Part 2 · Pre-update execution

- **repeated communication/ask inquiries within the session** (chat surface, can ask a human directly — separate track from headless inquiries, agent.md);
- **answer first, then change (2026-11-29 user ruling: "every inquiry went unanswered; it changed documents directly without a PLAN")**: the session must **first answer the user's question** (read-only tool query + plain-language reply), and only after there is a PLAN (which documents to change and why) and the user confirms may it produce a draft — no wording that allows changing documents without answering or without a PLAN;
- the only form of execution: **land what needs doing as a document pre-update (draft)** — the `POST /v1/design-docs/draft` pipeline (already implemented); never directly change authoritative documents;
- **draft visible + editable + Chinese summary (2026-11-29 user ruling: "I want to see the draft [summarize what the LLM changed. remember the prompt has Huaxia]. I still want to edit it")**:
  1. **the draft diff must be visible in the session/document surface** — which documents changed, each change inspectable;
  2. **each draft carries an LLM Chinese-language summary** (prompt in Chinese/Huaxia context — the summary speaks plainly: what changed, why, what it affects), not a bare diff thrown at the user;
  3. **the user may continue editing the draft** (a draft is a working copy, not a final version — edit then apply); the editor surface already supports a draft working-copy dual view, and the session-surface entry is aligned;
- **[no commands]**: if a user says "change the code / run a build" in a session → the session lands it as a pre-update of the corresponding document (e.g. a WorkflowDesign/ImplDoc revision); real execution goes through doc apply → workflow agent node (headless) — **all commands are executed by the agent at a workflow agent node**;
- when needed, **ask the user to apply** (the human-review gate, the only authoritative write entry); **after apply, enter part 3**.

## 5. Part 3 · Attribute reconciliation

**Trigger**: `DocApplied` (the part-2 pre-update was applied) starts it — no longer async SessionClosed.

**What it does (still LLM judgment)**: review the whole process and decide which attributes of which documents need changing:
- **ref attribute** (references resolved/newly produced during the process — register them along the way);
- **tag attribute** (tags/tagRelevance — tags that the new topic should carry, relevance rising or falling);
- **importance** (0-100 — including the anti-gaming diversity discount; context.md algorithm unchanged);
- **metainfo** (metadatainfo sidecar: trace{requires/implements/verifies/…}, digest and other metadata).

**Then update those attributes automatically by default** (write metadatainfo sidecars + index projections, without human review).

**Automatic but not invisible (2026-11-29 user ruling: "content is not human-reviewed. But humans can see it")**: attribute-class reconciliation **exempt from human review** but **must be visible** — each automatic reconciliation writes an attribute-change ledger entry (which document, which attributes, before→after, triggered by which apply), inspectable in the console attribute-reconciliation ledger; if a human sees a wrong change they can manually change it back (attributes are reversible), but no per-item approval is needed.

**Gate-narrowing ruling (modification to the old part 3)**:
| Output | Old rule | New rule |
|---|---|---|
| Attribute class (ref/tag/importance/metainfo) | effective only after Judge Agent arbitration | **automatically updated by default** (user ruling) |
| Cache supplementation (TagCtxShard attribution pruning) | Judge arbitration | automatic with attribute reconciliation (cache = derived, discardable and rebuildable, inherently risk-free) |
| Content-level Proposal | Judge + dedup | unchanged: dedup + human-review gate retained (content is not an attribute) |

## 6. Mechanism continuity with the old design (retained unchanged)

- **Relevance(A,B) 0-100 global relevance, Importance anti-gaming algorithm, TagCtxShard per-tag sharded cache, adjustable takeBudget**: all retained (context.md) — part-1 ② cache hits and part-3 importance/tagRelevance reconciliation use this mechanism;
- **part-2 prefix stability**: repeated inquiries stay in the same session (preserving Prefix KV Cache) — what changed is only that the session no longer executes, not that the session is chopped up;
- **DocApplied relevance-threshold rebuild** (≥75 marks stale): unchanged, still triggered after part-3 attribute reconciliation;
- **attribution trail recording** (used_effective/queried_irrelevant/missed_in_phase1): retained for part-3 reconciliation and cache supplementation.

## 7. Relationships with other concepts

- **Agent (two forms)**: the session hosts a chat agent (the human interaction surface); execution goes to workflow headless agent nodes — this design thoroughly implements the two-form ruling;
- **Workflow service node (2026-11-27 session ruling: "the agent of a builtin service can be solved with a session")**: the execution carrier of an in-service agent = **the same session mechanism layer as this document** (workflow.md §1.3) — a run lands at a unit = service node → the engine opens an execution session for the service's agent (`ServiceDesc.instances.agentRefs`), injecting `contextPassing` (previous-round judgment conclusions/plan and diff/acceptance findings/approval records) as **first-round input**, the run suspends at that node waiting for the session heartbeat to terminate → continues down the table with `history.sessionId` backfilled with the real session anchor. Relationship to the three-part: the three-part is the "human-and-document" session form (part 2 only produces drafts), while a service execution session is the "engine-and-system" session form (tool surface = that system's ops, output = op execution results) — the mechanism layer (background assembly / CtxCache / reconciliation) is shared, and the part-2 iron rule "sessions have no commands" does not apply to it (it is an executor, not a consultation surface);
- **Workflow**: session pre-update apply → DocApplied → workflow engine (developer-loop trunk or default-task) takes over execution;
- **developer_system**: the path for part-1 ⑦ repository discovery (ServiceInstance impl/docs reference chain);
- **Draft pipeline**: the only output channel of part 2 (design-docs/draft→apply);
- **ContextPolicy domain**: configuration surface for the 5k background budget, packLimits and cache parameters.

## 8. Design rules

1. **zero session execution** (iron rule 1): the console session surface offers no command-execution entry; the session agent's tool surface contains no execution-type ops.
2. **background ≤5k characters with per-block provenance**: over-budget truncation by RankScore; a block missing resource/file identification = assembly bug (lint-level requirement).
3. **attribute reconciliation touches metadata only**: part 3 never changes document bodies / authoritative object specs — crossing the boundary means rollback plus a ledger entry.
4. **automatic by default, human review for exceptions**: automatic attribute updates can be disabled (`autoMeta: false`) via the ContextPolicy domain; content class is always human-reviewed.
5. **part-1 constraint**: prefer system-provided context discovery (RAG/cache/index first); similar sessions import only descriptions, not full text.

## 9. Feasibility analysis (incl. current-state ledger)

| Stage | Status |
|---|---|
| builtin RAG (contextidx: `/v1/context/index\|find\|relevance`) | **implemented and deployed** |
| draft pre-update → apply pipeline (design-docs/draft + apply) | **implemented and deployed** |
| tag pool / metadatainfo sidecars / docrepo metadata direct output (#/tags surface landed) | **implemented and deployed** |
| SessionLog/ContextNotes recent session records | **implemented** |
| CtxCache/TagCtxShard mechanism (context.md) | design finalized (partly landed with contextidx) |
| part-1 ⑨ background-block provenance click (per-block jump in session ctx surface) | **not implemented (UI round)** |
| part-1 ⑥ similar-session retrieval surface | partial (SessionLog present, retrieval/ranking surface not wired) |
| part-1 ⑦ developer_system repository discovery automation | **not implemented (reference chain present, auto-location not wired)** |
| part-3 attribute reconciler (apply-triggered + automatic by default) | **not implemented (declared-deferred)** |

| Risk | Level | Note | Mitigation |
|---|---|---|---|
| 5k background cannot fit everything | ⚠️ medium | large-task context exceeds budget | block truncation by RankScore + part-2 JIT on-demand pull (context.find unchanged) |
| automatic attribute changes go wrong | ⚠️ low | LLM misjudges tag/importance | metadata-only, manually reversible at any time + attribution trail auditable |
| session mistaken for an executor | ⚠️ medium | user asks for direct execution in a session | rule 1 tool surface has no execution ops + conversational guidance lands a draft |
| part-3 misses reconciliation | ⚠️ low | reconciler not started after apply | DocApplied event-driven + a missed reconciliation is visible as a part-1 ② cache gap next round |

**Conclusion: feasible. Two and a half of the three parts' base is implemented (RAG/draft/tag surfaces); this change is mainly pipeline reordering + gate narrowing + two new surfaces (background provenance UI, attribute reconciler).**

## 10. Session forms in the business-domain layer + dialogue-turn convention (2026-11-29)

A scope-service agent runs two session forms (consultation = three-part producing only drafts / execution = workflow service node producing op results), differing in `sessionScheme`/`llmPrompt`/`docsPolicy.read`; soft isolation = default visibility ≠ maximum visibility (onDemand drill-down); dialogue-turn convention (read→answer→survey→ask→PLAN→confirm→draft+Chinese summary→editable→apply→attribute reconciliation→reconciliation) — **authority: [business-scope.md](business-scope.md) §5** (this document keeps only a pointer).

## 11. Open questions

See open-questions.md#session

## 12. Review annotation area

| Marker | Location | Note |
|---|---|---|
| | | |
