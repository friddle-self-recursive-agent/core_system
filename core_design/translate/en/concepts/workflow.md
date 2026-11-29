---
lang: en
translation_of: "../../../../concepts/workflow.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../../concepts/workflow.md is authoritative; consult it before relying on
  any wording here.
glossary: ../GLOSSARY.md
---

# Workflow — the loop itself (trigger rules → event triage → handling → document regression)

> **Non-authoritative translation** of
> [workflow.md](../../../../concepts/workflow.md). Terms follow
> [GLOSSARY.md](../GLOSSARY.md).

| Item | Value |
|---|---|
| Kubernetes analogy | a Controller/Reconciler (trigger + reconcile + brakes) combined with a Pod phase machine |
| Form | object: `global/workflows/` (builtin) and `systems/<s>/workflows/<name>.yaml` (system-defined) |
| Scope | Global (builtin) / System |
| Status | Finalized (terminal-state convention, rule/rule.md) |

## 1. Definition

Workflow is the **complete loop process**: **trigger rules → event triage → event handling (phase state machine) → document regression**. In one line: **a Workflow is a rule** — it declares "when to look, what to look at, how to handle it, how to regress"; the engine executes according to the rule and takes no action beyond it.

A Workflow can be **enabled/disabled as a whole** (`spec.enabled`, toggled via Apply): disabling means the rule no longer triggers or consumes, while completed rounds and regression records are retained. **Which services are involved, how they are involved and which LLM is used are all declared in the Workflow configuration** (`spec.services` / `spec.llm`) — changing the LLM or the service set is a config change, not a code change.

**A Workflow is a platform object, not merely an internal mechanism**: editable (spec = document, modified via Apply, every step adjustable), displayable (flow diagram/events/flow/data flow, see console), editable and manageable by third parties (import/clone/trigger settings, all through Apply + the permission system), start/stoppable (`spec.enabled`). **developer_system is one kind of workflow instance**; there is no separate loop Kind.

### Core builtin workflow bases: `core-system-developer-loop` and `default-task` (2026-11-27 user ruling)

