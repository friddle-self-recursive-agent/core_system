---
lang: en
translation_of: "../../../../concepts/builtin.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../../concepts/builtin.md is authoritative; consult it before relying on
  any wording here.
glossary: ../GLOSSARY.md
---

# Builtin — the origin marker (developed and shipped with core_system)

> **Non-authoritative translation** of
> [builtin.md](../../../../concepts/builtin.md). Terms follow
> [GLOSSARY.md](../GLOSSARY.md).

| Item | Value |
|---|---|
| Kubernetes analogy | kube-system (only analogous to "shipped with the system"; carries no privileged semantics) |
| Form | a marker: `scope: builtin` (residence) + the origin meaning "originally developed by the core_system system" |
| Status | Finalized (terminal-state convention, rule/rule.md) |

## 1. Definition

Builtin marks **"this was originally developed by the core_system system"** — nothing more. Concretely: the object is developed together with the core_system code repo and shipped with the default code — e.g. the default code carries the most basic `builtin_developer_system`, `builtin_deploy_system`, `builtin_storage_system`, as well as SelfRecursiveCore, builtin-connector and builtin-user-system.

Builtin content is the **most basic loop-invocation code**: the minimal built-in invocation implementation necessary to use a base (e.g. the agent dsh). They are not permanently exclusive: in the future they can be **replaced by complex real systems** — after the install service installs a mature system (e.g. developer-system replaced by an onedev implementation), the corresponding builtin item steps down to a replaceable default implementation (see §4).

It **carries no requirements on Scheme/Service** (nothing about "how every Scheme/Service must be"). Mandatory document types, required levels and admission strictness are things **Scheme (DocType registration) and each Service emphasize themselves**, not intrinsic attributes of the Builtin concept.

## 2. Boundary

**Is**: the origin marker + residence convention (the `core/` and `systems/builtin/` directories) + the default implementation of basic loop-invocation code.

**Is not** (early wrong design, deleted):
- does not carry mandatory document types (required levels belong to DocType registration and each Service's own declaration, doctypes/README.md §3);
- does not carry admission tiers (governance tiers are a permission-system rule matter, configurable by matching origin/scope);
- there is no managed "Builtin members" set (only the fact of "what ships with the code");
- not permissions (origin is unrelated to permissions; permissions remain the P7 union + permission system).

**The only relevant hard rule**: builtinRoot cannot be deleted — this is a permission-system hard rule protecting a specific critical object, not a class-level rule of the Builtin class.

## 3. Structure

```yaml
# No independent object. Expression:
metadata:
  scope: builtin # residence (core/ or systems/builtin/) — limited to fixed singleton documents packaged with the code (e.g. Scheme itself core/scheme.yaml)
  labels:
    core/origin: builtin # origin marker (the permission system may match governance rules on this, optional)
```

**System objects do not land in builtin scope**: a system's scope is always the system name (`systems/<s>/` means `<s>`, layout.md "path = scope"), builtin systems included — `scope: builtin` is not the addressing key of a system object. A builtin system's "built-in" is expressed by the **code-repo packaging layout + the `core/origin: builtin` label**; materialization in the document store (seed/install) always lands by system scope (`systems/<s>/`, frontmatter `scope: <s>`).

## 4. Lifecycle

An object is born with the core_system code repo (builtin systems = code and connector built in, in the workservice repo) → upgrades ride with code releases (document-side changes still go through Apply) → **may be replaced by an installed complex real system**: after the install service installs a mature system, the builtin item of the same capability degrades to a default/fallback implementation, with its fate handled by each Service's own declaration → whether a system later merged into the core_system code repo is marked builtin is a naming/governance convention (open-questions).

## 5. Relationships with other concepts

- Scope (concepts/scope.md): builtin is one of the four scopes, but has **only ownership and name-resolution semantics, no strictness semantics**; system objects (including builtin systems) always land in the system scope, see scope.md §1 system-object exception.
- DocType/Service: mandatory document levels are declared by themselves.
- Permission system: it is fine to configure human review for "built-in things" — just write a rule matching `core/origin: builtin` — a configuration-layer matter.
- List of objects of builtin origin: self-recursive-core, the developer/deploy/storage three systems, builtin-connector, builtin-user-system, builtinRoot, Scheme itself.

## 6. Design rules

1. Builtin answers only "where it came from" (developed in and shipped with core_system), never "how it must be".
2. Any design binding requirements (mandatory documents/human review/member approval) onto the Builtin concept is unconstitutional (this document is the counter-example).
3. The origin marker is expressed doubly by scope + label: scope governs where it lives, label is for permission-system matching.
4. builtinRoot's non-deletability is an independent hard rule (protecting a critical object), not generalized into a class rule.
- Terminal-state convention: this document shows only final results; change history lives only in git ([rule.md](../rule/rule.md)).

## 7. Feasibility analysis

| Risk | Level | Note | Mitigation |
|---|---|---|---|
| blurry origin boundary | ⚠️ low | whether a later-merged repo system counts as builtin | listed in open-questions; suggested criterion = whether it ships with default code releases |
| governance config has nowhere to live | ⚠️ low | scenarios previously hard-managed by builtin | permission-system rules configured by origin label (equivalent capability, different mechanism) |

**Conclusion: feasible. The concept got simpler, and the removed governance semantics all have correct homes in the permission system / DocType / Service layers.**

## 8. Open questions

See open-questions.md#builtin

## 9. Review annotation area

| Marker | Location | Note |
|---|---|---|
| | | |
