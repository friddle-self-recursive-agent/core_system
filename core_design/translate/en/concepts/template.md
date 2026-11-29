---
lang: en
translation_of: "../../../../concepts/template.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../../concepts/template.md is authoritative; consult it before relying on
  any wording here.
glossary: ../GLOSSARY.md
---

# Template — molds (five-layer `appliesTo`; requirements semantics, not actual systems)

> **Non-authoritative translation** of
> [template.md](../../../../concepts/template.md). Terms follow
> [GLOSSARY.md](../GLOSSARY.md).

| Item | Value |
|---|---|
| Kubernetes analogy | a Helm Chart (declares what is needed, how to install, and how to adopt it after installation) |
| Form | object (`global/templates/<name>.yaml`), a builtin Scheme; one kind × five layers of `appliesTo` |
| Scope | Global (the template body) / an installation instance lands as a WorkService / instantiation lands as ServiceInstance / Workspace / Workflow |
| Status | Finalized (terminal-state convention, rule/rule.md; **2026-11-26 ruling: a template = a requirement set (Ref semantics) — storage/endpoints/compute are all "requirements", not actual systems; the system automatically judges what is configured, and asks layer by layer when something is missing; the five-layer mold includes the `workflow` layer + layer-by-layer descent at instantiation**) |

## 1. Definition

A Template is a **mold**: it describes "what this layer needs (requirements), what the skeleton looks like (mold), and what to ask when installing/building (asks)". **Core semantics (user ruling): all resources in a template are "requirements", not actual systems** —
- `storage` is not an actual address like `nfs://nas/services/onedev`, but a **requirement**: a preferred type (oss/nas/self-provided/any), an **approximate size** (`~50Gi`) and a **speed requirement** (hot/warm/cold);
- `compute`/`ports`/`endpoints` follow the same logic — requirements and preferences, not facts;
- **the system judges what is configured and fills it in** (the resolver): it automatically selects against registered storage-system/Provider/WorkService capabilities; **when it cannot resolve, it asks layer by layer** (asks, with defaults and examples).

### 1.1 The five-layer mold (`appliesTo`)

| Layer | User-facing name | Question the mold answers |
|---|---|---|
| `workservice` | WorkServiceTemplate | what is needed to install an **external system** (image/storage/port requirements), how to install it, and how to adopt it afterward |
| `servicedesc` | ServiceTemplate / ServiceDescTemplate | which systems compose this **system** (the `systems` requirement list), what requirements it has and **which goals** |
| `serviceinstance` | ServiceInstanceTemplate | how **one instance** of this system lands (agentRefs/docs/instance-level requirements) |
| `workspace` | ServiceWorkSpaceTemplate | how this system's **workspace** is organized (project/session grouping/entry points) |
| `workflow` | WorkflowTemplate | how a **loop workflow** is orchestrated (a positive phase sequence/trigger events/gate-approval policy/rollback policy, workflow.md §9b) |

All five layers share one kind, one set of requirement semantics and one resolver→asks mechanism; the `chain` field declares the descent order at instantiation.

### 1.2 Instantiation inquiry chain (asking layer by layer)

```
create an instance
→ ① confirm the Service ("is it this service?" — an object picker searching by kind/scope, R-UX-2)
→ ② read that ServiceDesc's ServiceInstance template → the resolver tries first (requirements → automatic configuration from registered resources)
     → only what cannot be resolved produces asks (with defaults/examples; R-UX-1: inferable things are not asked)
→ ③ scan the corresponding ServiceWorkSpace template → likewise resolver→asks
→ ④ if a WorkService referenced by `requires` is not installed → descend into the WorkServiceTemplate install chain (its asks likewise resolver→ask)
→ one confirmation card per layer (automatic selections annotated "automatically selected X: reason", user can change it); execute only after all answered
```

## 2. Boundary

**Is**: the declaration of the five-layer molds (requirement set + skeleton + inquiry items + descent order); the workservice layer additionally carries deterministic install steps.

