---
lang: en
translation_of: "../../../../concepts/agent.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../../concepts/agent.md is authoritative; consult it before relying on
  any wording here.
glossary: ../GLOSSARY.md
---

# Agent — the execution and convergence unit

> **Non-authoritative translation** of
> [agent.md](../../../../concepts/agent.md). Terms follow
> [GLOSSARY.md](../GLOSSARY.md).

| Item | Value |
|---|---|
| Kubernetes analogy | Pod/Job (executor) + its controller's convergence awareness |
| Form | Global first-class object (not an embedded field of Instance) |
| Scope | Global (builtinRoot is Builtin) |
| Status | Finalized (terminal-state convention, rule/rule.md) |

## 1. Definition

An Agent is the smallest autonomous unit that does the work: receive a task → load documents on demand → analyze → plan → (ask by level) → execute → verify → write back → record. It has no intent of its own — **its intent is the documents it is bound to**; you manage an Agent not by watching it but by changing the documents bound to it.

**Default implementation**: an Agent = the existing agent plus in-program LLM calls to simulate the required functionality. The default runtime is **DSH** — the system implements itself inside DSH: each Agent is a dsh process session. **When spawning child agents, the child agent is a separate process at machine-instance level (not a subagent inside the runtime)** — no shared process state, no memory savings (the resource cost is explicitly accepted in exchange for isolation and direct control). **A child agent's runtime is not limited to dsh**: self-written agents, opencode or any other agent runtime are all acceptable — which runtime, which tools and which channel account are all **described or invoked in the ConnectorOps it references** (connector.md: the Agent references ops, ops declare the environment and tools; spawning a child agent is itself a ConnectorOps call, with the same semantics as calling an external tool). Simple dispatch goes through a `simple-shot` Workflow.

**Two forms (2026-11-27 user ruling): conversational agent and background execution (headless) agent, both implemented with DSH internally**:

- **conversational agent**: the interactive surface with humans — a dsh session attached to a person (console chat surface), multi-turn Q&A, able to ask the human directly in-session (suspending and waiting for a reply);
- **background execution agent (headless)**: unattended executor — the loop self-cycle, Task dispatch and the actual landing of Workflow runs are all carried by it (a dsh process started by the host core-headless);
- **the two forms differ in mode and in how they ask**: headless has no human present — the conversational wording "ask the human directly in-session" does not hold for headless (no one to answer = dead wait); headless inquiries always go through **two default tools**: **notification** (deliver what people should know, Notification surface) and **approval** (`ApprovalNeeded` promoted → `AwaitingApproval` suspended → approved by a role holder) — both tools are **added by default to the headless agent's tools** (same builtin injection slot as "default Skill"); the headless session's dialogue process is **observable** (2026-11-29 user ruling: "a run should be able to see the session's conversation and behavior process"): drilling into the run card and session view shows the headless session's multi-turn dialogue and tool-call behavior (implemented by the front-end `headless_chat.js` reusing the `chat.js` rendering pipeline, with the transcript/session read surface as the data source); the wording "repeatedly ask a human inside a headless session" is landed to the human surface via the notification and approval tools, not a dead wait;
- **the default Workflow can only use a background execution (headless) agent**: a Workflow run never lands on a conversational agent (§4; workflow.md §5); **boundary (2026-11-27 session ruling: "the agent of a builtin service can be solved with a session; break through the limit")**: the ban on binding chat / headless wording only constrains the agent nodes **directly mounted** by a workflow (the object surface where the engine validates `spec.mode`) — a service node's internal agent is mounted via `ServiceDesc.instances.agentRefs` (the ServiceDesc document surface, not a direct workflow spec mount), and the service drives execution with a **session** (workflow.md §1.3): a session is a complete execution form (multi-turn / tools / three-part mechanism layer), and its "inquiry" still goes through the headless dual default tools (notification + approval) — what the form breaks through is the "workflow direct-mount" restriction, not the inquiry-track separation;
- orthogonal to the existing "two types" (builtinRoot/ServiceAgent): that is a scope classification, this is an execution-form classification — every scope type can land as chat or headless form.

