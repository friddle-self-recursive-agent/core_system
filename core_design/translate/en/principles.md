---
lang: en
translation_of: "../../../principles.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../principles.md is authoritative; consult it before relying on any
  wording here.
glossary: GLOSSARY.md
---

# Design principles

> **Non-authoritative translation** of [principles.md](../../../principles.md).
> Terms follow [GLOSSARY.md](GLOSSARY.md).

> Every concept document must be self-consistent with these 10 principles. When
> concepts conflict, this file is the arbitration basis.

## P1. Everything is a document; every document is an object

Any managed thing (system, Agent, connection, rule, credential reference)
exists on the document plane as a document. Every document is an object: it has
a GVK (apiVersion/kind), a name, a scope, can be referenced and can be
validated. **A document without an object is prose; an object without a
document is a black box** — neither may be admitted into the store.

## P2. Spec / Status separation

Declaration (Spec: what is desired) and reality (Status: what is observed) are
physically separated, written in different places by different roles:

- Spec is written by humans or upstream systems via Apply;
- Status can only be written back by Workflow/Agent; humans may not hand-edit Status;
- the degree of convergence is expressed by `observedGeneration`: which Spec generation the recorded Status reflects.

Document types that violate the separation are not registered (see DocType).

## P3. Level-triggered, not edge-triggered

Workflow does not depend on event completeness. An event is only a signal of
"time to take a look"; on receipt, **desired and actual state are compared in
full again**. Lost, reordered or duplicated events cannot produce a wrong
state, at most one extra reconciliation. This is the fault-tolerance foundation
inherited directly from Kubernetes controllers.

## P4. Idempotency is a hard contract

Every write operation (to documents or to external systems) must be idempotent:
applying the same declaration 100 times produces the same result as applying it
once. A Connector's driver contract (get/plan/apply/verify) presupposes
idempotency. External systems that cannot be idempotent must be made idempotent
inside the Connector (compare before write, dry-run before write, verify after
write).

## P5. Convergence, not success

A Workflow has no "completed" state, only `InSync` (consistent at this moment).
Consistency is a continuously maintained property, not a milestone reached. Any
"finish and end" semantics belong to a Task, not to a Workflow.

## P6. Intent may not be privately modified at runtime

If an Agent/Workflow finds "reality cannot be changed" or "the intent itself is
wrong", it is **not allowed to tamper with Spec in place**; it may only:

1. keep failing convergence → retry → escalate (to the human bound via Bind);
2. generate a Proposal (an Event/document), merged via Apply by someone with permission.

This principle is the key guard against "the model writing its own incapacity
into the law".

## P7. Permissions travel with documents

The document is the permission surface: what an Agent can do = the union of its
referenced Connector + Ref + Bind, trimmed by the permission system. **Changing
a document equals changing permissions**, so document writes must pass admission
(the permission system); Builtin/Auth documents require human review by default.
Without this, declarative management turns privilege escalation into an editor.

## P8. The mechanism does not assume model capability

Approval points, verification steps and dry-run are part of the mechanism and
are not omitted because "the model should be fine"; but their **strictness is
configurable** (see the permission system). A stronger model → looser
configuration → greater autonomy, while the mechanism itself does not change.

## P9. Minimal bootstrap

A small kernel that cannot be managed by documents is allowed to exist
(builtinRoot igniter + resident Core process), but it must be: small enough,
self-declared with a Builtin document, and subject to the strictest admission.
Beyond it, no "state outside documents" is permitted. (See instance repo
runtime/bootstrap.md.)

## P10. Single responsibility of concept boundaries

Each concept has exactly one reason to exist. When two concepts overlap in
responsibility, merge them or layer them (one handles intent, one handles
mechanism); "both can do it" is not allowed. The arbitration tool is the
boundary decision tree in architecture.md.

---

## Priority when principles conflict

P2 (Spec/Status separation) > P6 (intent cannot be privately changed) > P7
(permissions travel with documents) > P4 (idempotency) > P3 (level-triggered) >
all others.
