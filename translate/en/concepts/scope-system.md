---
lang: en
translation_of: "../../../concepts/scope-system.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../concepts/scope-system.md is authoritative; consult it before
  relying on any wording here.
glossary: ../GLOSSARY.md
---

# ScopeSystem — the business-domain layer (scope-service / Concern / default Workflow hierarchy / registrable scheme objects / soft-hard two-tier isolation)

> **Non-authoritative translation** of
> [scope-system.md](../../../concepts/scope-system.md). Terms follow
> [GLOSSARY.md](../GLOSSARY.md).

| Item | Value |
|---|---|
| Kubernetes analogy | a "tenant domain" above Namespace: a **top-level domain** (`core`/`business`/`shared`) orthogonal to the four-level builtin/global/system/instance scope |
| Form | a concept rule (this document) + registration in `core/scheme.yaml` + business semantics in the CBS repo's `docs/concerns.md` / `specs/scope-domains.md` |
| Scope | core_system (mechanism/contract authority); the CBS repo (business-semantics authority, pointing back here) |
| Status | Finalized (scope=namespace is registrable: custom workflows/docTypes/systems are registrable objects; isolation is two-tier — soft (session/entry isolation) and hard (directory + scope validation)) |

> This document is the **single authority** for the scope domain. scope.md / session.md / workflow.md / servicedesc.md / interface.md / cli.md keep only pointers and do not copy the body.

## 1. Why this layer exists

core_system is the mechanism base; business semantics (concerns, business metrics, business workflows) do not belong in the mechanism layer. This layer turns "business extension" from "modify core" into "**Apply a scope-service inside a scope**" — zero mechanism changes, with concepts/default flows/rules/agents self-contained at the business layer.

## 2. Domain: a top-level cut of scope

**Directory = domain + scope** (core changes directories, business adds directories):

| Domain | Directory | Covers | Whose perspective |
|---|---|---|---|
| `core/` | the existing core tree, re-parented into a directory | builtin and global mechanism objects, `systems/builtin/*` | the core console |
| `business/<system>/` | a new physical directory | the business-system itself + imported systems (`origin.role=business`) | the business console |
| `shared/` | shared mechanism objects | Event / Role / Provider / base Workflows | visible on both machines (read-only projection) |
| `devops/` | `systems/devops/` (a fourth domain, domain = directory) | the devops body's own scope-service (`scopeRole: scope-agent`, bound to `agent/devops-agent`, one scope one service one agent) + SRE workflows/pages/Metrics | the devops console (the profile defaults to the devops domain, shared as a read-only projection, `view=all` transitional) |

- **all registration surfaces gain `domains` + `defaultScope`**: `kinds` / `docTypes` / `eventTypes` / `metrics` / `workflow` / `Concern` all carry domain annotations (machine-readable in scheme.yaml);
- **display**: the core console defaults to `view=core` (shared collapsed), business to `view=business` (shared collapsed); `view=all` is the transitional default, switching to a graded default once domain annotations are complete;
- **isolation is a cut, not a wall**: soft isolation (see §5), no hard blocking of cross-cut information.

## 3. scope-service (the sole seam of a domain)

A ServiceDesc's optional role field `scopeRole: scope-agent`:

```yaml
metadata: { name: <system>-scope, scope: business/<system> }
spec:
  scopeRole: scope-agent                # new field; absent = an ordinary service
  agentBinding: agent/<system>-agent   # bidirectional uniqueness: one scope one service one agent
  concepts:                             # a concept host (defined at the business layer)
    kinds: [Concern]
    metrics: [<biz-metric>@business]    # Metrics@business scope, no BusinessMetrics created
  defaultWorkflows:                     # default workflows (business-template)
    - {name: <biz>-reconcile, tier: business-template}
  provides:                             # the only surface interacting with core
    - {interface: scope-contract, version: v1, impl: ops}
    - {interface: concern-contract, version: v1, impl: ops}
  rules:                                # rule interaction (R-TYPE)
    - {ruleId: R-BIZ-C1, type: lint, checker: concern-gate-check}
```

**Three lints** (scheme validation): ① a scope with `scopeRole=scope-agent` must carry a domain prefix; ② at most one scope-service per scope; ③ an agent binds at most one scope-service (bidirectional uniqueness).

