---
lang: en
translation_of: "../../../../concepts/cli.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../../concepts/cli.md is authoritative; consult it before relying on
  any wording here.
glossary: ../GLOSSARY.md
---

# CLI — the command line (a same-source control-plane projection: read surfaces / Apply / Event-triggered self-loop)

> **Non-authoritative translation** of
> [cli.md](../../../../concepts/cli.md). Terms follow
> [GLOSSARY.md](../GLOSSARY.md).

| Item | Value |
|---|---|
| Kubernetes analogy | kubectl (a terminal projection of the same apiserver) |
| Form | the `corectl` binary (core_system_workservice `cmd/corectl`; a control-plane client) |
| Scope | same as the viewer: read surfaces go through cored's existing read surfaces; write surfaces go through request-level subject permissions |
| Status | Finalized (terminal-state convention, rule/rule.md) |

## 1. Definition

The CLI is a **same-source projection** of console/desktop functions: anything the desktop can view or submit, the command line can do; both share the same control plane and the same permission/Apply/Event chain. The CLI introduces no second API, connects directly to no DB, and copies no state.

**The ignition of the self-loop is also a system event**: `corectl loop` publishes `LoopRequested`, which through event routing and the wake bridge causes the host to start a core-headless session; the external `ignite-loop.sh` is only a transitional transport and retires after the bridge passes acceptance (R-UX-8).

## 2. Boundary

**Is**: read-surface commands (report/status/get/workflows/runs/events/approvals/inbox/wakes/dispatches/sessions/proposals), write-surface commands (apply/event publish/tick/loop), and an automation entry (`--json` + exit codes).

**Is not**:
- not a chat UI: sessions/conversations still go back to the console (dsh host); the CLI v1 only reads session state and prints entry points;
- not a new write path: write commands go only through `POST /v1/apply` and `POST /v1/events`, the same permission/admission/event chain as the desktop;
- not an approval bypass: approve/reject remain existing approval actions (v1 only reads the ledger; action commands are the next segment);
- not direct runtime manipulation: no process killing, no file changes, no shell-command assembly;
- not a secret outlet: no printing of secret values (`/v1/secrets` emits names only).

## 3. Commands vs desktop

| Desktop (console) | CLI | Underlying |
|---|---|---|
| attention report | `corectl report` | aggregation of scheme + objects + workflows + runs + inbox + events |
| system tree/details | `corectl get ServiceDesc` / `get ServiceInstance` | `GET /v1/objects/{kind}` |
| document view | `corectl get <kind> <name>` / `cat <kind> <name>` | `GET /v1/objects/{kind}/{name}` |
| Workflows | `corectl workflows` / `runs` | `GET /v1/workflows` / `/v1/workflows/runs` |
| events | `corectl events` / `event publish` | `GET /v1/events` / `POST /v1/events` |
| approvals/inbox | `corectl approvals` / `inbox` | `GET /v1/approvals` / `/v1/inbox` |
| connections | `corectl get WorkService\|ConnectorOps\|Provider` | `GET /v1/objects/{kind}` |
| sessions | `corectl sessions` / `wakes` | `GET /v1/sessions` / `/v1/agents/wakes` |
| document editing (Apply) | `corectl apply -f <file> [--dry-run]` | `POST /v1/apply` (the only write entry) |
| self-loop ignition | `corectl loop` | `POST /v1/events` type=`LoopRequested` |

- global flags: `--server` (default `CORED_ADDR` → `~/.dsh/cored.addr`), `--subject`, `--role/--group`, `--json`, `--timeout`.
- a write command's default subject is `console-operator` + `role/global/admin` (overridable on the deploy side), same wording as the desktop's `config.applySubject`.

## 4. Event-triggered self-loop (not ignited from outside)

