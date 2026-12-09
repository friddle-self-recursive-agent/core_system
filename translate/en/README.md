---
lang: en
translation_of: "../../README.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at ../../README.md
  is authoritative; consult it before relying on any wording here.
glossary: GLOSSARY.md
---

# core_system — the control plane that manages AI Agents with documents

> **Translation notice.** This is a non-authoritative English mirror of the
> [authoritative Chinese README](../../README.md). Terms follow
> [GLOSSARY.md](GLOSSARY.md). The Chinese source governs in every conflict.

> Write "what the system should be" into documents, then use a perpetual
> convergence loop to keep pulling "what the system actually is" toward it.
> This repository is not an archive of design drafts: **it is itself the root
> declaration managed by the mechanism** (a ServiceDesc; called SystemDesc in
> user-facing language) — changing here means changing the system (via Apply +
> the permission system).

## What problem it solves

Managing AI Agents today relies on three manual chores: repeatedly pasting
context, stacking guardrails plus human review as a backstop, and design docs
that are stale the moment they are written. These map to three pain points:

1. **Scattered knowledge** — the system's intent, constraints and data flows
   live in chat history, code and people's heads; if you cannot write it down,
   you cannot review it or constrain the data flow.
2. **Document drift** — a design doc is archived on completion and drifts away
   from the real system; nothing is responsible for pulling reality back to the
   document.
3. **Watch-the-agent management** — you manage an agent by watching it run; as
   models get stronger these patches all become redundant, and switching models
   means doing it all again.

core_system's answer is to port Kubernetes' logic: **do not make a single agent
stronger — win at the layer above it.**

- **Everything is a document; every document is an object.** Managed things
  (systems, Agents, connections, rules, permissions) all exist as objectified
  documents — typed, named, referenceable, verifiable. A document without an
  object is prose; an object without a document is a black box.
- **Documents are the runtime control plane.** Spec (desired) is written by
  humans via Apply; Status (reality) can only be written back by the system;
  the degree of consistency is expressed by `observedGeneration`. Changing a
  document = changing the system = changing permissions.
- **Manage agents by changing documents.** An agent works against the documents
  bound to it; its permission surface = the union of referenced ConnectorOps +
  Ref + Provider + Role bindings, trimmed by the permission system. Not by
  watching it.
- **The mechanism does not assume model capability.** Approval points,
  verification, idempotency and dry-run are part of the mechanism and are not
  skipped because "the model should be fine"; strictness is configurable — a
  stronger model means looser configuration and more autonomy, while the
  mechanism stays the same.
- **Convergence, not completion.** A Workflow has no "finished", only `InSync`
  (consistent right now); consistency is a continuously maintained property.
  An Event is only a signal of "time to take a look" — on receipt, a full
  reconciliation runs, so lost, reordered or duplicated events cannot produce a
  wrong state, at most one extra reconciliation.

## User perspective: you only do three things

| Your action | What it is |
|---|---|
| **Edit documents** | Edit Goal/Rule/Desc; Apply persists them = change the system. Agent-made edits go into a draft cache by default and only persist after you confirm. |
| **Approve escalations** | When convergence fails or the agent is unsure, it escalates to a human; it may also submit a proposal, merged by someone with permission. |
| **Read the attention report** | The console home screen is the attention report (deserves attention / does not + evidence chain), with a conversation pane beside it; system / workflow / event / approval pages are drill-down surfaces. |

The remaining work is split across four planes (single responsibility; nobody
crosses boundaries):

