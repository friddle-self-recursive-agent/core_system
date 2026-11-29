---
lang: en
translation_of: "../../../../concepts/core.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../../concepts/core.md is authoritative; consult it before relying on
  any wording here.
glossary: ../GLOSSARY.md
---

# Core — the control plane

> **Non-authoritative translation** of
> [core.md](../../../../concepts/core.md). Terms follow
> [GLOSSARY.md](../GLOSSARY.md).

| Item | Value |
|---|---|
| Kubernetes analogy | kube-apiserver + etcd + controller-manager (merged into one small process) |
| Form | **carried by the dsh plugin by default**: the core plugin provides the control plane inside the dsh host; the P9 exception list is unchanged |
| Scope | Builtin |
| Status | Finalized (terminal-state convention, rule/rule.md) |

## 1. Definition

Core is the control-plane runtime: it reads the document plane, runs the Workflow engine, dispatches Events and executes the Apply write path. It **defines no intent itself** — its behavior is declared by Builtin documents such as core.desc (self-description, see instance repo runtime/bootstrap.md).

**Carrier form**: by default **Core is carried by a dsh plugin** — Apply/Event dispatch/Workflow engine/Scheme/permission system are packaged as a `core` plugin inside the dsh host; no separate service form is created; **a separate Core UI is deferred** — the UI is the console plugin, and a dedicated Core UI will be built later once the flow is smooth.

Five responsibilities:
1. **Storage**: wraps the document store (default = sqlite docs DB + local storage; git layout = periodic export/public format), providing a read/write interface with optimistic locking (see Revision, R-DOC-7).
2. **Validation**: every write is validated against Scheme-registered types and permission-system admission.
3. **Dispatch**: Event generation, deduplication and routing (by Scheme.dispatch: type + involved/owner/scope dispatched to Workflow/Agent).
4. **Scheduling**: the Workflow engine — turns "time to converge" into task dispatch to concrete Agents (incl. backoff).
5. **Observation aggregation**: receives the DriftReport / MetricsInfo registry for query by the observation plane.

## 2. Boundary

**Is**: one process, one set of interfaces. There is no "Core object" in the document store, only Core's self-description documents.

**Is not**:
- not storage itself (storage is git/directory/future DB; Core only wraps it);
- not Scheme (Scheme is registry **data**, Core is the **process** that reads it);
- not Builtin (Builtin is a scope **marker**, Core is one of the marked objects);
- does not execute tasks (execution is the Agent's); does not connect to external systems (that is ConnectorOps); does not ship a separate UI (UI = console plugin);
- does not make business judgments (judgments are made by an Agent reading documents).

## 3. Self-description structure

```yaml
# core/core.desc.yaml (Builtin scope, mandatory human review)
apiVersion: core/v1
kind: ServiceDesc
metadata:
  name: core
  scope: builtin
  labels: { tier: control-plane }
spec:
  goal: "maintain the consistency, availability and auditability of the document plane and control plane themselves"
  docs: # references Builtin documents under core/
  - rule: core.rule.md # e.g. all writes must leave an audit record
  - auth: core.auth.md # who may change Builtin
  workflows: # Core itself is governed by Workflow
  - ref: workflow/core-self-check
status: # written back by the builtinRoot Agent
  conditions:
  - {type: Available, status: "True"}
  - {type: SelfConsistent, status: "True"} # Scheme matches the actual document-store contents
  observedGeneration: 3
```

## 4. Lifecycle

Startup (bootstrap ignition → start the dsh host → load the core plugin) → load Scheme → validate document-store self-consistency → start the Workflow engine → resident (inside the dsh host). Upgrade = Apply a new core.desc + builtinRoot rolling-restarts itself (similar to k8s self-hosting). Core crash → builtinRoot restarts it; builtinRoot crash → watchdog (process-level, the last mechanism outside documents, see bootstrap).

## 5. Relationships with other concepts

- depends on Scheme (loaded at startup), the permission system (invoked on writes), Revision (compared on writes).
- managed by the builtinRoot Agent (its only superior is the igniter).
- to Agent: Core is the task dispatcher; to Event: it is the bus; to Apply: it is the sole entry.

## 6. Design rules

1. No concrete system's business logic may appear inside the Core process; appearing = unconstitutional (P10).
2. All Core interfaces must support dry-run (preflight without state change).
3. Prefer stateless Core: all state lives on the document plane, a Core restart loses no brain.
4. Document-store writes must be serialized (single-writer queue); reads are unbounded.
- Terminal-state convention: this document shows only final results; change history lives only in git ([rule.md](../rule/rule.md)).

## 7. Feasibility analysis

| Risk | Level | Note | Mitigation |
|---|---|---|---|
| git directory has no transactions/watch | ⚠️ medium | concurrent writes and change notifications must be self-built | single-writer queue + polling diff/git hook simulating watch; Repository interface leaves a seam to swap in a DB |
| Core self-managed bootstrap | ⚠️ medium | upgrading itself is the easiest way to lock up | dual-partition method: the old Core does not exit until the new one is ready; rollback = reset to the previous core.desc |
| multi-instance performance/availability | ⚠️ low (current) | Core is **not single-process by default**: core = workflow interpreter + default workflow implementation + builtin implementation, intrinsically non-replaceable; **each external ConnectorOps is replaceable**. Components abstract the same connector set; global startup flags configure the deployment mode: single machine / HA / throughput | HA not required now; expected bottleneck = event filtering and multi-call performance — not considered now, evolve automatically by mode when a real bottleneck appears (switching to HA mode = change startup params, not code) |

**Conclusion: feasible, on condition that the v1 constraint of "git backend + serialized writes" is accepted.**

## 8. Open questions

See open-questions.md#core

## 9. Review annotation area

| Marker | Location | Note |
|---|---|---|
| | | |
