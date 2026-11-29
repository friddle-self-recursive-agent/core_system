---
lang: en
translation_of: "../../../../concepts/permission.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../../concepts/permission.md is authoritative; consult it before relying
  on any wording here.
glossary: ../GLOSSARY.md
---

# Permission — the permission system

> **Non-authoritative translation** of
> [permission.md](../../../../concepts/permission.md). Terms follow
> [GLOSSARY.md](../GLOSSARY.md).

| Item | Value |
|---|---|
| Kubernetes analogy | RBAC (Role/RoleBinding/Group) + the permission part of admission |
| Form | Kinds: `Role` (`global/roles/`), `Group` (`global/groups/`); User is provided by user-system (the human↔role holding surface) |
| Scope | Global |
| Status | Finalized (terminal-state convention, rule/rule.md) |

## 1. Definition

The permission system is the sole authorization and admission mechanism (the former "authorization system" concept was deleted). Four backbone points:

1. **permission domains by scope**: global has global permissions (governing global-headed objects and global actions); **system-prefixed objects have system permissions** (objects in each system domain are governed by that system's permissions). Whatever scope an object lands in is the layer of permission that governs it (linked with scope.md).
2. **default `global/admin` holds all permissions** (a builtin role, undeletable and non-downgradable — locking the last door of management).
2a. **builtin minimal login implementation**: by default use **dsh's token** (directly reused under dsh; no separate user-login system is built first, written later); user-system must provide a set of ConnectorOps making login very convenient (authentication protocol implementation: login/me/token exchange). This clause is a minimal starting path, not a permanent form.
2b. **builtinRoot mounts the builtin `global/admin`** (a default built-in binding, unchangeable: not deletable/rebindable/downgradable) — root **has a permission flag and goes through unified permission management**, with no bypass; its "highest permission" comes from that role's authorization surface, not from an identity privilege.
3. **everything binds only to roles**: permissions are granted only to roles; **users bind roles** (user→role), **users bind groups**, and **groups bind roles** (user→group→role). **Neither users nor groups bind permissions directly** — no exception channels.
3b. **objects mount roles** (the former Bind is merged in): `Role.spec.on: [objects]` — which Agent/system has this role mounted; the holder can handle that object (the dual channel with root, semantics unchanged).
4. **Agent permission judgment is not hard-wired**: an Agent's action permissions = the union of its bound roles (ConnectorOps/Ref/Provider/document domains); **who judges is flexible** — it may be agent-autonomous judgment (auto level), a role permission table, or a **superior agent** (parent approval/trimming). **Cross-system**: when system A's agent needs system B's agent to assist or be asked, **B's side judges** (B's agent/role/superior agent, any legitimate judging party) — the requested party holds the judgment authority, and A cannot self-approve.

## 2. Boundary

**Is**: authorization (who may do what in which scope) + the permission and risk part of admission (human-review interception).

**Is not** (the redistribution of the former four responsibilities):
- does not manage structural validation (mandatory sections/enums) → that belongs to Scheme/DocType;
- does not manage consistency validation (owner acyclicity, reference existence) → that belongs to the engine;
- not an approval-flow engine (a human-review action = an ApprovalNeeded event + Notification delivery, with no SLA machinery);
- hard rules (builtinRoot non-deletability etc., three clauses) are **built-in items of this system** (code-level, not relaxable by configuration).

## 3. Object structure

```yaml
apiVersion: core/v1
kind: Role
metadata: {name: devtools-admin, scope: global}
spec:
  on: [agent/ci-repair-agent] # object mounting (the former Bind.role/on merged in)
  permissions:
  - {scope: "systems/developer-system/*", actions: [read, write, approve]}
  - {scope: "ops/onedev-ci", actions: [call]}
---
apiVersion: core/v1
kind: Group
metadata: {name: devtools-team, scope: global}
spec:
  roles: [role/devtools-admin] # a group binds only roles, not permissions
---
# User.spec additions (linked with user-system.md):
# roles: [role/devtools-admin] # user binds role
# groups: [group/devtools-team] # user binds group→role
# builtin: role/global-admin (all permissions, undeletable)
```

## 4. Judgment flow (Agent actions)

```
action request (within this system)
  → judging party (flexible, declared in Agent/Workflow, not hard-wired):
  a. agent-autonomous (autoLevel=auto/all, within the whitelist)
  b. role permission table (lookup: action ∈ role union)
  c. superior agent (parent approval; root is the endpoint)
  → all fail = rejection + audit record; hits the human-review tier = ApprovalNeeded

Machine-readable human-review-tier judgment (first segment, linked with event.md rule 9): **the write-path permission admission is rejected ∧ the rejected object belongs to an authorization-surface-loaded class (kind ∈ Role|Group — objects this system loads into the authoritative snapshot are the authorization surface itself)**. The anchor = rule 5 / P7 "changing a role/binding = changing permissions = a high-sensitivity change (human review)": a write to the authorization surface itself being rejected means some subject is trying to change the permission structure — exactly the tier requiring human awareness/review, so the write-path engine self-produces ApprovalNeeded (source=permission, main-path `notification/*` delivery to the role holder). Two boundaries: **a hard-rule rejection ≠ the human-review tier** (code-level non-relaxable = never approvable, only rejection + audit, no event); **dry-run has zero side effects and produces no event**. The object-class list may expand (User/Provider/builtin scope and other human-review classes as declaration surfaces expand), with the first segment collecting only Role|Group, same source as the loaded surface.

Cross-system (A's agent requests B's agent)
  → A sends a request (proposal/inquiry), **B's side judges** (B's agent/role/superior agent)
  → B's judgment leaves a trace (SessionLog/audit); A has no self-judgment authority
```

## 5. Relationships with other concepts

- User (user system): the human↔role/group holding surface.
- Object mounting: `Role.on` carries "object↔role" mounting; `Role.status.holders` is written back by the user-system projection.
- Scope: the basis for dividing permission domains (global/system).
- Workflow §7's "approval promotion" among the three cross-permission exits — the human-review tier is configured by this system.
- Apply: the admission step of the write path calls this system (permission + human review); structural validation goes separately through Scheme.
- Event publication surface: the `publish` action × the `events` resource domain (concepts/event.md rule 8) — a permission domain separate from object writes (write × object scope), with neither serving as admission for the other.

## 6. Design rules

1. Permissions appear only in `Role.spec`; a permission field appearing in User/Group = validation failure (anti-bypass).
2. `global/admin` has built-in full permissions; no explicit role may copy its non-deletability semantics.
3. The judging party is flexible but **judgment must leave a trace** (who judged, on what basis, when) — flexibility exchanged for auditability.
4. Cross-system judgment authority always lies with the requested party (B's side).
5. Principle P7 (permissions travel with documents) is unchanged: changing a role/binding = changing permissions = a high-sensitivity change (human review).
6. **Permission dual state (2026-11-27 user ruling): direct grant by default + over-privilege dialog**:
   - **direct-grant state by default**: permissions need no control by default — **all permissions are granted directly** (zero approval friction for an agent's daily actions, no per-item blocking);
   - **over-privilege dialog state**: an explicit over-privilege/escalation request **triggers an authorization dialog by default** (built-in default, not dependent on configuration being enabled) — when a tool call declares an escalated permission tier (e.g. `sandbox_permissions: danger-full-access`) with a `justification` reason, it goes through ApprovalNeeded → a console **authorization dialog** (human approval = allow, rejection = recorded), reusing the existing approval gate anchor (the same path as headless inquiries), with a full trace;
   - the two states coexist without contradiction: direct grant is the daily default, the dialog is a **mandatory gate for risk-increasing actions** — when a requester itself declares it is crossing the boundary, it must obtain authorization in person; `justification` is retained with the audit ledger;
   - **spawn side follows the same wording** (2026-11-27 user ruling): the permission tier of a called dsh agent = **explicitly configured** (`default-dsh-agent/v1` contract's spawn-agent parameter `permissionMode`, builtin-connector interfaces/), not implicit full authority from a host script — the default danger-full-access is consistent with the direct-grant state, and overrides/downgrades/escalation declarations are all passed explicitly via contract parameters. **The configuration source is scheme** (`runtime.dshAgent.permissionMode/allowedModes`, 2026-11-27 user ruling: scheme is used as configuration to modify dsh-agent behavior, with zero code change to scheme); priority = `Task.spec.permissionMode` override > scheme default > contract declaration; out-of-whitelist values fall back to the default.
- Terminal-state convention: this document shows only final results; change history lives only in git ([rule.md](../rule/rule.md)).

## 7. Feasibility analysis

| Risk | Level | Note | Mitigation |
|---|---|---|---|
| flexible judgment → unpredictable | ⚠️ medium | the same action gets different conclusions from different judging parties | rule 3 mandatory traces + a declared judging party (written clearly in Agent/Workflow) |
| role explosion | ⚠️ low | one role set per system | role templates (builtin common sets) + group aggregation |
| admin abuse | ⚠️ low | the full-permission backstop abused daily | full audit of admin actions + a lit indicator on the observation surface |

**Conclusion: feasible. A standard RBAC backbone + a flexible judgment layer; complexity is comparable to the former authorization system but the boundaries are cleaner.**

## 8. Open questions

See open-questions.md#permission

## 9. Review annotation area

| Marker | Location | Note |
|---|---|---|
| | | |
