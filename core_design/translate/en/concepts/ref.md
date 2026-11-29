---
lang: en
translation_of: "../../../../concepts/ref.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../../concepts/ref.md is authoritative; consult it before relying on any
  wording here.
glossary: ../GLOSSARY.md
---

# Ref — declarative logical reference (say "what is wanted", not "where it is")

> **Non-authoritative translation** of
> [ref.md](../../../../concepts/ref.md). Terms follow
> [GLOSSARY.md](../GLOSSARY.md).

| Item | Value |
|---|---|
| Kubernetes analogy | Service name/DNS (logical name → address resolved by the authority); a declarative form of ExternalName |
| Form | object: `global/refs/<name>.yaml` or `refs/` inside a system directory |
| Scope | Global or System ("whether a Ref belongs to a System or Global" → decided by the Scope rules) |
| Status | Finalized (terminal-state convention, rule/rule.md) |

## 1. Definition

A Ref is mostly a **description/declaration**: it declares "what I need" — which system resolves it, what type it is, and key parameters (e.g. a project name). **At runtime the corresponding system is asked to find the instance**: the real address is managed and returned by the pointed-to system.

A typical example:

```
I need onedev source code
  → Ref declaration: resolve.system = developer-system, type = code, params.project = onedev
  → runtime: request resolution from developer_system
  → developer_system returns the real code address (git@…/onedev.git)
```

**This is how systems are decoupled**: the consumer writes only a logical declaration; the physical mapping (real address, where it is hosted, which environment) belongs to the owning system's control surface. Changing hosting or environment touches only the owning system; all referencing parties need zero changes.

## 2. Boundary

**Is**: the logical declaration (resolver + type + params) + lifecycle + resolution-result cache (an in-memory/redis cache table: ask across Services by default, and put the answer in the cache; **the cache does not conflict with permissions** — a cache hit does not bypass permission judgment).

**Member cap**: none — measure actual scale after v1 stabilizes; no preset quota.

**Is not**:
- **not an address**: the address is the resolution **result** (`status.lastResolution`), not written in spec;
- not a WorkService (that is external-system adoption; a Ref is a demand declaration);
- not an internal URI (internal document-store references still use `system://`; Ref targets external/cross-system resources);
- does not manage address validity: **reachability probing and address management belong to the resolver system**;
- does not copy content (only declares and resolves).

## 3. Object structure

```yaml
apiVersion: core/v1
kind: Ref
metadata:
  name: onedev-source
  scope: developer-system # declaring party's scope
  ownerRefs: [{kind: Agent, name: ci-repair-agent}] # whoever declares is responsible
spec:
  resolve: # declares "what is wanted"
    system: developer-system # which system desc resolves it (resolver)
    type: code # code | doc | url | resource | service
    params: {project: onedev} # e.g. project name
    purpose: "fetch source for ci build"
    ttl: 90d # declaration validity (optional)
status:
  lastResolution: # written back by the resolution action (cache)
    at: 2026-11-20T10:00:00Z
    by: developer-system/local-ci
    value: "git@host:onedev/onedev.git"
    cacheTtl: 10m
```

## 4. Runtime resolution

```
resolve(ref)
  → route to that system by resolve.system (its Agent/ConnectorOps provide the resolve capability)
  → return the real address/instance → write status.lastResolution (cached with cacheTtl)
  → use the cache directly while valid; re-resolve on expiry/invalidation event
failure: resolver unavailable → degrade with stale cache + Event(warn); no cache → Event(error) → notify the owner declaration
```

## 5. Lifecycle

declare (built by whoever uses it, ownerRef mandatory) → runtime resolution + caching → ttl expiry / resolver change → Event notifies owner → renew / change declaration / let it die → ownerless cleanup (unchanged).

## 6. Relationships with other concepts

- **the main decoupling battlefield**: `ConnectorOps.config`'s endpointRef/project references and WorkService endpoints are all logical declarations (real addresses resolved by the owning system).
- the resolver system manages physical mappings with WorkService + Ops (developer_system managing the scm address table is part of its ImplDoc).
- Skill/SessionLog record resolution results (auditing "which address was used at the time").

## 7. Design rules

1. `Ref.spec` must contain no physical address (http://, git@, oss:// etc. are allowed only in resolution results) — appearing triggers a lint warning (decoupling locked syntactically).
2. `resolve.system` must point at an existing ServiceDesc, and that system must declare resolution capability for the corresponding type (Scheme validation).
3. A resolution result must carry `cacheTtl`; a resolution failure must emit an Event.
4. Resolution-chain depth ≤2 (A's ref resolved by B, B may not recursively resolve via another ref); check for cycles at repo creation.
5. owner must be attached; internal document references do not use Ref.
- Terminal-state convention: this document shows only final results; change history lives only in git ([rule.md](../rule/rule.md)).

## 8. Feasibility analysis

| Risk | Level | Note | Mitigation |
|---|---|---|---|
| latency of the extra resolution hop | ⚠️ low | each address fetch asks the resolver | cacheTtl caching + invalidation-event-driven re-resolution |
| cyclic resolution | ⚠️ low | A→B→A | rule 4 depth limit + cycle check |
| resolver single point | ⚠️ medium | developer_system down → no address | cache degradation + Event + owning system's own HA |
| declaration/implementation drift | ⚠️ low | misspelled params cannot resolve | Event on resolution failure; lint vocabulary for common params |

**Conclusion: feasible. Equivalent to putting DNS/service discovery into the document plane — a purely incremental mechanism with immediate decoupling benefits.**

## 9. Open questions

See open-questions.md#ref

## 10. Review annotation area

| Marker | Location | Note |
|---|---|---|
| | | |
