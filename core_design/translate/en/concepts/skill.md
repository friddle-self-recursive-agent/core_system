---
lang: en
translation_of: "../../../../concepts/skill.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../../concepts/skill.md is authoritative; consult it before relying on
  any wording here.
glossary: ../GLOSSARY.md
---

# Skill — a cache of tool usage (session-layer experience)

> **Non-authoritative translation** of
> [skill.md](../../../../concepts/skill.md). Terms follow
> [GLOSSARY.md](../GLOSSARY.md).

| Item | Value |
|---|---|
| Kubernetes analogy | none (analogous to an image layer cache: what has been used stays, for direct reuse next time) |
| Form | a cache object at the Instance/Agent session layer (`systems/<s>/instances/<i>/skills/<name>.yaml`) |
| Scope | Instance (frequently used ones may be promoted to Global) |
| Status | Finalized (terminal-state convention, rule/rule.md) |

## 1. Definition

After an Ops has been used successfully somewhere, **the way it was used can be cached as a Skill**: a piece of practical experience about "how to use this tool here" (an injected prompt + call examples), loaded on demand by later sessions — the Agent need not relearn tool usage each time.

Three sources:
1. **Provider.llmPrompt** (a factory manual, static);
2. **real successful call patterns** (successful calls in SessionLog: parameters, ordering, pitfalls) → automatically/semi-automatically deposited;
3. **human-written** (essence fragments of a Runbook promoted).

## 2. Boundary

**Is**: a cache of tool usage (prompt + examples + applicability conditions).

**Is not**:
- not a TaskScheme (a Skill is experience about "how to use a tool well"; a TaskScheme is a deterministic step graph);
- not document-plane intent (a Skill is a cache, discardable and rebuildable at any time; losing it loses efficiency, not correctness);
- not a Plugin (it does not extend dsh; it is just text injected into the session).

## 3. Object structure

```yaml
apiVersion: core/v1
kind: Skill
metadata:
  name: onedev-build-report
  scope: builtin-developer-system/local-ci
spec:
  sourceOps: ops/onedev-ci # source tool
  when: {task: build-and-verify} # applicability conditions (task/scenario)
  prompt: | # injected prompt (derived from provider.llmPrompt + real-use corrections)
    write back build status with build-status rather than direct REST; before a failure retry, first read current state with gate-status…
  examples: # successful call examples (redacted)
  - {op: checkout, args: {ref: main}, outcome: ok}
  origin: {sessionRef: session-2026…, cachedAt: 2026-11-20}
  cache权限系统: {ttl: 30d, invalidateOn: {providerVersionChange: true}}
```

## 4. Lifecycle

cache at the use site (deposited after a successful session call) → loaded on demand by sessions (same mechanism as on-demand document loading, `docs权限系统.onDemand`) → a high-frequency Skill is promoted to Global (reused by many people/instances) or feeds back into Provider.usage/llmPrompt → automatically discarded on expiry/invalidation (TTL, provider version change, rising example failure rate).

## 5. Relationships with other concepts

- upstream: ConnectorOps (source tool), Provider.llmPrompt (factory draft), SessionLog (real-use record).
- consumption: injected on demand into Agent sessions (the "task-relevant Skill set" sits at the same level as the L0 minimum mandatory load).
- console: Skills are visible (which tools are used proficiently, how much experience is cached) — a kind of resource-tree node.

## 6. Design rules

1. A Skill is a cache, not truth: whenever a Skill conflicts with the Provider contract, the contract wins and the Skill is invalidated.
2. Deposition is automatic, promotion is human (promotion to Global goes through Apply + human review).
3. Examples must be redacted (the credential-pattern scan follows the same rule).
4. `invalidateOn.providerVersionChange` defaults to true (when the tool changes, the experience is void).
- Terminal-state convention: this document shows only final results; change history lives only in git ([rule.md](../rule/rule.md)).

## 7. Feasibility analysis

| Risk | Level | Note | Mitigation |
|---|---|---|---|
| wrong experience cached and amplified | ⚠️ medium | one lucky success deposits a bad Skill | example failure-rate monitoring; invalidation on contract conflict; TTL backstop |
| cache bloat | ⚠️ low | Skills accumulate | eviction by reference heat (LRU) + TTL |

**Conclusion: feasible. Essentially a prompt/example cache, a purely incremental mechanism whose risk is boxed in by the "cache is not truth" principle.**

## 8. Open questions

See open-questions.md#skill

## 9. Review annotation area

| Marker | Location | Note |
|---|---|---|
| | | |
