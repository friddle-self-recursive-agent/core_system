---
lang: en
translation_of: "../../../concepts/user-system.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../concepts/user-system.md is authoritative; consult it before relying
  on any wording here.
glossary: ../GLOSSARY.md
---

# UserSystem — the user system (builtin = single user + token authorization; the ldap/sso evolution brings a full user structure and cache)

> **Non-authoritative translation** of
> [user-system.md](../../../concepts/user-system.md). Terms follow
> [GLOSSARY.md](../GLOSSARY.md).

| Item | Value |
|---|---|
| Kubernetes analogy | no direct analogue (k8s does not manage people); akin to a cloud IAM user directory, but deliberately simplified |
| Form | a builtin service (`systems/builtin/user-system/`) + the Kind `User` (`global/users/<name>.yaml`) |
| Scope | Builtin (the service) / Global (User objects) |
| Status | Finalized (terminal-state convention, rule/rule.md) |

## 1. Definition

**For this builtin there is just one user. Authorization is the current token authorization. That is the builtin.**

- **builtin v0 = a single user + token authorization**: `builtin-user`, one built-in User object (undeletable), with authentication/authorization = env-injected token + session cookie — the token comes from a startup environment variable (deploy-side env injection, never stored); the first request may carry `?token=` in the URL, after which the server writes a session cookie and all later requests authenticate by cookie (SSO mode uses server-side session validation, no bare token in URLs). Zero external dependencies, zero user-management-UI burden.
- **all default agent nodes bind this built-in user**: every default agent (root agent / child agent / a workflow-dispatched headless agent) has execution-subject identity = `builtin-user` (the `Agent.spec.subject` default binding, agent.md); the permission surface still follows the P7 role union — the subject identity is only "in whose name".
- **the full user structure is ldap/sso's business**: multiple users, organization/group structures and a user cache exist **only when ldap/sso is implemented later** — deliberately absent in the builtin phase, no half-finished pre-embedding.
- **one-click install wizard**: the console can **one-click install via a use-session** — an installation-wizard session asks through concrete configuration/installation choices and builds the user system end to end (§6).

## 2. Boundary

**Is**: the built-in single user (identity anchor) + the token-authorization declaration + the role-holding directory (enabled at the ldap/sso stage) + the one-click install wizard (the setup surface).

**Is not**:
- not a multi-user management system (the builtin phase has one user; the full user structure = the ldap/sso stage);
- not an authentication-protocol implementation (v0 only uses env-token + cookie; OIDC/LDAP protocols belong to the ldap/sso evolution);
- not Role mounting (`Role.on` is object↔role; this system is the human↔role directory side);
- not a Provider (a Provider = an external account/key bundle, the machine side);
- does not manage permission semantics (permissions remain the P7 union + permission system).

## 3. Object structure

```yaml
apiVersion: core/v1
kind: User
metadata:
  name: builtin-user
  scope: global
spec:
  display: built-in user
  auth:
    mode: token # v0's only authorization method = the existing token authorization (the gate/dsh token mechanism; a declaration referencing current state, not a new protocol)
  contact: {} # the full contact resolution is enabled only at the ldap/sso stage
  roles: [role/global/admin] # the single user holds the admin role by default (role/global/admin is undeletable, same anti-lockdown as Scheme builtinSet)
status:
  lastSeen: 2026-11-27T09:00:00Z # console login/operation time (audit)
```

On the Scheme side (core/scheme.yaml): `User.builtinSet: [builtin-user]` (undeletable); `spec.auth.mode: token` (extended with an `idp` value at the ldap/sso stage). Multi-user/Group/organization-structure objects are **dormant and not pre-embedded** in the builtin phase — enabled in the ldap/sso landing round.

## 4. Lifecycle

builtin v0: the Igniter loads `builtin-user` (one user, holding at least the admin role) → token authorization (the current mechanism) → no add/edit/delete surface (one user, no such surface). ldap/sso evolution: one-click install wizard (§6) → the full user structure lands → the user cache takes effect → later human changes go through Apply + human review.

## 5. Relationships with other concepts

- **Agent (agent.md §3 spec.subject)**: default agent nodes bind=`builtin-user`; explicit subject overrides are retained and gain real meaning only at the ldap/sso stage.
- **Role.status.holders**: written back by this system (a projection); in the builtin phase holders are always `[builtin-user]`.
- **Notification route**: resolving a role to a human goes through this system's contact — in the builtin phase it always resolves to the built-in user.
- **Interface (interface.md)**: the `user-directory/v1` contract belongs to this builtin system; external providers such as ldap-user-system integrate by implementing that contract with ops (`impl: ops`).
- **Template resolver (workflow.md §9b)**: the source of the one-click wizard's inquiry-ladder mechanism (default/install/import).

## 6. One-click install wizard (use-session one-click installation of the user system) — requirement proposal (2026-11-27)

**Key points from the requirement**: "the UI can one-click install via use-session, then asking along the way about concrete configuration or installation to build the user system."

### 6.1 Interaction form

