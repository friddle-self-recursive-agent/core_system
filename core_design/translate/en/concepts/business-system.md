---
lang: en
translation_of: "../../../../concepts/business-system.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../../concepts/business-system.md is authoritative; consult it before
  relying on any wording here.
glossary: ../GLOSSARY.md
---

# BusinessSystem — the enterprise business system (common-bussiness-system, an independent system)

> **Non-authoritative translation** of
> [business-system.md](../../../../concepts/business-system.md). Terms follow
> [GLOSSARY.md](../GLOSSARY.md).

| Item | Value |
|---|---|
| Kubernetes analogy | an independently deployed application control-plane instance: its relationship to kube-system is "same mechanism, different system" (not a subdirectory/sublayer) |
| Form | an **independent system**: with its own repo `friddle-self-recursive-agent/common_bussiness_system`, running independently (not packaged with core's Go binary), managed by deploy-system via a standard import format |
| Scope | a commercial-system abstraction layer + a business-management layer (importing and managing other business systems) |
| Authoritative document | **this repo (core_design) keeps only a concept page; design authority = the common_bussiness_system repo** (the full requirements/knowledge/rules/workflows/specs evolve there) |
| Status | Finalized (terminal-state convention, rule/rule.md; **2026-11-27 user ruling: business-system is not a "layer" inside core_system — it is already an independent system and is not inside core_system**; the old "constraint layer/instance inheritance" framework is void) |

## 1. Definition

common-bussiness-system is an **independent business system** — the same standing as sre_system and codie-bi: not inside the core_system project, not packaged with core's Go binary, running separately, managed by deploy-system and integrated via a standard import format.

It carries a **dual role**:

1. **the abstraction layer of commercial systems**: carrying basic commercial requirements, business knowledge, business design rules/specs and default workflow descriptions — a home for "many business-system design rules, knowledge and specs" (the knowledge source of the R-BIZ rule family);
2. **the business-management layer**: **importing other systems and managing other systems** — integrating business systems (e.g. codie-bi, a future sre_system) into the business console for unified management via a standard import format; core_system can also be imported, but with a different role (mechanism base vs business management — essentially **management from a business perspective**, not mechanism adoption).

Relationship to the two consoles:

```
core-system (mechanism base, an independent system)   system console = its operating perspective (mechanism/objects/process running)
common-bussiness-system (an independent system)       business console = its operating perspective (conversation/Welcome[business events·approvals·descriptions]/Workflow, business perspective)
  ├─ imports and manages: codie-bi, sre_system, … (standard import format)
  ├─ can import: core_system (a different role — a business-management perspective, not mechanism adoption)
  └─ default permissions: high (import/manage actions default to the human-review tier, see that repo's specs/permissions.md)
```

**The business console's conversations, approvals and workflows are all based on this system** — business-perspective sessions, core business events, approvals and business-layer workflows are carried by common-bussiness-system (reusing core-system's Apply/Workflow/Permission/Event mechanisms, P10 reuse without modification).

## 2. Boundary

**Is**: an independent system; a commercial abstraction layer (requirements/knowledge/rules/default workflow descriptions); a business-management layer (standard import + managing other systems).

**Is not**:
- not an embedded layer/subproject/constraint package of core_system (the old "constraint layer inherited by instances" framework is void);
- not a new control-plane mechanism (Apply/Workflow/Permission/Event are all reused);
- does not carry a business instance's high-frequency transaction ledger (R-BIZ-2 unchanged: a ledger belongs to the business system's own code).

## 3. Standard import format (authority: that repo's specs/system-import.md)

A managed business system is imported in a standard format: **a manifest (declaring docs/workflow descriptions/custom pages/user-system bindings/permission requirements) + the documents and descriptions themselves**. Importing = connecting these documents/descriptions into the business console (the design-document surface + default workflow descriptions), not stuffing code into core:

