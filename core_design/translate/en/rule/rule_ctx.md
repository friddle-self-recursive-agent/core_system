---
lang: en
translation_of: "../../../../rule/rule_ctx.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../../rule/rule_ctx.md is authoritative; consult it before relying on
  any wording here.
glossary: ../GLOSSARY.md
source_frontmatter:
  name: rule-ctx
  docType: Rule
  scope: core_system
  ownerRefs: [{kind: ServiceDesc, name: core_system}]
---

# Rule — context and memory (R-CTX)

> **Non-authoritative translation** of
> [rule_ctx.md](../../../../rule/rule_ctx.md). Terms follow
> [GLOSSARY.md](../GLOSSARY.md).

> Part of: [rule.md](rule.md) rule directory. Rule IDs are globally stable; splitting a file never changes the numbers.

> User ruling (2026-11-25): documents first have an **index**, then levels/modules/tags/relevance; **call tools dynamically to fetch context, never read the full corpus**; built-in RAG; type-corresponding caches (Skill-like) + proactive invalidation on document updates. (Cross-turn handoff maintains `loop-next.md` prose — explicitly approved by the user.)
> User ruling (2026-11-26): **tag is the core of this RAG** — tags carry tagType; **all four families of documents / scheme / provider / service descriptions are tagged**; the vocabulary has no global numeric cap, with **limits only at the session-assembly surface** (pack: ≤5 per tagType, ≤20 total, configurable); **all system scores unified on 0–100** (`importance`, `tagRelevance`, `affinity`, the global relevance primitive `Relevance(A, B) ∈ [0, 100]`); **three-part Session** (① context-acquisition reconnaissance segment → ② task-execution segment (session self-reuse preserving Prefix KV Cache + dynamic incremental updates + triggered task cache) → ③ **async** summarization/evolution segment: submit Proposal / positive-attribution cache supplementation / anti-gaming Rerank + **independent review Agent arbitration and a UI human-comment factor**); **CtxCache triggered in fine-grained per-Tag shards (`TagCtxShard`) + asymmetric-coverage assembly**, with both cache capacity and per-extraction size (`takeBudget`) dynamically adjustable; document updates control related rebuilds by `Relevance(UpdatedDoc, Target) ≥ rebuildThreshold` (avoiding full-corpus write-amplification avalanche); **ctx is visible in the session UI with configurable cache effectiveness**. This rule group is a **base-layer system rule**.

## R-CTX-1 Index first

Any retrieval/assembly must be preceded by an index (DocIndex). The index is a derived artifact, discardable and rebuildable, **not authoritative in git**; no index = degrade to "read directly by path" with an explicit marker (`degraded:true`), never silently return empty.

## R-CTX-2 Retrieve, don't dump

By default an agent **may not read a whole design document** (especially a single document >20KB); the fixed order is `index hit → chunk summary → expand original on demand`. Context assembly uses a **generic interface** (`context.find / pack / expand`); each session may not build its own read method.

## R-CTX-3 Tag/TagType core and unified 0–100 scores (four families tagged, open vocabulary, constrained assembly)

