---
lang: en
translation_of: "../../../../concepts/servicedesc.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../../concepts/servicedesc.md is authoritative; consult it before relying
  on any wording here.
glossary: ../GLOSSARY.md
---

# ServiceDesc — the system declaration

> **Non-authoritative translation** of
> [servicedesc.md](../../../../concepts/servicedesc.md). Terms follow
> [GLOSSARY.md](../GLOSSARY.md).

| Item | Value |
|---|---|
| Kubernetes analogy | the **Spec part** of a Deployment / custom resource |
| Form | one directory (`systems/<name>/`) = one ServiceDesc; in v1, with no system DB, the folder is the store |
| Scope | Global (every system is peer-level) |
| Status | Finalized (terminal-state convention, rule/rule.md) |

## 1. Definition

ServiceDesc is the entire intent of "what a system should look like": a set of documents registered by DocType plus a piece of metadata. **Changing a ServiceDesc means changing the system** — a direct expression of "documents are the control plane" in this design.

It answers only **What / Why / constraints**, never How (How lives in the Instance-side implementation docs).

## 2. Boundary

**Is**: the collection of intent. Contains: Goal (mandatory), Desc (mandatory), Rule, WorkflowDesign, Metrics, DataDesign, DataMetrics, Auth, DeployDesign, CodeDesign (all optional/default; see doctypes).

**Is not**:
- no Status (P2: reality is written back on Instance);
- no implementation notes ("I implemented it with gitlab CI" belongs to the Instance-side ImplDoc);
- **no discount in emergencies**: when an urgent change is needed, **the ServiceInstance is updated together with the code** (intent and implementation land in the same batch) — there is no "capability declaration is unbound from implementation so we only change half in an emergency"; declaration-implementation consistency is caught up by Workflow reconciliation;
- no external system itself (gitlab is a WorkService; the Desc only references it);
- not "add any file to a folder": documents with unregistered DocTypes are rejected by the permission system (Scheme gate);
- no management grouping structure: `service_group` is a **pure classification attribute** on metadata (for management/classification and group-expanded display), not a new Kind, not a hierarchy, and does not change the peer-level system structure (see §3.1).

## 3. Object structure

```yaml
# systems/developer-system/system.yaml
apiVersion: core/v1
kind: ServiceDesc
metadata:
  name: developer-system
  scope: global
  labels: {domain: devtools}
  serviceGroup: devtools # service_group: management classification attribute (display grouping only, see §3.1)
spec:
  goalRef: goal.md # mandatory
  descRef: desc.md # mandatory
  docs: # the rest per the DocType registry
  - rule/workflow-rule.md
  - metrics.md
  - data-design.md
  workserviceRefs: # external dependencies (Ref/WorkService references)
  - workservice/gitlab
  - workservice/jenkins
  instances: # desired instance list (like replicas)
  - name: ci
    agentRefs: [agent/ci-repair-agent]
status: {} # empty. Desc has no Status; Status lives on Instance
```

### 3.1 service_group (service grouping)

service_group is a **pure management classification attribute** on the ServiceDesc `metadata.serviceGroup`: it tags peer-level systems with a group name, whose only purpose is **management/classification and group-expanded/collapsed display** (console system list, cross-system reconciliation views, etc. aggregate by group).

| Item | Value |
|---|---|
| Form | a metadata attribute (string group name), **not a new Kind, not an object** |
| Structural impact | zero. Systems remain globally peer-level; a group is a virtual display grouping, not in spec, not in the storage structure |
| Default | unset = "ungrouped" bucket (collected in display, not hidden) |
| Uniqueness | free-form group name, multiple systems may share a group; v1 registers no vocabulary (attach a tagType vocabulary when tightening is needed) |
| Lifecycle | changing a group = changing a metadata attribute, not a spec change: no `generation+1`, no reconcile, no cascades |

**Boundary**: groups do not nest (one level); groups participate in no runtime semantics — scheduling, permissions, triggering, etc. No implementation surface may read this field for routing or filtering decisions; inter-system references (`workserviceRefs`/`instances`) are independent of groups, and cross-group references are legal. Division of labor with `metadata.labels`: labels are general tagging (multi-value, retrieval), service_group is a single display grouping (single value, group expansion); the semantics are not mixed.

## 4. Lifecycle

```
create (Apply, permission system validates mandatory docs complete) → Active
  ↑ edit documents → generation+1 → trigger owning Workflow reconcile (level-triggered)
delete request → execute external cleanup (paired cleanup op in WorkService.tools) → real delete (deleting the directory cascades, incl. all Instances)
```