> **Core rulings**:
> 1. **Two builtin bases (`core-system-developer-loop` + `default-task`); all other redundant builtin workflows deleted**:
>    - **`core-system-developer-loop`**: the trunk workflow managing self-iteration and the R&D/release closed loop (shipped disabled by default `spec.enabled: false`, undeletable `undeletable: true`; 2026-11-27 user ruling: node topology **can be added/removed in the front end** — `immutableNodes: false`, adding nodes / removing acceptance nodes goes through draft→apply).
>    - **`default-task`**: the builtin general task phase state machine (`Idle → Analyzing → Planning → AwaitingApproval → Executing → Verifying → Reporting`), for single tasks and Agent Session execution, where `session` / `agent` nodes may reference corresponding `global` rules via `globalRuleRefs` (e.g. `rule/rule_eng`, `rule/rule_doc`, `rule/rule_ux`, `rule/rule_ctx`, `rule/rule_pub`).
>    - all other historical names (`core-workflow`, `bug-lifecycle`, `bug-workflow`, `dev-delivery`, `apply-workflow`, `simple-shot`, `watch-only`) retire into `core/scheme.yaml`'s `runtime.workflows.aliases` for Scheme Adapter compatibility mapping, no longer existing as independent builtin workflows.
> 2. **Shipped disabled by default (`spec.enabled: false`)**: `core-system-developer-loop` is explicitly enabled (`enabled: true`) in `core_system`'s own instance because it needs self-iteration, while in **business-instance** and other externally delivered projects it is **off by default** — it is enabled on demand only after selecting/configuring the bound `developer-system` and `deploy-system` via `systemBindings` (`default` default open-source habits / `install` template install / `import` import an external system, asking layer by layer).
> 3. **Undeletable, but trunk nodes can be added/removed in the front end, and all node parameters and environment bindings are configurable in Scheme/documents and the front end** (`undeletable: true`, `immutableNodes: false` — 2026-11-27 user ruling "what if I want to add a node or remove an acceptance node?"): configuration sinks into `scheme.yaml`'s `adapters` and the Workflow document object layer, no longer modifying Go code.
> 4. **Multi-node and multi-entry triggering + temporary `BugDoc` runtime closed loop (triggerable without changing the design, with the last step deleting `BugDoc` and writing back `InSync`)**:
>    - not only can the full loop be triggered from the first node (listening to logs/Events), when a **user modifies design documents via conversation/console** or **finds a Bug (without modifying design documents) produces/submits a temporary `BugDoc`** triggering `DocApplied`, entry is direct at node 4 **`doc-apply` (`Planning`)**, following the same downstream chain (`doc-apply → developer-system → verify → deploy-system → report-archive`).
>    - after the whole flow is done and released, the last step of the workflow summary, **`report-archive` (`Reporting`)**, automatically **deletes the temporary `BugDoc`** (calling `DELETE /v1/objects/...` emitting `DocDeleted`) and sets the target `ServiceInstance` status back to **`InSync`** (zeroing drift).
>    - **`BugDoc` is a runtime document (`category: runtime, exportDefault: false`), not exported by default**: document export is a **separate DB configuration item** (`docs_export_config` table + `GET/PUT /v1/docs-export/config`, seeded by `scheme.yaml`'s `docTypes[].exportDefault`; type judgments are never hard-coded in Go code).
> 5. **Default `OpenAIProvider` click-to-configure + model-IQ tiering mapped per task / per `ConnectorOps`**:
>    - all `session`, `connectOps`, `workflow` nodes are associated with a default Provider (`openai-default`); clicking any Provider badge in the console opens an **`OpenAIProvider` configuration drawer** (account/secret reference, base URL `baseUrl`, available model list and task-model mapping).
>    - different model tiers can be configured by task type and per `ConnectorOps`/node: **repetitive tasks / log cleaning and collection use a low-IQ lightweight model (`tier: low`)**, routine R&D tasks use a standard model (`tier: standard`), **design tasks / complex root-cause diagnosis / Agent review use a high-IQ reasoning model (`tier: high`)**; the mapping is freely editable in the UI.

```
【Entry 1: runtime logs / Event trigger / scheduled collection】
  ① log-event (Idle: listen to log Events + log filtering + ConnectorOps collects specified logs; if ConnectorOps is missing, a code-development task can be pulled out)
    ↓
  ② agent-judge (Analyzing: Agent decides whether it is worth fixing / produces a fix plan or temporary BugDoc; noise is ignored straight to Reporting)
    ↓
  ③ approval-gate (AwaitingApproval: approval / Agent automatic judgment — human manual | agent rule-based auto | auto fully automatic)
    ↓
【Entry 2: user conversation or editor modifies documents → DocApplied directly enters this node】
  ④ doc-apply (Planning: document persist Apply / convergence point — document already modified skips the first 3 steps straight to R&D implementation)
    ↓
  ⑤ developer-system (Executing: call the bound developer-system to land code; missing ConnectorOps also pulled into code-development editing here)
    ↓
  ⑥ verify (Verifying: acceptance — configurable how to verify code|agent|human|both plus a custom condition checklist)
    ↓
  ⑦ deploy-system (Deploying → Reporting: call the bound deploy-system to release → clean temporary BugDoc + document/memory regression convergence)
```

**Standard 7-node mapping to engine phase vocabulary of `core-system-developer-loop`** (the `global/workflows/core-system-developer-loop.yaml` document object and `scheme.yaml` share the same source):

| # | Node ID (`name`) | Engine phase (`phase`) | Node title (`title`) | Trigger entry (`entryEvents`) | Scheme Adapter and configurable capabilities |
|---|---|---|---|---|---|
| 1 | `log-event` | `Idle` | listen to logs and Events | `BugReport`, `MetricThreshold`, `ExternalChanged`, `ReconcileTick`, `LoopRequested` + `timer` | **`logSource` Adapter**: configure listened event types, minimum level (`minLevel`), service/keyword filters, scheduled inspection period, and the **`ConnectorOps` that collects specified logs** (if that `ConnectorOps` is missing or in `skeleton` state, after fixing the workflow a code-development task is pulled out to implement/edit it) |
| 2 | `agent-judge` | `Analyzing` | Agent judgment | — (advanced by node 1) | **`agentJudge` Adapter**: configure judgment criteria (`criteria`, e.g. whether a runtime bug is worth fixing), LLM model and branch outputs (`worth_fixing` enters approval; `ignore` goes straight to `Reporting`) |
| 3 | `approval-gate` | `AwaitingApproval` | approval / automatic approval | — (advanced by node 2) | **`approvalGate` Adapter**: front end and document can directly edit/switch `mode: human \| agent \| auto`; `agent` mode judges approval by `autoCriteria` and `maxRiskLevel`, falling back to human approval for high risk |
| 4 | `doc-apply` | `Planning` | Doc Apply (document-change convergence point) | **`DocApplied` (second entry: conversation/manual document change enters directly)** | **`docApplyEntry` Adapter**: both receives document persistence after prior approval and acts as a **multi-entry cut-in point** — when a user conversation changes a document and triggers `DocApplied`, skip the first 3 steps and enter directly at this node into `developer-system` |
| 5 | `developer-system` | `Executing` | developer-system (code development) | — (advanced by node 4) | **`systemBinding` Adapter (`developerSystem`)**: first `requires/select` bind `developer-system`, asking layer by layer by `default` (default open-source habits: `agent/<name>` branch, `worktrees/<repo>/<slug>`, `tmp/`, ≤800 lines per file) / `install` (template install) / `import` (import an existing system); supports pulling out code development and editing for missing `ConnectorOps` |
| 6 | `verify` | `Verifying` | verify | — (advanced by node 5) | **`verification` Adapter**: configurable how to verify (`mode: both \| code \| agent \| human`), bind `connectops-code-audit`, freely add/remove/edit the condition checklist (`conditions[]`) and failure policy (`onFail: retry-develop \| block \| ask`) |
| 7 | `deploy-system` | `Deploying` → `Reporting` | deploy-system (release and regression) | — (advanced by node 6) | **`systemBinding` Adapter (`deploySystem`)**: `requires/select` bind `deploy-system` (`default \| install \| import` asked layer by layer), target environments `envs`, production confirmation gate; on completion enters `Reporting` to delete the temporary `BugDoc` and archive `DriftReport`/`SessionLog` |

> **Positive phase sequence and sidecar states are strictly separate tracks (fixing the `Reporting --advance--> Failed` defect)**:
> - `spec.phases` **declares only the positive business step order**; the exceptional terminal state **`Failed`** and suspended state **`Paused`** are **sidecar states** and are forbidden from being listed at the linear end of `spec.phases`. By default the materialized adjacent `advance` edges stop at the last positive step (`Reporting` completion lands a single run in the normal closed state **`converged`**, and the Workflow itself keeps listening for the next trigger per P5 — it is never allowed to auto-`advance` from `Reporting` into `Failed`).
> - `Failed` / `Paused` are reachable only via explicit sidecar edges (e.g. `ApprovalRejected → Failed`, `StepFailed → Failed`, `Escalate → Paused`).
> - **single-run status closed set**: `triggered | running | suspended | converged | failed | canceled`; **the static transition rule table (`transitions`) and the runtime actual trace (`history: [{from, to, on, at, sessionId?, actor?}]`) must be separate** — the UI node graph marks actually traversed real nodes green by `history`, must not mis-mark all nodes before a failure green by array index, and must not display the static `transitions` as an event timeline.

### 1.1 Cross-project reuse and layer-by-layer inquiry binding (`core-system` vs external projects such as business instances)

`core-system-developer-loop` serves two scenarios at once, differentiated entirely through **Scheme Adapter + document configuration**, with zero code branches:

1. **`core-system`'s own instance**:
   - explicitly set `enabled: true` in `global/workflows/core-system-developer-loop.yaml` to directly govern `core-system`'s self-iteration;
   - `systemBindings.developerSystem.resolution = default` (follow this project's default open-source conventions: `agent/<name>` branch, `worktrees/<repo>/<slug>` isolation, ≤800 lines per file, temp files in `tmp/`);
   - `systemBindings.deploySystem.resolution = default` (default release to host and submodule chain).
2. **business-instance and other external project instances, or custom business Workflows (e.g. monitoring `bi-system` runtime bugs for auto-fix and release)**:
   - shipped `enabled: false` (do not auto-start core self-iteration);
   - when enabling or configuring, first `requires`/`select` the corresponding `developer-system` and `deploy-system`, and the system asks layer by layer via the Template `resolver -> asks` mechanism:
     - **`default`**: use the system's built-in default R&D/deploy channels and open-source repository conventions;
     - **`install`**: if the target environment has not installed `developer-system` (e.g. OneDev) or `deploy-system`, automatically descend into the corresponding `Template` (`appliesTo: servicedesc / workservice`) to ask for ports, storage, credentials and execute installation/adoption;
     - **`import`**: import an external existing code repo/CI-CD/deploy service as a `WorkService` + `ConnectorOps` and bind it to this workflow node.

### 1.2 Workflow landing and pulling out code development for missing `ConnectorOps` (`apply-workflow`)

- When a user configures a log-collection/filtering or business-interaction `ConnectorOps` (e.g. `connectops-bi-log-collector`) in `core-system-developer-loop` (or a custom business workflow) and that `ConnectorOps` does not yet exist or is only in `workflow-bind` skeleton state (`skeleton: true`):
  - after the Workflow definition is saved (`Apply`), **a code-development task for that `ConnectorOps` can be pulled out directly** (generate the `ConnectorOps` declaration skeleton and dispatch to the `developer-system` / `apply-workflow` agent to fetch the code repo for development and editing);
  - after development passes the `verify` node (`connectops-code-audit` + tests), `deploy-system` builds it into effect.
  - **self-update declaration surface (issue #41, 2026-11-29)**: the swap action of `deploy-system` is declared on the deploy side as a seven-step sequence — `pull --ff-only → build (with -ldflags commit stamp) → md5 comparison → swap (.bak archive + atomic mv in the same directory) → restart → probe (presence + version readback + optional HTTP) → audit trail`; the reference implementation is workservice `deploy/selfupdate_core.sh`, dry-run by default, restart only with an explicit deploy-side switch, never executed on design/unit-test machines. Three idempotency/debounce layers = version alignment skips build / identical md5 skips swap / flock + debounce window skips repeated calls; if any step is absent, one may not claim "deployed". The CLI is a read-only audit projection, adding no write path ([cli.md](cli.md) §11). The instance sample `gh-issue-trigger`'s `deploy-system` node keeps this declaration anchor; actual execution is by the bound deploy-system service.

### 1.3 Execution model: three execution-unit word forms connectops/agent/service (2026-11-27 user ruling), gate = control node, default binding of ConnectorOps, apply means implementation

- **Every node (phase/step) = one execution unit, with three word forms** (2026-11-27 user ruling "execution units should be connectOps/agent/service"; the old `session` word form is retired — the original session node is merged into agent/service by semantics):
  - **connectops**: deterministic glue-operator calls (log collection/filtering, code audit `connectops-code-audit`, release `release-publish`, etc.) — no judgment, execute per declaration. **Execution carrier = real op invocation (2026-11-28 user ruling "git commit isn't a feature. Delete the feature. Make it a workflow node, i.e. gh-release includes git push/release [scheme call]" — connectops changes from declared-deferred to a real path)**: when a run advances to a unit=connectops node, the engine **suspends at that node** (`suspendWhy=connectops`, history row `on=connectops-run`) and looks up the ops connector registry `Invoke` by the node's declared `connector`+`op` (params = static values declared in the node ∪ repo/number derived from `run.Involved` provenance — declared values take priority); on completion the receipt **continues directly** (on=`connectops-resume`, Note = result summary; on failure on=`connectops-error` leaving it suspended — gaps are visible, not silent; service failures follow the same pattern). Assembly gate = env `CORE_SYSTEM_CONNECTOPS_RUN=on` (absent = zero-flip semantics, connectops nodes still advance by pure table lookup); debug surface `POST /v1/connectops/{name}/{op}` is same-source. **Release node word form (linked to the R-DOC-7 revision)**: the gh-release node declares `connector: connectops-docs, op: release-publish` (a composite release op = ① docs git push ② delegate `connectops-gh` release-create — zero duplication of gh-domain logic; if `params.tag` is undeclared, release is skipped with an explicit note rather than faked), docs git export/push rides along with the release node and is not a resident feature.
  - **judgment branch (2026-11-28 user ruling "every fix doesn't necessarily require a tag release. By default a large-scale feature fix is completed, default one more per day, after judge judgment, then build here can directly release. Skip this step — workflow can support such a branch")**: the migration table declares **judgment edges** (`on: <judgment word>`, e.g. `release`/`skip-release` — coexisting with advance edges, advance = default path); **completion receipts carry the judgment word back** via three channels: ① service session conclusion's last line `[decision:word]` marker (host service-session parses and returns it with ServiceSessionCompleted) ② connectops op result JSON `decision` field (extracted by the ops bridge) ③ injection surface `POST /v1/events` `decision` field (human/external judgment). On resume, look up (current phase, judgment word): **hit = immediately follow the judgment edge** (the migration row's on=judgment word is reconcilable; if the landing is an execution-unit node, the same suspend-dispatch surface applies), miss = mechanical advance fallback (default path unchanged). **Default judgment-domain word form = connectops-jev** (user ruling "judge should support connectOps to jev for judgment, default connectOpsJev, same habit" — judge node `unit: connectops, connector: connectops-jev, op: judge`, `result.decision` is the judgment word; same-family habit = init self-registration + ApplyConfig declarative injection + baseUrl-referenced tokenEnv). **Sample branch** (gh-issue-trigger subchain Verifying): `advance`→Reporting = default skip release (no tag per fix), `release`→Deploying = release only when a large batch completes; gh-release daily-tag policy = absent tag derives `v<UTC date>`, already registered that day = skipped (at most one real release per day). **Front-end consistency emphasis graph** (same-day ruling "what the workflow page consistently emphasizes is the graph, because there are definitely crossing exits, the front end must support it this way"): workflow page phase display = real graph (`wfGraphHtml` branch edges carry judgment-word labels), the linear chain retires to builtin no-source fallback.
  - **agent**: the **judgment execution unit** ("an agent can judge") — judgment and output inside a session/standalone agent (Agent judgment, Doc Apply planning, summary archiving). **Click an agent node to configure it** (clicking that row in the front-end node table expands the configuration surface): that agent's default LLM (`provider`/`model`/`modelTier`), referenced docs `refDocs`, referenced rules `refRules` (workflow-level default remains `globalRuleRefs`), default referenced tags `refTags` and tag rules `tagRules`, carried tools `tools`, keepalive prompt `keepalivePrompt` (the agent-side landing of the watchdog — injected with the system prompt on startup; agent self-heartbeat / responds "continue" / proactively reports special states / declares escalation when unresolved; event.md rule 14c③, 2026-11-28 user ruling "the landing should be in the workflow node's agent scheme, namely the llm prompt");
  - **service**: **calls a target system** (developer_system / deploy_system…) — the execution node is a service, and **the service internally uses its own agent to execute**. **The execution carrier of the in-service agent = a session** (2026-11-27 user ruling "the agent of a builtin service can be solved with a session; break through the limit"): when a run advances to a unit=service node, the engine **opens a session** for the service's agent (`ServiceDesc.instances.agentRefs`) (the same wake-bridge/task-spawn-bridge family of session-start paths), with `contextPassing` of the previous round's detailed context (run history aggregated field by field — judgment conclusions/plan and diff/acceptance findings/approval records) **injected as first-round input**; the session is a complete execution form (multi-turn / tools / three-part mechanism layer, session.md), and the run **suspends at that node** waiting for session completion (session heartbeat terminates → run continues along the table, `history.sessionId` backfilled with the real session anchor) — **breaking two existing restrictions**: ① service-node execution changes from declared-deferred to a real path; ② "workflow directly mounted agents must be headless" constrains only agent nodes **directly mounted** by a workflow; an in-service agent is mounted under `ServiceDesc.instances.agentRefs` and driven by the service with a session, so it is not bound by that rule (same ledger as the two-form boundary note in agent.md). **The builtin developer_system's permissions are granted with documents** (P7 — `systemBindings.*.permissionRole` binds a Role document, `Role.permissions` declares `{scope, actions}` entries, mirrored on the developer-system system document).
  - **gate** (control node, not an execution unit): approval gate (`human` manual / `agent` automatic judgment / `auto` automatic pass) — not counted among the three execution-unit forms.
  - **workflow (sub-workflow node, fourth word form, 2026-11-28 user ruling "a workflow can start multiple branches by itself… workflow supports automatic sub-workflow mode")**: a `unit: workflow` node = **sub-workflow execution unit** — the parent run at that node **automatically fans out N child runs** per the judge-product plan (`fanout: {from: <plan key>, key: items}` — plan-entry driven, one child run per fix item; `workflow:` names the sub-workflow and may point at itself to form a reusable fix chain); the child-run payload carries a **`parentRun` anchor** (the run tree is visible); the parent run **suspends at join** until all child runs reach terminal state (converged/failed both counted) then continues along the declared edge; the merge node (successor unit=agent, `op: merge-results`) aggregates all child-run artifacts via contextPassing (diff/release/verification evidence/failure reasons). The three execution-unit forms expand to **three forms + the workflow word form** (gate is still not an execution unit).
- **Acceptance node = the developer-system Agent's acceptance session** (2026-11-27 user ruling "acceptance is also the developer-system Agent's acceptance session"): the verify node's unit=service points at developer-system (op=acceptance), and the in-service agent opens an acceptance session explaining/executing the `verification.conditions` checklist item by item; **the Report node is also an agent** (unit=agent) with carried tools (`tools`: read findings / write archive report / tag) — remember to provide the relevant tools.
- **Node topology can be added/removed** (2026-11-27 user ruling "what if I want to add a node or remove an acceptance node?"): `immutableNodes` is no longer always true (builtin trunk defaults to false) — the front-end node table supports adding/removing nodes (e.g. removing the acceptance node)/editing node parameters, and all changes are landed via draft→apply (sessions have no commands, same source as §1.2).
- **Default binding of a same-named ConnectorOps**: `core-system-developer-loop` binds `ConnectorOps/global/core-system-developer-loop`, automatically materializing the node wiring skeleton on workflow apply (`execution.state = bound`).
- **Feasibility**: word-form convergence = three-place enum sync in front end / scheme / YAML; **the service execution path (landed by the 2026-11-27 session ruling) = engine resolves unit=service** (object spec passthrough plus one projection: `SpecView.Nodes` — unit/service/op/agent fields) + session-start projection (ServiceSpawnSink optional capability interface, same pattern as WakeSink) + bridge start (plugin service-spawn bridge, same family as the task-spawn bridge: fixed command, payload via stdin, single-flight lock) + completion continuation (session heartbeat terminates → run advances along the table); contextPassing = run.history already has per-phase traces to aggregate, the engine just assembles declared payload fields; permissions = existing LoadObjects judgment on Role objects, zero new mechanisms.

## 2. Boundary

**Is**: trigger rules (incl. multi-entry node triggering and timer conditions) + log/event filtering (incl. `ConnectorOps` collection) + phase state machine + system bindings (`developer-system`/`deploy-system`) + acceptance conditions + brakes + document regression — a configurable, editable, displayable, start/stoppable platform document object.

**Is not**:
- not a hard-coded list scattered in Go code (only one builtin `core-system-developer-loop`; all configuration sinks into `scheme.yaml` and YAML document objects);
- not an uncontrollable black box (the `core-system-developer-loop` body itself cannot be deleted, but trunk nodes **can be added/removed in the front end** (add a node / remove an acceptance node), and every node's execution unit, agent configuration (LLM/ref docs/ref rules/ref tags/tag rules/tools), approval mode, log filtering, ConnectorOps, verification method and conditions are all human-visibly configurable in the front end).

## 3. Object structure (authoritative form of `global/workflows/core-system-developer-loop.yaml`)

```yaml
apiVersion: core/v1
kind: Workflow
metadata:
  name: core-system-developer-loop
  scope: global
  labels:
    core/origin: builtin
spec:
  enabled: false                    # shipped disabled; explicitly true for core-system self-iteration, false by default for external business projects
  immutableNodes: false             # 2026-11-27 ruling: trunk nodes can be added/removed in the front end, all parameters configurable; changes via draft→apply
  undeletable: true                 # builtin core workflow cannot be deleted
  services:
    involved: [core_system, developer-system, deploy-system]
    mode: act
  llm: {provider: llm-main, model: default}
  triggers:
    events:
      types: [BugReport, MetricThreshold, ExternalChanged, ReconcileTick, LoopRequested, DocApplied]
      minLevel: info
    timer:
      enabled: true
      interval: 10m
      resync: 10m
  logSource:                        # node 1: listen to log Events + ConnectorOps collection/filter config
    events: [BugReport, MetricThreshold, ExternalChanged, ReconcileTick, LoopRequested]
    minLevel: warn
    services: [core_system]
    keywordMatch: ""
    timer: {enabled: true, interval: 10m}
    collector:
      connector: connectops-log-collector
      op: collect-logs
      query: "level>=error"
      autoDevelopOnMissing: true    # if the ConnectorOps is missing/unimplemented, a code-development task can be pulled out with one click
  entryPoints:                      # multi-node entry config
    - node: log-event
      phase: Idle
      enabled: true
      events: [BugReport, MetricThreshold, ExternalChanged, ReconcileTick, LoopRequested]
      description: "Entry 1: runtime logs/exception events/scheduled inspection trigger, full Agent judgment and approval from the start"
    - node: doc-apply
      phase: Planning
      enabled: true
      events: [DocApplied]
      docTypes: [Goal, Desc, Rule, WorkflowDesign, CodeDesign, DeployDesign, BugDoc, Workflow]
      description: "Entry 2: user conversation or console document change triggers DocApplied, entering directly at doc-apply into developer-system → verify → deploy-system"
  approval:                         # node 3: approval / Agent automatic approval config (directly editable in front end)
    mode: agent                     # human (manual) | agent (Agent rule-based auto) | auto (fully automatic pass)
    autoCriteria: "auto-approve single-module non-destructive code or doc changes not involving high-sensitivity permissions or production data deletion; otherwise to human approval"
    maxRiskLevel: low
  systemBindings:                   # nodes 5 & 7: R&D and release system binding (default | install | import asked layer by layer)
    developerSystem:
      service: developer-system
      resolution: default           # default (open-source habits) | install (template install) | import (import external system)
      connector: connectops-developer
      op: develop
      permissionRole: role/developer-system-ops   # 2026-11-27 ruling: builtin developer_system permissions granted with documents (P7 — Role.permissions {scope,actions} entries)
      conventions:
        branchPrefix: "agent/"
        worktreeDir: "worktrees/<repo>/<slug>"
        tmpDir: "tmp/"
        maxFileLines: 800
    deploySystem:
      service: deploy-system
      resolution: default           # default | install | import
      connector: connectops-deploy
      op: release
      permissionRole: role/deploy-system-ops      # same as above: permissions granted with documents
      envs: [staging, prod]
      requireProdApproval: false
  verification:                     # node 6: verification method and condition config (freely editable in front end)
    mode: both                      # both (code+Agent) | code (code audit only) | agent (Agent rules only) | human (manual)
    connector: connectops-code-audit
    op: audit
    onFail: retry-develop           # retry-develop (back to developer-system) | block (block and report) | ask (human arbitration)
    conditions:
      - {id: lint-rules, kind: code, title: "Code lint and rule audit (R-PUB-1 / R-DOC-6 / R-ENG-7 ≤800 lines)", command: "connectops-code-audit/audit", required: true}
      - {id: unit-tests, kind: test, title: "Backend and frontend unit/integration tests all green (go test ./... & npm test)", command: "go test ./... && npm test", required: true}
      - {id: live-probe, kind: agent, title: "Live probe and no fake data/no errors on pages", command: "agent-verify", required: true}
      - {id: bugdoc-clean, kind: agent, title: "Temporary BugDoc cleanup after verification passes (R-DOC-10)", command: "doc-clean-check", required: false}
  phases:
    - {name: log-event,        phase: Idle,             title: "1. Listen to logs and Events",        unit: connectops, connector: connectops-log-collector, op: collect-logs, provider: openai-default, modelTier: low,      entryEvents: [BugReport, MetricThreshold, ExternalChanged, ReconcileTick, LoopRequested]}
    - {name: agent-judge,      phase: Analyzing,        title: "2. Agent judgment (or produce BugDoc)", unit: agent,      op: judge-issue,  provider: openai-default, modelTier: high,     refRules: [rule/rule_eng, rule/rule_doc]}
    - {name: approval-gate,    phase: AwaitingApproval, title: "3. Approval / automatic approval",     unit: gate,       op: approval-check}
    - {name: doc-apply,        phase: Planning,         title: "4. Doc Apply (design/BugDoc entry)", unit: agent, op: apply-doc,    provider: openai-default, modelTier: standard, refDocs: [goal], refRules: [rule/rule_doc, rule/rule_eng], refTags: [audit, fix], tagRules: [rule/tag_default], entryEvents: [DocApplied]}
    - {name: developer-system, phase: Executing,        title: "5. developer-system R&D (in-service agent executes)", unit: service, connector: connectops-developer, op: develop, service: developer-system, contextPassing: {previousRound: true, fields: [judge, plan, diff, approval]}, permissionRole: role/developer-system-ops}
    - {name: verify,           phase: Verifying,        title: "6. Verify (developer-system Agent acceptance session)", unit: service, service: developer-system, op: acceptance, contextPassing: {previousRound: true, fields: [diff, verifyConditions]}}
    - {name: deploy-system,    phase: Deploying,        title: "7. deploy-system release (in-service agent executes)", unit: service, connector: connectops-deploy, op: release, service: deploy-system, contextPassing: {previousRound: true, fields: [verifyReport, release]}, permissionRole: role/deploy-system-ops}
    - {name: report-archive,   phase: Reporting,        title: "8. Summary, delete BugDoc + write back InSync", unit: agent, op: archive-report, provider: openai-default, modelTier: low, tools: [findings-read, doc-draft, tag-write]}
  transitions:
    - {from: Idle,             on: advance,          to: Analyzing}
    - {from: Idle,             on: "entry:DocApplied", to: Planning}
    - {from: Analyzing,        on: advance,          to: AwaitingApproval}
    - {from: Analyzing,        on: worth_fixing,     to: AwaitingApproval}
    - {from: Analyzing,        on: ignore,           to: Reporting}
    - {from: AwaitingApproval, on: advance,          to: Planning}
    - {from: AwaitingApproval, on: ApprovalGranted,  to: Planning}
    - {from: AwaitingApproval, on: ApprovalRejected, to: Failed}
    - {from: Planning,         on: advance,          to: Executing}
    - {from: Executing,        on: advance,          to: Verifying}
    - {from: Verifying,        on: advance,          to: Deploying}
    - {from: Verifying,        on: retry-develop,    to: Executing}
    - {from: Deploying,        on: advance,          to: Reporting}
  onEscalate: {action: pause, notify: bind-role}
  onFailed:
    backoff: 30s*2^n
    maxAttempts: 3
    rollbackPolicy: by-step
    escalate: {to: root, notify: bind-role}
  trustGate:
    enabled: true
    mode: code
    verifierRef: "connectops-code-audit/verify-external"
    onReject: ask
  brakes:
    cooldown: 2m
    maxMutationsPerTick: 10
    avoidRepeatFix: true
  regression:
    statusWriteback: true
    bugDocPolicy: invalidate        # delete | invalidate (mark invalid and archive) | keep — configurable, actions addable/removable
    cleanTempBugDoc: false          # compatibility shorthand (true = bugDocPolicy=delete; default uses the addable/removable postActions declaration)
    postActions:                    # interpreter's generic closing-action list (front end/documents may freely add, remove or enable/disable any entry)
      - {id: bugdoc-lifecycle, kind: doc-lifecycle, targetDocType: BugDoc, action: invalidate, enabled: true, title: "Temporary BugDoc closing handling (optional: invalidate / delete / keep, or delete this entry)"}
      - {id: status-insync,    kind: status-writeback, targetPhase: InSync, enabled: true, title: "Write back ServiceInstance.status.phase = InSync"}
    reports: [DriftReport, SessionLog]
```

## 4. Lifecycle

Registration (builtin or system-defined, Apply) → a trigger hit starts one loop → phase operation (recorded in SessionLog) → regression (Status + DriftReport) → cooldown → wait for the next trigger. Phase-semantic changes require a new version name (add-only, never modify).

## 5. Relationships with other concepts

- ConnectorOps must be bound to a Workflow (default `default-task`) — the phase constraint of op calls.
- The Agent's task state machine = a reference to `default-task`; the Workflow engine (inside the core plugin) uniformly schedules all Workflow instances.
- **The execution carrier can only be a background execution (headless) agent (2026-11-27 user ruling)**: a Workflow run never lands on a conversational agent (a conversational agent is the human interaction surface; the two differ in mode and inquiry) — triggering **notification** and **approval** as headless agents' default tools are injected with the run (notification = Notification surface; approval = `ApprovalNeeded` → `AwaitingApproval` gate anchor suspending → approved by a role holder). Same ledger as agent.md §1/§4. **Boundary (2026-11-27 session ruling)**: the chat/headless word-form ban constrains only agent nodes **directly mounted** by a workflow; a service node's internal agent is mounted under `ServiceDesc.instances.agentRefs` and driven by a **session** (§1.3) — a session is a complete execution form and is not bound by that rule.
- **run→session transparent drill-down (2026-11-29 user ruling "the workflow UI should show runs, and a run should show the session's conversation and behavior process")**: the run card and session view **must connect** — the run detail page can drill into the **multi-turn conversation transcript and tool-call behavior** of every session started by that run (the transcript read surface exists; the front end adds the deep link run→sessionId→session view); implementation = front-end `headless_chat.js` **reusing the `chat.js` rendering pipeline** (same message-stream/tool-call-card rendering, data source = session transcript read surface), so headless sessions look the same as chat sessions; the **repeated ask inquiries inside a headless session** (multi-turn round trips while waiting for replies/approvals) are shown faithfully, not silently. Machine-readable criteria: run detail rows containing `history[].sessionId` are clickable into the session view; the session view shows turn-by-turn dialogue and tool-call records.
- **Sub-workflow references (2026-11-29 user ruling "a workflow may reference a workflow in the middle; e.g. the doc-update-to-dev-to-verify segment of gh-issue-trigger runs with a builtin workflow")**: the fourth word form's reference surface extends — `unit: workflow` not only has fanout semantics but can **inline-reference a workflow (including a builtin) as a sub-flow**: `unit: workflow, workflow: <name>`, e.g. gh-issue-trigger's "doc-apply→developer-system→verify" segment can wholly reference the builtin `core-system-developer-loop` workflow (the builtin aligns by default with gh-issue-trigger's node semantics — see §9c.2 builtin alignment ruling); execution semantics = the engine suspends at that node → lands a nested run per the sub-workflow declaration table (parentRun anchor backfilled, join semantics same as fanout: the parent continues after child runs reach terminal state) — **nested runs and fanout child runs share the same parentRun/join mechanism, differing only in the child-run workflow anchor (fanout = multiple instances of the same workflow; reference = a single instance of a specified workflow)**; both declaration-surface and builtin-surface targets are legal; a reference cycle (A→B, B→A) = rejected by Apply (static scheme admission check).
- Escalate exit: defaults up to the root agent; if a role is mounted, the role holder is reached in parallel via Notification.
- TaskScheme runs within the Executing phase; Skill caching serves the Agent layer.
- **Display (console)**: workflow detail = the same object workbench — default **attention report** (what happened / what deserves attention / next step) + resident conversation; flow diagram/events/flow/data flow/runs/config are secondary tabs; all operations (enable/disable/edit/clone/import) = Apply. All rendering data comes from Scheme + ops DB. **Cost observation belongs to metrics**, not the workflow detail page. (R-UX-7; acceptance/console/console-ui.md §14.6)
- **Third parties**: other systems/people editing, importing, managing and setting triggers go through the same Apply + permission-system entry; import = render external orchestration into spec (preview = dry-run, imported items start in observe mode).
- **Landing agent**: the wiring/code-ization of a new workflow is carried by the `apply-workflow` agent (§1.2).

## 6. Design rules

1. Phases/transitions are purely declarative (phase machine = standard FSM: the engine executes per declaration, no action beyond the rules; failures go through onFailed).
2. The brake trio (cooldown/maxMutations/avoidRepeatFix) is a mandatory Workflow-level default; it may be tightened but not disabled.
3. **Budget/cost is not part of core-loop semantics**: budget is something metrics watches (carried by the default workflow of ConnectorOps collection → agent report); not done for now — the core loop only has trigger/triage/phase/regression, no budget machinery added.
4. Builtin Workflows (**two builtin bases: `core-system-developer-loop`, `default-task`** — 2026-11-27 general-interpreter convergence; old names core-workflow/simple-shot/watch-only/dev-delivery/apply-workflow/bug-lifecycle retire into scheme `runtime.workflows.aliases` compatibility mapping, no longer independently registered) modification is a high-sensitivity permission-system item; the builtin positive-phase vocabulary mapping (§1 table) is the declaration surface, and the runtime registry shares its source — a workflow whose mapping is not landed in the design does not enter the registry (no improvisation); `Failed`/`Paused` are sidecar states, default materialized `advance` edges stop at the last positive step (landing `converged`), never auto-advancing to `Failed`.
5. Trigger rules must be linked to event Level (`minLevel` filtering).
6. **Core timer driver**: there is one core timer — a system's agent periodically handles events and reports, forwarding them to upstream global aggregation (which then runs workflow analysis); **the builtin domain does not go remote, events/reports are handled locally**. `timer.resync` is the fuse of this chain (level-triggered, lost events are covered by inspection).
7. **Flow readability**: the workflow spec is accompanied by an LLM-generated plain-language description of this segment + a flow diagram (mermaid), displayed with the object detail — rules are data, explanations and diagrams are generated on demand, not authoritative in storage (regenerable).
8. **Dataflow must be declared** (`spec.dataflow` inputs/outputs) — the basis for display and reconciliation; a missing declaration = lint alarm.
9. **Imported-item governance**: workflows with `origin=import` are forced into observe mode initially (read-only for a while before enabling act); third-party edits are trimmed by the same permission system (P7).
10. **Pause policy configurable (`onEscalate`)**: when an Escalate that AUTO cannot handle arrives — the Workflow **may decide whether to pause**, and may **auto-pause by policy**; pause = immediate suspension (Paused phase), finish-tick = stop after finishing this round, continue = notify only without stopping; default pause. The suspension scene and breakpoint are carried by SessionLog, resume = human-approved Resume (= Apply), notification goes through the bind-role dual channel (root report + Bind send).
11. **Landing code-ization**: a workflow's wiring and connection-layer implementation is code-ized by the `apply-workflow` agent through developer-system; the runtime does no improvisational wiring.
12. **Phase advancer segment 1 — migration judgment = monotonic advance along the declared sequence (real engine driver)**: run acceptance starts the signal — on the acceptance path the engine executes **single-step migration judgment**: a builtin run advances **one step monotonically along the declared phase sequence (§1 mapping table)** from the declared first phase (Idle→Analyzing), flipping run status `triggered→running` (trigger accepted → first step in progress). Migration rule = **sequence advance** (the machine-readable landing of "phase machine = standard FSM, the order is the declaration": the builtin phase sequence is a linear declaration, and the sequence itself is the migration declaration; the explicit Transition table's first segment landed in v0.25 = rule 14 — the judge changed to table lookup, sequence advance = a special case of the table; async advancement landed in v0.26 = rule 15 — after acceptance the assembly layer drives segment by segment). An object-source run without a phase projection cannot migrate and stays `triggered`; once at the sequence tail (terminal phases such as Failed) it advances no further. **"run appears ≠ reconciliation execution complete" semantics unchanged**: `running` = first step in progress (Analyzing in progress), later phase advancement is still driven segment by segment by the engine, not faking completion.
13. **Phase advancer subsequent-segment segment 1 — suspend/resume (gate-anchor suspension judgment + approval-signal migration, real engine driver)**: the gate anchor = the `AwaitingApproval` anchor in the declared phase sequence (§7 exit 3 human gate; dev-delivery's Gate = the same word anchor — **the gate anchor must be inside the declared sequence**; a sequence without a gate anchor has no suspension surface). Three-layer judgment (an extension of migration judgment on top of sequence advance, same judge landing point):
    - **gate-anchor suspension**: a run migration landing = gate anchor → the run suspends (status word = `suspended`) — suspension = the phase machine waiting for an external approval signal, neither terminal nor complete;
    - **approval promotion**: an approval-promotion signal (`ApprovalNeeded`, involved = Workflow object reference, event.md rule 11) arrives → that anchor's latest run phase lands suspended at the gate anchor (the machine-readable landing of §7's "AwaitingApproval phase insertion"); a sequence declaring no gate anchor = zero action;
    - **approval resume / rejection terminal**: an approval signal (`ApprovalGranted`) → the gate anchor continues along the declared sequence (status flips back to `running` — resume = sequence continuation, no phase rollback; fine-grained breakpoint resume relies on SessionLog, with the carrier not yet landed recorded as debt); a rejection signal (`ApprovalRejected`) → terminal state (phase = declared terminal anchor Failed, status=`failed`).
    Approval signals route by the involved workflow anchor (event.md rule 11) and act on **that anchor's latest run**; **an approval signal is a phase-machine migration event, not a new reconciliation trigger** — no new run is started (rule 6's "events only trigger" trigger object = the run phase-machine migration judgment). Zero-action defenses: object source cannot migrate, terminal states do not migrate, non-suspended states cannot be resumed, an anchor with no run has nothing to act on. **"run appears ≠ reconciliation complete" unchanged** (suspension/resume are phase-machine advancement traces).
14. **Explicit transition table segment 1 — judge = table lookup (declaration-table driven, real engine driver)**: migration judgment generalizes from "sequence advance" to **declaration-table-driven** — the builtin table = the declared sequence **materialized into adjacent rows** (`from=seq[i] on=advance to=seq[i+1]`, sequence advance = a special case of the table: all table rows materialized, the judge does pure lookup on `from+on` hit → `to`, miss = zero migration) + **suspend/resume approval edges as table-row precedents** (approval edge `from=gate anchor on=ApprovalGranted to=gate-anchor successor` — same target as the adjacent row, different event name; rejection edge `from=gate anchor on=ApprovalRejected to=terminal anchor Failed` — **the first non-adjacent migration row in the table**, with the mechanical discriminator = non-adjacent migrations are matched by table lookup rather than implicitly following the sequence). The three paths — acceptance first step, approval resume, rejection terminal — share the same lookup landing; **behavior unchanged** (materialized adjacent rows ⟷ sequence advance equivalent, zero flips to existing sequence semantics). The zero-action surface closes at table materialization: a sequence declaring no gate anchor / no terminal anchor has no corresponding approval edge (no judge special-casing). The query surface adds a **declaration-table visible key**: the run projection adds a `transitions` field (table rows from/on/to projected — **appearance of a new payload key = generation discriminator**; object-source spec follows the document surface and is not in this process, so an unprojected table = empty array). Workflow spec declares the terminal shape `transitions: ?[]{from, on, to}` (object self-declared transition table parsing landed in v0.27 = rule 16 — projection first; object-source table projection in rule 16). Margin: object-source phase projection and migration-judgment wiring (next segment).
15. **Async advancement segment 1 — assembly-layer timer driving (run advancement tick, real engine driver) → event-driven advancement source segment 1 (closed in the next segment)**: after acceptance, phase advancement is **carried segment by segment** by the engine — the assembly-layer timer executes **single-step migration judgment** on every live run each tick (table lookup `on=advance` — reusing the same lookup landing as the judge, this segment only adds a driver source without touching the judge). Landing semantics = **the general rule of migration-judgment landing** (a generalization of rule 13's first-layer judgment, same landing wording for StartRun/ResumeSignal): landing on the gate anchor (`AwaitingApproval`) → suspend (status=`suspended`); landing on a terminal anchor (`Failed`) → terminal state (status=`failed` — the RunFailed word means migration-terminal semantics, not engine-failure semantics); sequence tail (no advance row hit) → zero-action stop (status remains `running` — honest projection not faking completion, **no new `done` word form**). Zero-action defenses: `triggered` (object-source phase not projected), `suspended` (suspension surface does not advance — the phase machine waits before an approval signal), `failed` (terminal state does not migrate) are all preserved as-is; at most one step per run per tick (segment-by-segment, no skipping). Assembly wording = same as the inspection fuse (event.md rule 10 pattern): `--advance-interval` explicitly enables, default off with zero advancement (default does not change the existing behavior surface — acceptance-first-step synchronous advancement v0.23 wording always holds). The query surface adds an **advancement-visible key**: the run payload adds `advances` (cumulative run·step advancement count — **new payload key = generation discriminator**). Mechanical discriminators: run phase advances along the declared sequence with ticks (table-advancement rows) ∧ stopping on gate-anchor suspension ∧ continuing after approval resume until terminal stop ∧ disabled-instance run phases do not change over time.
    **Event-driven advancement source segment 1 (v0.29 — inspection tick and advancement tick merged)**: advancement driver sources = two — the assembly-layer timer tick (above) + an **event tick**: engine-internal source events (source=`core`, event.md rule 10 service-side judgment wording) landing on a run in the same tick execute one full single-step advancement on all live runs of that tick (same lookup landing and landing semantics as the timer tick, zero judge changes, only a driver source added; a run newly landing in this tick participates in this tick = full-corpus wording with no special cases; acceptance-first-step and event tick are two independent wording ticks). First-segment producer = ReconcileTick (event.md rule 10); other engine-internal sources such as connector watch/metrics thresholds are automatically included in the same tick surface as their declaration surfaces follow (landing on a run in the same tick = a tick, zero new switches). **connector watch bridge source enters the tick surface (v0.30 — driver-source set extended)**: second producer = the connector watch bridge (event.md rule 12 — the assembly-layer-driven Watch contract channel self-produces ExternalChanged, source service-side judgment always connector, dedupKey = driver-side reason declaration), landing on a run in the same tick = a tick — the tick-surface driver-source set = engine-assembled internal sources (`core` = rule 10 inspection + `connector` = rule 12 watch bridge + `metrics` = rule 13 threshold bridge; other engine-internal sources follow their declaration surfaces), zero new switches (the event tick is still the event surface jointly gated by the master switch, not a switch). v0.29 discriminator wording narrowed: human-injected events landing on a run do not trigger the event tick (the injection channel's source is always human — not in the tick surface); permission self-produced events are likewise not in the tick surface; the connector watch bridge source = engine-assembled internal source, enters the tick surface. **Shutdown semantics combination (declaration surface first)**: the advancement master switch is single = `--advance-interval` (wording unchanged above) — master off = all async advancement off (timer ticks and event ticks jointly gated, event-driven sources do not bypass the master switch; inspection-only deployment behavior surface has zero flips); `--reconcile-interval` off (or ReconcileTick unregistered) = no source events → the event tick is naturally absent (event-driven sources have no independent switch — driver-source existence follows the event source, same wording as "the registry is the only switch for engine-internal sources"); both sources on = two tick surfaces in parallel (each independent, each at most one step per run per tick, adjacent ticks each one step without merging or skipping); default (both flags 0) = zero async advancement, behavior unchanged. Mechanical discriminators: master on + inspection on → an instance's run phase advances at inspection points along the declared table (including a newly landed run taking a second tick step in the same tick) ∧ master off + inspection on → an instance's run phase stays in acceptance-first-step form (event tick jointly off) ∧ human-injected events landing on a run do not trigger an event tick (source dimension separated — the event tick only recognizes the engine-assembled internal source set, v0.30 = core+connector). **metrics threshold bridge source enters the tick surface (v0.31 — driver-source set extended)**: third producer = the metrics threshold bridge (event.md rule 13 — the assembly-layer threshold bridge's data-plane sample channel self-produces MetricThreshold with service-side judgment, source always metrics, dedupKey=`<metric>:<window>`), landing on a run in the same tick = a tick — the tick-surface driver-source set = engine-assembled internal sources (core+connector+metrics), zero new switches (the event tick is still the event surface jointly gated by the master switch, not a switch). The v0.29 discriminator narrowing is unchanged: human-injected events do not trigger the event tick; permission self-produced events are likewise not in the tick surface. Mechanical discriminator added: a metrics threshold event landing on a run takes two tick steps in the same tick (acceptance first step + event tick — same wording as the core/connector tick surface). Margin: remaining engine-internal source event-tick declaration surfaces follow, brakes/cooldown/minLevel wired to the real execution surface.
16. **Object declaration table parsing segment 1 — object-source run table projection (real engine driver) → phase projection and migration-judgment wiring (closed in next segment)**: a Workflow object's self-declared spec (`spec.phases` phase sequence + `spec.transitions` migration table, whose terminal shape is declared in scheme.yaml) follows the document surface — after apply persistence (validation gate = shape `{from, on, to}` rows + `[]Phase` sequence), an object-source run's query surface changes from always-empty projection to **object spec projection** (phase sequence + declaration table rows, declaration → trace surface: verbatim, order preserved, non-adjacent rows projected verbatim without semantic interpretation). Decoupling wording: the engine does not sense the document library — parsing is injected by the assembly layer (**optional capability**, same pattern as ResumeSink: no document library mounted / no hit / corrupt document / undeclared = zero projection, existing behavior unchanged); zero cache = effective immediately on apply persistence (hot-loading semantics naturally followed, no invalidation window; a single lookup projects both surfaces). **Phase projection is the lighting judgment**: the judge and advancer are fully table-driven (rules 14/15), so object-source runs declaring `phases` participate in the same lookup judgment — acceptance first step (`on=advance` hit → phase advances along the declared table, status flips `running`), approval signals (promotion → gate-anchor suspension / approval edge continuation / rejection edge terminal), async advancement (single-step table lookup per tick, gate-anchor suspension / terminal-anchor terminal / sequence-tail zero-action stop) — all three paths naturally take effect with zero judge changes; phase vocabulary base = the Agent eight phases + Deploying (§1 mapping table — gate anchor AwaitingApproval / terminal anchor Failed are within the vocabulary, so the defense surface naturally takes effect). **Zero-projection wording not diluted**: an object declaring no `phases` = zero phase projection (status always `triggered`, phase always empty — all three judgment paths' zero-action defense surfaces remain); declaring `phases` but no table = phase-projection start (acceptance projection = declared first phase) but no advance rows = zero migration (honest projection not faking advancement). Mechanical discriminators: object-source run payload `phases` = declared sequence (order preserved) ∧ acceptance first step `phase` = second phase ∧ `status=running` when a declared advance row hits ∧ approval signals migrate per the declared table (gate-anchor suspension / continuation / terminal) ∧ an object with no declared phases has `status` always `triggered` and `phases` empty array (control surface).
17. **Brakes segment 1 — cooldown gate and per-advancement-tick mutation cap (table-driven, real engine driver)**: the first segment of the brake trio's execution surface — **mandatory defaults** = cooldown 2m ∧ maxMutationsPerTick 10 (§3 sample values promoted to builtin mandatory defaults; avoidRepeatFix follows the DriftReport regression declaration surface, not landed in this segment). **Tightening judgment (machine-readable landing of "may tighten but not disable")**: spec.brakes declared values may only tighten — cooldown only increases ∧ maxMutationsPerTick only decreases; looser declarations (cooldown below default, mutation cap above default, or non-positive values) are all **clamped back to mandatory defaults** (the runtime neither improvises nor rejects — clamping is the mechanical landing of "cannot disable"; declaration-shape legality remains the write-path scheme validation gate). **Brake gate (assembly-layer optional capability, same pattern as ResumeSink)**: brake gate not mounted (default off) = zero brakes — all triggers land runs, advancement unlimited, existing behavior surface unchanged (baseline protection); once mounted, two paths take effect:
    - **cooldown gate (acceptance path)**: judged by same-anchor same-involved window — subsequent triggers within the cooldown window from that anchor's that involved's latest run acceptance time **do not land a run** (the trigger trace remains, the `braked` count is visible); outside the window they land normally; cross-involved do not step on each other (the anti-oscillation semantic granularity = the same object — object-level repair mutual stepping is oscillation itself, an anchor-level window would wrongly hurt parallel reconciliation). The cooldown anchor's first segment = run acceptance time (completion semantics absent — the "minimum interval after success" completion anchor switches once wired to the real execution surface; anchor-switch rules are declared first); the cooldown gate acts only on the acceptance-to-run path and does not distinguish source (a unified gate for trigger→run conversion); the approval-signal surface does not pass this gate (an approval signal is a migration event, not a reconciliation trigger, rule 13 wording unchanged).
    - **per-advancement-tick mutation cap (advancement path)**: per tick, the number of run phase changes per anchor is bounded by the effective brake value (change-unit first segment = run phase-change trace); the cap counts only migrations that actually occur (sequence-tail zero actions do not consume quota); an over-cap run takes zero action this tick and continues next tick (level-triggered does not lose ticks).
    **Shutdown semantics combination (declaration surface first)**: the brake gate has a single mount point = explicitly enabled by a deploy flag (default off = zero-brake behavior surface unchanged); the brake gate is orthogonal to the advancement master switch and the inspection gate (brakes act only on mounted execution paths, produce no events and bypass no gate; the acceptance cooldown gate is separate from the write-surface switch on the subscription path — a read-only assembly may mount it too). **Table-driven wording**: brake values are declaration data (spec.brakes → mandatory-default clamping → per-anchor effective value), zero improvisation in the judgment surface — each run payload projects the effective brake values (`brakes` key: cooldown, maxMutationsTick, source (default = mandatory default, spec = tightened declared value) — **new payload key = generation discriminator**). The query surface adds **brake-visible keys**: the run projection status adds `braked` (cumulative count of triggers blocked by the cooldown gate) and `capped` (cumulative count of run·steps blocked by the per-tick cap) — new payload keys = generation discriminators. Mechanical discriminators: a brake-gate-mounted instance's second trigger within the same-anchor same-involved cooldown window does not land a run (braked>0) ∧ outside the window it lands ∧ cross-involved it lands ∧ when per-tick per-anchor changes exceed the cap the excess run's phase is unchanged this tick (continues next tick) ∧ an unmounted instance lands all same-type triggers with braked=0 (dual-instance control). Margin: avoidRepeatFix and the DriftReport regression surface, cooldown completion-anchor switching, minLevel wired to the real execution surface, remaining event-tick source margin.
18. **Verify node = hard gate for rule verification (code→ConnectorOps; agent→hand to agent)**: the `Verifying` phase of the code-development flow must execute two kinds of verification — ① `mode: code` rules are audited by `connectops-code-audit` via scheme `runtime.ruleChecks` (read-only, structured findings); ② `mode: agent` rules hand the original rule text (`ref`+hash) + diff/context to a designated agent/service agent for verification (verdict + evidence). An `error` finding / `fail` verdict blocks Deploy; `warn` goes into Report; an unregistered/unimplemented/timed-out checker or an unavailable agent / `unverified` = explicit failure or degradation, **never default pass**. A missing Verify node = a flow defect (the phase sequence Execute→Verify→Deploy is mandatory).
19. **Rollback distinguishes "whether to roll back + four rollback methods + rollback document description" (2026-11-26 user ruling)**: rollback on Execute-phase failure is never one-size-fits-all; it strictly follows each step/tool's declared `rollback: {policy: never|auto|ask|optional, type: irreversible|code|agent|human, description, docRef?}`: some are fundamentally irreversible (`irreversible`, human review beforehand, remedial rather than inverse operations afterwards), some need no rollback (`never`, or `ask` deciding not to roll back and fixing directly), some are deterministically rolled back by code (`code`), some are rolled back by an Agent reading a rollback document description and diagnosing (`agent`), and some are suspended for a human to roll back per a Runbook (`human`).
20. **Concurrent conflicting tasks intercepted at the Apply gate and asked directly "pause the first or abandon the current task" (2026-11-26 user ruling)**: two conflicting concurrent tasks are blocked at the `Apply` gate by the optimistic lock (guaranteeing eventual consistency). After the first task Applies, the second reaches the Apply gate and judges whether a material conflict exists; if so, it suspends immediately and asks a superior Agent or human: **pause the first task (`pause-first`) or abandon the current task (`abort-current`)**.
21. **External-system `trustLevel` and Workflow-level configurable content-check gate (`trustGate`, 2026-11-26 user ruling)**: internal systems are trusted by default (`trustLevel: trusted`); `Provider` and `ConnectorOps` interfacing with external systems declare `trustLevel: external`. When a Workflow node consumes external content with `trustLevel: external`, the Workflow-level configurable `spec.trustGate` (`mode: code | agent | both`) first has code or an Agent judge whether the external content is OK (no injection/privilege escalation/pollution) before it may enter Context and downstream phases.
22. **Batch joint judgment and multi-run fanout (2026-11-28 user ruling "analyze multiple unclosed issues at once… when dispatching tasks you can publish multiple workflow runs")**: a run from a batch entry (timer full scan / multiple events in one tick) performs **one batch analysis** of all pending items at the judge node, producing an **execution plan** (items = fix items `{issues: [], scope, risk}` — merge criteria: same module/same root cause/same file merge into one item; noise items merge straight to Reporting); a Workflow declaring `fanout` has the engine **fan out N child runs** per plan item (rule §1.3 fourth word form); a single entry (single GhIssueEvent) without fanout remains one event one run. **join semantics**: after fanout the parent run suspends (status=`suspended`); after all child runs reach terminal state (converged/failed both counted, partial failures do not infect the parent) the `fanout-complete` transition continues — the merge node summarizes results and reports each item faithfully (successful items carry release/commit anchors, failed items carry the original reason). Criterion = batch-throttling cost/benefit (one LLM analysis of N items < N single-item startups). **Execution-surface red line (2026-11-28 empirical lesson)**: phase flow ≠ execution completion — the fanout/join/merge/feedback nodes must all produce real carriers (session/commit/feedback comment); an empty-turn sessionId advancing = an implementation defect (empirical runs 41-43: release existed before the run, feedback comments were posted by a human account, no commit produced).
23. **Builtin workflow self-approval default (2026-11-28 user ruling "the LLM agents of the several builtin workflows all approve themselves")**: the approval-gate of the four builtins (`core-system-developer-loop`/`default-task`/`gh-issue-trigger`/`agent-release`) defaults to `mode: agent` — the LLM self-approves/rejects per `spec.approval.autoCriteria`, and the verdict generates a **DocumentDiff verdict document as a trace** through `ops_core_inner_agent` (§9c approval-verdict document mechanism, displayed read-only in run/approval views); exceeding `maxRiskLevel` automatically falls back to human approval (approval promotion §7 exit 3 path unchanged); declaring `mode: human` remains a human gate. **The gate anchor must actually judge**: after the approval-gate lands at the gate anchor, agent mode = the engine immediately pulls the verdict (verdict pass → self-check self-approve `ApprovalGranted` continues / rejection → `ApprovalRejected` terminal); it is forbidden to only hang without judging (2026-11-28 empirical gap: mode=agent declared but engine not wired, 85 runs hung on AwaitingApproval with no human approval).
- Terminal-state convention: this document shows only final results; change history lives only in git ([rule.md](../rule/rule.md)).

## 7. Full cross-permission analysis

A Workflow is inherently cross-permission: one core-workflow round passes through five permission domains. Point-by-point:

| # | Crossing point | Permission involved | Holder | Overreach risk | Mechanism |
|---|---|---|---|---|---|
| 1 | event reading | bus subscription (by selector/level) | Workflow engine (core plugin) | low (reading a signal, not a resource) | engine subscribes uniformly, filters by `triggers.minLevel` |
| 2 | document reading | `docs权限系统.read` (L0/L1) | executing Agent | medium (read overreach = info leak) | allowlist + on-demand loading, SessionLog records docsLoaded |
| 3 | planning | no side effects | Agent | none | Planning phase is read-only |
| 4 | execution | ConnectorOps union | executing Agent | **high (core risk point)** | see "three exits for execution overreach" below |
| 5 | status write-back / document regression | fieldManager (engine/agent) | held separately by engine and Agent | medium | Status = engine-exclusive write; Spec class denied to Agent by default (P6) |

**Three exits for execution overreach (a Workflow cannot silently overreach)**:
1. **permissions complete**: the Workflow's owner Agent references all needed ConnectorOps (the permission union covers all steps) — the normal path.
2. **cross-system proposal**: a step lands in another system's domain → do not execute directly, Apply a proposal into the other party's pending-review area, handled by that party's own workflow (inter-system call = mutual Apply semantics).
3. **approval promotion**: permission missing and this Workflow must execute → insert the AwaitingApproval phase, approved by a role holder (one approval per batch, token-based optional).

**Delegation model (one-time full grant)**: superior delegation = **give all permissions at once** — the superior agent hands its whole permission package (ConnectorOps/Ref/Provider/role union) to the executing agent, with permission tokens and refs passed directly, no fine-grained per-step trimming. The child's permissions remain ⊆ parent (the subtract-only invariant holds — the only sources of expansion are the superior/approval, an agent cannot self-expand, and the expansion paths remain 2/3). **On discovering a runtime permission gap → ask the superior directly; the superior re-applies for the whole package and resends it all at once** (suspend/resume relies on SessionLog breakpoints). Root example: when the root's agent dispatches a task by default, it judges itself root → **first requests permissions from all Services** (each Service side judges and allows), then passes the obtained tokens and refs directly to the agent that needs to execute.

**Code-design impact (complexity sources and countermeasures)**:
- the engine must validate permissions per phase (Planning read-only allowed; Executing validates op ownership step by step) → the engine holds a permission index (materialized union of Agent references), validation is a lookup, not an ad-hoc computation.
- proposals and approvals are asynchronous → the phase machine needs suspend/resume (AwaitingApproval ↔ approve/reject), with breakpoint resume relying on SessionLog.
- cost observation belongs to metrics (budget not done for now): if cross-system cost allocation is later added, the rule follows "charge the initiator (the proposer pays), and record the executed round's cost on the executing party's side".

**Feasibility conclusion: ⚠️ high complexity, but feasible with a clear staged path**:

| Stage | Scope | Risk |
|---|---|---|
| v1 | exit 1 (permissions complete) + exit 2 (proposal); approval only as a high-risk block surface of the permission system | low — execution within a single owner's permissions, engine validation degrades to a "step ops ∈ owner union" lookup |
| v2 | full exit 3 (approval promotion token system) + suspend/resume completion | medium |
| v3 | ask-superior resend chain completion; cross-system cost allocation (belongs to the metrics domain) | medium |

Key judgment: **the complexity lies in the completeness of permission validation, not in the phase machine** (which is a standard FSM). v1 first does not block the first loop.

## 8. Feasibility analysis (regular items)

| Risk | Level | Note | Mitigation |
|---|---|---|---|
| oscillation | ⚠️ medium | fixes step on each other | brake trio (§6.2) |
| cost runaway | ⚠️ medium | high-frequency triggers × large context | brake trio + metrics after-the-fact aggregation (mandatory budget not done for now, budget belongs to the metrics domain) |
| multiple workflows fixing the same external resource | ⚠️ medium | cross-write | single owner Workflow writes; cross-domain goes through proposals (§7 exit 2) |
| third-party edit permission surface | ⚠️ medium | who may change whose system's workflow | scope write permission + permission-system trimming; builtin modification = high-sensitivity item |
| import render distortion | ⚠️ medium | external orchestration semantics ≠ declarative phases | import preview = dry-run; `origin=import` initially observe mode |
| display data dual source | ⚠️ low | front-end self-built state drifts | all rendering data comes from Scheme + ops DB (hard convention) |

## 9. Open questions

See open-questions.md#workflow

## 9a. "Workflow + Scheme = declaration layer, code = general interpreter" and the failure/convergence of the original temporary BugDoc closed loop (2026-11-27 user ruling)

> User's original words: "The complete builtin should be changed to this `core-system-developer-loop`, off by default at the factory. Because my core-system needs self-iteration to start it. External projects won't start it. `core-system-developer-loop` manages core-system self-iteration, undeletable, nodes not adjustable, only some base-environment-based configuration allowed, default following this project's open-source habits… this is the standard listen log event → agent judgment → [approval/auto-approval] → doc apply → developer-system → verify → deploy-system… and workflow can have multiple nodes, multi-node config, e.g. a user conversation modifies a document triggering doc apply, also following this logic. The temporary BugDoc closed loop should be void. Essentially workflow+scheme+code is the interpreter. Deleting BugDoc by default should be addable/removable and selectable as not deleting."

1. **Code only does the general interpreter**:
   - the workservice engine hard-codes no business-specific closed loop; the formerly separate "temporary BugDoc closed loop (`bug-lifecycle`)" is void.
   - how nodes trigger, what logs they filter, which `ConnectorOps` they call, by what conditions they verify, and what closing action they take on the temporary `BugDoc` — `invalidate` / `delete` / `keep`, or even adding/removing that closing action — are all declared in the **Workflow document + Scheme Adapter**, and executed by the interpreter per the declaration.
2. **Two entries converge on the same standard trunk**:

| Entry | Start node | Flow path |
|---|---|---|
| **Entry 1: runtime logs/Bugs/inspection events** (`BugReport` / `MetricThreshold` / `ExternalChanged` / `ReconcileTick` / scheduled log collection) | node 1 `log-event` (`Idle`) | `1. Listen to logs and Events` (incl. filtering and `ConnectorOps` collection) → `2. Agent judgment` (whether worth fixing, may produce a plan/temporary BugDoc) → `3. Approval/auto-approval` (`human \| agent \| auto`) → `4. Doc Apply` → `5. developer-system` → `6. Verify` (conditions freely addable/removable) → `7. deploy-system` (→ `8. Reporting` executes `BugDoc` invalidate/delete/keep + status regression per addable/removable `postActions`) |
| **Entry 2: user conversation or console modifies a document** (triggers `DocApplied`) | node 4 `doc-apply` (`Planning`) | directly from `4. Doc Apply` (skipping the first 3 steps) → `5. developer-system` → `6. Verify` → `7. deploy-system` (→ `8. Reporting` regression per `postActions`) |

- Historical names such as `bug-lifecycle`, `dev-delivery`, `core-workflow` exist only as Scheme Adapter compatibility mappings in `core/scheme.yaml`'s `runtime.workflows.aliases`; the default registry and list no longer keep redundant builtin workflows.
- When a business adds a monitoring-fix-release workflow for a specific service (e.g. `bi-system`), it is likewise executed by the interpreter from that service's Workflow document configuration (bind `bi-system`, configure log filtering and collection `ConnectorOps`, configure Agent judgment and auto-approval, bind `developer-system` and `deploy-system`, add/remove `BugDoc` invalidate/delete actions as needed).

## 9b. Workflow templates and layer-by-layer inquiry of dependency systems (2026-11-27 update)

- A Workflow template = **the Template concept applied at the workflow layer** (`appliesTo: workflow`): an instantiable business mold based on the `core-system-developer-loop` standard trunk (e.g. a cross-service Bug-monitoring-fix-release mold).
- On instantiation or when enabling `core-system-developer-loop` in a new project (e.g. a business instance), first `requires/select` the corresponding `developer-system` and `deploy-system`, asking layer by layer via Template `resolver -> asks` (**default `default` / install `install` / import `import`**).

## 9c. Platform-level declaration workflows: `gh-issue-trigger` and `agent-release` (2026-11-27 user ruling; same-day ruling renamed triage to trigger — semantics = trigger the fix loop, not merely triage)

> Key points from the user's original words: "core_agent's workflow can add a gh_issue_event, i.e. periodically organize github_issue, then the agent judges, then automatically updates documents → updates the release → github release (build will use gh). According to the rules, for github use gh to create the gh connector code, with definitions and code. Then add another workflow to update the business agent after code compilation. When the business agent itself reports errors at runtime in the future, it defaults to filing a github issue."

These two workflows are **declaration-layer configuration objects** (not builtin code; the interpreter executes per document, with vocabulary in the same family as core-system-developer-loop):

**Builtin lightweight agent lubricant (2026-11-28 user ruling "doc-apply approval and some service running can use the builtin agent as lubricant, i.e. low-IQ requirements can use the builtin agent")**: a phases row `executor: ?dsh|inner` (default dsh heavy path) — `inner` = **builtin lightweight agent** (the `ops_core_inner_agent` word form): the engine directly calls the Provider in-process (model name goes through the real-name mapping `taskModelMapping[op]`) to complete low-IQ segments (document organizing/summarization/simple judgment/doc-apply approval assistance/lightweight service-running checks), **with no session startup and zero startup overhead**; artifacts land in DocumentDiff (`inneragent-<node>-run<N>`) with `InnerDone` continuation (on=inner-resume trace row). Criterion: low IQ requirement → inner; real development/multi-file/long tasks → dsh heavy. The same workflow may mix them (declared per node).

**Approval-verdict document (2026-11-28 user ruling ops_core_inner_agent)**: the approval-decision segment goes through a **small builtin agent** (only an LLM call — `ops_core_inner_agent`, Provider low tier) to organize a **DocumentDiff**: on human-review suspension, read "current value vs. pending draft" → generate a **Diff document** (what changed / why / impact / risk, ≤300 characters) → persist (kind DocumentDiff, workflow-engine writer, idempotent by name); **run/approval views read and display the verdict document** — "I want to be able to see this verdict report in the actual run node of this workflow". Declaration surface = scheme docTypes DocumentDiff + `spec.approval.approvalDiff{enabled,agent,provider}` (scheme config changes behavior, zero code change).

**Plan session before execution (2026-11-29 user ruling "document apply seems to need an agent session after it for plan and design documents. I want to be able to see this plan and design document")**: the first segment after document apply enters execution = **an agent's session doing the plan and design document**, and **a human must be able to see** this plan and design document:
1. **Segment declaration**: the execution chain (developer-loop / gh-issue-trigger subchain, etc.) first pulls a **plan session** (unit=agent, headless dsh session) before touching code — input = this apply's document changes (DocApplied payload + diff), output = **two visible artifacts**: ① PlanDoc (what to do / why / which files to change / risks and rollback / acceptance criteria) ② a design document (ImplDoc revision or new — the "how" design). The artifacts go through the **same draft→apply human-review pipeline**? No — the plan artifacts themselves land as **document objects** (PlanDoc/ImplDoc draft state), human-**visible and rateable** (dual entry via run view and document surface), but plan artifacts do not block the execution chain (a human blocks at the approval-gate, not by cutting flow after plan);
2. **Visibility red line**: the run view must drill down to see the plan session's conversation process (§9c run→session transparency) and the original plan artifacts (PlanDoc/design document deep links) — "I want to be able to see it" = visibility is a criterion, not decoration; an empty-turn sessionId = an implementation defect (same wording as rule 22's execution-surface red line);
3. **Relationship to the executor word form**: the plan session uses the heavy path (executor=dsh, a real session) — planning and design are high-IQ segments, no inner lubricant; later low-IQ segments such as doc-apply/merge may still use inner;
4. **Word form**: node declaration `{unit: agent, op: plan-design, executor: dsh, outputs: [PlanDoc, ImplDoc]}`; scheme adapter word form `planSession: {enabled, agent, outputs}` mounted on workflow spec.

### 9c.1 `gh-issue-trigger` (GitHub Issue batch joint judgment → multi-run fanout fixes → merge and feedback closed loop; 2026-11-28 ruling changed to the batch-fanout form)

```
Entry 1: timer every 1h (full batch) | Entry 2: GhIssueEvent (connectops-gh watch bridge self-produced, single immediate, fanout=1)
  ① gh-issue-fetch (Idle: connectops-gh issue-list fetches all unclosed/needs-triage Issues — cli mode goes through gh CLI)
    ↓
  ② batch-judge (Analyzing: unit=agent — one batch analysis of all pending Issues (classify bug/doc/requirement/noise + root cause + merge criteria: same module/same root cause/same file merge into one item)
      → produces an execution plan plan[N fix items={issues[], scope, risk}]; noise items merge straight to ⑥)
    ↓
  ③ approval-gate (AwaitingApproval: builtin default mode=agent self-approval — LLM judges by autoCriteria + DocumentDiff trace; exceeding maxRiskLevel falls back to human)
    ↓
  ④ fanout-fixes (Planning: unit=workflow, fanout: {from: plan, key: items} — fan out N child runs per plan (one run per fix item, entering from doc-apply through
      doc-apply→developer-system→verify→gh-release single fix chain); parentRun anchor; parent run suspends at join waiting for all child runs terminal)
    ↓
  ⑤ merge-results (Reporting: unit=agent — reached by fanout-complete transition, aggregates all child-run artifacts (fix diff/release/verification evidence/failure reasons))
    ↓
  ⑥ issue-feedback (Reporting: connectops-gh posts a comment on each issue (conclusion + release/commit anchor; failed items faithfully report the unfixed reason) + closes; noise items get a "not processed" comment and are archived)
```

- Binds `ConnectorOps/global/connectops-gh` (`mode: cli` — core_agent defaults to cli; the deploy-side same-named object declares `mode: http` for GitHub REST), with code and definitions in the same repo `connectops-gh` (connector.md rule 12).
- A business agent's runtime errors default to filing a GitHub issue: its runtime surface submits the error via `connectops-gh` (`issue-comment/issue-create` semantics), automatically flowing back into this workflow's entry 2.
- **Execution-surface red line (rule 22)**: the issue-feedback node must really post the feedback comment with `connectops-gh issue-comment` (feedback author = system-side credential); converged with zero feedback comments = an implementation defect (2026-11-28 empirical: #1/#2 had no comments, #3's comment was posted by a human account).

### 9c.2 `agent-release` (update the business-side agent after code compilation)

```
Entry 1: DocApplied (business agent-related code merged/built)
  ↓
  ① build-check (Idle: connectops-gh checks the build artifact digest — build goes through gh)
  ↓
  ② release-judge (Analyzing: Agent judges the impact scope and upgrade window)
  ↓
  ③ approval-gate (AwaitingApproval: default agent auto; prod-class upgrades may switch to human)
  ↓
  ④ plan (Planning: declare the upgrade batch and rollback plan)
  ↓
  ⑤ build (Executing: compile + record the artifact digest)
  ↓
  ⑥ verify (Verifying: smoke probe + rule audit)
  ↓
  ⑦ rollout (Deploying: connectops-deploy mode=http pushes the deploy-side k8s rolling update)
  ↓
  ⑧ report-archive (Reporting: archive + github release sync)
```

- Shares `connectops-gh` with `gh-issue-trigger`; the release channel goes through `connectops-deploy` (deploy-side k8s defaults to http mode) — the same workflow document changes channels in different deployments by changing `systemBindings`/`mode` config, with zero code branches.

**Declaration key points (interpreter configuration surface)**: the authoritative YAML forms of the two workflows live in `core_system_instance/examples/workflows/` (`gh-issue-trigger.yaml`, `agent-release.yaml`), instantiated = applied to the docsRoot; all are document configurations with no builtin code.

**Builtin default alignment with gh-issue-trigger (2026-11-29 user ruling "set the builtin document's core-system-developer-loop defaults consistent with gh-issue-trigger. Then a workflow can reference a workflow in the middle; the doc-update-to-dev-to-verify segment of gh-issue-trigger runs with the builtin workflow")**:
1. **Alignment**: `core-system-developer-loop`'s builtin defaults align with `gh-issue-trigger` — the same nine-phase vocabulary, **judgment branch edges** (Verifying's `advance` = skip release default / `release` = release only after a batch completes), **self-approval default mode=agent** (rule 23), **batch joint judgment → fanout → join aggregation** form, **plan session before execution** (§9c ruling — after apply, first an agent session producing visible PlanDoc + design document), isomorphic systemBindings/verification/globalRuleRefs; differences only in entry (developer-loop = DocApplied/multi-node cut-in; gh-issue-trigger = GhIssueEvent+timer) and release-channel binding;
2. **sub-workflow reference**: gh-issue-trigger's "document update→development→verify" segment (doc-apply→developer-system→verify) **wholly references the builtin workflow to run** — the `unit: workflow, workflow: core-system-developer-loop, entryNode: doc-apply` word form (§1.4 sub-workflow reference ruling); nested runs share the parentRun/join mechanism, reference cycles rejected by Apply;
3. **front-end headless session transparency**: `headless_chat.js` reuses the `chat.js` rendering pipeline (run→session drill-down shows conversation and behavior process, same ledger as agent.md's two-form segment).

**Current-state errata (2026-11-28 full-chain retrospective additions)**: ① the runtime BugDoc object currently lands via `kind: Agent` + `docType: BugDoc` (e.g. `Agent/global/bug-workflow-agent-502-20261127`) — scheme has not registered a `BugDoc` kind; this is a transitional carrier pending registration; ② the authoritative YAML of `gh-issue-trigger`'s doc-apply/report-archive nodes has retired the old `unit: session` word form to `agent` along with the three execution-unit forms (fixed per the 2026-11-27 user instruction); ③ **self-approval not wired**: `approval.mode: agent` exists on the declaration surface but the engine's gate anchor only hangs without judging (2026-11-28 empirical: 85 runs hung on AwaitingApproval with no human approval, incl. a batch of 8 at 09:54) — rule 23's verdict path awaits wiring; ④ **execution-surface empty-turn empirical evidence**: runs 41-43 (nine phases converged) had all sessionIds empty, mechanical 30s-tick advancement, no commit output, release v0.1.0 (15:25:48) earlier than run acceptance (15:30:30), and #3's comment posted by a human account (friddle) — **phase-machine flow = real path, while the nodes' real execution paths (session startup / LLM verdict / code fix / feedback comment) = gaps**, closed by this batch (rules 22/23 + sub-workflow word form) wiring.

## 9d. Default Workflow hierarchy + Concern execution landing (2026-11-29)

`builtin-default` (core factory) → `business-template` (scope-service `defaultWorkflows`) → `instance` (fork copy); a Concern (business concern item) only declares, and execution lands in the developer-loop entry form. **Authority: [business-scope.md](business-scope.md) §4** (this document keeps only a pointer).

## 10. Review annotation area

| Marker | Location | Note |
|---|---|---|
| | | |
