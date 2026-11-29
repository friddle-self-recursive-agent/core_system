---
lang: en
translation_of: "../../../../../systems/devops/desc.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../../../systems/devops/desc.md is authoritative; consult it before relying
  on any wording here.
glossary: ../../GLOSSARY.md
source_frontmatter:
  name: devops-desc
  docType: Desc
  scope: devops
  ownerRefs: [{kind: ServiceDesc, name: devops}]
---

# Desc — devops (the fourth-domain scope-service / the SRE operations domain)

> **Non-authoritative translation** of
> [desc.md](../../../../../systems/devops/desc.md).

## overview

devops is the **fourth domain** besides `core`/`business`/`shared`, with `systems/devops/` as its domain directory (the directory is the domain; authority: [business-scope.md](../../concepts/business-scope.md) §2). It is self-contained within its domain: the scope-service, default workflows, rules, SRE pages and metrics all belong via `scope: devops` / `labels.domain: devops`.

- **identity**: `scope=devops` itself is the sole scope-service (`scopeRole: scope-agent`, `agentBinding: agent/devops-agent`), obeying the three lints of one scope one service one agent (① a domain prefix ② at most one scope-service per scope ③ at most one scope-service bound per agent).
- **responsibility**: declare the SRE closed loop of "discover—judge—handle—self-heal—monitor" as reconcilable documents and workflows, writing no execution code and adding no execution mechanism.
- **authoritative design**: [docs/devops-service-design.md](../../../../../systems/devops/docs/devops-service-design.md) (finalized: the fourth domain / the A+B dual path / the agent-judge scheme detailed / the four SRE page regions); this document only lands contracts and boundaries and does not copy the body.

## boundaries (what it is / is not)

**Is**:
- the fourth domain's **constraint/seam layer**: declaring the scope-service identity, two interface pairs, the concept vocabulary, six metrics and pages, for core to integrate by contract without hard-coded changes;
- the **declaration host** of the built-in `builtin-devops-core` (`builtin-default`): path A (declaration/config/code changes → a proposal → reusing the `approval-gate` of `core-system-developer-loop.yaml:94`) coexists with path B (service startup/self-healing → up → watch×3), with judge cross-branching and a feedback closed loop (up to N rounds, default 3);
- the **data contract** of SRE monitoring pages: four regions (operating status / runtime / exception alarms / resource usage) taking MetricsInfo with `scope=devops`;
- the host of the rule `R-DEVOPS-1` (lint, checker=`devops-scope-gate`).

**Is not**:
- does not write WorkService implementation code or bind to a specific vendor/instance (the capability declaration belongs to this domain, implementation belongs to the instance layer/ops);
- does not create a new execution mechanism: the A/B dual path, judge, approval gate, watch, MetricsInfo and Apply all land on the existing Workflow phase machine + gate + service + MetricsInfo + Apply; the only extension is the agent-judge scheme configuration surface and the LLM output schema (a configuration declaration, not a new mechanism);
- does not invent another state machine: `Status` takes the k8s phase directly (`Running/Pending/Failed/Unknown`), and `ServiceStatus` is only a read-only projection word form of that phase;
- does not modify `core/scheme.yaml` (globally forbidden to change): domain registration items are declared along with this ServiceDesc, and what needs to land in scheme is handled uniformly by the main agent (see "pending/handoff" at the end);
- is neither the business domain's business-logic layer nor the core mechanism layer; it interacts with both only through the `scope-contract` seam.

## contract surface (contracts)

| Surface | Value | Note |
|---|---|---|
| scope identity | `scope: devops`, `domains: [devops]`, `scopeRole: scope-agent` | one scope one service one agent; `agent/devops-agent` is bidirectionally unique |
| default workflow | `builtin-devops-core` @ `builtin-default` | a built-in default; later replaceable by a user-created deploy-service (with the same scope contract, just swapping the Ref) |
| interface A | `scope-contract` (v1, `impl: ops`) | a contract registered in core; the op set ⊇ `domain-resolve` / `concept-list` / `workflow-bind` / `rule-check` (see `systems/builtin/self-recursive-core/interfaces/scope-contract.yaml`) |
| interface B | `sre-metrics` (v1, `impl: ops`) | an SRE metric query/projection contract; the Interface registration entry awaits unified landing by the main agent (see the final section) |
| concept kinds | `ServiceStatus`, `ServiceMetric` | business-layer word forms; `ServiceStatus` projects the k8s phase and does not invent a state machine |
| six metrics | `service-up`, `service-status`, `service-runtime`, `service-cpu`, `service-memory`, `service-abnormal` | corresponding to design §4's `service-up / status / runtime / cpu / memory / abnormal`, unified under the `service-` prefix; landing in MetricsInfo (scheme.yaml:78) |
| page | `devops-sre` (`kind: native`, `selfControlled: true`, `defaultOn: true`) | on by default when installing `builtin-deploy-service`, can be turned off; the four regions take the six metrics above |
| rule | `R-DEVOPS-1` (`type: lint`, `checker: devops-scope-gate`) | machine-readable validation of scope ownership / the three lints |

## Consistency with scope.md's four-level wording

The four-level ownership (`Instance → System → Global → Builtin` with nearest shadowing, [scope.md](../../concepts/scope.md) §1–§2) is unchanged; devops only adds a top-level domain cut:

| Level | Landing point within the devops domain |
|---|---|
| Builtin | `builtin-devops-core`'s `builtin-default` tier = a core factory/origin marker, not a system-object addressing key |
| Global | Events (`inspection-hang` etc.) / Role / Provider / base Workflows, as read-only projections in the devops domain |
| System | `scope=devops` → `systems/devops/`, i.e. this scope-service itself (the `<system-name>` level) |
| Instance | a user's forked workflow copy / a `stand-deploy-service` template instance, changing only binding values and approval tiers |

`scope=devops` is a System-level value, orthogonally overlaid with the top-level domain cut of `labels.domain=devops`, with no conflict.

## Pending/handoff (not changed by this domain; handed to the main agent)

- the `sre-metrics@v1` Interface has no registration file yet; `core/scheme.yaml` has not registered the `ServiceStatus`/`ServiceMetric` kinds or the six metric word forms either (globally forbidden to change; this domain does not self-modify).
- the domain table in `B/specs/scope-domains.md` is occupied by S1 and needs a fourth devops row added (this agent does not touch the B repo).
- the agent-judge scheme extension (`scheme.yaml:531`), changing the `inspection-hang` event's scope to devops, and the `builtin-devops-core` workflow body belong to other batches; this domain only declares reference names.

## Acceptance clauses

See [goal.md](goal.md) `acceptance`; the data-plane criteria are in [docs/sre-metrics.md](../../../../../systems/devops/docs/sre-metrics.md).
