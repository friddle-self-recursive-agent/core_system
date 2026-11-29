---
lang: en
translation_of: "../../../../concepts/workservice.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../../concepts/workservice.md is authoritative; consult it before relying
  on any wording here.
glossary: ../GLOSSARY.md
---

# WorkService — the complete management description of an external system (six-faced body)

> **Non-authoritative translation** of
> [workservice.md](../../../../concepts/workservice.md). Terms follow
> [GLOSSARY.md](../GLOSSARY.md).

| Item | Value |
|---|---|
| Kubernetes analogy | Node + its exporters/tool surface (one object manages one whole external node) |
| Form | `global/workservices/<name>/workservice.yaml` (six-faced spec; scope = Global in the same table row — materialized into the `global/` bucket from v0.44, with the old root-level layout migrated in the same round) |
| Scope | Global |
| Status | Finalized (terminal-state convention, rule/rule.md) |

## 1. Hierarchy ruling

```
System = deploy_system (ServiceDesc)
Instance = a business-domain development instance (ServiceInstance)
WorkService = jenkins / onedev / bug-management systems
```

That is: deploy_system declares intent → the business instance lands it → it depends on three WorkServices: jenkins/onedev/bug-management. WorkService is not limited to devops — **any managed external system** (including code repositories and business systems such as bug-management) is one.

## 2. Definition (six faces)

WorkService is the **complete management description** of an external system — one object with six faces:

