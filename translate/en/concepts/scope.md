---
lang: en
translation_of: "../../../concepts/scope.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../concepts/scope.md is authoritative; consult it before relying on
  any wording here.
glossary: ../GLOSSARY.md
---

# Scope — four-level scoping and name resolution

> **Non-authoritative translation** of
> [scope.md](../../../concepts/scope.md). Terms follow
> [GLOSSARY.md](../GLOSSARY.md).

| Item | Value |
|---|---|
| Kubernetes analogy | Namespace (+ the cluster-level/namespaced resource dichotomy, expanded into four) |
| Form | enum values of the `metadata.scope` field + resolution rules |
| Scope | itself is the rule |
| Status | Finalized (terminal-state convention, rule/rule.md) |

## 1. Definition

Scope answers "who owns this thing and where to find it". The four levels carry **only ownership and name-resolution semantics** (admission strictness is not an intrinsic attribute of scope; governance tiers are configured by permission-system rules, matchable by scope/origin). **Scope-scoped custom docTypes/workflows/systems are registrable objects** (scope-system.md; a scope's system is exactly one, translation via scheme + raw concepts + core code); isolation is two-tier: soft (session/entry) and hard (directory + scope validation):

| Level | Value | Lives in | Semantics | Example |
|---|---|---|---|---|
| Builtin | `builtin` | `core/`, `systems/builtin/` | **origin marker**: developed in and shipped with core_system (limited to fixed singleton documents) | builtinRoot, Scheme itself |
| Global | `global` | `global/` | globally shared | Agent, ConnectorOps, Workflow, Role, Ref, WorkService |
| System | `<system-name>` | `systems/<name>/` | system-private domain | that system's documents |
| Instance | `<system>/<instance>` | `systems/<s>/instances/<i>/` | instance-private domain | ImplDoc, DriftReport |

> **A system object always lands in the system scope**: a system's (including a builtin system's) scope = the system name, materialized in `systems/<s>/`; `scope: builtin` is only a packaging/origin marker and is not the addressing key of a system object (builtin.md §3, layout.md "path = scope").

## 2. Name resolution (nearest shadowing)

When resolving a name (e.g. `connectors/gitlab-driver`), search outward from the referrer's level and stop at the first hit:

```
Instance → System → Global → Builtin
```

A lower level may shadow a higher one (a system-private Connector overrides a global one of the same name); cross-branch referencing of another system's internal objects is forbidden (to reference it, promote it to Global or go through a Ref).

## 3. Boundary

**Is**: ownership rules + resolution order + admission-tier mapping.

**Is not**:
- not physical isolation (all in one git repo; logical isolation relies on the permission system);
- not a label (a label is free annotative metadata with no selection semantics; Scope is vertical ownership — "which system does this document belong to" uses Scope);
- not the permission model itself (permissions are the P7 union; Scope only decides the default admission tier).

## 4. Lifecycle

Scope is fixed at object creation and cannot change afterwards (changing ownership = delete/recreate + cascade; the directory is the object).

## 5. Relationships with other concepts

- the permission system takes the default admission strategy by scope tier.
- a Ref's "belongs to which System or Global" = a `metadata.scope` value question, declared by the creator by "who depends on it" using nearest scope.
- Builtin is one of the four levels, an origin marker only (builtin.md).

## 6. Design rules

1. scope is immutable; renaming/migration = recreation.
2. nearest shadowing may only **converge** capabilities (a child-domain override must be a more restricted version), never amplify permissions.
3. cross-system dependencies allow only three forms: referencing a Global object, being applied via a proposal, or being pointed to by a Ref.
4. each level's directory structure is fixed by the instance repo's layout.md; the directory is the scope (the filesystem naturally implements resolution paths).
5. **unattached-system resources displayed in two categories in the console **: the console system tree displays resources not attached to any system in two categories by residence, never mixed — **builtin** = shipped with core_system code (rebuildable from code; persisted in an independent sqlite, discardable, isolated from the main-line consistency domain, see event.md rule 21③); **runtime** = documents/objects produced at runtime (main-line persistence). Events are runtime objects and do not enter the tree (event.md rule 21①).
- Terminal-state convention: this document shows only final results; change history lives only in git ([rule.md](../rule/rule.md)).

## 7. Feasibility analysis

| Risk | Level | Note | Mitigation |
|---|---|---|---|
| shadowing causes debugging confusion | ⚠️ low | which level a name hits is unintuitive | all resolution results recorded in audit; `core resolve <name>` debug command |
| logical isolation bypassed via git permissions | ⚠️ medium | someone with repo write access can change any scope | v1 acknowledges this (single repo); the permission system blocks at the Apply layer; multi-repo/submodules deferred |

**Conclusion: feasible. "Directory is scope" makes v1 cost-free.**

## 8. Top-level domain cut (2026-11-29)

The four-level ownership is unchanged; on top of it add `core`/`business`/`shared` top-level domains, with directory = domain+scope, registration surfaces `domains`/`defaultScope`, and domain-default views in the console — **authority: [scope-system.md](scope-system.md) §2** (this document keeps only a pointer).

## 9. Open questions

See open-questions.md#scope

## 10. Review annotation area

| Marker | Location | Note |
|---|---|---|
| | | |
