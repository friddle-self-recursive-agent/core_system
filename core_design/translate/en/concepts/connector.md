---
lang: en
translation_of: "../../../../concepts/connector.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../../concepts/connector.md is authoritative; consult it before relying
  on any wording here.
glossary: ../GLOSSARY.md
---

# ConnectorOps — the tool-invocation surface (mounted for use)

> **Non-authoritative translation** of
> [connector.md](../../../../concepts/connector.md). Terms follow
> [GLOSSARY.md](../GLOSSARY.md).

| Item | Value |
|---|---|
| Kubernetes analogy | an installed command-line entry point (the point of tool use) |
| Form | `global\|systems/<s>/…/connector-ops/<name>.yaml` |
| Scope | Global / System / Instance |
| Status | Finalized (terminal-state convention, rule/rule.md) |

## 1. Definition

ConnectorOps is the **direct way of invoking tools / provided capabilities**: it mounts a WorkService's tools somewhere (global/system/instance) for an Agent to call. **Agents mount ConnectorOps by default**; use requires permission (role union, P7).

All descriptive content — type/code binding/download location/llmPrompt — lives in **WorkService** (the connector face and tools face of the six-faced body, concepts/workservice.md); Ops is only responsible for "this one mount": which WorkService it points to, what environment is configured, which ops are exposed and which Workflow is bound.

## 2. Boundary

**Is**: the mount-and-use surface (workserviceRef + environment + op subset + Workflow binding). Each ServiceInstance may self-implement its own Ops (nearby shadowing).

**Is not**: not type registration (that is the WorkService.connector face); not tool description (that is the WorkService.tools face); does not make business judgments; has no complex lifecycle (it is just a binding).

## 3. Object structure

```yaml
apiVersion: core/v1
kind: ConnectorOps
metadata:
  name: onedev-ci
  scope: builtin-developer-system/local-ci
spec:
  workservice: onedev # points at the WorkService (formerly the provider field)
  workflow: default-task # phase constraint (default)
  trustLevel: trusted # internal default trusted; external systems explicitly set external (or inherit auth.provider's trustLevel)
  config: {endpointRef: ref/onedev-endpoint} # logical declaration
  auth: {provider: provider/onedev-robot} # account goes through Provider
  ops: [checkout, build-status, gate-status, verify] # subset of provided capabilities
---
# Notification-class Ops (the default notification mounting surface for default user-system Events, event.md rule 7):
apiVersion: core/v1
kind: ConnectorOps
metadata:
  name: notify-send-email
  scope: global # default user-system global mount (notification channel does not belong to a single system)
spec:
  workservice: notify # notification WorkService (implementation = common_connector notify OpsConnector, contract = connectors package OpsConnector five methods)
  workflow: default-task
  config: {} # recipient list is on the Provider configuration surface (provider/email-notify config.to)
  auth: {provider: provider/email-notify} # account goes through Provider (secret-reference value retrieval)
  ops: [notify, send-email] # ⊆ notify WorkService.tools (lint)
```

## 4. Lifecycle

Minimal (unchanged): bind → use → delete. No concept-level liveness/drift/finalizer mechanisms.

## 5. Relationships with other concepts

- upstream: WorkService (description source); Provider (account); Workflow (phase).
- downstream: `Agent.connectorOps`, `TaskScheme.steps.connector` both reference Ops.
- Skill (concepts/skill.md): the use site of Ops is cached as a skill.
- **Workflow default binding**: every workflow by default binds a same-named ConnectorOps (`spec.connector` may override it); ConnectorOps is the workflow node's **flow-implementation surface** — internally it may call Service operations, wake Agents, or nest other ConnectorOps; implementation writing begins with the `apply-workflow` agent on apply (code-ized, not runtime improvisation); the engine only handles phases/brakes/accounting.

## 6. Design rules

