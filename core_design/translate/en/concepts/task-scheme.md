---
lang: en
translation_of: "../../../../concepts/task-scheme.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../../concepts/task-scheme.md is authoritative; consult it before relying
  on any wording here.
glossary: ../GLOSSARY.md
---

# TaskScheme — the four-layer execution model (intent → Agent → Scheme → code)

> **Non-authoritative translation** of
> [task-scheme.md](../../../../concepts/task-scheme.md). Terms follow
> [GLOSSARY.md](../GLOSSARY.md).

| Item | Value |
|---|---|
| Kubernetes analogy | a Job/CronJob spec (deterministic steps) — Kubernetes' answer to "long-running systems cannot rely on improvisation" |
| Form | object (`systems/<s>/schemes/<name>.yaml`), one of the builtin Scheme kinds |
| Scope | System or Instance |
| Status | Finalized (terminal-state convention, rule/rule.md) |

## 1. Definition

The default execution hierarchy has four layers: **user intent → Agent → Scheme → code**.

```
intent layer (Goal/command/Event) : say clearly "what is wanted" (documents)
Agent layer : understand intent, route to a Scheme, handle exceptions and escalation (the LLM is only at this layer)
Scheme layer (TaskScheme) : deterministic step graph: trigger→steps→failure policy (declarative, reviewable)
code layer (Connector/Plugin) : idempotent execution (get/plan/apply/verify/undo)
```

Core motivation: **a long-running system absolutely cannot rely on Agent improvisation**. An Agent may "customize a Scheme" (write a TaskScheme document and land it via Apply), but execution always follows the registered Scheme steps + basic scheduling (a configurable scheduling template for common tasks), never Agent improvisation. Convergence risk moves from runtime to review time (a Scheme enters the store through the permission system).

## 2. Boundary

**Is**: a task-level deterministic execution graph; an Instance may customize one (registration via Apply); common tasks have a builtin template library (build/verify/report/sync etc., with configurable parameters).