**Three-part Session and on-demand context assembly (R-CTX-4, finalized 2026-11-27 — authority: [session.md](session.md))**: one logical intent/task is completed by a **three-part Session**: **part 1 · background assembly** (LLM describes the command → tag analysis first consults CtxCache → three-way injection (tool usage / service descriptions and tags / global index and tags) → builtin RAG → similar sessions → developer_system locates the repo → layered organization → background ≤5k characters with per-block clickable provenance); **part 2 · pre-update execution** (repeated `ask` inquiries; **sessions have no commands** — the only possible action is a document pre-update draft, and **all commands are executed by the agent at a workflow agent node** (headless, two forms in §1); after user apply, enter part 3); **part 3 · attribute reconciliation** (apply-triggered: the LLM decides which documents' ref/tag/importance/metainfo need changes, **updated automatically by default** — the Judge gate is narrowed to gate only content-class Proposals). The mechanism layer (Relevance 0-100 / CtxCache / Importance anti-gaming / stable KV prefix) is unchanged, see concepts/context.md.

**One Service, one Agent**: each Service (system) has one responsible Agent (ServiceAgent); **the full design of the Agent↔Service communication protocol is in the instance repo runtime/agent-service-protocol.md**. Key points:
- **part-1 minimal base pre-insertion**: when handling an intent, the Agent first injects basic command conventions and the Service resource catalog Index (shelf tags), preferentially triggers `TagCtxShard` cache shards, and fetches full text itself for delta tags;
- **no information isolation among Agents inside a Service**: no SubAgent-level information isolation — the ServiceAgent decides for itself what to read and who to show it to;
- **one intent = one three-part logical Session** (reconnaissance segment → execution segment self-reuse → async summarization-evolution segment);
- a Service may **propose document updates** during runtime or part-3 async summarization (Proposal, dedup before submitting), and may **submit Ref-type records at runtime** (resolved resources registered along the way);
- **the default memory system lives in the Service's document management and CtxCache**: persistent experience is stored as documents in the Service document domain (Memory DocType, SQLite `docs DB` authoritative + Git export at release nodes — R-DOC-7 2026-11-28 revision), and hot session memory lands in per-Tag sharded `CtxCache` (capacity and extraction size both adjustable).

**Default Skill (system document and context query)**: when an Agent is invoked (root/upstream dispatches a task), it is by default fed "query this system and context" as a skill (the part-1 pre-inserted base) — a set of imperative tools (`context.find / pack / expand`, fetch documents by scope/name/DocType, read Status/recent events/recent related Sessions); the Agent obtains context by calling commands, not by guessing from memory. This skill belongs to the builtin base-loop call code (concepts/builtin.md), ships with the code and takes effect automatically.

**Global read-only tool injection and form boundary (2026-11-29 user ruling: "a session only has continuous read-only reading; it cannot modify the system")**: the conversational agent's (chat) tool surface = a **global read-only tool set** — query the ServiceDesc/Interface shelf (what capabilities each system offers, what it can do), context retrieval, read Status/events/run — **zero writes, zero execution**; execution-class capabilities (git clone, builds, code changes, external writes) belong **only** to workflow headless agent nodes. The boundary is mechanically enforced by the profile permission tier (chat profile has no execution permission tier), not a prompt convention. If a user asks in a session "what can a service do" → answer via read-only shelf query; to execute → land a draft → apply → workflow dispatch.

**Retrieval (tag core + 0–100 global relevance formula)**: on Session/Doc/TaskScheme updates, `tags[]`, `tagRelevance (0-100)`, `importance (0-100)`, optional `humanScore (0-100)` and `digest` are maintained automatically (export sidecars per R-DOC-6). Retrieval and ranking uniformly use the global relevance formula `Relevance(A, B) ∈ [0, 100]` (asymmetric Tag coverage + affinity propagation + BM25 + scope prior), with on-demand pagination, never importing the full corpus.

Two types:

- **builtinRoot** (RootAgent): the root Agent, Builtin scope, manages the life and death of Core, Scheme and other Agents. **Has a permission flag**: mounted with the builtin role `global/admin` (highest permission, built in by default, binding cannot be changed), goes through unified permission management, no bypass. **AUTOLEVEL uses the same mechanism as ordinary Agents**: autoLevel is configurable (default `ask`, also `auto`/`all`, with `all` requiring explicit authorization, A64). Cannot be deleted or disabled (hard rule fallback in the permission system).
- **ServiceAgent**: an ordinary Agent, referenced by a ServiceInstance to participate in convergence; may carry a Parent/Sub tree (parent-child = machine-level process dispatch + owner chain).

## 2. Boundary

**Is**: the executor that reads documents to make judgments; permission surface = the union of referenced ConnectorOps + Ref + Provider + Role mounts, trimmed by the permission system (P7).

**Is not**:
- not the author of documents: it does not tamper with Spec (P6 unchanged); its operation leaves **records** (see §6 rule 1) rather than per-write approvals;
- not a connector (it calls ConnectorOps, does not write glue code itself);
- not an attribute of Instance (a global object, referenced);
- not a resident daemon (started per task; the resident cadence is the Workflow engine's business).

## 3. Object structure

```yaml
apiVersion: core/v1
kind: Agent
metadata:
  name: ci-repair-agent
  scope: global
  labels: {tier: exec, domain: ci}
  ownerRefs: [{kind: Agent, name: dev-ops-root}] # ParentAgent
  spec:
  runtime: dsh # rootAgent default = dsh plugin; child agent depends on implementation: self-written go agent, direct opencode call, or continued dsh (described via ConnectorOps)
  mode: headless # chat (conversation with humans) | headless (background execution, default) — inquiry wording tracks mode: chat may ask humans in-session; headless only uses the default tools notification + approval (default tools injection); default workflows refuse to bind a chat agent
  subject: {user: builtin-user} # execution-subject identity bind (2026-11-27 user ruling: default agent nodes all bind this builtin user — user-system.md builtin single user + token authorization; default always builtin-user, explicitly overridden only in ldap/sso phase)
  autoLevel: auto # AUTOLEVEL: ask | auto | all (§3.1)
  connectorOps: # default mounts ConnectorOps (not the Provider type)
  - {ops: onedev-ci, as: onedev} # what runtime the child agent uses is described here (ops declare tools and environment)
  providers: # Provider binding: API accounts/interfaces (concepts/provider.md)
  - provider/llm-main
  refs: [ref/jenkins-docs]
  roles: [role/ci-approver] # object mounts a role (Role.on reverse reference; redundant here as a hint)
  escalate: root # default escalation up to root agent; if a role is mounted, both channels arrive
  docs权限系统: # verbatim YAML key from the Chinese source (document permission surface)
  read: [{scope: systems/developer-system/*}]
  onDemand: true # on-demand loading: implemented by the dsh session itself
  eventScopes: # explicit scope range of Events this Agent may consume/handle (event.md rule 19)
  - systems/developer-system
  - systems/developer-system/*
  subAgents:
  - {name: ci-verifier, spawn: machine-instance} # machine-level child process; runtime not limited to dsh (opencode/self-written agents both OK), dispatch/call described via ConnectorOps
  retry: {maxAttempts: 3, backoff: 30s*2^n, escalateTo: root} # default root, bind may be inserted optionally
status: # written back by the Workflow engine
  phase: Idle | Analyzing | Planning | AwaitingApproval | Executing | Verifying | Reporting | Failed
  workflow: default-task # currently running Workflow (agent.md task state machine = default-task)
  currentSession: {id, startedAt, docsLoaded: [...]}
  conditions:
  - {type: Healthy, status: "True", reason: heartbeat-ok}
```

### 3.1 AUTOLEVEL (intelligence/autonomy level)

| Level | Semantics |
|---|---|
| `ask` | ask a superior before acting: the parent agent (if any) or the human mounted via a role (resolved through the user system) |
| `auto` | automatic within whitelist/Scheme; escalate on boundary exit or failure |
| `all` | fully automatic without asking (only for explicitly authorized low-risk closed domains) |

**Default levels**:

| Agent | Default AUTOLEVEL | Reason |
|---|---|---|
| RootAgent (builtinRoot) | `ask` (default, configurable) | same mechanism as ordinary Agents: Root can also be configured to auto/all (`all` requires explicit authorization); with `ask` and no superior → ask the human mounted via a role |
| ServiceAgent | `auto` | routine tasks automatic within TaskScheme; high-risk still blocked by the permission system |

`all` always requires explicit declaration + permission-system approval (P8: a stronger model allows a higher level, the mechanism does not change).

**Permission dual-state default (2026-11-27 user ruling, permission.md rule 6)**: permissions by default need no control — **all permissions are granted directly** (zero approval friction for daily actions; AUTOLEVEL no longer blocks each item in the default state); the only mandatory gate = **explicit over-privilege requests pop up an authorization dialog by default**: when a tool call declares an escalated permission tier (e.g. `sandbox_permissions: danger-full-access`) and includes a `justification`, it must go through ApprovalNeeded → a console **authorization dialog** (human approval grants / denial is recorded), built in by default and not dependent on configuration.

## 4. Lifecycle (= Workflow `default-task`)

The task state machine is the builtin Workflow (concepts/workflow.md §1); the Agent defines no state machine of its own, only references it:

**Execution carrier = background execution (headless) agent (2026-11-27 user ruling)**: default-task and every Workflow run land only on agents with `mode: headless`; a conversational agent (chat) does not carry Workflow — it is the human interaction surface. "Asking a human" inside a run is carried by headless default tools: notification = the Notification delivery surface; approval = the `AwaitingApproval` gate anchor suspending → approved by a role holder (workflow.md rule 13). The engine validates `spec.mode` on dispatch; default workflows refuse to bind a chat agent.

```
Idle → (dispatch) Analyzing → Planning → [permission system hit → AwaitingApproval → human approve/reject]
  → Executing → Verifying → Reporting → Idle
Any state → Failed → backoff retry → over-limit Escalate (human mounted via role) → Idle
```

Simple dispatch uses `simple-shot` (Idle→Executing→Reporting). Tasks are idempotent and re-entrant: a task carries a taskId and a breakpoint; after an Agent crash the Workflow re-dispatches to resume.

## 5. Relationships with other concepts

- **referenced** by ServiceInstance (`agentRefs`), dispatched tasks by the Workflow engine.
- reaches the outside via ConnectorOps (tools and environment declared in ops); gets accounts via Provider; humans mounted via roles are resolved through the user system; Escalate defaults up to root, and if a role is mounted the role holder is reached in parallel (Notification delivery).
- child agents: machine-instance-level separate processes, **runtime not limited to dsh** (self-written agents, opencode, etc. are all acceptable), dispatch/call described or invoked via ConnectorOps; dispatched/interrupted/queried by the parent through a direct-control channel; permissions = **one-time full grant from the parent** (⊆ parent, only subtract, never add; on a runtime permission gap, ask the superior directly, which re-applies for the whole package and resends, see workflow.md §7 delegation model).
- builtinRoot deletion/disable requests are always rejected by the permission system (hard-coded); its permission binding (builtin role `global/admin`, A63) likewise cannot be changed/rebound/downgraded.

## 6. Design rules (revised)

1. Every PLAN of an Agent, and every completed Session (granularity depends on implementation), must be recorded as a document in the ServiceInstance (PlanDoc / SessionLog). Records are written via Apply (storage mechanism) — an after-the-fact trail, not per-write approval.
2. On-demand document loading is implemented by the dsh session itself (`docs权限系统.onDemand`); the Workflow only guarantees the L0 minimum mandatory load (Goal.acceptance + Rule summary).
3. Using ConnectorOps requires permission (ops union + permission-system trimming, P7 landing point); ops with `rollback.type: irreversible` (or `undo:none`, truly unrollbackable) require human review on every call.
4. Child agents are always dispatched as machine-level processes (`spawn: machine-instance`); any runtime-internal shared-process subagent is forbidden — isolation and direct control take priority over memory cost. **A child agent's runtime is not limited to dsh** (self-written agents, opencode, etc. are all acceptable); its dispatch and invocation go through ConnectorOps, with the same semantics as calling an external tool.
5. SubAgent permissions = one-time full grant from Parent (⊆ parent, only subtract, never add; no fine-grained per-step trimming); on a runtime permission gap, ask the superior to resend the whole package; cyclic parent-child relations are refused admission.
6. AUTOLEVEL changes go through Apply + the permission system (a privilege-escalation action); `all` requires explicit authorization.
7. builtinRoot cannot be deleted (hard rule unchanged).
8. **Mandatory constraint on the `scope` range of Events handled by an Agent (event.md rule 19)**: every Agent must explicitly declare, via `spec.eventScopes`, the range of event `scope`s it is allowed to handle (a ServiceAgent defaults to its owning `systems/<s>` and `systems/<s>/instances/*`; a child Agent's `eventScopes` must be $\subseteq$ its ParentAgent's `eventScopes`; only `builtinRoot` may hold `["*"]`); both dispatch routing and pull consumption must validate `event.metadata.scope ∈ agent.spec.eventScopes` on both sides; consuming events across scope boundaries is strictly forbidden, and part-1 reconnaissance pulls of "recent related events" default to non-hidden events only within this Agent's `eventScopes` (automatically filtering base-layer events such as `Heartbeat` with `visibility: default-hidden`).
9. **Process and session liveness is watched and recovered by `Heartbeat` (`pingheart`); high availability is out of scope at this layer (2026-11-26 user ruling)**: this layer explicitly does not design multi-replica HA (Non-HA) or complex cascading process leases; the liveness of Agents and machine-level child Agents is uniformly watched and recovered by the `Heartbeat` (`pingheart`) watchdog — loss of liveness triggers the `SessionStalled` / `HeartbeatLost` self-healing chain (inject "continue" to wake up → diagnose restart/re-dispatch → report).
- Terminal-state convention: this document shows only final results; change history lives only in git ([rule.md](../rule/rule.md)).

## 7. Feasibility analysis

| Risk | Level | Note | Mitigation |
|---|---|---|---|
| LLM does not guarantee convergence | ❗ high (mechanism backstop) | fixes may fail/oscillate/make things worse | Workflow onFailed (backoff + cap) + dry-run + undo + Escalate (conclusion unchanged) |
| Session records omitted | ⚠️ medium | "depends on implementation" granularity tends to loosen | PlanDoc/SessionLog are mandatory docTypes of Instance; missing records = drift (Workflow reconciliation) |
| machine-level child-process overhead | ⚠️ low (accepted) | one process per agent, memory doubled | explicitly accepted (architecture decision); in exchange for crash isolation + direct control + no shared state |
| on-demand loading misses key constraints | ⚠️ medium | a session deciding what to read may miss a Rule | L0 minimum mandatory load injected by Workflow (rule 2); SessionLog records docsLoaded so "what was read" is auditable |
| chat/headless inquiry wording mixed up | ⚠️ medium | headless wrongly using in-session question wording = dead wait with no responder | inquiry wording tracks `spec.mode`: headless tools have no in-session question wording, only the **notification + approval** default tools (builtin injection); Workflow engine validates mode on dispatch, default workflow refuses to bind chat agent |
| Provider/ops reference bloat | ⚠️ low | permission surface grows | union + permission-system trimming unchanged; warn about unreferenced Providers |

**Conclusion: feasible. This design relaxes write-path control and substitutes "records + grading" governance — like AUTOLEVEL, both are the landing of P8 (the mechanism does not assume model capability).**

## 8. Open questions

See open-questions.md#agent

## 9. Review annotation area

| Marker | Location | Note |
|---|---|---|
| | | |
