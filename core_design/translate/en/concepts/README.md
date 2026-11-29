---
lang: en
translation_of: "../../../../concepts/README.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../../concepts/README.md is authoritative; consult it before relying on
  any wording here.
glossary: ../GLOSSARY.md
---

# Concept document master index (terminal-state convention)

> **Non-authoritative translation** of
> [concepts/README.md](../../../../concepts/README.md). Terms follow
> [GLOSSARY.md](../GLOSSARY.md).

> One document per concept, with a uniform template: definition / boundary /
> object structure / lifecycle / relationships / design rules / feasibility /
> open questions / review annotation area.
> Terminal-state convention ([rule.md](../rule/rule.md)): this index and each
> document show only final results; deleted/merged concepts leave no tombstone,
> history lives only in git.

## Core concepts

| Document | Kind | In one line | Kubernetes analogy |
|---|---|---|---|
| [core.md](core.md) | — | control plane (carried by the dsh plugin) | apiserver+etcd+controller-manager |
| [scheme.md](scheme.md) | Scheme | type registry + event routing table | scheme/CRD registration |
| [agent.md](agent.md) | Agent | execution and convergence unit (dsh session; AUTOLEVEL) | Pod/Job + controller |
| [servicedesc.md](servicedesc.md) | ServiceDesc | system declaration = a set of documents | Deployment Spec |
| [serviceinstance.md](serviceinstance.md) | ServiceInstance | realization of the declaration | Pod + status |
| [workservice.md](workservice.md) | WorkService | full management description of an external system (six faces) | Node + exporter |
| [connector.md](connector.md) | ConnectorOps | tool invocation surface | installed tool entry |
| [ref.md](ref.md) | Ref | declarative logical reference (what, not where) | Service name/DNS |
| [builtin.md](builtin.md) | Builtin | origin marker (shipped with core_system) | kube-system ("built-in" analogy only) |
| [event.md](event.md) | Event | short-lived signal (log-style level; dsh queue) | Event/watch |
| [apply.md](apply.md) | — | only write path to the document plane = inter-system calls | kubectl apply |
| [workflow.md](workflow.md) | Workflow | the loop itself (trigger → triage → handle → regression; Workflow = its instance) | Controller/Reconciler + phase machine |
| [proposal.md](proposal.md) | Proposal | requirement proposal (console request → approval → dispatch, as a first-class object) | Issue/Enhancement proposal |
| [task-scheme.md](task-scheme.md) | TaskScheme | deterministic step graph (third layer of four-layer execution) | Job spec |
| [template.md](template.md) | Template | unified mold × four-layer `appliesTo` (requirement semantics / Resolver / per-layer inquiry) | Helm Chart |
| [business-system.md](business-system.md) | — | enterprise business-system layer (common-business-system constraint library: five-domain discipline of state/finance/business/monitoring/transaction, zero new mechanisms) | application-semantics layer above Kubernetes |
| [provider.md](provider.md) | Provider | external-capability account bundle (`auth.secret` internalized) | Secret+ConfigMap+Endpoint aggregate |
| [notification.md](notification.md) | Notification | notification channel (one Scheme, one Instance) | Alertmanager route |
| [user-system.md](user-system.md) | User | user directory (builtin local table) | — |
| [permission.md](permission.md) | Role/Group | permission system (scope domains; bind only roles; flexible decisions) | RBAC |
| [skill.md](skill.md) | Skill | tool-usage cache (session-layer experience) | — |
| [doctype.md](doctype.md) | DocType | document type registration (this system's CRD) | CRD mechanism |
| [docs.md](docs.md) | — | document-management kernel (D/R/A categories + temperature + pagination + cold-storage + cleanup) | — (storage tiering + informer cache) |
| [scope.md](scope.md) | — | four-level scope (directory is scope) | Namespace |
| [revision.md](revision.md) | — | version management (optimistic lock / audit / semantic diff) | resourceVersion + audit |
| [context.md](context.md) | — | context assembly (index/search/compression/cache/background sessions) | — (informer cache + scheduling predicate) |
| [attention.md](attention.md) | — | attention report (read-side derivative: deserves attention / does not + evidence chain, default home screen) | — (human-readable grouping of alert summaries) |
| [cli.md](cli.md) | — | command line (terminal projection of the same control plane; `corectl loop` event ignition) | kubectl |
| [rule-verification.md](rule-verification.md) | — | rule verification (code→scheme→ConnectorOps; agent→hand the rule to the agent) | admission/policy audit |
| [task-scheduler.md](task-scheduler.md) | Task | multi-task concurrency scheduling (unrelated agents parallel, related serial; configurable concurrency) | Job/queue controller |
| [engineering.md](engineering.md) | — | high-performance and engineering baseline (lint family incl. R-ENG-7 / read-side performance / library choices / RuntimeStore) | — (engineering baseline) |

## Boundary matrix (one-screen overview)

| Concept | Intent or reality | Internal or external | Single reason to exist |
|---|---|---|---|
| ServiceDesc | intent | internal | say clearly what the system should be |
| ServiceInstance | reality snapshot and evidence | internal | prove what the system is now |
| WorkService | six-faced description of an external system | external | bring external systems (incl. code repos) under the control plane |
| Agent | — | internal | do the work and converge |
| ConnectorOps | — | boundary | tool invocation surface |
| Ref | declaration | external | say what is wanted; address supplied by the owning system |
| Event | reality edge | — | trigger a "take a look" |
| MetricsInfo | reality series | — | support judgment and verification |
| Core/Scheme | mechanism | internal | make all of the above hold |
| common-business-system | intent (constraints) | internal | how enterprise semantics land on existing mechanisms (state/finance/business/monitoring/transaction five-domain discipline, zero new mechanisms) |
| AttentionReport | reality (read-only derivative) | internal | answer "what deserves attention now" (not a fact source, not a document object) |
| CLI (corectl) | control-plane projection | internal | make the same control plane usable in a terminal (not a second API) |
| RuleVerification | intent verification | internal | how rules are verified (code→scheme→ConnectorOps / agent→agent) |
| Docs | mechanism (document-plane lifecycle) | internal | govern categories/temperature/pagination/cold-storage/cleanup, without defining intent for any concept |
| TaskScheduler | execution scheduling | internal | how multiple tasks run in parallel/queue (unrelated parallel, related serial, configurable) |
