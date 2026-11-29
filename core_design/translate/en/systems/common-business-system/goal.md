---
lang: en
translation_of: "../../../../../systems/common-business-system/goal.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../../../systems/common-business-system/goal.md is authoritative; consult
  it before relying on any wording here.
glossary: ../../GLOSSARY.md
source_frontmatter:
  name: common-business-system-goal
  docType: Goal
  scope: common-business-system
  ownerRefs: [{kind: ServiceDesc, name: common-business-system}]
---

# Goal — common-business-system

> **Non-authoritative translation** of
> [goal.md](../../../../../systems/common-business-system/goal.md).

## intent

Provide a unified constraint base for all enterprise business instances: a data-flow/information-flow design and loop-governance discipline for enterprises' actual operating state (the five domains of state/finance/business/monitoring/transaction), all landing on core-system's existing mechanisms, with zero new mechanisms and zero business logic. The first instance = the business-system instance repo (a private repo on private SCM).

## acceptance

- A1. each of the five domains' constraints has a mechanism carrying it and is identifiable (StateModel/Finance DocTypes registered; the flow domain = DataDesign, the monitoring domain = Metrics, the transaction domain = a tools undo contract, the loop domain = Workflow reconciliation) — the domain↔mechanism mapping table has zero empty entries.
- A2. R-BIZ-1..7 are all admitted as Rule entries and referenceable through instance inheritance (stable ruleIds).
- A3. the state-domain dogfood holds: a Proposal object satisfies R-BIZ-1 (a closed set + explicit transitions + subject discipline) — an existing fact, serving as a control anchor.
- A4. the instance-inheritance path works: a business instance lands a skeleton repo by "inheriting the base vocabulary → specializing/extending it", inheriting without copying mechanisms (the instance repo defines zero mechanisms).
