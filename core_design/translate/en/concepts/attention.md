---
lang: en
translation_of: "../../../../concepts/attention.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../../concepts/attention.md is authoritative; consult it before relying
  on any wording here.
glossary: ../GLOSSARY.md
---

# AttentionReport — the attention report (read-side derivative: deserves attention / does not + evidence chain)

> **Non-authoritative translation** of
> [attention.md](../../../../concepts/attention.md). Terms follow
> [GLOSSARY.md](../GLOSSARY.md).

| Item | Value |
|---|---|
| Kubernetes analogy | no direct analogue (≈ an alert summary + a human-readable grouping of `kubectl get`) |
| Form | **a derived view, not a document object**: no DocType registration, not in git, no revision; cache lands in the ops DB `attention_report` (discardable and rebuildable) |
| Scope | trimmed by viewer permissions; may be global (the union of scopes the viewer can read) or object-anchored (service / workflow / instance) |
| Status | Finalized (terminal-state convention, rule/rule.md) |

## 1. Definition

The attention report is the content of the console's standalone page (`#/report`), reachable in one click from the home page (`#/`) via sidebar navigation: it answers three questions in plain language — **how things are now, what deserves your attention, and what has already been checked and is normal**. The reader is a human (business/operations perspective), not a metric wall.

Three fixed blocks: **status / anomalies / important proposals and approvals**; plus two: **checked and normal (clear)** and **data trustworthiness (as-of / window / degradation)**.

Generation = **deterministic candidates + LLM narration**:

- candidates are collected by rules from fact sources (ops DB / Status / DriftReport / runs / events / approvals), with severity given by a mapping table, all auditable;
- the LLM decides only "what is worth saying and how", with a strict output structure; **numbers may only come from candidates/server facts (allowlist validation, no fabrication)**; every item must cite a candidate and evidence, and fabricated items are discarded.

## 2. Boundary

**Is**: a read-side derived view; human attention routing (read the report first → click an item into a conversation/object/approval); a permission-trimmed view (different people may see different reports).

**Is not**:
- not a document object (no Apply, not in git, no revision, no owner — it is not a declaration of the system);
- not a replacement for the alerting system (Event / Metrics / Status remain the fact sources; the report only aggregates and narrates);
- not a decision maker (no approval/execution/state changes; all actions return to existing entry points);
- not the only view (system tree / workflows / event stream / approvals remain drill-down surfaces; the report is an entry, not a destination).

## 3. Structure

```yaml
# ops DB attention_report (derived record; example)
report:
  id: ar-20261126-001
  asOf: 2026-11-26T12:00:00+08:00
  window: {from: 2026-11-25T12:00:00+08:00, to: 2026-11-26T12:00:00+08:00}
  scope: {kind: global | service | workflow | instance, ref: "..."}  # home = global; workflow page = that workflow
  viewer: {subject: user/root, scopes: [core_system, developer-system], permHash: sha256(...)}
  generatedBy: llm | rules                 # rules = degradation
  generator: {version: 1, promptVersion: 1, model: "<PROVIDER tier>"}  # reproducibility record
  dataQuality: {degraded: false, missing: [], stale: false}
  facts: {systems: 6, runs24h: 49, failures24h: 0, approvalsPending: 4, driftsOpen: 2}  # server-injected, LLM cannot write
  summary: "one-sentence judgment (no numbers)"
  attention:
    - candidateId: c-001
      category: status | anomaly | proposal    # three blocks: status / anomaly / proposal-approval
      severity: critical | high | medium
      title: "developer-system gate failed 3 rounds in a row"
      why: "the last 3 rounds all failed at the same verification step, most recently 12 minutes ago; affects dev-delivery."
      impact: "dev-delivery delivery stalled"  # optional
      evidence:                               # ≥1; server-resolved from candidates, LLM does not backfill URLs
        - {kind: run, id: run-123, ref: "<repo>/<path>#<anchor>", hash: "...", at: "..."}
        - {kind: event, id: evt-456}
      action: {kind: chat | open | approve | proposal, target: "..."}
  clear:
    - candidateId: c-010
      note: "Checked: all 6 systems' generations caught up (gen 12/12)."
```

Field discipline: `evidence` has at least one item resolved by the server; `action` points at an existing route/ops; `category` is fixed to the three blocks and the UI renders by block, with no number grid; `facts` and LLM text are physically separated.

## 4. Lifecycle

1. **candidate collection (deterministic)**: take facts from the ops DB / Status — run terminal states, DriftReport, threshold crossings, approval backlogs, Proposals, unreachable connectors, stale ctx, session stalls (KI-003), unbound executors etc.; each item carries an object reference, a time window and a severity from the mapping table.
2. **permission trimming (before generation)**: filter candidates by the viewer's readable scopes (approval counts also only within readable scopes); the report cache key contains a permission fingerprint, so different roles do not share one report.
3. **tier guard**: critical/high candidates are forced into attention (the LLM may not silently downgrade them); approvals and pending proposals always appear; medium may be judged clear or promoted by the LLM; low defaults to clear.
4. **LLM narration**: summary / title / why / clear note; **numbers must hit the candidate/facts allowlist** (validated item by item by the server; an out-of-range item is rejected and falls back to a template); strict JSON output, validating that candidateId exists and evidence resolves, with unknown items discarded and counted in `dataQuality`.
5. **ordering and budget**: critical → high → medium; within a tier by impact scope and freshness; attention cap default 7 (**truncating only medium**, all critical/high shown) with an "N more items" marker.
6. **cache and invalidation**: key = {window, scope, permHash, candidateDigest, generatorVersion}; TTL default 5m with stale-while-revalidate (show the previous report with a stale marker, recompute in the background); DocApplied / run terminal / approval / connector change → candidate fingerprint changes → background recompute.
7. **degradation**: LLM timeout/unavailable/budget exhausted → a deterministic report with `generatedBy: rules` (same structure, template narration, ordered by severity); missing data sources → `degraded:true + missing`; stale → `stale:true`. All three states must be visible in the UI.
8. **attention feedback**: the viewer's "ignore 24h / this too needs attention / handled" lands in the ops DB (per viewer), affecting only that person's subsequent ordering weight, never facts or global severity.

