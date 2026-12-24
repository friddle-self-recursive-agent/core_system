---
lang: en
translation_of: "../../../concepts/doctype.md"
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../concepts/doctype.md is authoritative; consult it before relying on
  any wording here.
glossary: ../GLOSSARY.md
---

# DocType — document type registration (this system's CRD)

> **Non-authoritative translation** of
> [doctype.md](../../../concepts/doctype.md). Terms follow
> [GLOSSARY.md](../GLOSSARY.md).

| Item | Value |
|---|---|
| Kubernetes analogy | CustomResourceDefinition: a document type = a custom resource type |
| Form | the `doctypes/` registry (the expanded `docTypes` section of core/scheme.yaml) |
| Scope | Builtin (the registry itself), types usable at all layers |
| Status | Finalized (terminal-state convention, rule/rule.md) |

## 1. Definition

The implementation mechanism of "documents are objects" (P1): every kind of document is a Kind that must be registered before it can enter the store. Registration covers: mandatory sections, scope rules, mandatory level (by system class), who may write, and admission tier. **Adding a new document type = registering a DocType, with no code change at all** — this is this system's extension model, isomorphic to Kubernetes adding a CRD without adding code.

## 2. Boundary

**Is**: the meta-definition of a document type (schema reference + governance attributes).

**Is not**:
- not Scheme (Scheme is the overall registration center, DocType is the expanded definition entry for document types within it; the relationship = the CRD mechanism vs a single CRD);
- does not perform validation (validation is done by the permission system against the schema reference registered by DocType);
- does not restrict prose content: it constrains only **structurally mandatory sections** (e.g. Goal must have an "acceptance clauses" section), and within a section the content is natural language — a structured skeleton + natural-language flesh.

## 3. Structure

```yaml
# doctypes/goal.yaml (one DocType registration entry)
apiVersion: doc.core/v1
kind: DocType
metadata:
  name: Goal
spec:
  appliesTo: {kinds: [ServiceDesc], scopes: [global, builtin]}
  category: declared # declared | runtime | audit (fixed; determines storage/export/retention, see docs.md and R-DOC-11)
  exportDefault: true # D class = true (export to git at release nodes); R/A class = false
  retention: # declared only for R/A; omitted for D class (never coldized)
    after: terminal
    idle: 30d
    policy: archive # invalidate | archive | delete
    keepRef: true # ref+hash+summary stays in DocIndex
  required: # mandatory sections (validated by the permission system)
  - intent # intent statement
  - acceptance # acceptance clauses (verifiable)
  writers: [human, bind-role:owner] # default writers (Agent has no rights by default)
  admission: normal | strict
  mandatory: required # mandatory level (DocType registration level, unrelated to Builtin); a Service may tighten it
  lifecycle: versioned # changes go through Apply, generation linkage
```

## 4. Lifecycle

register (Builtin-level admission) → effective (the permission system validates incoming documents accordingly) → evolve (add-only; **compatibility period/migration approach configurable — default auto-generate, auto-modify, auto-evolve**, with full records: migration actions go into the ops DB) → deprecate (tombstone, existing documents read-only).

**Fixed category, dynamic temperature**: `category` (declared/runtime/audit) is fixed at registration; changing category = a new version through Builtin-level admission; temperature (hot/warm/cold) is mechanically judged by the engine per the `retention` declaration, with no Agent participation ([docs.md](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/docs.md) / R-DOC-11).

## 5. Relationships with other concepts

- The document sets of ServiceDesc and the implementation-side Docs of Instance all take their types from here.
- The permission system is its enforcer; Scheme is its registration center.
- The first built-in type list is in doctypes/README.md (Goal, Desc, Rule, WorkflowDesign, Metrics, DataDesign, DataMetrics, Auth, DeployDesign, CodeDesign, ImplDoc, VerifyDoc, DriftReport, Runbook).
- [docs.md](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/docs.md) consumes this registration's `category` / `exportDefault` / `retention`: the category decides where to store, whether to export, and when to coldize/clean up; Scheme's `aspect: docs` volume is its machine-readable landing.

## 6. Design rules

1. Every type must declare `writers`, defaulting to the narrowest (human/owner).
2. Keep mandatory sections ≤3: a document type's job is "prevent missing key sections", not "format writing".
3. Two types for the same semantics are not allowed (lesson: the Prometheus type merged into the Metrics type is an application of this rule).
4. The verifiable `acceptance` section is the Workflow's Verifying basis — **a Goal without acceptance clauses is not admitted** (the core mitigation of servicedesc.md's feasibility analysis).
5. **Cross-layer DocType 1:N `[metadata association]` tracing (R-DOC-9)**: design-class DocTypes with `appliesTo: ServiceDesc` (`Goal` / `Desc` / `Rule` / `CodeDesign` / `DataDesign` / `WorkflowDesign`) and implementation/verification-class DocTypes with `appliesTo: ServiceInstance` (`ImplDoc` / `VerifyDoc`) are in a **1:N mapping**. All `ImplDoc` / `VerifyDoc` must bind upstream design documents via `metadata.trace.implements` / `verifies` (with optional section anchors and `designRev`), and `DocIndex` plus `.md.metadatainfo` sidecars reverse-aggregate them into the design document's `trace.implemented_by` / `verified_by` (a 1-to-N tracing list), supporting automatic downstream `stale` marking and orphan-design (`orphan`) reconciliation on design changes.
6. **Lifecycle fields registration-ized (R-DOC-11)**: every type must declare `category` and `exportDefault`; R/A classes additionally declare `retention` (`after/idle/policy/keepRef`), D class omits it and is never coldized. Hard-coding type judgments in Go code is forbidden — export and cleanup both read registration declarations and go through workflow nodes.
7. **Fixed category, dynamic temperature**: a category may not be changed after registration (a change = a new version); `policy` allows only `invalidate` / `archive` / `delete`; before deleting, live references and D-class `trace` must be checked; A-class ledgers are never deleted.
- Terminal-state convention: this document shows only final results; change history lives only in git ([rule.md](../rule/rule.md)).

## 7. Feasibility analysis

| Risk | Level | Note | Mitigation |
|---|---|---|---|
| natural-language sections cannot be machine-validated | ⚠️ medium | section presence ≠ section quality | tiered validation: structural sections hard-validated by the permission system; semantic quality evaluated in the Workflow analysis phase and counted as drift |
| type proliferation | ⚠️ low | everyone wants to add a new type | registration = Builtin-level human review, a naturally high barrier |
| template rigidity | ⚠️ low | mandatory sections too rigid | rule 2 limits section count; labels and the rest of the body allow free content |
| category drift | ⚠️ low | changing category at runtime flips export/cleanup semantics | rule 7 fixed category; changing category = new version through Builtin-level admission |

**Conclusion: feasible. The compromise of a structured skeleton + natural-language flesh is this design's core answer to "documents facing both humans and machines".**

## 9. Review annotation area

| Marker | Location | Note |
|---|---|---|
| | | |