- **docs**: basic commercial requirements, knowledge, rules and default workflow descriptions (on import, connected to the design-document surface);
- **pages**: some systems may bring their own pages like a plugin and control them themselves (e.g. a future sre_system may be discovered and have a custom UI imported, specs/plugin-pages.md);
- **user-system binding**: a system may bind its own user system (the spec is in that repo's specs/user-system-binding.md);
- **deploy**: a non-core-packaged independent runtime surface is managed by deploy-system (that repo's impl/README declares the runtime form);
- **permissions**: a high-permission tier by default (import/binding/page mounting default to human review).

## 4. Five-domain model (a business-knowledge summary; the full text is in that repo's docs/rules.md)

The cut of an enterprise's operating state is unchanged: **object→flow→control→observation→loop**; the two DocTypes StateModel/Finance and the R-BIZ-1..7 rule family are the first landing points of this knowledge (closed-set states, books/reality separation, money movement must be reviewed, flows must be declared, no go-live without metrics, transactions rollback-able, loop reconciliation). The mechanism carrier is entirely core-system reused (P10), and details/evolution are **maintained only in the common_bussiness_system repo**.

## 5. Lifecycle

```
an independent repo finalizes (requirements/knowledge/rules/default workflow descriptions + the import-spec family)
→ itself connects to the business console via the standard format (dogfood: the first imported system is itself, with service.yaml as the sample)
→ imports other systems (codie-bi etc.; a future sre_system comes with custom pages)
→ the business console carries business-perspective operation (conversation/Welcome/Workflow; approvals via the core-system mechanism, with high permissions by default)
```

## 6. Relationships with other concepts

- **core-system**: the mechanism base (reused, not modified); it may also be imported and managed by this system (with a different role);
- **the two consoles**: the system console = the core_system perspective; the business console = the common-bussiness-system perspective (the default entry = the business workbench);
- **the R-BIZ rule family**: the authoritative text has migrated to that repo's docs/rules.md (the old core_design `systems/common-business-system/` declaration surface retires with the migration; until then that repo governs);
- **deploy-system**: the deployer and manager of the independent runtime surface;
- **business-system instance repos**: likewise independent business systems, in an "imported/managed" relationship with this system (no longer called "instance inheritance").

## 7. Design rules

1. **an independent system**: its own repo, independent operation, managed by deploy-system; any design that "puts it back inside the core_system project" is unconstitutional.
2. **import = document connection**: the essence of the standard import format is connecting the imported system's docs/workflow descriptions/page declarations/binding declarations into the business console; zero code packaged into core.
3. **high permissions by default**: import, binding, page mounting and workflow changes default to the human-review tier; configuration may be graded but may not be loosened by default.
4. **business-perspective management**: importing core_system is management from a business perspective (the mechanism base keeps running as usual), not a mechanism takeover.
5. **pages self-controlled**: plugin-style custom pages are controlled by the imported system itself (discovery + import + mounting follow specs), and the business console does not write page logic for it.
- Terminal-state convention: this document shows only final results; change history lives only in git ([rule.md](../rule/rule.md)).

## 8. Feasibility analysis

| Risk | Level | Note | Mitigation |
|---|---|---|---|
| memory/reference drift from the old "constraint layer" framework | ⚠️ medium | the old core_design `systems/common-business-system/` declaration surface and R-BIZ references remain | the concept page has declared the authority migration; the declaration-surface directory retires once the import spec lands (git history retains the record) |
| confusion between the two consoles | ⚠️ low | a system perspective vs a business perspective | the default entry = the business workbench; both machines' semantics are presented with the same word forms in sidebars/documents |
| over-designed import format | ⚠️ medium | too large a manifest surface slows integration | v1 accepts only five sections: docs/workflows/pages/binding/permissions; a real codie-bi import serves as the acceptance sample |
| plugin-page security | ❗ high | self-brought pages = a third-party UI injection surface | page discovery + mounting default to human review; pages are self-controlled but have independent permission domains (specs/plugin-pages.md) |
| friction from high-permission defaults | ⚠️ low | human review at every step reduces smoothness | graded configuration retained (strict-default, loosenable per system/action), never loosened by default |

**Conclusion: feasible. Essentially "another usage perspective of existing mechanisms" made into an independent system: zero new mechanisms, with the new surfaces = the import-spec family + one independent repo; the real risks lie in the import format and page security, contained by the v1 five-section manifest + human-review defaults.**

## 9. Open questions

See [open-questions.md](../../../../open-questions.md#business-system); new: the migration timing of the `systems/common-business-system/` declaration surface, and the scope of codie-bi's first import window.

## 10. Review annotation area

| Marker | Location | Note |
|---|---|---|
| | | |