**Is not**:
- not an actual system/actual address (**requirements ≠ facts**: every resource in a template is a requirement awaiting resolution, Ref semantics — say what is wanted, not where it is);
- not a TaskScheme (a Template installs a "system"; a TaskScheme runs a "task"; install steps may internally reference a TaskScheme);
- not a WorkService/ServiceDesc/ServiceInstance (a mold vs the finished product);
- contains no business configuration (how to use it after installation is a ServiceDesc/Connector matter).

## 3. Object structure

```yaml
# ① workservice layer (the former WorkServiceTemplate; installs an external system)
apiVersion: core/v1
kind: Template
metadata: {name: onedev, scope: global, labels: {core/template: workservice}}
spec:
  appliesTo: workservice
  provides: {capabilities: [scm, ci], category: developer}
  requires:                                # requirement set (Ref semantics; all resolvable/degradable by the resolver)
    images:
    - {name: onedev-server, source: "oss://templates/onedev/onedev-server.tar.zst", digest: "sha256:..."}
    storage: {kind: any, size: "~50Gi", speed: warm}   # type preference + approximate size + speed requirement — not an actual address
    ports: [6610]
    compute: {cpu: "~2", mem: "~4Gi"}
    endpoints: {host: {ask: true}}          # endpoints = requirements (where to bind is decided by the resolver/user)
  mold: {workservice: "onedev-six-facet"}  # produces the WorkService six-faced skeleton; Ops are mounted by the consumer
  install:                                 # deterministic steps (executed by deploy-system)
  - {action: pull-image, from: images[0], verify: digest}
  - {action: render-config, template: config.tmpl, with: asks}
  - {action: start-service, check: {httpGet: "/api/server-info", timeout: 120s}}
  postInstall:
  - {action: register-workservice, as: workservice/onedev}
  asks:                                    # asked only when the resolver cannot resolve (always with defaults/examples)
  - {field: endpoint.host, question: "hostname to bind the service to?", default: "onedev.internal"}
  - {field: auth.provider, kind: provider-ref, question: "which Provider for the admin account?"}
---
# ② servicedesc layer (which systems/requirements/goals)
apiVersion: core/v1
kind: Template
metadata: {name: developer-system, scope: global}
spec:
  appliesTo: servicedesc
  goals: ["self-hosted scm/ci services", "integrated with the core console"]
  systems: [ref/onedev, ref/prometheus]    # which systems (a WorkService requirement list; if not installed, descend into ①)
  requires: {storage: {kind: system, size: "~20Gi"}}    # system-level requirements (same requirement semantics)
  mold: {servicedesc: "goalRef+descRef+docs structure"}
  asks:
  - {field: repo.visibility, kind: enum, options: [private, internal], default: internal}
---
# ③ serviceinstance / ④ workspace layers follow the same pattern; asks use the same mechanism.
---
# ⑤ workflow layer (based on the core-system-developer-loop standard 7-node trunk)
apiVersion: core/v1
kind: Template
metadata: {name: wf-developer-loop, scope: global}
spec:
  appliesTo: workflow
  requires:
    systems: [ref/developer-system, ref/deploy-system]   # depends on the R&D and release systems (if unbound, ask layer by layer default|install|import)
  mold:
    workflow:
      triggers: {events: {types: [BugReport, DocApplied], minLevel: warn}}
      phases: [Idle, Analyzing, AwaitingApproval, Planning, Executing, Verifying, Deploying, Reporting]
      approval: {mode: agent}
  asks:
  - {field: services.involved, kind: resource-ref, question: "which business system does this workflow monitor and act on (e.g. bi-system)?"}
  - {field: systemBindings.developerSystem.resolution, kind: enum, options: [default, install, import], default: default, question: "how to obtain developer-system?"}
  - {field: systemBindings.deploySystem.resolution, kind: enum, options: [default, install, import], default: default, question: "how to obtain deploy-system?"}
  - {field: approval.mode, kind: enum, options: [human, agent, auto], default: agent, question: "approval-gate policy?"}
```

## 4. Lifecycle and resolver