Each tag belongs to exactly one **tagType** (domain registration, no global numeric cap); **all four families — Document / Scheme / Provider / ServiceDesc — are tagged** (one shared vocabulary; Events enter the pool via type→tags, Sessions via task tags).
- **all system scores unified as `0–100` integers/fixed-point**: document `importance` (0–100), `tagRelevance` (`map<tag, 0-100>`, document×tag relevance), `affinity` (tag↔tag affinity 0–100), event `importance` (0–100), and the **global relevance scoring function `Relevance(A, B) ∈ [0, 100]`** (measuring relevance between any two objects/tasks/documents/caches/proposals A and B, the unique relevance primitive).
- **internal authority + sidecar export**: all tag/relevance/importance values (incl. the UI's human-review score `humanScore`) are maintained internally (SQLite `docs DB` / `DocIndex`) and evolve dynamically with Rerank; the same-directory `<name>.md.metadatainfo` sidecar is an **export snapshot** of internal metadata (R-DOC-6/7), preserved in export/GitHub mirroring.
- **limits only at the session-assembly surface**: the tag set carried by a ContextPack has ≤5 per tagType and ≤20 total (configurable via ContextPolicy). The tag affinity matrix is recomputed periodically by `connectops-context`, with **configurable factors effective after versioning**.

## R-CTX-4 Three-part Session + per-Tag fine-grained CtxCache triggering + session self-reuse

One logical task/intent is completed collaboratively by a **three-part Session**, balancing **Prefix KV Prompt Caching** and self-recursive evolution:

1. **Part 1 · context-acquisition Session (reconnaissance segment)**:
   - **minimal base pre-insertion**: only basic command-usage conventions (this system's CLI/Skill tool descriptions) + the corresponding top-level directory Index (catalog one-line shelf);
   - **per-Tag fine-grained CtxCache triggering + delta reconnaissance**: the Agent first identifies the task's target tag set and triggers fine-grained cache shards directly by single Tag **`TagCtxShard[tagType:tag]`** (or hits the combo cache via asymmetric weighted coverage `TagCoverage(Task, ComboCache) ≥ 90`); **hit and non-stale Tag shards are extracted directly (extraction size `takeBudget` dynamically adjustable)**; the reconnaissance session calls commands to fetch **only missed/stale delta Tags** (the full Tag vocabulary and TagRules, the four families Rule/Doc/Scheme/Provider/Service, active/recently related Events, **recently related Sessions**, each object's `importance` and `Relevance(A,B)`), assembling a `ContextPack`.
2. **Part 2 · task-execution Session (execution segment)**:
   - **session self-reuse (preserving Prefix KV Cache)**: multi-turn dialogue and continuous execution **always reuse the current Session itself** (fixed canonical prefix ordering, never overturning/reordering the head Prefix each turn), triggering and fetching task caches on demand within the session (`CtxCache` capacity ceiling and per-fetch `takeBudget` both adjustable);
   - **dynamic incremental updates (JIT)**: when mid-execution the background proves insufficient or cross-module, call context commands again to incrementally fetch and update the context set held by the current session, faithfully recording the attribution trail (`used_effective` / `queried_irrelevant` / `missed_in_phase1`).
3. **Part 3 · summarization/evolution Session (async background segment + independent Agent arbitration)**:
   - **naturally async**: part 2's end returns the result to the user/upstream immediately (zero main-path latency blocking), and a `SessionClosed` event asynchronously triggers the part-3 summarization Session (Sleep-Time-Compute-like);
   - **three fixed candidate outputs, applicable only after arbitration by an independent review Agent (Judge Agent) + a UI human-comment factor**:
     1. **submit a Proposal for unreasonable points (with a threshold and dedup)**: generate a proposal draft only when the task hits a real blocker, a rule conflict, or a measured document/code mismatch (must carry `ref+hash` evidence); before submitting, compute `Relevance(DraftProposal, ExistingProposals & Docs)` (`≥ 85` → auto-merge supplements into the existing ticket, no duplicate);
     2. **positive-attribution pruning to generate/supplement memory caches (Attribution Pruning)**: promote actually-used `used_effective` into the cache (`+5~+15`), remove and demote trial-and-error-irrelevant `queried_irrelevant` (`-5~-10`), and for `missed_in_phase1` (missed in part 1 but rescued by part 2's extra fetch) add the current task Tag and write prominently into the corresponding `TagCtxShard`;
     3. **anti-homogeneous-gaming Importance / TagRelevance Rerank**: local high frequency only adjusts `tagRelevance(doc, tag)`; global `importance(doc)` must add the **cross-task diversity discount** $w_{\text{div}}(T_i) = 1 - \max_{j<i}\text{Relevance}(T_i,T_j)/100$ (5 highly related homogeneous tasks do not raise global `importance`) + the **rigid L0 constitutional floor (95–100)** + the **UI human review/comment factor (`humanScore`)**, and the Rerank/Cache/Proposal drafts produced by summarization **must pass validation by another independent review Agent** (high-risk or human-pinned items go through UI human review) before taking effect.

## R-CTX-5 ref+hash references and adjustable-budget compression

Every summary in a pack or a `CtxCache` shard must carry **`ref` (system address = `<repo>/<path>#<anchor>`) + `hash` (commit/blob sha)**, expandable back to the original; if a summary conflicts with the original, the original wins. **Both the `CtxCache` storage capacity (`cacheSizeLimit` / `shardMaxTokens`) and the per-session extraction budget (`takeBudget`, default = 30% of the window, adjustable per session/per call) support configuration and on-demand scaling**; over-budget must be compressed/truncated with a `truncated:true` marker. Cross-turn handoff `loop-next.md` follows the same discipline: the pack carries only its **compressed summary** (`ref`+hash pointing to the original), and the prose original remains the sole authoritative channel.

## R-CTX-6 Fine-grained Tag cache + relevance-threshold-controlled rebuild + visible/controllable ctx

Three cache levels: L1 chunk summaries / L2 **per-Tag fine-grained sharded cache (`TagCtxShard[tagType:tag]`) and combo ContextPack** / L3 **session context cache** (key includes content fingerprint, extractor/policy/matrix version).
- **suppress rebuild write amplification by relevance threshold**: on `DocApplied` / a repo commit, incrementally recompute only the changed document's own chunks; for related documents and downstream `CtxCache` entries $B$, first compute $\text{Relevance}(D_{\text{updated}}, B) \in [0, 100]$ via the global relevance algorithm — **only when $\text{Relevance}(D_{\text{updated}}, B) \ge \theta_{\text{rebuild}}$ (`ContextPolicy.cache.rebuildThreshold`, default 75, adjustable) mark `stale:true` and trigger invalidation and prewarm rebuild**; low-relevance entries are not rebuilt, eliminating the full-corpus write-amplification avalanche by tuning the relevance algorithm and threshold.
- **ctx visible and rateable in the session UI**: display tagSig / hit `TagCtxShard` / chunks (ref+hash) / tokens / sources / hit statistics, support manual invalidation, TTL changes, extraction-size changes, and provide a **human comment/score factor (`humanScore` 0–100)** during UI review that directly anchors document/cache importance; write operations go through write-surface gating, and the audit surface (event_log) is unaffected by caching.

## R-CTX-7 Async writeback of summaries and the dual-Agent review closed loop

Part 2's session end immediately starts the part-3 summarization Session asynchronously, compressing logs into ContextNotes and producing attribution statistics (`used_effective / queried_irrelevant / missed_in_phase1`), `TagCtxShard` incremental updates and Rerank candidates; after passing judgment by an independent review Agent (Judge Agent), these land in the session context cache and index metadata, forming the closed loop "retrieval → execution trace → async attribution → independent review/human rating → cache and score evolution".

## R-CTX-8 Base-layer rule (load four families of context by Tag + recent Sessions)

At session start, **loading rule / provider / service description / document four families of context by tag (plus recently related events and recently related sessions)** is a **system base-layer rule**: before any session starts work, assembly must be completed via CtxCache per-Tag triggered reuse or part-1 delta reconnaissance (multi-turn dialogue reuses the session's own context and triggers task caches on demand); assembly failure must explicitly degrade (`degraded:true`) and be visible — **never silent, never an optional optimization**.

Terminal-state convention: this document shows only final results; change history lives only in git ([rule.md](rule.md)).