**Is not**:
- not a workflow engine (no if-else business orchestration, no human-written scripts; the only failure policies are retry/escalate/rollback);
- not a Workflow (a Workflow = reconciliation cadence; a TaskScheme = a single task's execution graph; tasks dispatched by a Workflow land in a TaskScheme for execution);
- not a replacement for an Agent (when no Scheme can be routed to, the Agent falls back + proposes a new Scheme — with the fallback fully traced in a DriftReport).

## 3. Object structure

```yaml
# systems/<s>/schemes/<name>.yaml (strictly one file one TaskScheme, R-DOC-8)
apiVersion: core/v1
kind: TaskScheme
metadata:
  name: build-and-verify
  scope: builtin-developer-system/local-ci
spec:
  aspect: ci-build-verify # fine-grained aspect identifier (build | verify | reconcile | notify | deploy | ...)
  trigger: {events: [ExternalChanged], match: {source: onedev, type: push}}
  steps:
  - {id: checkout, connector: onedev-driver, op: checkout, args: {ref: "{{.branch}}"}, rollback: {policy: never, type: code, description: "read-only checkout; no rollback needed on failure"}}
  - {id: build, connector: dsh, op: exec, args: {host: local, cmd: "./gradlew build"}, rollback: {policy: never, type: code, description: "local build artifacts are in a temp directory; no rollback needed, supports fix-forward rerun"}}
  - {id: gate, connector: dsh, op: exec, args: {cmd: "./gradlew lint test"}, rollback: {policy: never, type: code, description: "read-only verification, no external side effects"}}
  - {id: artifact, connector: oss-driver, op: put, args: {from: build/libs, digest: true}, rollback: {policy: auto, type: code, inverseOp: delete, description: "if a later step fails, code cleans the uploaded unpublished artifact by digest"}}
  - {id: report, connector: onedev-driver, op: build-status, rollback: {policy: optional, type: agent, description: "on status-writeback anomaly the Agent checks the remote PR state and decides whether to supplement a failed status"}}
  params: [branch] # configurable (basic scheduling = template + parameters)
  onFailure:
    retry: 2
    backoff: 30s
    rollbackPolicy: ask # never | auto | ask | by-step (decides whether to trigger rollback of executed steps on whole-graph failure)
    then: escalate
```

## 4. Relationships with other concepts

- Workflow's Dispatch → the Agent selects a Scheme (matched by trigger) → the code layer executes → Verify → Status writeback. The four layers are embedded in the core-workflow pipeline's Plan/Execute phases.
- Scheme (the type registry) registers the TaskScheme Kind; TaskScheme is the "execution surface of the declaration layer".
- **Workflow division of labor**: a Workflow governs phases (the Executing segment), while a TaskScheme governs the step graph inside the Executing segment — steps always run within some Workflow's Executing phase.
- builtin template library: `global/templates/task/` (build/verify/sync/report/install etc.), referenced by Instances with parameters, avoiding a rewrite per system. **Four template operations** (all through Apply + the permission system):
  - **use**: reference a template + parameters (no change to the template body).
  - **adjust**: builtin internal templates have a fixed origin (undeletable) but may be **adjusted** — fork a copy and change the spec (Scheme-style description: parameters, steps and **prompts** = the LLM-injection segments of each generation phase), with the copy managed in its own scope.
  - **import**: import an existing task orchestration from an existing system (an existing CI pipeline/ops-script description), rendered into a TaskScheme spec in the store — bringing stock assets into the template library, the most important expansion channel; import preview = dry-run, and imported items start in observe mode.
  - **delete**: delete a self-created/imported copy (refused when reference count > 0; builtin origin is undeletable).

## 5. Design rules

1. A step may reference only ops of registered ConnectorOps (the step's `connector` field names the ops) — no free shell (dsh's `exec` is also an op, with parameters under an allowlist).
2. Every step is idempotent; the whole graph is re-entrant (a breakpoint = the set of completed steps).
3. A new Scheme entering the store passes the permission system (high-risk ops such as `exec` require human review).
4. Template metadata carries `origin` (builtin/adjusted/imported) and generation-phase prompts (the `prompt` section) — prompts are part of the template and versioned with it.
5. All four template operations (use/adjust/import/delete) pass the permission system; builtin-origin templates are read-only, and adjustment must produce a copy.
6. **one file one Scheme and fine-grained `aspect` (R-DOC-8, 2026-11-26 user ruling)**: every TaskScheme must carry a fine-grained `spec.aspect` identifier (e.g. `build / verify / reconcile / notify / deploy`), and `.yaml` files saved by the system itself **strictly forbid multiple Schemes in one file**; only an `import` of external orchestration may accept a multi-Scheme aggregate input package, which must be automatically split into one file per Scheme on persistence.
7. **Changing Scheme values needs no code change vs unsupported contracts must trigger code changes (R-ENG-4, 2026-11-26 user ruling)**:
   - if orchestration needs only **TaskScheme parameter values, step combinations or behavior descriptions** (the referenced ConnectorOps and `op` are already implemented by existing code), Apply takes effect immediately with **no Go/TS code change or recompilation**;
   - if a TaskScheme references an **`op`/parameter value unsupported by existing code, or modifies the Scheme contract itself**, the system automatically judges `execution=unbound` and **triggers the corresponding `connectops-<concept>` / `workservice` code change, build and commit**.
8. **Rollback must distinguish "whether to roll back + rollback type + rollback document description" (2026-11-26 user ruling)**:
   - on a step or whole-graph failure, **blind one-size-fits-all mechanical rollback is strictly forbidden**; each step may inherit `WorkService.tools` or override in `steps[].rollback` with `{policy, type, description, docRef?, inverseOp?}`, while the whole graph's `onFailure.rollbackPolicy` controls `never | auto | ask | by-step`;
   - **whether to roll back (`policy`)**: `never` (no rollback, preserve the scene for fix-forward, or no side effects), `auto` (automatic rollback), `ask` (**first ask a superior Agent or human whether to roll back**), `optional` (the Agent judges per scene);
   - **rollback type (`type`)**: ① **`irreversible`** (fundamentally unrollbackable: already-sent notifications/physically irreversible actions, no rollback attempt, high-risk permission gate before execution, and after failure follow `description` for post-event notification/remediation); ② **`code`** (code rollback: deterministic code/command/snapshot reversion such as `git revert`, `inverseOp`, SQLite version rollback, executed directly by the code layer); ③ **`agent`** (Agent rollback required: a complex half-done scene, wake the Agent to read the `description`/`docRef` rollback document, check the current state and execute targeted compensation); ④ **`human`** (human rollback required: high-risk production/manual correction, the system suspends and presents the `description`/`docRef` Runbook to a human, resuming after human confirmation);
   - **rollback document description mandatory**: any step requiring rollback (`policy != never` and `type != irreversible`) must write a clear `description` (or a `docRef` pointing at an ImplDoc rollback section); blind rollback without a document description is forbidden.
- Terminal-state convention: this document shows only final results; change history lives only in git ([rule.md](../rule/rule.md)).

## 6. Feasibility analysis

| Risk | Level | Note | Mitigation |
|---|---|---|---|
| insufficient expressive power of template parameters | ⚠️ medium | real builds vary widely | parameters + an overlay section; if insufficient, fork an adjusted copy or write a new Scheme (exactly the design intent: explicit, not improvised) |
| import render distortion | ⚠️ medium | stock orchestration semantics ≠ a deterministic step graph | import preview = dry-run showing the render result; origin=imported starts in observe mode |
| copy proliferation | ⚠️ low | everyone forks templates out of control | reference counts + periodic reconciliation (unreferenced copies flagged for cleanup) |
| blurry Agent fallback boundary | ⚠️ medium | when is an Agent allowed not to follow a Scheme | rule 3: fallback must leave a DriftReport trace and be human-reviewable; N consecutive same-type fallbacks → a Scheme proposal is mandatory |
| data passing between steps | ⚠️ low | artifact paths etc. | v1 uses a local working directory + digest references, no data bus |

**Conclusion: feasible. This is the key mechanism that cages "LLM convergence cannot be guaranteed" (H1) — determinism sinks down, intelligence floats up.**

## 7. Open questions

See open-questions.md#task-scheme

## 8. Review annotation area

| Marker | Location | Note |
|---|---|---|
| | | |
