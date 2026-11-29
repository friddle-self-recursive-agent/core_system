---
lang: en
translation_of: "../../../../../systems/devops/goal.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../../../systems/devops/goal.md is authoritative; consult it before relying
  on any wording here.
glossary: ../../GLOSSARY.md
source_frontmatter:
  name: devops-goal
  docType: Goal
  scope: devops
  ownerRefs: [{kind: ServiceDesc, name: devops}]
---

# Goal — devops (the fourth-domain scope-service)

> **Non-authoritative translation** of
> [goal.md](../../../../../systems/devops/goal.md).

## intent

Add a fourth domain `devops` to core-system, making the SRE closed loop of "discover—judge—handle—self-heal—monitor" into a declarable, approvable and reconcilable scope-service: one scope one service one agent, with zero new mechanisms (everything lands on the existing Workflow phase machine + gate + service + MetricsInfo + Apply), and the only extension being the agent-judge scheme configuration surface and the LLM output schema (a configuration declaration, not an execution mechanism). The authoritative design is [docs/devops-service-design.md](../../../../../systems/devops/docs/devops-service-design.md).

Prerequisites are the same as design §6: synchronization of the host core_design/common_bussiness_system baselines (#97), judge-prompt de-hardcoding and output-schema extension (#93), dedup-contract unification (#88), and a shared clock for the 10min criterion and the restart-lost-session fix (#90/#82).

## acceptance (verifiable clauses)

- **A1. domain registration visible**: `corectl get ServiceDesc devops` returns this ServiceDesc; the domain table of [business-scope.md](../../concepts/business-scope.md) §2 contains a `devops/` row (the domain is the directory `systems/devops/`); a devops profile exists in the console, defaulting to the devops domain with shared as a read-only projection, with `view=all` available transitionally.
- **A2. scope identity unique and lintable**: `scopeRole: scope-agent` and `agentBinding: agent/devops-agent` are bidirectionally unique; all three lints (a domain prefix / at most one scope-service per scope / at most one scope-service bound per agent) pass; `R-DEVOPS-1` (`type: lint`, `checker: devops-scope-gate`) is machine-readably identifiable.
- **A3. scheme reference names consistent, zero dual sources**: `concepts.kinds`' `ServiceStatus`/`ServiceMetric` and the six metrics (`service-up`/`service-status`/`service-runtime`/`service-cpu`/`service-memory`/`service-abnormal`) have the same name and meaning in design §2/§4, [scope.md](../../concepts/scope.md)'s four-level wording, and this [desc.md](desc.md); `pages` contains `id: devops-sre`, `defaultOn: true`; no `BusinessMetrics` created and no state machine invented (`Status` takes the k8s phase).
- **A4. the A/B dual path and judge cross-branching hold**: the `inspection-hang` event's scope=devops triggers `builtin-devops-core`'s agent-judge; path A = `proposal → /proposal → the approval-gate of core-system-developer-loop.yaml:94`, **not persisted directly**; path B = `up → watch` with 3 consecutive all-ok → finish; judge may declare `branches: [proposal, up]` and `order`, with a bounded `maxParallel`; a not-ok result feeds back into judge forming a closed loop, with at most N rounds (default 3) before Escalate.
- **A5. grace period and dedup per contract**: counting from cored's ready time, no anomaly is judged within 10min if the session has not started; only on timeout is it handed to judge; the dedup key is `<workflow>:<reason>` (scheme.yaml:418), with same-cause refreshes not creating new entries; the run number enters the payload list.
- **A6. SRE page's four regions have data**: after installing `builtin-deploy-service`, `devops-sre` is visible by default and can be turned off; the four regions (operating status / runtime / exception alarms / resource usage) each bind one of the six metrics with an identifiable data source; `/v1/metrics` and `/v1/metrics/query` go from empty arrays to data backed by MetricsInfo objects; `Status` takes the k8s phase (`Running/Pending/Failed/Unknown`).
- **A7. template switching and fork/rebind**: within the same scope the default `builtin-deploy-service` may be switched to `stand-deploy-service` (k8s/docker + documents); after installation the agent proactively asks about forking and rebinds the binding to the user's repo (details of #98 are a separate case).
- **A8. reconciliation and tracing**: the three states (Status/data plane/documents) are consistent; dedup follows the A5 contract; judge verdicts and the approval gate are fully traced (100%) and auditable.

> Every item is judgeable by data or machine-readable configuration — no "verifying by feeling"; landing items belonging to other batches (scheme registration, the workflow body, front-end panels, event scope) use A3/A4/A6 as their integration criteria, while this domain holds only the declaration and acceptance wording.
