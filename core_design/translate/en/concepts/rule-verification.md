---
lang: en
translation_of: "../../../../concepts/rule-verification.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../../concepts/rule-verification.md is authoritative; consult it before
  relying on any wording here.
glossary: ../GLOSSARY.md
---

# RuleVerification — rule verification (code→scheme→ConnectorOps; agent→hand the rule to the agent)

> **Non-authoritative translation** of
> [rule-verification.md](../../../../concepts/rule-verification.md). Terms follow
> [GLOSSARY.md](../GLOSSARY.md).

| Item | Value |
|---|---|
| Kubernetes analogy | admission/policy audit (a code-level gate) + semantic review (an agent) |
| Form | Rule-entry verification metadata + the Scheme `ruleChecks` registry + a ConnectorOps implementation / an agent verdict |
| Scope | Global (Builtin rules) / System (system rules) |
| Status | Finalized (terminal-state convention, rule/rule.md) |

## 1. Definition

Besides "what it constrains", every Rule must state **how it is verified**. One of three modes:

| Mode | Applies to | Execution | Failure semantics |
|---|---|---|---|
| `code` | rules mechanically decidable in code/structure | **Rule → Scheme `ruleChecks` → `connectops-code-audit` ConnectorOps** runs the checker | structured findings; `error` blocks Verify/Deploy, `warn` goes into Report/Drift |
| `agent` | rules needing semantic judgment, not regex/structure | hand the original rule text (`ref`+hash) + diff/context **to an agent for verification**, returning a verdict + evidence | verdict=`fail` blocks/escalates; `unverified` is an explicit failure, never faked |
| `human` | high-risk/subjective rules needing human arbitration (default) | human review / ApprovalNeeded | not passed without human approval |

In one line: **don't babysit code rules by hand — go through scheme registration + ConnectorOps auditing; for agent rules, just hand them to an agent for verification.**

## 2. Boundary

**Is**: the declaration, registration, execution and criteria of rule-verification methods; the traceability chain rule → registry → implementation.

**Is not**:
- not a new write path (auditing is read-only, changes no code/documents);
- not automatic fixing (findings only report; fixes still go through proposals/Apply);
- not an approval substitute (`code`/`agent` verification passing ≠ approval; high-risk still goes through Human/Gate);
- not "code-ify all rules" (semantic rules explicitly belong to `agent`/`human`).

## 3. Structure

### 3.1 Rule-entry metadata

```yaml
# an entry in a Rule document (illustrative; the body remains the rule itself)
- id: R-ENG-1
  mode: code                 # code|agent|human (default human)
  checker: connectorOps/code-audit#check   # mandatory for code mode: a ConnectorOps reference + op
  targets: [go, ts]          # optional: check targets (language/path/repo)
  severity: error            # error = blocking; warn = reporting
  params: {maxFileLines: 1000}  # optional: checker parameters (declaration surface)
- id: R-UX-3
  mode: agent                # a semantic rule: handed to an agent for verification
  agent: service-agent       # optional: the verifying agent; default = the agent responsible for that system
  severity: error
```

### 3.2 Scheme registry (rule → scheme)

`core/scheme.yaml` gains `runtime.ruleChecks` (a machine-readable registry, bidirectionally traceable to Rule entries by ruleId):

```yaml
runtime:
  ruleChecks:
    - {ruleId: R-ENG-1, mode: code, checker: "connectorOps/code-audit#check", targets: [go, ts], severity: error}
    - {ruleId: R-UX-3, mode: agent, agent: service-agent, severity: error}
```

- the registry is the only machine-readable "rule→implementation" mapping; an inconsistency between a Rule document's metadata and the registry = drift (reported by the checker).
- `mode: code` with a missing registry row / an unregistered checker = **not in effect** (not "skipped"); Verify must explicitly report `unbound`.
- `mode: agent` registers no checker; the original rule text and context are handed to the agent.

### 3.3 ConnectorOps: `connectops-code-audit`

