---
lang: en
translation_of: "../../../rule/rule.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../rule/rule.md is authoritative; consult it before relying on any
  wording here.
glossary: ../GLOSSARY.md
source_frontmatter:
  name: doc-rule
  docType: Rule
  scope: core_system
  ownerRefs: [{kind: ServiceDesc, name: core_system}]
---

# Rule — the rule directory (master document)

> **Non-authoritative translation** of
> [rule.md](../../../rule/rule.md). Terms follow
> [GLOSSARY.md](../GLOSSARY.md).

| Item | Value |
|---|---|
| Form | a **directory**: each `rule/rule_xxx.md` describes one aspect; `rule/rule.md` is the master document of the ruleset object (this file) |
| Scope | core_system (Builtin rules) |
| Metadata | each document is accompanied by `<name>.md.metadatainfo` (tag / tag_type / importance 0–100; R-DOC-6) |
| Status | Finalized (terminal-state convention, rule.md) |

## 1. Layout

| File | Aspect | Rule group |
|---|---|---|
| rule.md | master document of the rule directory: layout / numbering / metadata / index (this file) | — |
| rule_doc.md | document rules: terminal-state convention / dual-repo carrier / metadata sidecars | R-DOC-* |
| rule_eng.md | engineering rules: language / idempotency / code ownership | R-ENG-* |
| rule_ux.md | human interaction: conversation / scheme / user perspective / report home / workbench | R-UX-* |
| rule_ctx.md | context: index / retrieval / tags / cache (the standalone Memory concept is repealed — context cache is the only memory surface) | R-CTX-* |
| rule_pub.md | public-exposure surface: redaction / decision ledger / runtime artifacts | R-PUB-* |
| rule_type.md | rule types and checker contract + rule index | R-TYPE-* |

## 2. Document model (a rule is also a document)

1. **The ruleset is a document object**: `rule/rule.md` is its master document (complete frontmatter / scope / ownerRefs); each `rule_xxx.md` is a volume of the same object, and is itself a `docType: Rule` document, referenceable, retrievable and verifiable individually, with a sidecar.
2. **One file, one aspect**: adding an aspect = adding a `rule_<aspect>.md` and registering it in §1; never edit someone else's file.
3. **Globally stable IDs**: `R-<group>-<n>` is unique across files and add-only with never-changing numbers; splitting a file does not change IDs; cross-aspect references write the ruleId (e.g. R-CTX-3).
4. **The master document does not repeat clauses**: this file holds only layout / numbering / meta-rules / index; clause bodies live only in the aspect files (single source of truth).
5. **Rule types and checkers**: `type: policy|lint` and the checker contract are in [rule_type.md](rule_type.md); a lint-type rule must have a code implementation.
6. **Metadata sidecars**: each `.md` has a `<name>.md.metadatainfo` alongside it holding `tags` (`{tag, tag_type}`) and `importance` (0–100, max 100); missing/invalid = lint red (R-DOC-6, checker=`core_system_instance:tools/docs-lint/metadatainfo.sh`).
7. **Export preserved**: GitHub export/mirroring carries the `rule/` directory and sidecars; the index only links, never copies clauses.

## 3. Index

- Rule types/checker master table: [rule_type.md](rule_type.md) "Rule index (type annotations)"
- Document rules: [rule_doc.md](rule_doc.md)
- Engineering rules: [rule_eng.md](rule_eng.md)
- Human interaction: [rule_ux.md](rule_ux.md)
- Context and memory: [rule_ctx.md](rule_ctx.md)
- Public-exposure surface: [rule_pub.md](rule_pub.md)

Terminal-state convention: this document shows only final results; change history lives only in git ([rule.md](rule.md)).