**registered into core (zero core change)**: `provides` points at registered contracts → Interface lint (op set ⊇ contract) → a rule checker verifies the gate → enters the scheme domain view → the console filters by domain. core needs only the two pre-existing Interfaces `scope-contract` / `concern-contract`; core does not know Concern's internal structure.

## 4. Default Workflow hierarchy + Concern

**Hierarchy**: `builtin-default` (core factory, with immutableNodes untouched) → `business-template` (a scope-service's `defaultWorkflows`, carried on import) → `instance` (a fork copy, changing only binding values/approval tiers). core only recognizes the default implementation + the contract.

**Concern**: a business-worded declaration of Monitor+AgentRun, **declared only, not executed**. The detailed schema is in the CBS repo's `docs/concerns.md`; the compilation mapping: `target`→WorkService.data, `watch+condition`→Metrics/DataMetrics thresholds→a `MetricThreshold` event, `action`→Event dispatch / a three-part draft / a Workflow (in the core-system-developer-loop entry form). `gate` defaults to human, and `brakes` reuse the Workflow mandatory defaults. **Aligning gate/brakes tiers with the CBS five gates is a deferred item**.

**No BusinessMetrics**: Metrics already appliesTo ServiceDesc (a business system is also a ServiceDesc), so business metrics = Metrics@business scope; creating another type would be a dual source.

## 5. Soft-isolation session (one agent, two forms)

The agent bound to a scope-service runs two session forms, differing only in injection:

| Cut | consultation form (human and documents, three-part) | execution form (engine and system, a workflow service node) |
|---|---|---|
| `sessionScheme` | `business-consult` | `business-exec` |
| `llmPrompt` | business wording | **mechanism wording — it must understand how core is implemented** |
| `docsPolicy.read` (ref define) | `business/<scope>/*` + `shared/*` | plus `core/*` |
| `docsPolicy.onDemand` | `true` (drill-down allowed) | `true` |
| `eventScopes` | all domains (no hard block) | all domains |
| tool surface | the global read-only set | this scope's ops (incl. writes) |
| output | **drafts only** (effective only after a human applies) | op execution results (the run continues) |

- **what is isolated is "how much is seen by default", not "how much can be seen"**: the default read scope is narrowed to reduce noise, while `onDemand=true` + all-domain `eventScopes` guarantee drill-down into the same context at any time;
- **documents are not hard-isolated**: an agent involved with a service must understand core's implementation (session/workflow/interface/event mechanism surfaces); giving only a business perspective is insufficient;
- the dialogue-turn convention is in session.md §4.1 (read→answer→survey→ask→PLAN→confirm→draft+Chinese summary→editable→apply→attribute reconciliation→reconciliation).

## 6. Relationships with other concepts

- **scope.md**: the four-level ownership is unchanged; this document adds the top-level domain cut;
- **session.md**: the two session forms share the mechanism layer; iron rule 1 applies only to the consultation form;
- **workflow.md**: the default Workflow hierarchy + the Concern execution landing point (the developer-loop entry form);
- **interface.md**: the two builtin contracts `scope-contract` / `concern-contract` (owned by the core system, implemented by business with ops);
- **cli.md**: `--view core|business|all` domain filtering + `get Concern` / `get ServiceDesc --scope business/<s>` (a CLI same-source projection);
- **the CBS repo**: `docs/concerns.md` (Concern authority), `specs/scope-domains.md` (the domain spec), `docs/rules.md` (R-BIZ-13), `docs/knowledge.md` (K-7/K-8).

## 7. Feasibility analysis

| Risk | Level | Note | Mitigation |
|---|---|---|---|
| cost of the domain-directory refactor | ⚠️ medium | core changes directories, business adds directories | storage templates resolve by domain prefix; `view=all` transitional and non-blocking |
| bidirectional-uniqueness constraint too rigid | ⚠️ low | one scope one agent limits parallelism | parallelism inside a scope via Tasks/workflows, not multiple agents |
| soft isolation misused as hard isolation | ⚠️ medium | someone uses `eventScopes` to hard-block | this document makes `eventScopes` all-domain explicit; isolation relies only on the default `docsPolicy.read` range |
| Concern declaration/execution divergence | ⚠️ medium | declared at the business layer, executed in a core workflow | the compilation mapping table enters scheme; reconciliation BIZ-WF-5 adds a domain-consistency state |

**Conclusion: feasible. Business extension = Apply one scope-service; core has zero hard-coded changes and zero new execution logic; soft isolation preserves understanding of the whole context while in the same conversation.**