A **new implementation** for code-level auditing (R-ENG-3: code belongs to deploy-system's `connectops-code-audit` repo; declaration → code → build into effect → runtime, every change committed):

```yaml
# WorkService (description surface)
apiVersion: core/v1
kind: WorkService
metadata: {name: code-audit, scope: global}
spec:
  category: tool
  connector:
    types: [local]
    impl: {kind: source, ref: ref/connectops-code-audit}
    scheme:
      ops: [check, verify]
      params: {timeout: 10m, concurrency: 4}   # implementation-side defaults; overridable by ConnectorOps config
  tools:
    - {name: check,  description: "audit code/repos per ruleChecks, returning findings"}
    - {name: verify, description: "audit and aggregate into a VerifyDoc fragment (check+summary)"}
---
# ConnectorOps (mount surface; used by dev-delivery's Verify node)
apiVersion: core/v1
kind: ConnectorOps
metadata: {name: code-audit, scope: builtin-developer-system}
spec:
  workservice: code-audit
  workflow: dev-delivery
  ops: [check, verify]
```

**`check` contract**:

```
input:  {repo, ref, base?, rules?: [ruleId], targets?: [go,ts,...]}
output: {
  findings: [{ruleId, mode:"code", file, line?, severity, message, evidence:{ref,hash}, checker}],
  summary: {checked, failed, warned, unbound},
  digest
}
```

- read-only, idempotent; writes no code, commits nothing, applies nothing.
- executes the scheme `ruleChecks` checker per ruleId; unregistered/unimplemented = an `unbound` finding (severity=error), never silently skipped.
- findings go into VerifyDoc / DriftReport / Report; `error` blocks Deploy; `warn` is recorded and enters the report.
- a checker may be a built-in language check, a shell-lint wrapper or an external tool; **all are invoked uniformly through the ConnectorOps entry**, and the Agent does not run loose commands directly.

## 4. Lifecycle

1. A Rule entry declares `mode/checker/agent/severity` → aligned with the scheme `ruleChecks` (lint at Apply).
2. After a dev flow's Execute produces code/diff, enter **Verify**:
   - `code` rules → `connectops-code-audit#check` (or `verify`);
   - `agent` rules → assemble the rule ref+hash + diff/context and hand them to the designated agent / service agent;
   - `human` rules → ApprovalNeeded / Gate.
3. Verdict aggregation: all pass → VerifyDoc / Status catches up; failure → Report (`error` blocks Deploy, `warn` recorded); an agent `unverified` is treated as failure.
4. Fix → re-Verify; audit traces = apply_log/VerifyDoc/Event.

## 5. Relationships with other concepts

- **Rule / R-TYPE**: a Rule provides constraints and verification metadata; R-TYPE defines type/checker; this document defines verification modes and the execution surface.
- **Scheme**: `ruleChecks` is the machine-readable rule→checker registry; scheme is the single source of truth.
- **ConnectorOps / WorkService**: `code-audit` is the mounted implementation of code-level auditing (the R-ENG-3 lifecycle).
- **Workflow (dev-delivery)**: the Verify node is the execution point; a missing checker/agent = unbound, not passed.
- **Agent**: `agent` mode hands the rule to an agent; the verdict is evidence, not an Apply right.
- **Report/DriftReport/ApprovalNeeded**: the archiving and escalation exits of findings/verdicts.

## 6. Design rules

1. **every rule must have a verification mode**: `code|agent|human`; default `human` (policy), with no "unverified" rule allowed to take effect.
2. **the three-segment chain for code rules**: a Rule entry → Scheme `ruleChecks` → `connectops-code-audit`; the ruleId is bidirectionally traceable across all three.
3. **a code rule without a checker = not in effect**: Verify reports `unbound` (error), never skipped or default-passed.
4. **an agent rule is simply handed to an agent**: the original rule text (`ref`+hash) + diff/context go to the agent; the verdict must carry evidence; `unverified` does not count as a pass.
5. **auditing is read-only**: `code-audit` changes no code/commits nothing/Applies nothing; fixes go through proposals/Apply.
6. **verification ≠ approval**: `code`/`agent` passing does not replace Human/Gate approval; high-risk rules still go through approval.
7. **the Verify node is mandatory**: Verify in dev-delivery and other code-development flows must run code auditing + agent-rule verification; absence = a flow defect.
8. **failures explicit**: an unregistered/timed-out/crashed checker, an unavailable agent, an uncertain verdict — all explicit failures/degradations, never silent passes.
9. **reproducible**: checker version/ruleChecks version/agent model and prompt version are recorded with findings/verdicts; the same input yields the same result (agent text may differ, but conclusions must be explainable).
10. **security**: `code-audit` reads only repos/worktrees and does not touch secret values; output contains no plaintext credentials (R-PUB).
Terminal-state convention: this document shows only final results; change history lives only in git ([rule.md](../rule/rule.md)).

## 7. Feasibility analysis

| Risk | Level | Note | Mitigation |
|---|---|---|---|
| incomplete code-checker coverage | ⚠️ medium | rule semantics exceed mechanical decidability | clarify the boundary of mode=code; what it cannot judge belongs to agent/human; unbound explicit |
| ruleChecks/Rule-document drift | ⚠️ medium | a rule changed but the registry did not | ruleId bidirectional traceability + Apply lint + Verify reconciliation |
| checker performance/timeout | ⚠️ medium | whole-repo auditing is slow | incremental (ref/base diff) + concurrency cap + explicit timeout failure |
| unstable agent verdicts | ⚠️ medium | free text/misjudgment | structured verdict + evidence ref+hash + unverified-not-passed + human-review backstop |
| the audit surface becoming a write surface | ❗ high | a checker "helpfully" changes code | read-only contract/sandbox/no secrets; fixes go through Apply |
| Verify bypassed | ❗ high | direct Deploy | the dev-delivery phase sequence enforces Execute→Verify→Deploy; no Verify = unbound/failure |
| cost of landing a new ConnectorOps | ⚠️ low | one more implementation repo | a thin implementation: execute the registry's checkers + aggregate; reuse existing lint/language tools |

**Conclusion: feasible. Code rules are audited uniformly by ConnectorOps through scheme registration, while agent rules are simply handed to an agent; the Verify node turns both verification types into a hard gate, with zero new write paths.**

## 8. Open questions

See [open-questions.md#rule-verification](../../../../open-questions.md) (the implementation scope of `connectops-code-audit`, the first batch of ruleChecks entries, and the agent verdict schema).

## 9. Review annotation area

| Marker | Location | Note |
|---|---|---|
| | | |
