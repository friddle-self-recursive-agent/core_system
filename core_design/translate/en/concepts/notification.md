---
lang: en
translation_of: "../../../../concepts/notification.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../../concepts/notification.md is authoritative; consult it before relying
  on any wording here.
glossary: ../GLOSSARY.md
---

# Notification — notifications (one Scheme, one Instance)

> **Non-authoritative translation** of
> [notification.md](../../../../concepts/notification.md). Terms follow
> [GLOSSARY.md](../GLOSSARY.md).

| Item | Value |
|---|---|
| Kubernetes analogy | a declarative form of Alertmanager's route/receiver |
| Form | type (Scheme registration) + instance object: `global/notifications/<name>.yaml` |
| Scope | Global (overridable per system) |
| Status | Finalized (terminal-state convention, rule/rule.md) |

## 1. Definition

Notification is the declaration of "delivering things in the system that people should know about to the people": **one notification channel configuration = one type registered in Scheme + one creatable instance**. Trigger sources hook into Events (ApprovalNeeded/Escalate/critical events), routing targets are role holders (humans resolved via the user system), and channels go through Providers (im/email/webhook).

"One Scheme, one Instance" means: a Notification **type** (e.g. im notification, email notification, webhook callback) is registered in Scheme; each channel lands one **instance** object — adding a channel = creating an instance, with no code change.

## 2. Boundary

**Is**: the routing and channel declaration of outbound notifications.

**Is not**:
- not an Event (an Event is an in-system signal; a Notification is outbound delivery — an Event triggers a Notification, not the reverse);
- not a Role (a Role defines permissions and mounts; a Notification defines "how to deliver to a human"; delivery targets resolve by default to Role.on holders, falling back to the root agent when there is no mount);
- not the observation surface (the observation surface = a human actively looking; a Notification = the system proactively calling out).

## 3. Object structure

```yaml
apiVersion: core/v1
kind: Notification
metadata:
  name: approval-im
  scope: global
spec:
  channel:
    kind: im # type annotation (the notification type registered in Scheme)
    provider: provider/im-feishu # channel account bundle
    on:
      events: [ApprovalNeeded, Escalate, HeartbeatLost]
      severity: [critical, warning]
    route:
      to: role-holders # resolve the holders of Role.on mounting relationships (user-system projection); no mount → root agent
      dedup: {window: 10m} # same-cause aggregation, preventing bombardment
    template: {ref: ref/notify-tpl} # copy template (may be absent, using builtin)
status:
  delivered: {last24h: 12, failed: 0}
```

## 4. Lifecycle

registration (via Provider validation: channel reachability probe) → event subscription → delivery (incl. dedup, failure retry → degradation to backup channel) → silence windows (optional oncall-schedule linkage) → deregistration.

## 5. Relationships with other concepts

- upstream: the Event bus (subscribing by `on.events`+severity).
- downstream: Provider (im/email/webhook accounts and channels) → ConnectorOps (when not a direct connection).
- object: Role mounting (when `route.to=role-holders`, resolve the holders of `Role.on`).
- a Workflow's Escalate exit and the permission system's ApprovalNeeded default-connect to one Notification instance (by default `approval-im`).

## 6. Design rules

1. critical must have a reachable channel (a system whose critical events have no Notification coverage raises a warning when the system is created via the permission system — the notification surface may not dangle).
2. a dedup window is mandatory (aggregation by dedupKey); after retry failure, degrade (im→email→webhook log).
3. notification content carries no sensitive plaintext (the credential/key pattern scan follows the same rule).
4. delivery records go into the ops DB (linked to approval/escalate audits).
5. **notification-stage gate** (v0.35, the machine-readable landing of root causes 3/4 of the KI-001 email storm): a notification is triggered only by **phase-terminal facts** — on the event axis, the human-attention terminal family (ApprovalNeeded approval promotion, Escalate, HeartbeatLost, SessionStalled — KI-003: stalling is a human-attention fact, in the same family of liveness terminals as HeartbeatLost) always passes; on the run axis, other events (progress facts such as DocApplied) require the involved owner's current run phase to have reached a terminal state (the declared sequence tail = the Report phase complete, or a terminal anchor) as endorsement, with no run evidence surface = fail-closed block. **Apply writes do not trigger user notifications** (apply ≠ phase completion); gated events still leave traces, archive and advance the run (the gate acts only on the user-notification surface; the `gated` block count is queryable). Three gates in order on the delivery surface within one window: minLevel filtering (declared in `on.levels`) → the stage gate → `dedup.window` aggregation (at most one message per dedupKey per window, with the rest counted as `deduped` and queryable but not projected — discriminator: N injections of the same key within a window produce 1 actual send).
6. **bind-user channels and page fallback (the KI-003 reporting surface)**: a notification's default delivery targets = the session's bind user and the Role.on holders. **Channels follow what is configured**: whatever channel the bind user (or Notification instance) has configured is used (email/im/webhook); **no channel configured = no notify** — no outbound, no push, no email; that notification is **displayed only on the page** (console notification center/session page: severity, object chain, evidence pointer) — "no notify means no notify". Approval escalations (ApprovalNeeded/Escalate) and human reporting of session stalls follow the same wording; the outbound surface remains subject to the stage gate and dedup.window (rule 5), while page display is not suppressed by dedup.
- Terminal-state convention: this document shows only final results; change history lives only in git ([rule.md](../rule/rule.md)).

## 7. Feasibility analysis

| Risk | Level | Note | Mitigation |
|---|---|---|---|
| channel depends on external availability | ⚠️ low | IM webhooks may fail | retry + multi-channel degradation + failed delivery into dead-letter alarms |
| notification bombardment | ⚠️ medium | event storms carry over | dedup window + severity filtering + rate cap |

**Conclusion: feasible. An Alertmanager-proven pattern, declarative with no new risk.**

## 8. Open questions

See open-questions.md#notification

## 9. Review annotation area

| Marker | Location | Note |
|---|---|---|
| | | |
