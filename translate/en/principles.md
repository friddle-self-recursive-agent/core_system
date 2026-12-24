---
lang: en
translation_of: "../../principles.md"
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../principles.md is authoritative; consult it before relying on any
  wording here.
glossary: GLOSSARY.md
---

# Design principles

[Design philosophy in Chinese](../../philosophy.md) · [Chinese source](../../principles.md)

## P1. Manage design documents as objects

Give each design a stable identity and a version. Trace its concepts through a Scheme, an implementation, and acceptance criteria. The same input and version should produce the same judgment at every layer. Store instance settings and execution evidence separately.

## P2. Separate desired and observed state

Spec describes the target. Status reports observations. Check which version an observation covers, including observedGeneration where available.

## P3. Reconcile from current state

An event prompts a check. Compare the current target with observed state before acting. Account for repeated, delayed, or missing signals. Define when persistent objectives will be checked again.

## P4. Make retries safe

Repeated submission of a declaration should preserve its effect. For non-idempotent operations, check the actual result before retrying. Stop if the outcome is uncertain and recovery cannot proceed safely.

## P5. Distinguish a finished Run from convergence

A Run can finish while the system remains out of sync. Compare evidence with the requested version. A later change can introduce drift again.

## P6. Protect intent

An executor must not relax the acceptance criteria to remove a failure. Follow recovery policy or propose a change for authorized review and Apply.

## P7. Enforce permissions on changes and execution

References express what a task needs. Scope, roles, and policy limit the capabilities available. Permission to read a rule provides no authority to perform the action it describes.

## P8. Keep checks independent of the model

The system enforces preflight checks, approvals, verification, and recovery. A model response cannot substitute for a receipt from the executor.

## P9. Bootstrap only what is missing

The startup kernel loads declarations and initializes missing content. Preserve edited objects and activation choices across restarts and upgrades. Apply the same authorization, versioning, and verification rules to Core itself.

## P10. Assign each concept a clear responsibility

Give each type a definition, a declaration, validation, and an implementation entry point. Shared code can serve multiple types. Document phase transitions and handoffs for each workflow.

## Priority when principles conflict

P2 → P6 → P7 → P4 → P3 → the remaining principles.