The console's user-system entry provides a **one-click install** button → clicking it creates a **use-session** (a conversation session attached to a human) and assembles a default-task run of the installation Template (`user-system-install`) → the agent, as wizard host, **asks through** concrete configuration or installation choices (each step with defaults, so pressing Enter all the way works) → each step's answer is applied immediately → all steps complete = the user system is InSync.

```
Console [#/users one-click install] button
  └─→ create a use-session (conversation attached to a human) + a user-system-install Template run
        ├─ Q1 mode selection: builtin single user (default, Enter all the way) | LDAP | SSO (Template resolver asks, three choices, R-UX-1)
        ├─ Q2 (builtin branch) confirm the built-in user and token authorization → apply User(builtin-user) → done
        ├─ Q2 (ldap branch) host/bindDN/bind password/baseDn (the password is asked as a secret reference, never plaintext)
        │     └─ apply Provider(ldap-user-system)+ConnectorOps(connectops-ldap)+User projection switch
        │     └─ connectops-ldap missing/skeleton → one-click "pull out code development" (same as connector.md rule 6) to developer-system
        ├─ Q2 (sso branch) IdP address/clientId/clientSecret → apply WorkService(idp)+Provider
        ├─ Q3 cache policy (ldap/sso branches): TTL/invalidation-event binding (user-cache configuration)
        └─ close: InSync writeback + wizard session archived (SessionLog)
```

### 6.2 Authoritative declaration object

The Template `user-system-install` (`appliesTo: system/user-system`) authoritative YAML lives at `core_system_instance/examples/templates/user-system-install.yaml` — a pure declaration (the asks ladder + defaults + the apply list), with no builtin code; the interpreter drives the use-session conversation per the Template resolver (R-UX-1: only ask what the resolver cannot resolve, always with defaults/examples).

### 6.3 Front-end criteria (acceptance surface in the instance repo acceptance/console/console-ui.md §19.9)

- the one-click button exists and one click = one use-session (not a form screen — human-centered conversation, the same form as the home chat);
- every inquiry carries a default, and "press Enter all the way" completes the builtin branch;
- password-type questions show only the reference name, never echoing plaintext;
- after each step's apply the object is immediately visible (#/tags / object-detail deep links);
- a wizard interruption can be resumed (the Session persists, and re-entry continues the questions).

## 7. Design rules

1. **builtin = single user + token authorization**: one built-in `builtin-user`, `auth.mode: token` referencing the current mechanism; no user add/edit/delete surface.
2. **default agent nodes bind the built-in user** (agent.md spec.subject default=`builtin-user`); explicit overrides are retained and gain real meaning only at the ldap/sso stage.
3. **no pre-embedding of the full user structure**: multiple users/organization/group structures/user caches are all part of the ldap/sso landing round; Group/multiple-User objects are dormant in the builtin phase.
4. **one-click install = a use-session conversation wizard**: no separate form installer; the mechanism = Template resolver asks (layered inquiry + defaults) + the doc-apply pipeline + Provider secret references, all reusing existing concepts, zero new mechanisms.
5. **zero plaintext for passwords/credentials**: credentials collected by the wizard are all landed in Providers as secret references (R-PUB-1 / separation of runtime configuration and real values).
6. **contact stores only references/addresses, not IM credentials** (credentials live in `Provider.auth.secret`).
7. **authority transfer after switching IdP**: the User spec marks `syncedFrom: workservice/<idp>`, and local writes become read-only; the user cache (TTL/invalidation events) is declared with that stage.
- Terminal-state convention: this document shows only final results; change history lives only in git ([rule.md](../rule/rule.md)).

## 8. Feasibility analysis

| Risk | Level | Note | Mitigation |
|---|---|---|---|
| is a single user with token authorization enough | ⚠️ low | core's own use + early external use | the current mechanism is already running live on the deploy machine (gate token); ldap/sso is a pure incremental evolution |
| can the one-click wizard actually be built | ⚠️ low | "use-session asking all the way" has no precedent? | it does: the Template resolver asks (R-UX-1) + the use-session conversation infrastructure (same as the home chat) + the doc-apply pipeline are all ready; the only new surfaces are one Template declaration and one front-end button |
| wizard credential leakage | ⚠️ medium | plaintext pasted into the conversation | rule 5: questions collect only reference names / secrets land on the deploy side; session logs redacted (the same discipline as SessionLog) |
| builtin/ldap dual-authority conflict | ⚠️ low | built-in user vs IdP projection | rule 7: after switching IdP, local read-only + a `syncedFrom` note; both implementations of the `user-directory/v1` contract coexist (interface.md rule 4) |
| user-cache consistency | ⚠️ low (deferred) | only exists at the ldap/sso stage | cache policy (TTL/invalidation events) declared with the Interface contract version in that landing round |

**Conclusion: feasible. The builtin phase is simpler than the previous design (one user + the existing token); the one-click wizard is a pure declaration + a small front-end change, reusing existing concepts throughout (Template asks/use-session/doc apply) with no new mechanisms.**

## 9. Open questions

See open-questions.md#user-system

## 10. Review annotation area

| Marker | Location | Note |
|---|---|---|
| | | |
