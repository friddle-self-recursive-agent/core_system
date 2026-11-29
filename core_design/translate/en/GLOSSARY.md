---
lang: en
document_type: glossary
translation_of: ~
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  This glossary is a non-authoritative English companion for international
  readers. It follows the Chinese authoritative documents under ../../../.
  Where a wording differs, the Chinese source governs.
sources:
  - "../../../concepts/README.md"
  - "../../../concepts/context.md"
  - "../../../concepts/servicedesc.md"
  - "../../../concepts/workflow.md"
  - "../../../rule/brand.md"
  - "../../../architecture.md"
---

# Glossary — English terms for the core_system design

> **Non-authoritative.** This glossary exists so English readers can follow the
> English mirrors under `core_design/translate/en/`. It is not a source of truth:
> the Chinese design documents in the repository root are authoritative. Terms
> below mirror [concepts/README.md](../../../concepts/README.md),
> [architecture.md](../../../architecture.md) and the rule documents.

## Reading this glossary

- **Keep vs. translate**: brand names, Kind names, field names, rule IDs and
  protocol verbs are kept verbatim. Only the surrounding prose is translated.
- One Chinese term maps to one English rendering here. If a source document
  uses a term differently, the source wins and this glossary should be flagged
  stale.
- "Three-part session" (三段式) is the historical user-facing wording; the
  current architectural name is **Agent Flow**. See [issue #64/#66 context]
  and `concepts/context.md` in the Chinese source.

## Brand and naming

| Term | English rendering | Notes |
|---|---|---|
| Fio | **Fio** (never translated) | Brand of the friddle-self-recursive-agent system and the standard name of its system-level Agent object. First mention: "Fio (friddle-self-recursive-agent)"; afterwards just "Fio". Do not render as "FIO"/"fio". Authority: `rule/brand.md`. |
| friddle-self-recursive-agent | friddle-self-recursive-agent | Full project name; keep verbatim. |
| core_system | core_system | Repository name; keep verbatim. |
| core_system_instance | core_system_instance | Repository name; keep verbatim. |
| core_system_workservice | core_system_workservice | Repository name; keep verbatim. |
| core-system / core-headless | core-system / core-headless | Historical engineering names; user-visible surfaces prefer the brand term Fio. |
| builtinRoot / Igniter | builtinRoot / Igniter | Bootstrap agent / ignition process. Keep verbatim. |

## Core concepts and objects

| Chinese | English | Short definition |
|---|---|---|
| 控制面 / 文档面 / 执行面 / 观测面 | control plane / document plane / execution plane / observation plane | The four layers; see architecture.md. The "one surface" is the console/UI projection. |
| 文档即对象 | documents-as-objects | Every managed thing exists as an objectified document with GVK, name and scope. |
| ServiceDesc（用户术语 SystemDesc） | ServiceDesc (user term: SystemDesc) | Declaration side: "what the system should be", a set of heterogeneous documents. |
| ServiceInstance | ServiceInstance | Realization side: "what the system actually is", implementation docs + metrics + status/evidence. |
| MetricsInfo | MetricsInfo | Observed-reality series, not a document object. |
| DriftReport | DriftReport | Drift signal consumed by the observation plane. |
| AttentionReport / 关注报告 | AttentionReport / attention report | Read-side derived "what deserves attention now" + evidence chain; not a fact source. |
| Core | Core | Control-plane runtime: storage wrapper, validation, event dispatch, workflow scheduling, observation aggregation. Hosted by the `core` dsh plugin by default. |
| Scheme | Scheme | Object-type + doc-type registry and event routing table. |
| DocType | DocType | Document type registration (the system's CRD mechanism). |
| Apply | Apply | The single write path to the document plane and the single form of inter-system calls. |
| 权限系统 | permission system / admission | Document-driven authorization; admission is mandatory, not optional. |
| Agent | Agent | Global first-class execution and convergence unit (dsh session; AUTOLEVEL). |
| SubAgent | SubAgent | Child agent in the agent tree. |
| Bind | Bind | Binding of an Agent to a person/user (also the "bind" object). |
| ConnectorOps / Connector | ConnectorOps / Connector | Tool invocation surface; glue driver for external systems. |
| WorkService（六面体） | WorkService (six-faced) | Full management description of an external system: connection / observation / data / flow / runtime state / tools (A53). |
| Provider | Provider | External-capability account bundle (auth.secret internalized). |
| Ref | Ref | Declarative logical reference: "what is wanted" without writing "where it is"; TTL + owner. |
| Event | Event | Short-lived signal ("take a look"); triggers a full reconciliation, never mutates state itself. |
| Workflow | Workflow | The reconciliation loop itself (trigger → triage → handle → regression); a first-class, configurable object. |
| Proposal | Proposal | Requirement/change proposal; a first-class event/document merged by an authorized human via Apply. |
| Escalate / 升级 | Escalate | Hand a stuck or uncertain convergence to the bound human. |
| InSync | InSync | "Consistent right now" — the only terminal-like state of a Workflow; not "finished". |
| observedGeneration | observedGeneration | Which Spec generation the current Status reflects. |
| ownerRef | ownerRef | Ownership reference linking realization to declaration. |
| Scope（四层作用域） | Scope (four-level) | Global / builtin / org / project-style scopes; "directory is scope". |
| Revision | Revision | Optimistic locking, audit and semantic diff. |
| Rule / 规则 | Rule | Normative document; rule IDs like R-DOC-6, R-UX-4, R-PUB-2. |
| Goal / Desc / Rule | Goal / Desc / Rule | Root ServiceDesc document categories. |
| ImplDoc / VerifyDoc | ImplDoc / VerifyDoc | Implementation and verification documents on the ServiceInstance side. |
| Template | Template | Unified mold with four-layer `appliesTo`. |
| TaskScheme / TaskScheduler / Task | TaskScheme / TaskScheduler / Task | Deterministic step graph / concurrency scheduler / task object. |
| Docs（文档管理内核） | Docs (document-management kernel) | D/R/A categories + temperature + pagination + cold-storage + cleanup (R-DOC-11). |
| 三段式会话 | three-part session | Historical wording; current architectural name: Agent Flow. |
| Agent Flow | Agent Flow | Current name for the three-part session architecture (issue #64). |
| ContextPack / TagCtxShard / DocIndex / ContextNotes / CtxCache | (kept verbatim) | Derived, discardable/rebuildable artifacts of context assembly. |
| 0–100 全局相关性 | 0–100 global relevance | Context scoring scale from `concepts/context.md`. |
| AcceptanceDoc | AcceptanceDoc | Acceptance-document concept; runtime docs do not enter the core loop (issue #69 lineage). |
| raw（11-28 YAML 裁决） | raw (2026-11-28 YAML ruling) | YAML treated as raw text in the relevant rule chain; see `rule/rule_ux.md`. |
| md.metadatainfo | md.metadatainfo | Sidecar per document: `tags[{tag,tag_type}]` + `importance` 0–100 (R-DOC-6). |
| 终态制 | terminal-state convention | Concept docs show only final results; no tombstones, history lives in git. |
| Level-triggered / Edge-triggered | level-triggered / edge-triggered | Reconciliation re-compares desired vs. reality on every signal (P3). |
| dry-run | dry-run | Preflight a write without mutating state (P4/P8). |
| InSync / 收敛 | InSync / convergence | Continuously maintained consistency, not a completed milestone (P5). |
| dsh plugin / dsh host | dsh plugin / dsh host | Plugin carrier of the Core control plane and the host process. |
| K8s 对照 | Kubernetes analogy | Column used throughout the docs to map concepts to Kubernetes equivalents. |

## Rule ID families (kept verbatim)

| Prefix | Area | Source |
|---|---|---|
| R-DOC-* | Document management / metadata sidecars | `rule/rule_doc.md` |
| R-UX-* | User experience and user-language rules | `rule/rule_ux.md` |
| R-PUB-* | Public-surface discipline | `rule/rule_pub.md` |
| R-ENG-* | Engineering baseline and lint family | `concepts/engineering.md` |
| R-CTX-* | Context assembly | `concepts/context.md` |
| R-WF-* / R-AGENT-* | Workflow / Agent rules | `concepts/workflow.md`, `concepts/agent.md` |

## Stale-source discipline

Each mirrored file carries `translation_of` (path to the Chinese authoritative
source) and `translation_date` in its YAML frontmatter. When a source changes,
the mirror is **stale** and must be re-translated; mirrors are read-only and must
never be written back into the Chinese source or into `core/scheme.yaml`.