Version and generation: every spec-side change increments `metadata.generation` by 1, and the Instance's `status.observedGeneration` chases it — convergence progress is visible at a glance.

## 5. Relationships with other concepts

- is the owner of ServiceInstance (cascading create/delete).
- declares external dependencies through `workserviceRefs`; actual driving is via Connector.
- its document set is the Agent's **primary context source** (authorized by `docs权限系统.read`).

## 6. Design rules

1. A ServiceDesc missing Goal/Desc is not created (DocType enforcement level).
2. No concrete vendor/instance names inside a Desc ("use gitlab" is a WorkService-layer matter; the Desc says "needs code-hosting capability") — **declare capability, do not bind implementation**. Acceptance: a `gitlab.com/...`-style string appearing in a document triggers a permission-system warning.
3. Inter-document references use relative paths or `system://<name>/<doc>` URIs, not bare file paths (leaving a seam for future storage swaps).
4. one system, one directory; directory name = object name (instance repo layout.md).
5. **1:N `[metadata association]` traceability of design docs to implementation docs (R-DOC-9)**: one design document under `ServiceDesc` (`Goal`, `Desc`, `Rule`, `CodeDesign`, `DataDesign`, `WorkflowDesign`, etc.) often corresponds in reality to **N** `ServiceInstance`-side implementation documents (`ImplDoc`) or verification documents (`VerifyDoc`) (across multiple instances or multiple modules/repos within one instance). The system establishes **bidirectional 1:N traceable associations** via document frontmatter `metadata.trace` and the `trace` field of the `<doc>.md.metadatainfo` sidecar:
   - **design side (the 1 side)**: may declare `trace.requires: [ImplDoc, VerifyDoc]` (requiring downstream implementation/verification coverage), and `DocIndex` automatically reverse-aggregates and fills `trace.implemented_by: [{doc, instance, sections?, designRev, status: synced|stale}]` and `trace.verified_by: [...]` (the 1-to-N mapping table; the original timed-exporter linkage was retired with the 2026-11-28 R-DOC-7 revision — export = release-node execution plane);
   - **staleness and orphan detection**: when the 1-side design document updates (`resourceVersion` / `blobSha` advances), all N `ImplDoc` / `VerifyDoc` linked via `trace.implemented_by` are automatically marked `stale` (and given a structural-coupling prior of full `100` in the global relevance `Relevance(DesignDoc, ImplDoc)`), driving Workflow reconciliation to produce a `DriftReport`; design clauses with no `ImplDoc` linkage are detected as "orphaned design".
6. **service_group is management/classification display only (§3.1)**: a group is a virtual grouping of peer-level systems, default "ungrouped"; changing a group does not touch spec/`generation` and triggers no reconcile; implementation surfaces are forbidden from reading this field for scheduling/permission/routing decisions; if a real hierarchy is needed, establish a separate concept for review.
- Terminal-state convention: this document shows only final results; change history lives only in git ([rule.md](../rule/rule.md)).

## 7. Feasibility analysis

| Risk | Level | Note | Mitigation |
|---|---|---|---|
| natural-language Goal undecidable | ⚠️ medium | "the system should be easy to use" cannot be accepted | Goal template forces verifiable acceptance clauses (verify section); the Verifying phase uses them as criteria |
| documents contradict each other | ⚠️ medium | Rule conflicts with WorkflowDesign | lint-level validation in the permission system (cross-reference checks) + Workflow analysis phase explicitly reports contradictions |
| over-abstraction of capability | ⚠️ low | "no implementation binding" abstracted beyond comprehension | v1 allows annotative mentions of implementation; only normative fields are forbidden |
| service_group mistaken for hierarchy/structure | ⚠️ low | group treated as an org structure, then wanting permission/scheduling semantics on it | concept layer locks "pure attribute + display only" + design rule 6 forbids implementation surfaces reading it for routing; a real hierarchy requires a separate concept review |

**Conclusion: feasible. The core risk is decidability of natural language, contained by templates + verification sections.**

## 8. Open questions

See open-questions.md#servicedesc

## 9. scope-service (the sole seam of the domain, 2026-11-29)

A ServiceDesc has an optional role `scopeRole: scope-agent` + a bidirectional unique `agentBinding` + `concepts`/`defaultWorkflows`/`provides(scope-contract,concern-contract)`; one scope, one service, one agent. **Authority: [business-scope.md](business-scope.md) §3** (this document keeps only a pointer).

## 10. Review annotation area

| Marker | Location | Note |
|---|---|---|
| | | |