| Face | Content | Absorbed from |
|---|---|---|
| **connector** | type annotations `types`, implementation binding `impl` (tool/image/source + Ref), `download`, usage schema, `usage` | the whole former ConnectorProvider merged in |
| **observation** | how this service is observed: metric points, log locations, alarm surface (intent description; data itself is in MetricsInfo) | new |
| **data** | what data it manages, where the data is, how to fetch it (for Ref resolution and DataMetrics) | new |
| **flows** | description of its business flows (jenkins pipeline stages, a bug system's state machine…) | new |
| **runtime** | probe definitions for health/version/reachability (→ status conditions) | former status responsibilities formalized |
| **tools** | which tools it provides and how they are called: op set, parameters, llmPrompt injection notes | the former ConnectorOps description layer |

## 3. Boundary

**Is**: the six-faced management description of an external system. Standalone tools (dsh/http/gitfs) are registered as WorkServices with `category: tool` — a local tool is also a kind of "service".

**Is not**:
- not a ServiceInstance (the ruling is set: Instance is the landing of this system's Desc; WorkService is the description of the external system itself);
- not just connection (the review's "empty shell" judgment was wrong — it should be larger, not smaller, and was rejected);
- does not store the data itself (the data face only describes where/how to fetch);
- does not make business judgments (judgment still belongs to the Agent).

## 4. Object structure

```yaml
apiVersion: core/v1
kind: WorkService
metadata:
  name: onedev
  scope: global
  labels: {category: developer} # tool type: category: tool
spec:
  connector: # connection face (former ConnectorProvider)
    types: [scm, ci]
    impl: {kind: source, ref: ref/workservice-repo}
    download: "git://…/deploy-side usage repo/connectors/onedev" # usage-type driver: deploy-side repo (rule/rule_eng.md R-ENG-3)
    scheme: {ops: [checkout, build-status, gate-status, verify, watch]}
    usage: "REST+git dual channel…"
    llmPrompt: "you can use onedev tools…"
  observation: # observation face
    metrics: [{name: pickup_p95, query: "...", thresholds: [{op: gte, limit: 5}]}, {name: runners, query: "..."}] # thresholds = alarm-face declaration (gt|gte|lt|lte; assembly-layer threshold-bridge binding anchor, out-of-declaration predicates unbound; effective immediately on apply persistence — DocApplied drives hot rebind of the binding table without restart, event.md rule 13 v0.47 note; for self-referential events.<type> thresholds the sample-source continuity is a deploy-side responsibility — injection/real traffic, unbinding breaks the stream and a zero-sample first window after rebinding is a legal waiting state, event.md rule 13 v0.48 note)
    logs: {ref: ref/onedev-logs}
  data: # data face
    entities: [{name: project, store: ref/onedev-db, access: via-connector}]
  flows: # flow face
  - {name: build-flow, stages: [checkout, build, gate, report]}
  runtime: # runtime-state observation face
    probes: [{httpGet: /api/server-info, period: 1m}, {version: "16..18"}]
  tools: # tools and invocation-description face (every op must explicitly declare rollback type, policy and document description)
  - op: checkout
    params: {ref: string}
    idempotent: true
    rollback: {policy: never, type: code, description: "read-only checkout of the workspace; no rollback needed on failure, just clean or re-checkout"}
  - op: build-status
    params: {commit, result}
    idempotent: true
    rollback: {policy: optional, type: code, inverseOp: build-status, description: "write back build status; on a false report code can call build-status again to overwrite"}
  - op: prod-release
    params: {version: string}
    idempotent: false
    rollback: {policy: ask, type: agent, docRef: "docs/impl-release-rollback.md#prod", description: "on production-release failure first ask whether to roll back; the Agent checks traffic split and DB migration state per the rollback doc before performing the rollback"}
status:
  conditions: [Reachable, VersionSupported] # written back by runtime-face probes
```

## 5. Lifecycle

registered (Apply) → runtime-face probes continuously write back status → observation/data/flow/tool description changes = intent changes (via Apply, triggering related Workflow reconciliation) → deregistration (**side-effect cleanup is one of the responsibilities of its tools/flows**: there is no system-level Finalizer afterward; before deleting a WorkService, the cleanup flow declared in its tool list is executed).

## 6. Relationships with other concepts

- **ConnectorOps** (concepts/connector.md): the mount-and-use surface — its provider field points at **WorkService** (the connection face); tool descriptions come from the tools face.
- Ref resolution: the data face is one authoritative source of "where the code/resource is" (e.g. onedev source address = developer_system + onedev WorkService data face).
- Observation/Metrics: query definitions on the observation face → MetricsInfo collection.
- The hierarchy ruling becomes the standard answer to Q2 of the architecture boundary tree.

## 7. Design rules

1. All six faces may be empty (a tool-type usually has only connector+tools); but at least one of `connector.types` and `tools` must be non-empty (otherwise there is nothing to manage).
2. `llmPrompt`/`download` are mandatory on the connection face.
3. Observation/data/flows are **intent descriptions** — writing scraped data into them violates Q1 (data goes into MetricsInfo).
4. The name-resolution rule (no prefix = default org) migrates with the connection face and applies to impl/download references.
5. **The `capabilities` vocabulary is governed by Scheme**: one built-in vocabulary globally (maintained in scheme.yaml); non-global system domains add and manage their own (system-prefixed names, e.g. `<system>:<capability>`) — preventing "reference by capability" from degrading into "reference by name".
6. **External-system ownership conflicts are not arbitrated by this system**: if one external system is adopted/operated simultaneously by two systems and things break, that is outside this system's responsibility (each connector does its own idempotency protection).
7. Cleanup responsibilities are explicitly written into tools/flows (instead of a Finalizer): a tool with an external creation action must declare a paired cleanup op (lint).
8. **Tool rollback classification, policy and document description are mandatory (2026-11-26 user ruling)**: every write/side-effect `op` on the `tools` face must explicitly declare `rollback: {policy, type, description, docRef?, inverseOp?}` — stating both **whether to roll back (`policy`)** and **the rollback type (`type`) and document description (`description`)**:
   - **whether to roll back (`policy`)**: `never` (no need/no rollback, e.g. read-only, idempotent overwrite or fix-forward) | `auto` (automatic rollback on failure) | `ask` (on failure **first ask the superior Agent or human whether to roll back**) | `optional` (the Agent judges per scene and description);
   - **rollback type (`type`)**:
     - `irreversible` (**fundamentally unrollbackable**, e.g. an email sent / an irrevocable third-party notification / physical destruction — gated by the permission system's high-risk gate before the call; after failure, remediate/notify rather than attempting an inverse operation);
     - `code` (**code rollback**: a deterministic inverse command, `inverseOp`, Git/SQLite snapshot reversion exists and is executed directly by code);
     - `agent` (**Agent rollback required**: the scene has half-finished work or conditional branches, requiring the Agent to be woken to read `description`/`docRef`, diagnose residual state and execute compensating steps);
     - `human` (**human rollback required**: involves high-risk production state or manual offline correction; the system suspends and notifies a human with the `description`/`docRef` Runbook, and resumes after the human confirms completion);
   - **rollback document description (`description`/`docRef`)**: for any operation with `policy != never` and `type != irreversible`, a clear rollback explanation or a pointer to an ImplDoc rollback section is mandatory (when to roll back, when not, and how), with blind rollback without documentation strictly forbidden.
9. **Driver code in separate repos** (rule/rule_eng.md R-ENG-3): the workservice repo's `connectors/` holds only builtin drivers (gitfs/dsh); usage-type drivers (onedev/nas/oss etc., changing with the deployment) live in separate deploy-side repos, with impl/download pointing at their actual repos and the dependency direction always usage repo → workservice.
- Terminal-state convention: this document shows only final results; change history lives only in git ([rule.md](../rule/rule.md)).

## 8. Feasibility analysis

| Risk | Level | Note | Mitigation |
|---|---|---|---|
| the six-faced body becomes a huge volume | ⚠️ medium | each external-system document gets thicker | faces may be empty + template generation (install templates directly produce a six-faced skeleton); a big volume is precisely evidence of "complete adoption" |
| tool-type WorkService proliferation | ⚠️ low | every small tool gets registered | `category: tool` uses a lightweight template (two faces suffice) |
| cleanup not written → residue | ⚠️ medium | no Finalizer, relying on explicit declarations | rule 7 mandatory paired declarations + lint |

**Conclusion: feasible. The six-faced body makes WorkService the landing point of "everything is a document" for external systems, dual to ServiceDesc ("everything is a document" for internal systems).**

## 9. Open questions

See open-questions.md#workservice

## 10. Review annotation area

| Marker | Location | Note |
|---|---|---|
| | | |