```
corectl loop
  → POST /v1/events {type: LoopRequested, dedupKey: <loop>:<round>}
  → eventbus (the same trunk: dedup/dispatch/event_log with zero bypass)
  → dispatch table {on: LoopRequested, dispatch: root-agent}
  → TriggerHub → WakeLog (wake projection /v1/agents/wakes)
  → WakeNotifier (explicitly enabled by CORE_SYSTEM_WAKE_ADDR)
  → POST host plugin /wake/spawn (fixed payload, no command execution)
  → host validates type=LoopRequested ∧ agent=root → single-flight pgrep
  → executes deploy-side config.loopCommand / CORE_SYSTEM_LOOP_CMD (fixed command)
  → core-headless loop session starts (loop-next.md + runtime guardrails)
```

Failure semantics (all explicit, never faking success):

| Situation | Behavior |
|---|---|
| `CORE_SYSTEM_WAKE_ADDR` not configured | cored only lands the wake projection, zero outbound (a pure-projection deployment has zero flips) |
| loop command not configured | host 503; the event is still accepted and recorded; explicit log |
| a loop is already running | host 200 `already-running` + **persistent pending** (same-cause merge, 0600); after the loop exits a timed retry auto-starts it; the event is not lost |
| host unreachable/startup failed | cored stderr note; the event is still accepted; the next event retries |
| cored unreachable | CLI exits nonzero with an HTTP error, no faked receipt |

`corectl tick` publishes `ReconcileTick`, triggering a core-workflow reconciliation run; it does **not** start a loop session — the two semantics are separate.

**Session end is also a CLI submission**: a loop session may not self-`setsid` ignite the next round; before ending, submit the next round with `corectl loop` (ignite-loop.sh guardrail 6). If the current round is still winding down at submission, the host returns `already-running` and lands a pending, auto-starting after exit — every round of the loop is driven by the event chain.

## 5. Lifecycle

submission (CLI/any subject) → event_log archiving → dispatch judgment → wake projection → host bridge startup/single-flight → loop session execution → SessionClosed / the next round's event → loop. Events may be lost or duplicated; loop correctness does not depend on a single event (P3 level-triggered), with the next `LoopRequested` or an inspection event re-triggering it.

## 6. Relationships with other concepts

- **Apply**: `corectl apply` is Apply's terminal entry; dry-run/permission/optimistic lock/events match the desktop.
- **Event**: `LoopRequested` is a registered event type; publication goes through the existing publication surface (source judged service-side, always human).
- **Workflow**: `ReconcileTick` triggers core-workflow; `tick` does not overreach into creating runs.
- **Agent**: the wake projection anchors root; the host bridge only starts deploy-side configured loop commands and invents no agent.
- **Console**: the same read/write surfaces; the CLI is a second entry beyond the desktop, not a second source of truth.
- **Permission**: the same request-level subject judgment; no role = rejection, no bypass.
- **Context**: a loop session still assembles four-family context at start per R-CTX-8.

## 7. Design rules

1. **same source**: every command must map to an existing read or write surface; the CLI has no independent state and no second API/DB.
2. **single write surface**: write commands go only through `POST /v1/apply` and `POST /v1/events` (secrets through the existing gated surface); direct DB/file/process access is forbidden.
3. **consistent subject**: the request-level subject follows the desktop wording; the admin default is only a deploy-side convenience and can be overridden to a restricted role.
4. **event ignition**: the sole self-loop trigger = the `LoopRequested` event; the external ignite script retires after bridge acceptance and may not run in parallel with event ignition.
5. **single-flight and dedup**: an existing loop session on the same host/profile = no duplicate startup, but the event **suspends as pending** (persisted, same-cause merged) and auto-starts after the loop exits; the event's dedupKey is supplied by the caller (default CLI timestamp).
6. **fixed command**: the host executes a deploy-side configured loop command; the event payload goes only into logs and participates in no command construction (zero injection surface).
7. **address discovery**: when the host is ready it writes `~/.dsh/cored.addr` (0600); the CLI's read priority is `--server` > `CORED_ADDR` > the file; the address belongs to the deploy side and is not in public repos.
8. **explicit degradation**: cored unreachable, bridge absent, command unconfigured, single-flight hit — all must have explicit output/status codes, never silent or faked success.
9. **auditable**: the event receipt's eventId/dedupKey, CLI subject and host spawned/already-running logs are mutually reconcilable; `--json` is for automation.
10. **no privilege expansion**: v1 provides no approval-action/session-send commands; the next segment still goes through existing gates with no bypass.
Terminal-state convention: this document shows only final results; change history lives only in git ([rule.md](../rule/rule.md)).

