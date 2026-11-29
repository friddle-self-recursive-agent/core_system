---
lang: en
translation_of: "../../../../concepts/task-scheduler.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../../concepts/task-scheduler.md is authoritative; consult it before
  relying on any wording here.
glossary: ../GLOSSARY.md
---

# TaskScheduler — multi-task concurrency scheduling (unrelated tasks run agents in parallel, related tasks serialize/wait)

> **Non-authoritative translation** of
> [task-scheduler.md](../../../../concepts/task-scheduler.md). Terms follow
> [GLOSSARY.md](../GLOSSARY.md).

| Item | Value |
|---|---|
| Kubernetes analogy | a Job/queue controller (adjustable concurrency + dependencies/mutual exclusion) |
| Form | a `Task` document object + the cored scheduler + the host agent spawn bridge; task state lands in ops/Status |
| Scope | Global / System / Instance (by `Task.scopeRef`) |
| Status | Finalized (terminal-state convention, rule/rule.md) |

## 1. Definition

A TaskScheduler turns "things to be done" into a concurrently runnable task queue: **tasks with no correlation start agents simultaneously; related tasks queue/serialize**. Concurrency is adjustable (global/service/repo/per-task), failures are isolated, and results land via Apply/the merge queue.

In one line: **not all work is crammed into one self-loop session; unrelated tasks run in parallel, related tasks queue.**

## 2. Boundary

**Is**: a task's dependency/write-set/mutual-exclusion declarations, readiness judgment, concurrency control, agent startup, leases and failure isolation, task state and observation.

**Is not**:
- not a Workflow phase machine (a Workflow = one loop rule; a Task = one unit of work in a queue);
- not a TaskScheme (a TaskScheme = the deterministic step graph inside one task; a Task = the cross-task scheduling unit);
- not a permission/Apply bypass (task artifacts still land via Apply/approval/the merge queue);
- not unlimited concurrency (there are default caps and backpressure; adjustable but maxing out is discouraged).

## 3. Structure

### 3.1 The Task object

```yaml
apiVersion: core/v1
kind: Task
metadata: {name: "fix-gate-123", scope: self-recursive-core}
spec:
  title: "fix developer-system gate's consecutive failures"
  summary: "locate and fix the gate failure; acceptance = 3 consecutive green dev-delivery rounds"
  source: proposal | event | drift | manual | loop
  sourceRef: proposal/global/xxx | event/evt-... | DriftReport/...
  scopeRef: {kind: ServiceDesc, name: developer-system}   # impact domain
  dependsOn: [task/global/upgrade-base]                   # dependency DAG (may cross scopes)
  touches:                                                # write set (conflict judgment)
    repos: [core_system_workservice]
    paths: [internal/workflow/, cmd/cored/]
    objects: [Workflow/global/dev-delivery]
    exclusive: [deploy/prod]                              # exclusive resource (same value = mutual exclusion)
  priority: low | normal | high | critical
  agent: agent/global/dev-1                               # optional: a designated executing agent
  workspace: {mode: worktree | inplace, base: main, branch: "task/<name>"}
  limits: {maxConcurrent: 1, timeout: 45m}                # optional: a per-task override
status:
  phase: queued | ready | blocked | running | verifying | done | failed | canceled
  attempts: 0
  agentSession: session-...                               # host session ID
  dependsOn: [...]                                        # a projection of current dependency state
  lastAction: "..."                                       # one sentence (for humans)
  lastError: "..."                                        # the failure reason (for humans)
```

### 3.2 Scheduler configuration (`scheme.runtime.taskScheduler`)

```yaml
runtime:
  taskScheduler:
    enabled: true
    maxConcurrent: 4            # global concurrency cap (adjustable)
    perService: 2               # per-service concurrency cap
    perRepo: 1                  # per-repo serial by default (worktree/merge safe; adjustable)
    strategy: independent-first # first run tasks with no dependency and disjoint write sets
    conflictPolicy: serialize-overlap  # dependsOn overlap / touches overlap / same exclusive value → serialize/block
    leaseTtl: 30m               # task lease (preventing zombies)
    maxAttempts: 2              # failure retries (isolated, not dragging down unrelated tasks)
    spawn: "host:/task/spawn"   # the host agent spawn bridge (one dsh session per task)
```

**Adjustable**: global/service/repo caps, leases, retries and the conflict policy all come from scheme (effective via Apply); a single task's `limits` may override (only tighten, never loosen a global hard cap).

### 3.3 Correlation/conflict judgment

Two tasks may run concurrently iff:
1. `dependsOn` has no (transitively) unmet dependencies;
2. `touches.repos/paths/objects` do not intersect;
3. `touches.exclusive` has no identical value (e.g. `deploy/prod`, `db/migrate`);
4. `maxConcurrent/perService/perRepo` are not exceeded.