1. workservice is mandatory and must already be registered (the six-faced body has at least connector or tools non-empty).
2. the ops subset ⊆ the op set declared in WorkService.tools (lint).
3. use requires permission (role union + permission system, P7).
4. **rollback type, policy and document description (2026-11-26 user ruling)**: tools with `rollback.type: irreversible` (or `undo: none`, fundamentally unrollbackable), declared in `WorkService.tools`, require human review on every call; tools needing rollback must distinguish **whether to roll back** and **code rollback / Agent rollback / human rollback** via `rollback: {policy: never|auto|ask|optional, type: irreversible|code|agent|human, description, docRef?}`, with a clear rollback-document description (see workservice.md rule 8, task-scheme.md rule 8).
- Terminal-state convention: this document shows only final results; change history lives only in git ([rule.md](../rule/rule.md)).
6. **ConnectorOps = node flow-implementation surface (not a trigger)**: triggers/phases/brakes/accounting belong to the Workflow engine; node content and inter-node flow belong to the bound ConnectorOps (Service calls / Agent wake-up / nesting other ConnectorOps). Naming convention: default = same name as `<workflow>`; an empty binding or unimplemented ops makes `execution=unbound` visible on the decision surface (gap not silent).
7. **Code ownership and lifecycle (R-ENG-3)**: ConnectorOps code always belongs to a git repo managed by **deploy-system**, named after the small concept `connectops-<concept>` (e.g. connectops-chrome / connectops-dsh / connectops-opencode / connectops-gh); lifecycle = declaration (docs) → repo code → **build into effect** → runtime; **every change must be committed** (overrides too) — no runtime code changes; not built into effect = not referenceable at runtime (`execution=unbound` visible).
8. **`connectops-context` (context index/affinity/invalidation/prewarming)**: the code-carrying capability for context retrieval belongs to deploy-system's `connectops-context` repo (R-ENG-3 same lifecycle: declaration → code → build into effect → runtime; every change must be committed). Op set: `index` (incremental/full DocIndex build), `affinity` (tag affinity matrix recompute, scheduled), `invalidate` (proactively invalidate chunk/pack caches on document changes), `prewarm` (L0/L1 resident summary prewarming), `evaluate` (hit-rate regression, factor suggestions only, no auto-apply). Two scheduling entries share one code path: cored built-in scheduling (flag off by default) or a deploy-side timer calling the CLI; factors and budgets come from the ContextPolicy object (effective via apply), not hard-coded.
9. **`connectops-code-audit` (code-level rule auditing)**: `mode: code` rules are uniformly audited by this ConnectorOps (R-TYPE-3): a Rule entry → scheme `runtime.ruleChecks` (ruleId→checker/params/severity) → the `connectops-code-audit` repo (deploy-system, R-ENG-3 lifecycle) executes. Op set: `check` (audit a repo/worktree by ruleId/targets, returning findings: ruleId/file/line/severity/message/evidence{ref,hash}), `verify` (check + aggregation, producing a VerifyDoc fragment). Read-only, idempotent, no commit, no Apply; an unregistered/unimplemented code rule = unbound error, never silently skipped. Findings go into VerifyDoc/DriftReport/Report; `error` blocks Deploy; `warn` is recorded. `mode: agent` rules do not use this implementation — the Verify node hands the original rule text (`ref`+hash) + diff to an agent for verification (see rule-verification.md).
10. **Internal-trust default and external-system `trustLevel` field (2026-11-26 user ruling)**: internal systems are trusted by default (`spec.trustLevel: trusted` by default, inheriting `auth.provider`'s `trustLevel` when not explicitly declared); ConnectorOps interfacing with uncontrollable external systems add `spec.trustLevel: external`. When a Workflow calls a `trustLevel: external` ConnectorOps to obtain external content, a **Workflow-level configurable `trustGate` (`mode: code | agent`)** has code or an Agent judge the content first before allowing it through.
11. **Ops dual channels: cli and http (2026-11-27 user ruling)**: all Ops (ConnectorOps/WorkService.tools) by default **support both cli and http invocation modes** (`spec.mode: cli | http | both`, default `both` — same op semantics, same implementation, two transport channels):
    - **cli mode**: via local command-line tools (`gh`, `dsh`, `kubectl`, `ldap-utils`…); core_agent defaults to cli;
    - **http mode**: via web/REST (`http_ai`, GitHub API, LDAP REST gateway, k8s API…); the deploy side later hands it to the k8s system, defaulting to http;
    - implementation = one op dispatcher + two transports (cliTransport / httpTransport); the declaration surface changes only `mode` to switch channels, **zero code coupling** (there are many inter-process playbooks: same-machine cli, cross-machine http, mesh sidecar — all decided by configuration).
12. **builtin vs external-repo boundary (R-ENG-3 landing wording, 2026-11-27 user ruling)**: drivers **compiled with the engine** in the core body are part of core body code (`core_system_workservice/connectors/`: gitfs/dsh/codeaudit — this is the specialness of builtin); **everything else gets a gh repo** `connectops-<concept>` (e.g. `connectops-gh`), with **definitions (WorkService/ConnectorOps YAML objects) and implementation code in the same repo** (`objects/` = declarations, `<pkg>/` = code), lifecycle = declaration → repo code → build into effect → runtime; anything using github capabilities creates `connectops-gh` via gh (issue triage, release, workflow dispatch all through gh).
13. **External access to builtin contracts = implement with ops (2026-11-27 user ruling, concepts/interface.md)**: a builtin system creates an Interface contract (`systems/builtin/<s>/interfaces/`, scheme-versioned); core_system calls a builtin directly through the interface (in-process); integrating ldap/others later **only requires implementing that contract with ops** (the ConnectorOps/WorkService.tools op set ⊇ the contract op set) + one `provides` annotation (`impl: ops`). **Direct ServiceWork calls between systems are those systems' own business, unrelated to this project** — the corresponding interface-authorization documents are written in each system's own repo; this project makes no agreement and does not govern them.

## 7. Feasibility analysis

| Risk | Level | Note | Mitigation |
|---|---|---|---|
| Ops and WorkService.tools description drift | ⚠️ low | tool changes leave a dangling subset | rule 2 lint + WorkService changes trigger related Workflow reconciliation |

**Conclusion: feasible. Responsibilities are thinner than in the previous design (all descriptions live in WorkService), and the risk is smaller.**

## 8. Open questions

See open-questions.md#connector

## 9. Review annotation area

| Marker | Location | Note |
|---|---|---|
| | | |
