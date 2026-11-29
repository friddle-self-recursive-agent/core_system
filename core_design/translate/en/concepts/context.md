---
lang: en
translation_of: "../../../../concepts/context.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../../concepts/context.md is authoritative; consult it before relying on
  any wording here.
glossary: ../GLOSSARY.md
---

# Context — context assembly (tag core / 0–100 global relevance / per-tag sharded cache / three-part session and self-evolution)

> **Non-authoritative translation** of
> [context.md](../../../../concepts/context.md). Terms follow
> [GLOSSARY.md](../GLOSSARY.md).

| Item | Value |
|---|---|
| Kubernetes analogy | — (no direct analogue; akin to an informer's local sharded cache + a scheduler's predicate/priority scoring) |
| Form | Mechanism concept (no new storage object); derived artifacts DocIndex / TagCtxShard / ContextPack / ContextNotes / CtxCache are discardable and rebuildable |
| Scope | Global (retrieval surface filtered by scope) |
| Status | Design finalized (2026-11-26 user ruling: **tag is the RAG core**; **all system scores unified on 0–100** with the global relevance formula `Relevance(A,B) ∈ [0,100]`; **fine-grained per-tag triggering of CtxCache** (capacity and extraction size both adjustable); **human-comment factor + cross-task diversity anti-gaming Rerank**; **rebuild suppression by relevance threshold to prevent write amplification**). **2026-11-27 user ruling: the three-part Session is finalized** — the three parts are **background assembly → pre-update execution → attribute reconciliation** (sessions have zero execution; attributes are updated automatically by default). Authority: [session.md](session.md); this document retains only the mechanism layer (Relevance/CtxCache/Importance algorithms unchanged). |

## 1. Definition

**Context is not "reading documents into a prompt" — it is the mechanism that assembles the smallest high-signal token set for a task and then evolves asynchronously after execution.** It consists of five things, and **the core keys organizing those five are tags and the global relevance function `Relevance(A, B)`**:

1. **Index (DocIndex)**: all documents + events + recent Sessions + a structured projection of the declaration plane (level / module / tag / section / summary / content fingerprint) — a prerequisite: **no index, no retrieval**;
2. **Global relevance and scoring (`Relevance(A, B) ∈ [0, 100]`)**: every score in the system (`importance`, `tagRelevance`, `affinity`, `humanScore`, event `importance`) is unified on a **`0–100` scale**; relevance between any two entities (task, document, chunk, cache shard, event, proposal, session) is computed by the same global formula `Relevance(A, B) ∈ [0, 100]`;
3. **Fine-grained per-tag sharded cache (`CtxCache`: `TagCtxShard` + `ComboCache`)**: replaces coarse whole-pack Cosine matching — cache shards are split **by a single Tag (`tagType:tag`)** (hitting any Tag triggers the corresponding shard cache), supplemented by asymmetric weighted coverage (`TagCoverage ≥ 90`) for combo reuse; **the total `CtxCache` capacity / shard size and the per-session extraction budget (`takeBudget`) are both dynamically adjustable**;
4. **Three-part Session (finalized 2026-11-27, authority: [session.md](session.md))**: **part 1 · background assembly** (LLM describes the command → tag analysis and cache hits → three-way injection → builtin RAG → similar sessions → developer_system repo discovery → layered organization → background output ≤5k characters with per-block clickable provenance); **part 2 · pre-update execution** (repeated `ask` inquiries; **sessions have no commands** — the only thing they can do is a document pre-update draft; command execution belongs to workflow agent nodes; after user apply, proceed to part 3); **part 3 · attribute reconciliation** (apply triggers it: LLM decides which documents' ref/tag/importance/metainfo need changes, **updated automatically by default**); the old "session self-reusing execution segment / async summarization-evolution segment + Judge gate" definition is void — the mechanism layer (stable KV prefix / cache / formulas) is fully retained;
5. **Rebuild suppression by relevance threshold (anti write-amplification avalanche)**: `DocApplied` only triggers recompute and invalidation for highly relevant documents/cache shards satisfying $\text{Relevance}(D_{\text{updated}}, B) \ge \theta_{\text{rebuild}}$, reducing cascading rebuilds by tuning the relevance algorithm and threshold.

### 1.1 Tag model and the unified 0–100 scale (RAG core)

- **TagType domain registration**: each tag belongs to exactly one tagtype (`domain` / `mech` / `surface` / `lifecycle` / `doc`…); the **vocabulary of tagtypes and tags has no global numeric cap** and grows naturally with tagging.
- **Four families of objects + events + recent Sessions share one Tag pool (scores unified 0–100)**:

  | Family | Carrier | Tagging and score fields (unified 0–100) |
  |---|---|---|
  | Document | docs DB (SQLite authoritative) and exported md | `tags` (grouped by tagtype) + **`tagRelevance`** (`map<tag, 0-100>`, document relevance to that tag) + **`importance`** (`0–100`) + **`humanScore`** (`?0–100`, human-review anchor from UI comments) + level/module/digest (export sidecars per R-DOC-6) |
  | Scheme | `core/scheme.yaml` and `aspect` volumes | `tags` + `aspect` (the problem domain associated with that kind/eventType/aspect) |
  | Provider | provider objects | `tags` (capability domains: llm/git/notify/…) |
  | ServiceDesc | `systems/<s>/system.yaml` | `tags` (system-level problem domains) |
  | Event / Session | `event_log` / `SessionLog` & `ContextNotes` | Events enter the pool via `type→tags` + `importance (0-100)`; recent Sessions via task `tagSig` + `ContextNotes` |

- **Limits live in the assembly surface, not the vocabulary**: the tag set carried by one ContextPack = **≤5 tags per tagtype, ≤20 tags total** (configurable default in ContextPolicy). Open vocabulary, constrained assembly — this is the structural guarantee of "retrieval focus".

### 1.2 Global relevance formula `Relevance(A, B) ∈ [0, 100]` and the anti-gaming Importance algorithm

#### ① Global relevance primitive `Relevance(A, B) -> 0..100`
Any two entities $A$ (e.g. current task/query/new proposal/just-updated document) and $B$ (candidate document/chunk/cache shard/historical Session/existing proposal) map into the same feature space $\Phi(X) = (\text{Tags}(X), \vec{r}_X, \text{Keywords}(X), \text{Scope}(X), \text{Kind}(X))$, where $\vec{r}_X(t) \in [0, 100]$ is entity $X$'s relevance on tag $t$:

$$\text{Relevance}(A, B) = \text{clamp}_{0..100}\Big( w_{\text{tag}} \cdot S_{\text{tag}}(A, B) + w_{\text{aff}} \cdot S_{\text{aff}}(A, B) + w_{\text{kw}} \cdot S_{\text{kw}}(A, B) + w_{\text{scope}} \cdot S_{\text{scope}}(A, B) \Big)$$
(default weights: $w_{\text{tag}}=0.45,\ w_{\text{aff}}=0.20,\ w_{\text{kw}}=0.25,\ w_{\text{scope}}=0.10$, $\sum w = 1$):

1. **Asymmetric weighted Tag coverage score $S_{\text{tag}}(A, B) \in [0, 100]$ (Tversky Recall, replacing brittle discrete Cosine)**:
   $$S_{\text{tag}}(A, B) = \frac{\sum_{t \in \text{Tags}(A)} \vec{r}_A(t) \cdot \min\!\big(\vec{r}_A(t), \vec{r}_B(t)\big)}{\sum_{t \in \text{Tags}(A)} \big(\vec{r}_A(t)\big)^2} \times 100$$
   When $B$ (e.g. a cache or large document) carries extra tags beyond all the tags $A$ needs, symmetric Cosine misjudges it as low similarity due to denominator inflation (a false miss), while the asymmetric coverage score precisely measures "how much of $A$'s need is satisfied by $B$".
2. **Tag affinity propagation score $S_{\text{aff}}(A, B) \in [0, 100]$**: cross-tag semantic proximity via `affinity[t_a][t_b] ∈ [0, 100]` (e.g. affinity 85 between `proposal` and `approval`).
3. **Text/BM25 overlap score $S_{\text{kw}}(A, B) \in [0, 100]$**: title/summary/body keyword overlap normalized to `0–100`.
4. **Scope and reference-chain prior score $S_{\text{scope}}(A, B) \in [0, 100]$**: `100` for same `scope`/`module` or a direct reference, `70` for `global`, `0` across unrelated systems.

#### ② Assembly ranking score `RankScore(A -> B) -> 0..100`
Only entities with $\text{Relevance}(A, B) \ge \theta_{\text{min}}$ (default 20, to prevent wholly irrelevant documents from sneaking in on high importance alone) participate in ranking:
$$\text{RankScore}(A \to B) = \text{clamp}_{0..100}\Big( 0.70 \cdot \text{Relevance}(A, B) + 0.20 \cdot \text{Importance}(B) + 0.10 \cdot \text{Recency}(B) \Big)$$

#### ③ Anti-homogeneous-task-gaming `Importance(B) ∈ [0, 100]` algorithm (with human-comment factor and diversity discount)
To prevent five consecutive homogeneous tasks (e.g. fixing five front-end style issues in a row) from inflating a peripheral document's global `importance` to 100 and squeezing out the L0 constitution, **local high frequency and global importance are strictly decoupled**:
- **local high frequency only raises `tagRelevance(B, tag)`**;
- **global `Importance(B)` is composed of three parts**:
  $$\text{Importance}(B) = \text{clamp}_{L_{\text{floor}}..100}\Big( \alpha_L \cdot I_{\text{base}}(\text{level}) + \alpha_H \cdot I_{\text{human}}(B) + \alpha_E \cdot \Delta_{\text{emp}}(B) \Big)$$
  1. **Level baseline and constitutional floor $I_{\text{base}}(\text{level})$**: L0 constitution has a rigid floor $L_{\text{floor}} = 95$ (never squeezed out); L1 concept baseline $80$, L2 runtime baseline $70$, L3 evidence baseline $40$, L4 note baseline $30$;
  2. **UI human review/comment factor $I_{\text{human}}(B) \in [0, 100]$**: score given by a user reviewing/commenting on a document or session ctx in the Console (including weighting up/down pointed to by the comment); once a human explicitly scores it, $I_{\text{human}}$ carries the highest anchor weight ($\alpha_H = 0.60$);
  3. **Cross-task diversity-discount empirical term $\Delta_{\text{emp}}(B) \in [-15, +15]$**: when a task sequence $\{T_1, \dots, T_k\}$ attributes document $B$ as `used_effective`, task $i$'s contribution to global `Importance(B)` must be multiplied by the **task diversity discount factor $w_{\text{div}}(T_i)$**:
     $$w_{\text{div}}(T_i) = 1 - \max_{j < i} \frac{\text{Relevance}(T_i, T_j)}{100}$$
     - If the recent 5 tasks are highly mutually relevant ($\text{Relevance}(T_i, T_j) = 90$), later tasks get $w_{\text{div}} = 0.10$, barely raising global `Importance(B)` (only local `tagRelevance` rises);
     - Only when several **cross-domain, mutually low-relevance** tasks ($\text{Relevance}(T_i, T_j) \le 30 \Rightarrow w_{\text{div}} \ge 0.70$) all depend on document $B$ does $B$'s global `Importance(B)` rise materially; each round also applies EMA mean reversion, eliminating repo-wide score inflation.

### 1.3 Cross-turn handoff unchanged

The cross-turn memory division of labor is unchanged (user ruling): **cross-turn handoff still uses `loop-next.md` prose as authority**; Context is responsible only for the read-side projection — the pack carries a **compressed summary** of loop-next (with `ref`+hash pointing at the original; the original remains authoritative and expandable).

## 2. Boundary

**Is**: the retrieval, assembly, compression and per-tag sharded-cache surfaces for documents/events/recent Sessions/declaration plane; background acquisition, in-execution incremental supplementation and async summarization evolution of the three-part Session; the control surface for visualizing ctx, human scoring and cache effectiveness.

**Is not**:
- not document authority (authority is the SQLite `docs DB`; the index and `CtxCache` are **derived** and rebuildable after deletion);
- not an ungated auto-tamperer (Rerank / cache updates / Proposal drafts produced by part-3 async summarization **must be arbitrated by a separate independent review Agent**, never blindly Applied);
- does not break the Prefix KV Prompt Cache (multi-turn reuse within one Session, prefix normalized and ordered, not rebuilding the prompt head every turn);
- does not do full-corpus dumping ("read all 13MB of documents" is an anti-pattern this concept explicitly eliminates);
- not a permission surface (tags do not replace role/scope filtering; retrieval and ctx display happen within the caller's permission domain).

## 3. Structure

```yaml
# DocIndex (derived; built per repo/docs DB, incrementally updated by relevance threshold)
apiVersion: context.core/v1
kind: DocIndex
spec:
  builtAt: "2026-11-26T00:00:00Z"
  source: {backend: sqlite, highWaterRv: 128, commit: "<export-sha>"}
  docs:
    - path: concepts/event.md
      level: L1               # L0 constitution / L1 concept / L2 runtime design / L3 evidence / L4 note
      module: event           # primary module (single value)
      tags:                   # grouped by tagtype (tag belongs to exactly one tagType)
        domain: [event, notification]
        mech: [dedup, urgency]
      tagRelevance: {dedup: 90, urgency: 80, notification: 60}   # unified 0-100 scale
      importance: 85          # 0-100 (document importance, max 100)
      humanScore: null        # ?0-100 (UI human comment/review score; when present anchors importance)
      digest: "event triage and dedup; type→tags; relevance factors"
      sha: "<blob sha>"
      chunks:
        - id: "event#r16"     # path#<anchor> (section anchor)
          heading: "6. Design rules 16"
          summary: "type→tags, importance 0-100, affinity matrix recomputed periodically"
          sha: "<chunk normalized content sha>"
          tokens: 180
  objects:                  # three declaration-plane families + recent Session in the same index (shared tag pool)
    - {kind: Scheme, path: core/scheme.yaml, aspect: root, tags: {domain: [scheme]}}
    - {kind: Provider, name: "<provider name>", tags: {domain: [llm, gateway]}}
    - {kind: ServiceDesc, name: "<system name>", tags: {domain: [core, deploy]}}
    - {kind: SessionLog, name: "<session id>", tags: {domain: [console], mech: [cache]}, importance: 75}

# TagCtxShard (cache shard triggered by a single Tag — finer granularity, easy hit, canonical ordering preserves KV Cache)
apiVersion: context.core/v1
kind: TagCtxShard
spec:
  tagKey: "mech:cache"        # <tag_type>:<tag> (atomic trigger key)
  shardMaxTokens: 6000        # shard size dynamically adjustable (ContextPolicy.cache.shardMaxTokens)
  tokens: 3200
  chunks:                     # summary blocks pre-sorted by Relevance(tag, chunk) and importance
    - {ref: "core_design/concepts/context.md#3", hash: "<sha>", relevance: 95, importance: 90, tokens: 800, summary: "..."}
    - {ref: "core_system_instance/runtime/context-rag.md#6", hash: "<sha>", relevance: 92, importance: 85, tokens: 950, summary: "..."}
  builtAt: "2026-11-26T03:00:00Z"
  expiresAt: "2026-12-03T03:00:00Z"
  hits: 14
  stale: false

# ContextPack (background package handed from part 1 to part 2; assembled from hit TagCtxShards + delta reconnaissance)
apiVersion: context.core/v1
kind: ContextPack
spec:
  query: {text: "...", kinds: [Workflow], modules: [console], takeBudget: 30000}   # takeBudget dynamically adjustable per session
  tagSig:                 # constrained tag set for session assembly (≤5 per tagType, ≤20 total)
    domain: [{tag: console, weight: 95}, {tag: workflow, weight: 80}]
    mech: [{tag: cache, weight: 90}, {tag: retrieval, weight: 75}]
  shardsHit: ["domain:console", "mech:cache"]     # cache shards hit directly by Tag trigger
  deltaSearched: ["mech:retrieval"]               # delta reconnaissance in part 1 only for missed/stale Tags
  chunks:
    - {ref: "core_design/concepts/workflow.md#1.3", hash: "<blob sha>@<commit>", why: "TagShard domain:workflow hit", score: 88, tokens: 900}
    - {ref: "core_system_instance/acceptance/console/console-ui.md#11", hash: "<blob sha>@<commit>", why: "TagShard domain:console hit", score: 84, tokens: 2400}
    - {ref: "loop-next.md#full", hash: "<blob sha>@<commit>", why: "cross-turn handoff compressed summary", score: 100, tokens: 800}
  citations: ["<repo>@<commit>:<path>#<anchor>"]
  tokens: 24500                                    # ≤ takeBudget
  cacheKey: "pack:<canonical-tagSig>:<indexVersion>"
  provenance: {discoverySession: "<recon session id>", tagShardHitRate: 75, comboCoverage: 92}

# ContextPolicy (configurable factors; declaration-plane object, applied via apply)
apiVersion: context.core/v1
kind: ContextPolicy
spec:
  scoreScale: "0-100"         # unified 0-100 scale across the system
  relevanceWeights:           # global Relevance(A, B) weights (Σ=1)
    tagCoverage: 0.45         # asymmetric weighted Tag coverage (Tversky Recall)
    affinity: 0.20            # Tag affinity matrix propagation
    keyword: 0.25             # keyword/BM25
    scopePrior: 0.10          # scope/module/reference-chain prior
  rankWeights:                # RankScore(A -> B) weights
    relevance: 0.70
    importance: 0.20
    recency: 0.10
  importanceModel:            # anti-homogeneous-gaming Importance composition parameters
    levelFloors: {L0: 95, L1: 65, L2: 50, L3: 20, L4: 10}
    levelBases:  {L0: 98, L1: 80, L2: 70, L3: 40, L4: 30}
    humanWeight: 0.60         # UI human comment/review factor weight
    diversityDiscount: true   # enable w_div = 1 - max Relevance(T_i, T_j)/100
    requireJudgeAgent: true   # part-3 summary output must be arbitrated by a separate review Agent
  recency: {halfLifeDays: 30}
  budget:                     # CtxCache capacity and per-extraction size both adjustable
    cachePoolMaxTokens: 500000
    shardMaxTokens: 6000
    defaultTakeRatio: 0.30
    defaultTakeMaxTokens: 60000
    minTakeTokens: 2000
  packLimits: {maxTagsPerType: 5, maxTagsTotal: 20}
  reuse:
    mode: "tag-shard-first + asymmetric-coverage"
    comboCoverageThreshold: 90   # TagCoverage(Task, ComboCache) ≥ 90 → reuse whole combo slice; otherwise trigger TagCtxShard per Tag
  cache:
    ttl: 7d
    rebuildThreshold: 75         # on DocApplied, only Relevance(UpdatedDoc, Target) ≥ 75 marks stale and triggers rebuild (suppresses write amplification)
    prewarm: true
  proposalGate:
    dedupRelevanceThreshold: 85  # Relevance(Draft, Existing) ≥ 85 → merge instead of re-submitting
  ui: {sessionCtxView: true, humanReviewFactor: true, adjustableCacheSize: true}
```

## 4. Lifecycle (three-part Session closed loop)

1. **Part 1 · background assembly (finalized 2026-11-27, authority: [session.md](session.md) §3)**: LLM describes the command → tag analysis and **first consult CtxCache** (a `TagCtxShard`/`ComboCache` hit is sliced directly; asymmetric coverage reuse and `takeBudget` unchanged; missed tags go through delta retrieval) → three-way injection (tool-use conventions / service descriptions and tags / global index and tags) → **builtin RAG queries relevant documents** (core constraint: prefer system-provided context discovery) → similar sessions imported as description → code repositories located via developer_system → layer-by-layer organization producing **background**: at most 5k characters by default, each block explicitly identifying which resource and which file, clickable to its context;
2. **Part 2 · pre-update execution (sessions have zero execution)**: repeated `ask` inquiries in the session (same session preserves the Prefix KV Cache, JIT on-demand `context.find/expand`, attribution trail unchanged); **sessions have no commands** — the only possible action is a **document pre-update (draft)**; command execution all goes to workflow agent nodes (headless, two agent forms in agent.md); the user reviews the draft diff → apply → part 3;
3. **Part 3 · attribute reconciliation (apply-triggered, automatic by default)**: the LLM decides which documents' **ref / tag / importance / metainfo** attributes need changing, **updated automatically by default** (writes metadatainfo sidecars + index projections); cache attribution pruning (`used_effective`/`queried_irrelevant`/`missed_in_phase1` compensation into `TagCtxShard`) happens automatically with reconciliation; **content-level Proposals still require dedup + human review**; the old "Judge Agent arbitrates all part-3 output" is narrowed to gate only content-class output (session.md §5 gate-narrowing ruling); the anti-gaming Importance/TagRelevance Rerank algorithm (diversity discount $w_{\text{div}}$ and `humanScore` factor) is used as normal during reconciliation;
4. **Document update → relevance-threshold filtering → localized hints and rebuild**:
   - When `DocApplied` occurs, compute $\text{Relevance}(D_{\text{updated}}, B) \in [0, 100]$;
   - **only related documents and `TagCtxShard` / `ContextPack` with $\text{Relevance}(D_{\text{updated}}, B) \ge \theta_{\text{rebuild}}$ (default 75, adjustable) are marked `stale:true` and rebuilt**; tuning the relevance algorithm lowers rebuilds of unrelated/weakly related documents, blocking the write-amplification avalanche.

## 5. Relationships with other concepts

- **Scheme**: index metadata fields follow `conventions.tags` (unified `0–100`); Scheme supports fine-grained splitting by `aspect: <xxx>` (one file per Scheme, R-DOC-8), each aspect tagged independently into the index.
- **Provider / ServiceDesc**: declaration plane is tagged (capability domains / system domains), sharing one tag pool — one tag retrieves "rules + provider + service declarations + documents + recent events + recent sessions" together.
- **Event**: events participate in indexing and scoring via `type→tags` and `importance (0-100)` (event.md rule 16).
- **Agent / Session**: unified three-part session lifecycle across `agent.md`, `agent-service-protocol.md` and `agent-session.md`.
- **Proposal**: the institutionalized exit for part-3 session summaries (dedup `Relevance ≥ 85` before submitting) + submission-node context comparison (proposal.md §4.6).
- **ConnectorOps**: index building / affinity recompute / threshold invalidation / prewarming belong to `connectops-context` (R-ENG-3).
- **Docs (document-management kernel)**: DocIndex is a derived artifact; cold items keep only a summary + `ref + hash` in the index, with the body expanded on demand via `Expand(ref)` ([docs.md](docs.md) / R-DOC-11). Cold data does not enter the hot `CtxCache`.
- **Console**: the session UI shows the ctx panel (hit `TagCtxShard`, chunks, tokens, sources, hit rate), supports **dynamically adjusting cache capacity and extraction size**, manual invalidation / TTL changes, and **human review comment scoring (`humanScore`)**.

## 6. Design rules

1. **Index first**: any retrieval must be built on DocIndex; when unindexed, degrade to "read directly by path" and mark it in the report (`degraded:true`), never silently.
2. **Tag core, four families + Event + Session in one pool, unified 0–100 scale**: tag belongs to exactly one tagType, no global cap on the vocabulary; **Document / Scheme / Provider / ServiceDesc / Event / recent Session** share one tag pool; all-system `importance`, `tagRelevance`, `affinity`, `humanScore` and the global relevance function `Relevance(A, B)` are **unified on the `0–100` scale**.
3. **Constrain at the assembly surface**: the tag set carried by a ContextPack is limited — ≤5 per tagtype, ≤20 total (configurable in ContextPolicy); **the vocabulary is unbounded, session context is bounded**.
4. **Retrieve, don't dump**: agents by default may not read a whole design document; the fixed order is `TagCtxShard / index hit → chunk summary → expand original on demand`.
5. **Three-part Session and async summarization**: ① context acquisition segment (minimal base pre-insert + per-Tag `TagCtxShard` triggering + delta reconnaissance of four families/Event/recent Sessions only for missed tags) → ② task execution segment (**session self-reuse preserves Prefix KV Cache** + dynamically triggered task cache + JIT incremental updates) → ③ **async** summarization and evolution segment (submit Proposal / positive-attribution cache supplementation / anti-gaming Rerank).
6. **Per-tag fine-grained cache triggering + dual-adjustable capacity/extraction size**: `CtxCache` uses the single-Tag shard `TagCtxShard[tagType:tag]` as the atomic trigger unit, supplemented by asymmetric coverage `TagCoverage(Task, Cache) ≥ 90`; **total cache size / shard size and the per-session `takeBudget` all support dynamic adjustment**.
7. **Independent review Agent + human comment factor + anti-homogeneous-gaming algorithm**: part-3 summaries are not an automatic pass-through to Apply — they must be reviewed and approved by **another independent review Agent (Judge Agent)**; global `importance` recomputation must be multiplied by the cross-task diversity discount $w_{\text{div}}(T_i) = 1 - \max_{j<i}\text{Relevance}(T_i,T_j)/100$ (5 highly related tasks only raise local `tagRelevance`, not global `importance`), plus the L0 constitutional floor (95–100) and the UI **human review comment factor (`humanScore`)**.
8. **Rebuild write-amplification suppression by relevance threshold**: on `DocApplied`, only related documents and cache shards satisfying $\text{Relevance}(D_{\text{updated}}, B) \ge \theta_{\text{rebuild}}$ (default 75, configurable) are invalidated and rebuilt, reducing cascading rebuilds by tuning relevance scores.
9. **ref+hash references**: every summary in a pack or cache shard must carry `ref` + `hash`, expandable back to the original; if a summary conflicts with the original, the original wins.
10. **Proposal dedup threshold**: proposals from part-3 summaries must carry measured conflict/blocking `ref+hash` evidence and first compute `Relevance(Draft, Existing)` (`≥ 85` → auto-merge supplements rather than re-submit).
11. **ctx visible, controllable, rateable**: the session UI shows the full ctx picture, supports adjusting cache size / extraction budget / TTL / manual invalidation, and provides a human comment scoring entry in the review UI.
12. **Same discipline for loop-next**: the cross-turn handoff prose remains the sole authoritative channel; the pack carries only its compressed summary (`ref`+hash pointing at the original).
13. **Base-layer rule**: loading the four families of context and recent events/sessions by tag at session start is a **system base-layer rule** (rule/rule_ctx.md R-CTX); every session must complete it before starting or explicitly degrade (`degraded:true`).

## 7. Feasibility analysis

| Risk | Level | Note | Mitigation |
|---|---|---|---|
| Document-update write-amplification avalanche | ⚠️ medium→low | frequent Applies that rebuild everything would crush index and cache | localized invalidation/rebuild by `Relevance(UpdatedDoc, B) ≥ rebuildThreshold`; sidecars refreshed only when exporting to Git at a release node (R-DOC-7 2026-11-28 revision — export = workflow-node execution plane) |
| Per-turn new reconnaissance breaking Prefix KV Cache | ⚠️ high→low | reordering the head or reopening sessions each turn spikes Prefill cost | session self-reuse across turns + `TagCtxShard` canonical lexicographic ordering + part-1 delta reconnaissance only for missed tags |
| Discrete Cosine ≥ 0.9 false misses/matches | ⚠️ medium→low | whole-pack Cosine hit rate is very low | switch to per-Tag fine-grained `TagCtxShard` triggering + asymmetric coverage `TagCoverage(Task, Cache) ≥ 90` |
| Homogeneous-task gaming inflating Importance | ⚠️ high→low | 5 similar tasks inflate a peripheral document to 100 | cross-task diversity discount $w_{\text{div}}$ + local/global decoupling + rigid L0 floor 95 + independent review Agent + human comment factor |
| Part-3 summaries adding main-path latency | ✅ low | synchronous execution would slow every response | part-3 summarization is naturally async (triggered in background by `SessionClosed`), zero main-path blocking |
| Summary distortion | ⚠️ medium | compression drops key constraints | mandatory ref+hash expandability; original wins on conflict |

**Conclusion: feasible. The three-part async closed loop + per-tag fine-grained sharded cache + 0–100 global relevance formula preserve Prefix KV Cache performance while achieving safe self-recursive evolution through dual-Agent review and diversity discounting.**

## 8. Open questions

- chunk granularity (section vs paragraph) and the default maximum chunk size need measurement (suggest sections first, split paragraphs beyond 2k tokens).
- the initial naming set of tagtypes (domain/mech/surface/lifecycle/…) is fixed at first full tagging, then add-only with no renames (open vocabulary, but renaming = invalidation amplification).

## 9. Review annotation area

| Marker | Location | Note |
|---|---|---|
| | | |