Conservative by default: **the same repo serializes even with disjoint paths (`perRepo:1`)**; loosening requires explicitly adjusting `perRepo` together with worktrees/the merge queue. Different services with disjoint write sets may run in parallel.

### 3.4 Execution topology

```
Task(queued) → scheduler (dependencies/write sets/caps)
  → ready → lease → host /task/spawn (one agent session per task)
  → agent execution (worktree/branch or Apply)
  → task Verify (per rule-verification: code/agent/human)
  → merge/Apply landing (related landings serialize)
  → done / failed → unlock dependent tasks
```

- The host spawn bridge is in the same family as the `LoopRequested` wake bridge: fixed commands/args, payloads do not enter shell, single-flight, leases.
- The same write set/same object/same exclusive resource never runs concurrently; a conflict means `blocked` (human-visible), not a silent queue.
- Failure isolation: one task's failure blocks only its dependents, while unrelated tasks continue; after the retry limit, `failed` + Escalate/notification.

## 4. Lifecycle

1. Task sources: an approved Proposal, an Event/Drift, a manual request, or loop-handoff split items; written into a Task object (Apply).
2. The scheduler tick: recompute dependencies/write sets/caps → select the ready set → lease → spawn.
3. The executor: an agent session; state/heartbeat/last action are written back to `Task.status` (a system write).
4. Verify: per rule verification (code → ConnectorOps; agent → agent); failure → failed/retry/escalation.
5. Landing: code via worktree/branch + the merge queue; documents via Apply; a successful landing → done → unlock dependents.
6. Cancellation/timeout: lease expiry → reclamation/re-dispatch (idempotent); a human may cancel.

## 5. Relationships with other concepts

- **Workflow**: a Workflow handles "when to look / how to loop"; a TaskScheduler handles "how to do many things in parallel". `LoopRequested` is a single-loop ignition; multiple tasks are driven by the Task queue.
- **Proposal**: an approved Proposal may generate a Task (`source=proposal`), retaining acceptance/landing.
- **Agent**: one agent session per task (or a designated agent); concurrency is constrained by Agent/pool capacity.
- **ConnectorOps**: the code carrier of task execution/merge/verification; the spawn bridge belongs to the host tool surface (no new connector driver).
- **Apply / the merge queue**: the only landing path for task artifacts; concurrent writes to the same object/path are prevented by write-set mutual exclusion.
- **Console**: the task center `#/tasks` / `#/task/:id` shows concurrency lanes, status, nodes, sessions and approvals; see console-ui §16.
- **Permission**: task creation/scheduling/cancellation follow Roles; an agent's permissions still follow the mounted union, not expanded by concurrency.

## 6. Design rules

