---
lang: en
translation_of: "../../../../rule/rule_type.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../../rule/rule_type.md is authoritative; consult it before relying on
  any wording here.
glossary: ../GLOSSARY.md
source_frontmatter:
  name: rule-type
  docType: Rule
  scope: core_system
  ownerRefs: [{kind: ServiceDesc, name: core_system}]
---

# Rule — rule types (R-TYPE)

> **Non-authoritative translation** of
> [rule_type.md](../../../../rule/rule_type.md). Terms follow
> [GLOSSARY.md](../GLOSSARY.md).

> Part of: [rule.md](rule.md) rule directory. Rule IDs are globally stable; splitting a file never changes the numbers.

## R-TYPE-1 Every rule may carry a type

Every rule entry inside a Rule document may carry a `type` field (default `policy`):

| type | Meaning | Execution |
|---|---|---|
| `policy` (default) | design/process constraint requiring semantic judgment | human review + Workflow inspection |
| `lint` | mechanically decidable constraint (regex/structurally checkable) | **must have checker code attached**, run at Apply/CI time, violation = rejection/alarm |

**Once type=lint, a code implementation is mandatory**: the checker lives in core_system (this repo's `lint/` or workservice's `lint/`), or becomes its own repo when large or shared across repos. A lint rule without a checker = not in effect; Apply refuses registration.

## R-TYPE-2 Checker contract

- bidirectional traceability: the rule entry writes `checker: lint/<name>.sh`, and the checker's header comment points back to the ruleId.
- lint does only mechanical judgments; what it cannot judge stays policy (feasibility: regex/structure checks are cheap; risk = the rule changed but the checker did not, contained by ruleId back-reference + inspection comparison).
- landed: **R-PUB-1 → [lint/personal-info.sh](../../../../lint/personal-info.sh)** (scanning IP/intranet domains/deploy paths/credential names/personal choices); **R-DOC-6 → [lint/metadatainfo.sh](../../../../lint/metadatainfo.sh)** (existence and field validity of each document's sidecar); **R-ENG-7 → [lint/max-file-lines.sh](../../../../lint/max-file-lines.sh)** (hard ≤800-line-per-file cap, rule/rule_eng.md).

## R-TYPE-3 Rule-verification modes: code→scheme→ConnectorOps; agent→hand the rule to the agent (2026-11-26 user ruling)

> User's original words: "code in a rule → scheme → code [a new ConnectorOps implementation doing code-level auditing]"; "an agent rule is handing the rule to the agent for verification"; "look at the workflow code-development flow, it has a verify node".

1. **Every rule must declare its verification mode**: `code | agent | human` (default `human`/policy); a rule with "no verification" is not allowed to take effect.
2. **code three-segment chain**: a Rule entry (`mode: code` + `checker`) → Scheme `runtime.ruleChecks` (machine-readable registry of ruleId→checker/params/severity) → **`connectops-code-audit` ConnectorOps implementation** (deploy-system's `connectops-code-audit` repo, R-ENG-3 lifecycle: declaration → code → build into effect → runtime, every change committed). The ruleId is bidirectionally traceable through all three segments.
3. **agent simply gets the rule thrown at it**: a `mode: agent` rule has no code checker; the original rule text (`ref`+hash) + diff/context are handed to a designated agent/service agent for verification, returning a structured verdict + evidence; `unverified` does not count as a pass.
4. **Verify node mandatory**: the `Verifying` phase of code-development flows such as dev-delivery must execute code-rule auditing (ConnectorOps) and agent-rule verification; absence = flow defect/unbound, never skipped or default-passed.
5. **Auditing is read-only; verification ≠ approval**: `code-audit` does not change code/commit/Apply; passing verification does not replace Human/Gate approval.
6. **Failures explicit**: an unregistered/timed-out/crashed checker, an unavailable agent, an uncertain verdict — explicit failure or degradation, never silent pass.

Criteria: a Rule entry has a mode; a code rule has a row in `ruleChecks` with a registered checker; Verify output contains code findings + agent verdict (or explicit unbound); an `error` finding / `fail` verdict blocks Deploy; the same ruleId is traceable in Rule/Scheme/implementation.

## Rule index (type annotations)

| ruleId | type | checker |
|---|---|---|
| R-DOC-1..5 | policy | — (terminal-state convention relies on human review; R-DOC tail-note existence lintable, deferred) |
| R-DOC-6 | **lint** | lint/metadatainfo.sh (all tracked `.md` sidecars and 0–100 scores) |
| R-DOC-7 | policy | — (sqlite default / git export; startup params and export tasks judged by deploy acceptance probes) |
| R-DOC-8 | **lint** | lint/single-scheme.sh (no multiple Schemes in one file; import persistence must split to one Scheme per file; fine-grained `aspect`) |
| R-DOC-9 | policy | — (bidirectional `trace` and staleness detection for 1:N `[metadata association]` between `ServiceDesc` ↔ `ServiceInstance` design/implementation documents) |
| R-DOC-10 | policy | — (bug documents are intermediate temporary artifacts; after task completion and Verify OK, delete the entry or the whole temporary `bug.md`) |
| R-DOC-11 | policy | — (category/exportDefault/retention registration + cleanup workflow-node watermark idempotency judged by deploy acceptance criteria; checker deferred) |
| R-ENG-1..4 | policy | — (R-ENG-4 Scheme value changes need no code change vs contract changes must trigger a code build) |
| R-ENG-7 | **lint** | lint/max-file-lines.sh (≤800 lines per file — all code/markup languages; dist and lockfile exemptions) |
| R-ENG-8 | **agent** | temp/verification files always in in-repo `tmp/` + `.gitignore` never committed (agent self-check; long-term acceptance evidence goes through the `acceptance/<topic>/` layering exception) |
| R-PUB-1 | **lint** | lint/personal-info.sh |
| R-PUB-2 | lint (partial) | personal-info.sh scans for residual references to friddle_decision.md |
| R-PUB-3 | lint (directory-level) | `acceptance/` root is in .gitignore, `acceptance/<topic>/` admitted; checker deferred |
| R-TYPE-* | policy | — (R-TYPE-3's `ruleChecks`/`connectops-code-audit` judged by Verify/CI criteria; may become lint after implementation lands) |
| R-CTX-* | policy | — (tag-core index/two-part session/cache are runtime mechanisms; pack records auditable, lint deferred) |
| R-UX-* | policy | — (UI wording/structure criteria go into prep probes and DOM assertions, see core_system_instance acceptance/console/console-ui.md §13.4/§14.7) |

Terminal-state convention: this document shows only final results; change history lives only in git ([rule.md](rule.md)).