```
template discovery (search GitHub org for *-template repos → TemplateFound) → admission (global/templates/, scan + digest)
→ use:
   workservice layer: present requires (with the resolver's automatic prefill) → asks layer by layer → human confirmation → install → postInstall adoption
   servicedesc/instance/workspace layers: the instantiation inquiry chain (§1.2) layer by layer resolver→asks→confirmation card
→ resolver rules:
   1) storage requirement resolution order: a self-provided storage-system → a matching registered Provider/WorkService capability (oss/nas/…) → asks;
   2) size/speed are preferences — degradable (oss→nas, hot→warm), but automatic selections must leave a trace (the "automatically selected X: reason" note goes into the confirmation card and audit), and the user can change them;
   3) execution does not proceed while any ask is unanswered (a default does not count as "answered" — a disputed point).
```

## 5. Relationships with other concepts

- **Ref**: `requires` is the templated form of the Ref philosophy — declare "what is wanted" (type/size/speed preference), with the address given by the resolver/owning system.
- **Provider / WorkService / storage-system**: the resolver's resolution targets (a registered capability list).
- **ServiceDesc / ServiceInstance / Workspace**: the finished products of the servicedesc/instance/workspace molds.
- **deploy-system**: the executor of the workservice layer's install section.
- **Intake (R-UX-1)**: asks and confirmation cards go through the conversational input engine (`/v1/intake/*`), with scheme-driven controls (R-UX-2).
- **DocType**: the `appliesTo` pattern is homologous (one kind registered for multiple application surfaces).

## 6. Design rules

1. **requirement semantics**: `requires` forbids actual addresses/actual system names (`nfs://…`/a concrete host) — only type preferences + quantified requirements (size/speed/count) + `ask` markers are allowed; a violation = lint rejection. An image `source` is an exception (a requirement for where to fetch, where the resolver may change the source while the digest stays).
2. **resolver before inquiry**: a requirement that can be resolved from registered resources may not be thrown to the user; automatic selections must leave a trace (reason + changeable); asks are used only when unresolvable, and asks must carry defaults and examples (R-UX-1).
3. **layer-by-layer descent (`chain`)**: instantiation follows the `chain` layer order, with one confirmation card per layer; a cross-layer requirement (a `systems` reference to an uninstalled WorkService) automatically descends into that layer's template without re-asking already resolved items.
4. A template must declare a digest (for images); non-empty asks require human confirmation; even with no asks, one explicit confirmation is required (preventing accidental installation).
5. All install steps are idempotent, with three-segment undo (image/config/service).
6. When a template itself comes from a GitHub repo, the cloned copy is scanned by the permission system (a full-store plaintext-credential-pattern scan).
- Terminal-state convention: this document shows only final results; change history lives only in git ([rule.md](../rule/rule.md)).

## 7. Feasibility analysis

| Risk | Level | Note | Mitigation |
|---|---|---|---|
| no template in the org at cold start | ⚠️ low | no one has written templates initially | first official templates: onedev, prometheus (both examples and directly serving developer-system) |
| resolver selection miscalibrated | ⚠️ medium | a preference resolves to an unsuitable resource | selection trace + changeable + an explicit degradation chain (oss→nas→system) + an asks fallback |
| layer-by-layer inquiry too cumbersome | ⚠️ low | many layers mean many questions | resolver first (configure what can be configured) + every question has a default + no re-asking resolved items across layers |
| malicious template | ⚠️ medium | the install section has arbitrary actions | digest + human review + a permission-system high-risk-action block; template sources limited to this org |
| Kind rename migration | ⚠️ low | former WorkServiceTemplate objects | stock ones migrate by `appliesTo: workservice` (the directory is the object, a one-time migration commit) |

**Conclusion: feasible. Five layers share one mechanism (including workflow templates), with requirement semantics isomorphic to Ref/Resolver — a template answers "what is wanted", the system answers "which one to use".**

## 8. Open questions

See open-questions.md#template

## 9. Review annotation area

| Marker | Location | Note |
|---|---|---|
| | | |
