---
lang: en
translation_of: "../../../architecture.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../architecture.md is authoritative; consult it before relying on any
  wording here.
glossary: GLOSSARY.md
---

# Overall architecture and concept map

> **Non-authoritative translation** of [architecture.md](../../../architecture.md).
> Terms follow [GLOSSARY.md](GLOSSARY.md).

## 1. Four planes and one surface

See the architecture diagram in [README.md](README.md) §2. Plane responsibilities:

| Plane | Composition | Only responsible for | Never responsible for |
|---|---|---|---|
| Document plane | ServiceDesc / ServiceInstance / object declarations | Storing intent and constraints | Executing any action |
| Control plane | Core process (Apply / Workflow engine / Event dispatch / Scheme / permission system) | Validating document access, scheduling convergence | Doing the work (that is the Agent's job) |
| Execution plane | Agent / Connector / WorkService | Converging intent, driving external systems | Defining intent |
| Observation plane | Event aggregation / MetricsInfo / DriftReport (the attention report is a read-side derivative) | Making things visible to humans | Directly changing state in reverse |

## 2. Concept relationship diagram

```
                    ┌────────── Core (control-plane process, self-described in Builtin scope) ──────────┐
                    │  Scheme ── Apply ── permission system ── Workflow engine ── Event dispatch        │
                    └───────┬───────────────────────────────────┬────────────────┘
                            │ manages                            │ dispatches
              ┌─────────────▼──────────┐            ┌───────────▲─────────────┐
              │ builtinRoot Agent      │            │ Event (trigger signal)  │
              └─────────────┬──────────┘            └───────────▲─────────────┘
                            │ starts/manages                     │ produces
              ┌─────────────▼────────────────────────────────────┴──────────────┐
              │ Agent (Global, incl. SubAgent tree; Bind → human)                 │
              └──────┬──────────────────────────────────────────────┬────────────┘
                     │ converges (ownerRef)                         │ drives
        ┌────────────▼────────────┐                      ┌──────────▼──────────┐
        │ ServiceDesc (declaration) │   instantiation    │ Connector (glue code)│
        │  Goal Desc Rule ...docs  │──────────────┐       └──────────┬──────────┘
        └────────────▲───────────┘              │                  │ calls
                     │ ownerRef                  │       ┌──────────▼──────────┐
        ┌────────────┴─────────────┐            └──────►│ WorkService (external)│
        │ ServiceInstance (realized)│                    │ gitlab / jenkins ... │
        │  Agent refs + impl docs   │──── MetricsInfo ──►└──────────────────────┘
        │  + MetricsInfo + Status   │──── Ref (temporary pointer to unregistered resource)
        └───────────────────────────┘
```

## 3. Boundary decision tree

For any candidate thing, ask four questions in order; the answers uniquely
decide which concept it belongs to:

```
Q1 Is it "intent/description" or "reality/data"?
     intent ─────────────► document object (continue to Q2)
     reality/data ───────► MetricsInfo / Event / Status (not a document object)

Q2 Is it inside this system or an external third party?
     internal intent ─────► documents under ServiceDesc (continue to Q3 for type)
     external, persistently managed ► WorkService (six faces: connection/observation/data/flow/runtime state/tools, A53)
     external resource, temporary pointer only ► Ref (logical declaration, A46)

Q3 Declaration side or implementation side?
     "what it should be" ──────► ServiceDesc/docs (Goal/Rule/...)
     "how I implement/guarantee it" ► ServiceInstance/docs (impl docs + verify docs)

Q4 Is it a type or an instance?
     type definition ──────────► Scheme / DocType (registry)
     one concrete copy ────────► object of the corresponding Kind
```

Typical routing examples:

- "The system must back up daily" → Q1 intent → Q2 internal → Q3 declaration side → Rule document.
- "Yesterday's backup actually took 40 min" → Q1 reality → MetricsInfo, not a document.
- "Use gitlab for code hosting" → external, persistent → WorkService(gitlab) + Connector(gitlab driver).
- "Just note a link to this third-party tutorial" → Ref (temporary, with TTL).
- "Prometheus scrape config" → intent, but at the implementation layer → Instance-side implementation docs; Prometheus itself is a WorkService.

## 4. Kubernetes comparison table

| This system | Kubernetes | Key difference |
|---|---|---|
| Document plane | etcd | Authority = sqlite docs DB (R-DOC-7; no transaction/watch problems); git = periodic exported public/backup format |
| Core process | kube-apiserver + controller-manager | Merged into one small process; not split in v1 |
| Scheme | scheme + CRD mechanism | Registers object types and document types together |
| ServiceDesc | Deployment (Spec part) | Spec is a set of heterogeneous documents, not a single yaml |
| ServiceInstance | Pod | Contains implementation-side docs and MetricsInfo |
| Agent | Pod executor + controller awareness | Agent is a global object; Instance references rather than embeds it |
| WorkService | Node / external Provider | Declares "an external thing with capabilities" |
| WorkService (six faces) / ConnectorOps | Node+exporter / installed tool entry | v0.13: Provider folded into the WorkService connection face; hierarchy ruling deploy_system → business instance → jenkins/onedev/bugmgmt |
| Ref | ObjectReference/ExternalName | Adds TTL/owner, making the "temporary" semantics explicit |
| Event | Event + watch | Triggers only, never modifies; consumed per P3 |
| Apply | kubectl apply / SSA | Also the single form of inter-system calls |
| Workflow | Controller/Reconciler | First-class object with configurable trigger sources and escalation policy |
| Permission system | Admission Webhook | Documents are permissions; admission is mandatory |
| ~~Finalizer~~ | ~~Finalizer~~ | Removed: cleanup = paired WorkService tools/flows declarations |
| Bind | RBAC Binding + scheduler binding | Humans are also first-class bound objects |
| Builtin | kube-system ("built-in" analogy only) | v0.5: origin marker only, no enforced requirement |

## 5. Naming conventions

Following Kubernetes habits:

1. **Kind** uses UpperCamelCase singular: `Agent`, `ServiceDesc`, `ServiceInstance`.
2. Object names use lowercase with dashes: `ci-repair-agent`, `developer-system`.
3. apiVersion is uniformly `core/v1`; document types are registered under `doc.core/v1` (see DocType).
4. Boolean fields use positive semantics (`readOnly`, not `noWrite`); times use RFC3339; durations use strings like `30s/5m`.
5. Reserved words: `metadata` (name/labels/annotations/ownerRefs/finalizers/resourceVersion), `spec`, `status` — no document type may repurpose them.

## 6. Anti-pattern list (see one → judge "not by design")

- Writing if-else branch scripts inside a Workflow → that is the workflow engine; this system only declares intent (the original "Workflow Design" document is a **human-facing functional-flow design**, not executable orchestration; see doctypes).
- An Agent bypassing Apply to edit files directly → breaks P4/P7.
- Status written by hand → breaks P2.
- Writing scraped monitoring data as a .md document → breaks Q1 (reality is not a document); it belongs in MetricsInfo.
- Writing a second Connector for an external system without registering its type → breaks the Scheme single-registration rule.