## 5. Relationships with other concepts

- **Event / Status / DriftReport / run stream**: fact sources; the report copies no facts, only references them (ref/id/hash).
- **Context**: at generation time assembles system/rule/document summaries by tag (the R-CTX-8 base); when an item opens a conversation, the involved objects' tags are carried into the session ctx (the starting point of the three-part session's part 2).
- **Proposal / approvals**: one of the report's three blocks; clicking = existing approval entry; the report has no approval power.
- **Workflow**: the report may be scoped to a workflow (the workflow page's default view); the generator may be prewarmed by an existing Workflow timer (the same generator, not a new engine).
- **Console**: the default landing is the conversation entry (`#/`), the attention report is the standalone `#/report` page and the overview remains at `#/welcome` (rule/rule_ux.md R-UX-6); an item lands in the object workbench (R-UX-7).
- **Permission**: trimming before generation; cache isolated by permission fingerprint; the report must not become an over-privileged read channel.

## 6. Design rules

1. **plain language and judgment first**: the report is primarily judgment sentences; numbers are only server-injected factual footnotes, never a metric grid.
2. **three fixed blocks + clear mandatory**: status / anomalies / proposal-approvals; an empty block explicitly states "none in this window" + the inspection scope; no clear area = a substandard report (avoiding "silence = no problem").
3. **every item carries evidence**: ≥1 clickable ref/id; evidence is resolved by the server, never fabricated by the LLM; a broken link = the item is degraded and counted in `dataQuality`.
4. **deterministic candidates, LLM-ized narration**: severity is given by a mapping table; critical/high are forced on screen and may not be silently downgraded by the LLM; approvals and pending proposals always appear.
5. **numbers only from facts**: `facts` are aggregated and injected by the server; numbers in LLM text must be within the candidate/facts allowlist (server-validated, out-of-range rejected/rewritten), never self-invented.
6. **report ≠ decision**: no Apply/approve/execute rights; all actions go through existing permission and approval chains.
7. **permission trimming before generation**: never generate everything then filter on the front end; the cache key includes the permission fingerprint.
8. **three states explicit**: `generatedBy:rules` / `degraded + missing` / `stale` — any occurrence must be visible in the UI, never silent.
9. **attention budget**: the attention cap (default 7, truncating only medium), generation frequency and token budget are configurable; critical/high are not truncated.
10. **derivative discipline**: no DocType registration, not in git, no revision; deleting the cache is rebuildable; generation parameters (model/prompt/mapping-table version) are recorded with the report.
11. **reproducibility**: with the same window + candidate fingerprint + generator version, the item set and ordering are stable (LLM text may differ, but critical/high may not be added/removed).
12. **live-convergence wording (aligned with P3 level-triggered, preventing endless backlog)**: the attention report, pending-review area and inbox (`/v1/inbox`) **project only currently unconverged live items** — when a Workflow run has left `AwaitingApproval` (entered `running`/`converged`/`failed`/`canceled`), a Proposal has left `submitted`, a draft has been Applied/discarded, or an `Escalate` has been confirmed/archived or its session terminated, it **immediately exits the pending queue**, remaining only in historical events/approval audit streams; showing append-only historical event counts as "pending for you" is strictly forbidden.

Terminal-state convention: this document shows only final results; change history lives only in git ([rule.md](../rule/rule.md)).

## 7. Feasibility analysis

| Risk | Level | Note | Mitigation |
|---|---|---|---|
| LLM hallucination/items without evidence | ❗ high | the report fabricates incidents or references nonexistent objects | candidates collected by rules; entries must carry candidateId; evidence server-resolved; unknown items discarded; critical/high cannot be downgraded by the LLM |
| permission leakage | ❗ high | the report aggregates over-privileged content, more insidiously than list pages | trim by viewer scope before generation; cache key includes permHash; overreach assertions in acceptance |
| cost and latency | ⚠️ medium | running the LLM on every open | report cache + stale-while-revalidate + candidate fingerprint (no change = no recompute) + token budget + frequency limits; rules degradation as a fallback |
| noise/attention fatigue | ⚠️ medium | saying everything = saying nothing | explicit clear area, attention cap, ignore/later feedback, adjustable severity mapping |
| the report becoming a second source of truth | ⚠️ medium | system objects start referencing report content | a derived view has no DocType/git; items only reference facts, which still return to the source; report ids never enter object references |
| subjective judgment criteria | ⚠️ medium | "important" varies by person | deterministic severity mapping + critical/high guard; LLM narrates only within candidates; feedback stored per viewer |
| no data/all-empty state | ⚠️ low | blank first screen on a new system | honest empty state + inspection scope + onboarding CTA; no fake items generated |
| generator/front-end dual source | ⚠️ low | the front end assembles its own report | reports generated server-side; the front end only renders the structure; data-source row nailed down |

**Conclusion: feasible. Zero new mechanisms — read-side derivation + existing Provider (LLM) + ctx assembly + ops DB cache; worst-case degradation = a rule-template report, never a blank UI.**

## 8. Open questions

See [open-questions.md#attention](../../../../open-questions.md) (three items: item-count thresholds / cache granularity and TTL / clear window).

## 9. Review annotation area

| Marker | Location | Note |
|---|---|---|
| | | |
