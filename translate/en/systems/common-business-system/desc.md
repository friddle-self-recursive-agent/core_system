---
lang: en
translation_of: "../../../systems/common-business-system/desc.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../systems/common-business-system/desc.md is authoritative; consult
  it before relying on any wording here.
glossary: ../../../GLOSSARY.md
source_frontmatter:
  name: common-business-system-desc
  docType: Desc
  scope: common-business-system
  ownerRefs: [{kind: ServiceDesc, name: common-business-system}]
---

# Desc — common-business-system

> **Non-authoritative translation** of
> [desc.md](../../../systems/common-business-system/desc.md).

**Is**: a generic enterprise-service model (a constraint layer) above core-system — a data-flow/information-flow design and loop-governance discipline for enterprises' actual operating state. Outputs = DocTypes (StateModel/Finance) + the R-BIZ rule set + a common state-basis vocabulary.

**Is not**: does not do business logic (fulfillment/accounting engines/reports belong to the instance layer); does not add new Kinds or execution mechanisms (all constraints land on already-registered mechanisms); is not an organizational/HR system ("who the person is" lives in user-system); is not an ERP.

The constraint rules are in [rule/biz-rules.md](../../../../systems/common-business-system/rule/biz-rules.md) (R-BIZ-1..7); the machine-readable landing wording is in the instance repo's runtime/business-system.md.