1. **concurrent only when unrelated**: no dependency ∧ disjoint write sets ∧ no exclusive-resource conflict; any failure = serialize/block.
2. **conservative by default**: `perRepo:1`, a per-service cap of 2, a global cap of 4; loosening goes through Apply with traces and rollback.
3. **adjustable**: four levels of caps (global/service/repo/task); only tighten, never loosen hard caps; config changes = Apply.
4. **isolated workspaces**: code tasks use worktree/branch; never concurrently write main; landing goes through the merge queue, with conflicts explicitly `blocked`.
5. **one agent session per task**: the host spawn bridge uses fixed commands/args; payloads do not enter shell; single-flight + lease + idempotency.
6. **failure isolation**: a failure blocks only dependents; unrelated tasks continue; after the retry limit, failed + Escalate, never silent retries.
7. **task state is system-written**: phase/lastAction/agentSession may only be written back by the scheduler/executor; a human changes only spec.
8. **observable**: Task.status + `TaskStateChanged` events + the task center; any in-progress task can be seen in one place ("what is being done / where it is stuck / who is doing it / next step").
9. **no verification bypass**: a task must pass Verify before completion (code/agent/human, R-TYPE-3); a verification failure may not reach done.
10. **budget and backpressure**: concurrency is constrained by LLM/machine/quota; over-limit tasks queue without burning quota; queue backlogs are visible.
11. **concurrent conflicting tasks are intercepted at the Apply gate and asked directly "pause the first or abandon the current task" (2026-11-26 user ruling)**: even if two concurrent tasks did not declare overlapping `touches` during scheduling, at the landing `Apply` (or the merge queue) the optimistic lock intercepts them. After the first task Applies, the second judges at the gate whether a material conflict exists; if so, it **suspends immediately and asks a superior Agent or human: "pause the first task (`pause-first`) or abandon the current task (`abort-current`)?"** — background mutual stepping between two tasks is never allowed.
12. **Task watchdog: startup traversal + hang reclamation + auto keepalive (2026-11-28 user ruling "after service startup there should be a watchdog traversing unfinished agents, auto-keeping them alive; problems go through the ERROR flow; theoretically unresolvable ones must have human intervention" — closing issue #1 "a Task hung in running after a spawn-bridge headless abnormal exit with no watchdog reclamation")**:
    - **three-state judgment (with the account as source of truth)**: for tasks with `phase∈{running,verifying}`, judge each as `alive` (the agentSession's session account advances / a heartbeat exists) | `stalled` (past `leaseTtl` with no heartbeat but the account exists) | `orphan` (the spawn process is dead ∧ the account has stopped updating — **a dead spawn pid ≠ a dead task**, the pid is the starter, not the executor; closure of the session account governs); an absent liveness projection (sessions) does not participate in judging death (event.md rule 14c② scan-basis wording).
    - **startup traversal**: the watchdog's first tick after service startup performs a full traversal of unfinished Tasks (queued/ready/blocked/running/verifying) to rebuild the current state and leases (preventing lost accounts on restart), applying the three-state judgment to each; orphan/stalled items enter the handling chain directly.
    - **auto keepalive chain**: orphan/stalled → **idempotently re-pull headless within `maxAttempts`** (a single-flight lock prevents double pulls, with a `lastAction` trace "pull N/3") → a successful re-pull = keepalive (no error event); re-pulls exhausted → `phase=failed` + `TaskStalled` (error-level, event.md rule 14c④ diagnostic payload: lastAction/judgment evidence/state-query anchor) + Escalate — **humans intervene only at this point**, and the watchdog does not bypass the approval chain on its own.
    - **agent-side landing = an LLM keepalive prompt (2026-11-28 user ruling "theoretically the landing should be in the workflow node's agent scheme, namely the llm prompt")**: keepalive has two halves — the engine half (this rule's scan/judgment/re-pull backstop) + the **agent half = the node agent scheme's `keepalivePrompt`** (workflow.md §1.3's click-to-configure item; the spawn bridge payload carries this section too): injected with the system prompt on startup, the agent session participates in keepalive autonomously — periodic heartbeats, resume on receiving a "continue" injection, proactively reporting special states through the ERROR flow, and explicitly declaring escalation rather than spinning and pretending to work when it confirms it cannot resolve.
    - **sole terminal-state wording**: a task's death may only be judged by the watchdog from account closure and landed as `failed`; no path (incl. recovery restart) may rewrite `running` directly to `done` — done must come from the executor's Verify-passing writeback.
Terminal-state convention: this document shows only final results; change history lives only in git ([rule.md](../rule/rule.md)).

## 7. Feasibility analysis

| Risk | Level | Note | Mitigation |
|---|---|---|---|
| concurrent write conflicts | ❗ high | multiple agents stepping on each other in one repo/path | write-set mutual exclusion + worktree/branch + the merge queue + `perRepo` default 1 |
| dependency judgment errors | ⚠️ medium | a missing dependency declaration causes disorder | explicit `dependsOn` + conservative `touches` conflicts + visible `blocked` |
| resource/quota exhaustion | ⚠️ medium | multiple agents call the LLM/machine at once | global/service/repo caps + budget/backpressure + quota hold |
| task zombies/lease leaks | ⚠️ medium | an agent crashes/disconnects | `leaseTtl` + reclamation/re-dispatch (idempotent) + heartbeat/last action |
| merge conflicts | ⚠️ medium | parallel branches conflict on landing | serialized merge queue + a rebase-retry limit + human escalation |
| observation fragmentation | ⚠️ medium | many tasks/sessions are hard to find | the task center + bidirectional session/workflow links + status events |
| privilege amplification | ❗ high | concurrent agents share credentials | each task's subject/mounted union is unchanged; a fixed spawn bridge command; no shared secrets |
| scheduler complexity | ⚠️ medium | a new component | a thin scheduler: DAG + write sets + caps; execution/verification/landing reuse existing Agent/Apply/Verify |

**Conclusion: feasible. The scheduler only "selects tasks + limits concurrency + starts them"; execution/verification/landing all reuse the existing Agent/Apply/Verify. The biggest risk is write conflicts, contained by write-set mutual exclusion + worktrees/the merge queue.**

## 8. Open questions

See [open-questions.md#task-scheduler](../../../../open-questions.md) (default concurrency values, Task-DAG persistence, spawn-bridge session association, and merge-queue implementation).

## 9. Review annotation area

| Marker | Location | Note |
|---|---|---|
| | | |
