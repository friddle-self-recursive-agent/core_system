---
lang: en
translation_of: "../../../../concepts/scheme.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../../concepts/scheme.md is authoritative; consult it before relying on
  any wording here.
glossary: ../GLOSSARY.md
---

# Scheme — the type registry and fine-grained aspects

> **Non-authoritative translation** of
> [scheme.md](../../../../concepts/scheme.md). Terms follow
> [GLOSSARY.md](../GLOSSARY.md).

| Item | Value |
|---|---|
| Kubernetes analogy | client-go scheme + CRD registration mechanism |
| Form | single-file-per-Scheme documents split by `aspect: <xxx>` (root entry `core/scheme.yaml` + volumes `core/schemes/scheme_<aspect>.yaml`) + an in-memory Core index |
| Scope | Builtin / System |
| Status | Finalized (terminal-state convention, rule/rule.md; **2026-11-26 user ruling: ① Scheme is split more finely by `aspect: <xxx>`; ② multiple Schemes in one file are forbidden (except imported Schemes — self-saved authoritative files strictly forbid merging multiple Schemes); ③ changing values and behavior descriptions of an already-supported Scheme requires no code change, but an unsupported Scheme value or a Scheme-contract change must trigger the corresponding code change**) |

## 1. Definition

Scheme is the type and contract registry of everything that "may exist": **object types** (Agent, ServiceDesc, Connector…), **document types** (Goal, Rule, Metrics…, see DocType), **event types**, the **event routing table**, and runtime/context conventions for each aspect. An unregistered type is refused storage by Core, refused routing by Event and refused reference by Agent — the first gate against document-plane rot.

**Fine-grained split by `aspect: <xxx>` (one file, one Scheme)**: to avoid cramming all concepts into one giant file and to make the boundary clear between "change only an aspect's value" vs "change an aspect's code contract", Scheme supports splitting by `spec.aspect` (e.g. `aspect: root` / `kinds` / `docTypes` / `eventTypes` / `dispatch` / `runtime` / `context` / `permission`…):

```yaml
# core/scheme.yaml (root entry, one file one Scheme)
apiVersion: core/v1
kind: Scheme
metadata:
  name: default
  scope: builtin
spec:
  version: core/v1
  aspect: root # aspect identifier: root | kinds | docTypes | eventTypes | dispatch | runtime | context | ...
  imports: [] # optional: references independent single-Scheme files split by aspect (core/schemes/scheme_<aspect>.yaml)
  kinds:
  - {kind: Agent, storage: global/agents/<name>/agent.yaml}
  - {kind: ServiceDesc, storage: systems/<name>/system.yaml}
  - {kind: ServiceInstance,storage: systems/<s>/instances/<name>/instance.yaml}
  - {kind: WorkService, storage: global/workservices/<name>/workservice.yaml}
  - {kind: ConnectorOps, storage: "…/connector-ops/<name>.yaml"}
  - {kind: Workflow, storage: "global/workflows/<name>.yaml | systems/<s>/workflows/<name>.yaml"}
  - {kind: Role, storage: global/roles/<name>.yaml}
  - {kind: Ref, storage: global/refs/<name>.yaml}
  docTypes: # references the registry in doctypes/README.md
  - Goal / Desc / Rule / WorkflowDesign / Metrics / DataDesign /
    DataMetrics / Auth / DeployDesign / CodeDesign /
    ImplDoc / VerifyDoc / DriftReport
  eventTypes:
  - {type: ExternalChanged, source: connector, route: owner-instance-workflow}
  - {type: MetricThreshold, source: metrics, route: owner-instance-workflow}
  - {type: DocApplied, source: core, route: owner-workflow}
  - {type: ApprovalNeeded, source: permission, route: notification/*}
  - {type: HeartbeatLost, source: core, route: parent-agent}
  dispatch: # how events find their handler
  - {on: ExternalChanged, for: workservice/gitlab, dispatch: instances/*/workflows/*}
```

## 2. Boundary

**Is**: data + index. Loaded into memory at Core startup; changes go through Apply.

**Is not**:
- not the Core process;
- does not validate content (validation is done by the permission system against the schema registered in Scheme; Scheme only registers schema references);
- does not produce Events (it is only consulted for routing after an Event has occurred).

## 3. Lifecycle

At bootstrap builtinRoot writes the first version → afterwards only **append and expand** (add new types, add optional fields); breaking changes require a new version number `core/v2` with a v1 compatibility period (consistent with the CRD version strategy). Modifying Scheme itself is Builtin-level admission (human review by default).

## 4. Relationships with other concepts

- DocType is the expanded definition of the `docTypes` section in Scheme (DocType = CRD, Scheme = registration center).
- After an Event occurs, Core routes it by Scheme.dispatch.
- Core self-check at startup: the GVK of every object in the document store must hit Scheme, otherwise startup fails (no wild objects).

## 5. Design rules