## 8. Feasibility analysis

| Risk | Level | Note | Mitigation |
|---|---|---|---|
| cored's random port makes the CLI unusable | ⚠️ medium | the port changes on every restart | the host writes `~/.dsh/cored.addr` when ready; the CLI reads it by default; `--server` overrides |
| duplicate loop startup | ❗ high | event replay / multiple subjects submitting → several loop sessions competing to write | host `pgrep -f` single-flight + `already-running`; event dedupKey; no repeated spawn |
| command injection | ❗ high | event payload enters shell | the host spawns only the fixed configured command, with an empty argument array and `shell=false`; the payload only enters logs |
| permission bypass | ❗ high | the CLI's default admin abused | the same subject judgment as the desktop; deploy-side override to a restricted role; public documents describe only the mechanism |
| bridge unavailable/host restart | ⚠️ medium | the event is accepted but the loop not started | explicit 503/log; the next event retries; the external ignite is retained until bridge acceptance (transitional) |
| event loss/reordering | ⚠️ low | one LoopRequested lost | level-triggered: the next event/inspection event re-triggers; no dependence on a single event |
| CLI/desktop dual source | ⚠️ low | the CLI assembles its own state | all reads go through cored's existing endpoints; no local state; `--json` passed through verbatim |
| address file overwritten by another profile | ⚠️ low | multiple profiles on one machine write the same file | only core-system configures `coredAddrFile`; other profiles do not write; file 0600 |

**Conclusion: feasible. The CLI is a thin client of the existing control plane; event ignition reuses the existing event bus/routing/wake surface, with only the host wake bridge and deploy-side loop-command configuration added — zero new write paths, zero new permission models.**

## 9. Open questions

See [open-questions.md#cli](../../../../open-questions.md) (three items: multi-profile address-file naming, approval/session commands, CLI watch).

## 10. Domain filtering (2026-11-29)

`--view core|business|all` domain filtering (default follows the profile: core profile=core, business profile=business; transitional period all), `get Concern`, `get ServiceDesc --scope business/<s>` — a same-source projection with the console. **Authority: [business-scope.md](business-scope.md) §2/§6** (this document keeps only a pointer).

## 11. Self-update declaration surface (deploy side; CLI read-only)

issue #41 (2026-11-29): **self-update is a deploy-side swap sequence, not a CLI v1 command**. The boundary in §2 is not loosened by self-update — the CLI still does not directly manipulate processes/files or assemble shells; it only reads the same control plane's audit projection (`corectl get ServiceInstance`, `corectl events`), adding no write path.

Declaration sequence (the order is the contract; if any step is missing one may not claim "deployed"):

```
pull --ff-only → build (with -ldflags commit stamp) → md5 comparison → swap (.bak archive + atomic mv in the same directory)
              → restart (a new binary does not take effect without restart) → probe (presence + version readback + optional HTTP) → trail (per-line audit ledger)
```

- **three idempotency/debounce layers**: ① installed commit == source HEAD → skip build; ② artifact md5 == installed md5 → skip swap; ③ `flock` single-flight + a debounce window (default 5 min) → repeated calls only record skipped. Any layer hit leaves the service untouched.
- **explicit failures**: `pull` is fast-forward only, divergence = failure exit (no merge/reset); build/swap failure keeps the current version; a probe failure = unverified, never faked as deployed.
- **execution gate**: the reference implementation `core_system_workservice/deploy/selfupdate_core.sh` is dry-run by default (writing the actions it would perform into the audit ledger); only an explicit deploy-side `SELFUPDATE_APPLY=1` performs a real swap and restart. Design repos/unit-test machines do not set that variable — this document declares the surface only and does not execute a restart on this machine.
- **reconcilable**: each of the seven steps has one audit-ledger line (pull/build/md5+swap/restart/probe/trail), with the ServiceInstance.status writeback + event_log following the same wording.

## 12. Review annotation area

| Marker | Location | Note |
|---|---|---|
| | | |
