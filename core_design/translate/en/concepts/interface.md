---
lang: en
translation_of: "../../../../concepts/interface.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../../concepts/interface.md is authoritative; consult it before relying
  on any wording here.
glossary: ../GLOSSARY.md
---

# Interface — builtin-system capability contracts (builtin-system content)

> **Non-authoritative translation** of
> [interface.md](../../../../concepts/interface.md). Terms follow
> [GLOSSARY.md](../GLOSSARY.md).

| Item | Value |
|---|---|
| Kubernetes analogy | the contract surface of built-in APIs: the contract travels with the builtin system, and external providers integrate using the same-shaped ops |
| Form | `systems/builtin/<s>/interfaces/<name>.yaml` |
| Scope | System (inside the builtin system) |
| Status | Finalized (terminal-state convention, rule/rule.md) |

## 1. Definition (2026-11-27 user ruling)

An Interface is **content of a builtin system**: core-system's builtin systems (builtin-user-system, builtin-developer-system…) **create and own** capability contracts (an op set + semantics + version). When core_system calls these builtins, it **calls the interface directly** (an in-process Go interface; the connectors package's OpsConnector five methods are the ready-made pattern).

**To integrate ldap/others in the future, one only needs to implement this interface with ops**: an external system implements the contract's op set (may add ops, may not omit any) as ConnectorOps/WorkService.tools ops and annotates its own ServiceDesc `provides` with `{interface, version, impl: ops}` — zero platform-code coupling.

## 2. Boundary

**Is**: a builtin system's contract content; the reconciliation anchor for external ops integration (the `provides` annotation + lint).

**Is not**:
- **not an inter-system call protocol — direct ServiceWork calls between systems are those systems' own business and unrelated to this project**; the corresponding **interface-authorization documents are written clearly in each system's own repo**;
- not implementation code (that is in the connectors package / a `connectops-<concept>` repo); not tool mounting (ConnectorOps); does not make permission judgments (P7 belongs to Role).

## 3. Object structure

```yaml
apiVersion: core/v1
kind: Interface
metadata:
  name: user-directory
  scope: builtin/user-system        # the contract is owned by its builtin system
spec:
  version: v1                       # scheme versioning: the name is unchanged and the version increments (same-major compatible evolution, breaking changes bump major)
  semantics: "user/group directory queries and authentication verification"
  ops:                              # the contract op set (external integrations implement with ops: may add, may not omit, lint-reconciled)
    - {op: user-get, params: {uid}, idempotent: true}
    - {op: user-auth, params: {uid, password}, idempotent: true}
    - {op: user-search, params: {filter}, idempotent: true}
    - {op: group-get, params: {group}, idempotent: true}
    - {op: group-members, params: {group}, idempotent: true}
status: {}
```

An implementer's annotation (`ServiceDesc.spec`, with scheme.yaml already extended with the fields):

```yaml
spec:
  provides:                         # which contracts I implement
    - {interface: user-directory, version: v1, impl: builtin}   # builtin-user-system: built-in direct call
    # the ldap-user-system side uses the same annotation with impl: ops (implementing the same contract with ops, connector.md rule 13)
  requires:                         # which contracts I depend on (when missing the resolver asks layer by layer, same as workflow.md §9b)
    - {interface: contact-resolution, version: v1}
```

The value of `impl`: `builtin` (built-in, a direct in-process Go interface call) | `ops` (external integration, implementing the same contract with ops).

## 4. Lifecycle

A contract evolves with its owning builtin system: version increments (same-major backward-compatible: add ops/optional params; breaking changes bump major) → a deprecation marker → deletion only after no implementer references it. External providers coming/going do not change the contract, only trigger `provides` reconciliation.

## 5. Relationships with other concepts

- **ServiceDesc**: `provides`/`requires` annotate implementation and dependency (the anchor surface).
- **WorkService/ConnectorOps**: the implementation and mounting surface of external integrations (ops implementation); `Interface.ops` is the authority for op-semantics reconciliation.
- **Template resolver**: layer-by-layer inquiry when a `requires` is missing (default/install/import).

## 6. Design rules

1. **the contract belongs to the builtin system** (2026-11-27 user ruling): an Interface is content of a builtin system, not a globally independent registration surface; third parties **may not** create/modify builtin contracts.
2. **versioning**: `name + spec.version` is the identity; same-major versions are backward compatible; a consumer's `requires.version` binds exactly, with the default = the latest same-major version.
3. **external integration only needs ops to implement it**: integrating ldap/others = implement the contract op set as ops (may add, may not omit, semantics aligned) + one `provides` annotation; no platform-code change.
4. **lint reconciliation**: `provides[].interface` must point at a registered builtin contract; an implementer's ops ⊇ the contract ops; an `impl: builtin` capability must exist in the core connectors package (guaranteed at compile time).
5. **inter-system matters are out of scope**: direct ServiceWork calls between systems and interface-authorization documents are written clearly by each system in its own repo — this project makes no agreement and does not govern them.

## 7. Feasibility analysis

| Risk | Level | Note | Mitigation |
|---|---|---|---|
| contract/ops-implementation drift | ⚠️ low | a provider's op change leaves `provides` dangling | rule 4 lint + WorkService changes trigger reconciliation |
| drift between the builtin Go interface and the YAML contract | ⚠️ low | the two surfaces are edited separately | rule 4 compile-time guarantee + interface-method comments pointing back to interface.yaml |
| overreaching governance of inter-system calls | ⚠️ low | the platform sticks its hand into inter-system transactions | rule 5's explicit boundary: this project does not manage them, each system's documents handle themselves |

**Conclusion: feasible. A contract is a small piece of a builtin system's declaration content; external integration = an ops implementation + one annotation, with zero platform coupling.**

## 8. Open questions

See open-questions.md#interface

## 9. Business-domain-layer contracts (2026-11-29)

core pre-defines two builtin Interfaces, `scope-contract` / `concern-contract` (owned by the core system), and a business-layer scope-service implements the same op set with `impl: ops` — core does not know Concern's internal structure. Same as rules 3/4. **Authority: [business-scope.md](business-scope.md) §3** (this document keeps only a pointer).

## 10. Review annotation area

| Marker | Location | Note |
|---|---|---|
| | | |