1. One type, one registration: two unmerged registration entries for the same capability = unconstitutional (P10).
2. Storage paths are written into the registration entry (which directory an object lands in is decided by Scheme; the instance repo layout.md aligns with it).
3. Type evolution is add-only: deleting fields or changing semantics requires a version bump.
4. The dispatch table must exhaustively declare default routes for every event type; unroutable events go to DeadLetter with an alarm — silent dropping is forbidden.
5. **Route expressions must support predicates beyond equality/sets**: exists / notIn / prefix / regex etc. (v1 at least equality + sets + notIn + exists; syntax evolves with Scheme) — equality/sets alone are insufficient.
6. **spec declares machine-readable semantics (the admission checker's reading convention; R-TYPE: where there is a rule there is a checker)**: `!` prefix or decl suffix `!` = required (incl. subfields, precedent `system: ref!`); `?` = optional; no annotation = not forcibly required but **shape validated when present** (type/enum/nested structure); `a|b` = enum (a segment containing `<placeholder>` = wildcard segment always hits; `…` segment = open marker stripped then judged; segments containing whitespace/`=`/colon = prose judged as a whole); `[]X`/`{…}` recurse; declared values may be quoted strings or real nested maps (WorkService description faces). Unknown fields pass (the admission-side mirror of rule 3's add-only policy); unparseable documents are governed by the storage layer. The checker is workservice `scheme.ValidateDoc`, applied ① as step 3 of apply-engine admission (kind registration → permission → spec structure; cored-bridge.md §2.1) — bad objects are escalated from the authorization surface to a write-entry block. **Application point ② = clean-ingress lint for existing objects (v0.48, docsRoot clean-ingress five gates)**: the checker blocks only the write entry, so existing objects (persisted before the checker or via bypass) passed with zero validation — the read surface `globObjects` silently skipped unparseable documents (bad existing objects invisible in List reads), and shape-violating existing objects passed reads but returned 400 on first edit and could not be restored from the original text (read-lenient/write-strict double-standard split). Clean-ingress lint = workservice `cmd/cored-lint` (`internal/repository.LintGitDocs`): a filesystem glob over all yaml under docsRoot (not through the List read surface), applying the same five gates as the write path per file — path registration (storage template wildcard hits exactly one kind, zero hits = wild object / multiple = ambiguity), parseability (catching what the read surface silently drops), identity consistency (metadata.name/scope vs filename and path-derived scope), spec admission (`ValidateDoc` same gate), credential-source shape (Provider write-surface same gate) + a scheme-mirror drift gate (docsRoot `core/scheme.yaml` consumer mirror compared byte-for-byte with the loaded authority — closing the dual-source drift blind spot). Wrapper = `lint/docsroot-admission.sh` (R-TYPE-2 bidirectional traceability). lint is pure read-only with no write surface.
7. **Fine-grained split by `aspect: <xxx>` and the one-file-one-Scheme iron rule (R-DOC-8, 2026-11-26 user ruling)**:
   - Scheme and TaskScheme may be split by `spec.aspect` into finer aspects (e.g. `kinds` / `docTypes` / `eventTypes` / `dispatch` / `runtime` / `context` / `build` / `verify` / `reconcile`), each aspect tagged independently into the index;
   - **multiple Schemes in one file are forbidden (self-saved authoritative files)**: any `.yaml` file the system saves itself strictly contains **one** Scheme/TaskScheme object (no `---` multi-document concatenation or merged Schemes; checker = `lint/single-scheme.sh`);
   - **import exception**: only when importing from outside is an aggregate file containing multiple Schemes allowed, but **on import/persistence it must be automatically split into one file per Scheme**.
8. **Changing Scheme values needs no code change vs changing the Scheme contract must trigger code changes (R-ENG-4, 2026-11-26 user ruling)**:
   - **no code change (declaration takes effect)**: if existing code drivers and the Scheme contract already support it, changing only **Scheme values or behavior descriptions** (e.g. adjusting route-table values, thresholds, parameters, or composing already-registered ConnectorOps steps in a TaskScheme) takes effect immediately on Apply persistence and **triggers no** code compilation or repo creation;
   - **code change mandatory**: if the required **Scheme value is not supported by existing code** (e.g. a new unimplemented driver op / new enum behavior), or the **Scheme's structural contract itself is modified/extended (`scheme change`)**, the control plane must mark the gap `execution=unbound / scheme-contract-changed` and **automatically trigger the corresponding code-change flow** (generate a code change in `workservice` or the corresponding `connectops-<concept>` repo, build into effect and commit).
- Terminal-state convention: this document shows only final results; change history lives only in git ([rule.md](../rule/rule.md)).

## 6. Feasibility analysis

| Risk | Level | Note | Mitigation |
|---|---|---|---|
| event-routing table grows with scale | ⚠️ low | many system × event-type combinations | default routes + direct routing by type/involved/owner/scope (dispatch table), no per-system enumeration |
| version-evolution complexity | ⚠️ medium | a doc-type revision touches all existing documents | add-only policy + compatibility period + migration executed by Workflow |
| dsh semantic misunderstanding | ⚠️ low | if the original draft's dsh meant something else, redefine | folded into dispatch; awaiting user ruling |

**Conclusion: feasible, a mature pattern (a reprise of CRD registration).**

## 7. Open questions

See open-questions.md#scheme

## 8. Review annotation area

| Marker | Location | Note |
|---|---|---|
| | | |