| Plane | Composition | Only responsible for | Never responsible for |
|---|---|---|---|
| Document plane | ServiceDesc / ServiceInstance / object declarations | Storing intent and constraints | Executing any action |
| Control plane | Core process (Apply / Workflow engine / Event dispatch / Scheme / permission system) | Validating document access, scheduling convergence | Doing the work (that is the Agent's job) |
| Execution plane | Agent / Connector / WorkService | Converging intent, driving external systems | Defining intent |
| Observation plane | Event aggregation / MetricsInfo / DriftReport (the attention report is a read-side derivative) | Making things visible to humans | Directly changing state in reverse |

One convergence loop:

```
External change → Event → Agent analysis (against documents) → plan → execute (Connector drives external system) → verify
        → Status catches up → visible on the observation plane → (signal triggers the next full reconciliation)
```

If you know Kubernetes, this maps at a glance (full comparison and differences
in [architecture.md](architecture.md)):

| This system | Kubernetes | In one line |
|---|---|---|
| ServiceDesc | Deployment Spec | what the system should be (a set of heterogeneous documents) |
| ServiceInstance | Pod + status | what the system actually is (reality snapshot and evidence) |
| Agent | Pod executor + controller | doing the work and converging |
| Workflow | Controller / Reconciler | the loop itself (first-class object, start/stop, configurable trigger sources) |
| Apply | kubectl apply | the only write path to the document plane = the only form of inter-system calls |
| Permission system | Admission | documents are permissions; admission is mandatory |
| WorkService | Node / external Provider | brings external systems (gitlab/jenkins/code repos/…) under the control plane |

## Three repositories, three concepts (self-demonstration)

The first object managed by this mechanism is itself: the repository split is
the first landing of three concepts.

| Repository | Conceptual role | What it holds |
|---|---|---|
| **core_system** (this repo) | ServiceDesc | Declarations: requirements archive, Goal/Desc/Rule, concept definitions (Scheme layer), builtin service declarations ([systems/builtin/](../../systems/builtin/)) + common business-system declarations ([systems/common-business-system/](../../systems/common-business-system/), [systems/devops/](../../systems/devops/)) |
| [core_system_instance](https://github.com/friddle-self-recursive-agent/core_system_instance) | ServiceInstance | Implementation form: ImplDoc/VerifyDoc, runtime design (four-layer execution, dsh plugin, console UI, ops logs), Workflow pipelines and bootstrap |
| [core_system_workservice](https://github.com/friddle-self-recursive-agent/core_system_workservice) | Code | Igniter, Core process, dsh plugin host, builtin Connectors |
| [core_system_dsh_plugin](https://github.com/friddle-self-recursive-agent/core_system_dsh_plugin) | Code (plugin plane) | dsh plugin host + connector implementations; the core binary is built in the workservice repo and points to the latest via submodule `core_system/` |
| Usage repo (**private**, hosted on private SCM; address not in public repos) | Code (usage-type connectors) | Drivers chosen by deployment usage (onedev/nas/oss); workservice `connectors/` only accepts builtin drivers. Example (ops): a deployment's onedev usage repo — the onedev driver implementation plus that deployment's connection parameters |
| Business-instance repos (**private**, hosted on private SCM) | Deployment-instance design | Business instances for developer/deploy: node-binding values and measured contracts (private SCM adopt, deployment-channel instances); the builtin bodies live in the other four repos, with zero deployment anchors (business-side content = private repos on private SCM). Example (system): the business-system instance repo — biz-example, the first instance of common-business-system (instance-side design lands in a private SCM repo) |
| [connectops-mail](https://github.com/friddle-self-recursive-agent/connectops-mail) | Code (mail connectOps) | Notification/email OpsConnector, SMTP (first repo of the common_connector per-module split; default user-system Event notification) |

Six builtin services ([systems/builtin/](../../systems/builtin/)) form the
minimal bootstrap set: **self-recursive-core** (the control plane itself),
developer-system (development pipeline), deploy-system (installation execution; the SRE fourth domain lives in `systems/devops/`), storage-system (document and artifact storage), connector (default
Ops host), user-system (user directory). Cold start = Igniter ignition → Core
brings all builtin services to InSync per the documents, with no manual edits
to runtime state.

## Directory layout

```
core_system/
├── system.yaml / goal.md / desc.md      # root ServiceDesc object (incl. acceptance clauses)
├── requirements/                        # raw requirements archive (background / runtime / workflow platform / agent pool)
├── principles.md                        # 10 design principles (conflict-arbitration basis)
├── architecture.md                      # four planes + one surface / boundary decision tree / K8s analogy
├── rule/                                # rule directory: rule.md master + rule_xxx.md per aspect (R-DOC-6 sidecars)
├── concepts/                            # concept definitions (terminal-state convention, rule/rule.md)
│   └── docs.md                          # document-management kernel (D/R/A categories + temperature + pagination + cold-storage + cleanup, R-DOC-11)
├── doctypes/README.md                   # document type registry
├── core/scheme.yaml                     # first Scheme: type registration + event routing + runtime base
├── systems/builtin/                     # declarations of the six builtin services in the bootstrap set
├── *.md.metadatainfo                    # sidecar next to each doc: tags[{tag,tag_type}] + importance 0-100 (R-DOC-6)
└── open-questions.md                    # live question list (real open questions about existing concepts)
```

**Metadata sidecars**: each document `<name>.md` has a
`<name>.md.metadatainfo` in the same directory (`tags[{tag,tag_type}]` +
`importance 0–100`), preserved by export/GitHub mirroring; rules in
[rule/rule_doc.md](rule/rule_doc.md) R-DOC-6, validated by `core_system_instance:tools/docs-lint/metadatainfo.sh`.

## Reading / review order

1. [requirements/runtime.md](requirements/runtime.md) (original runtime requirements: three-repo structure, runtime rules, builtin systems, install flow)
2. [goal.md](../../goal.md) (acceptance clauses) → [principles.md](principles.md) → [architecture.md](architecture.md) → [rule/](rule/rule.md) (look up rules by aspect)
3. [concepts/](concepts/README.md) (new readers start from the README index)
4. Implementation → instance repo (feasibility = intermediate docs already converged and deleted along with the implementation, R-DOC-10; feasibility analysis lives in concept-doc subsections and runtime criteria)

## How to review

Directly edit a concept document to its terminal state (or append a line in the
"review annotation area" at the end of the document); new questions go into
[open-questions.md](../../open-questions.md). The design side does not ask
about each item one by one.

## Workflow

The pipeline state machine, bootstrap order and how developer_system satisfies
the loop are all in the instance repo (workflow/, impl/). This repo only
declares "there must be a Workflow, and what its contract is"
([concepts/workflow.md](concepts/workflow.md)).

## Self-update (declaration side)

The contract of the deployment-side swap sequence is declared in
[concepts/cli.md](concepts/cli.md) §11 / [concepts/workflow.md](concepts/workflow.md):
`pull --ff-only → build → md5 → swap → restart → probe → audit trail`; version
alignment / identical md5 / debounce-window hit means an idempotent skip. The
reference implementation is workservice `deploy/selfupdate_core.sh` (dry-run by
default; restart only with an explicit deployment-side switch). This repo
declares the surface only; it does not execute a restart on the design/unit-test
machine.
