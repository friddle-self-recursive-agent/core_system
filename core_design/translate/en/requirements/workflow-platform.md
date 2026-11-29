---
lang: en
translation_of: "../../../../requirements/workflow-platform.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../../requirements/workflow-platform.md is authoritative; consult it
  before relying on any wording here.
glossary: ../GLOSSARY.md
---

# Raw requirements archive: workflow platformization and the console tree (2026-11-22, fourth batch)

> **Non-authoritative translation** of
> [workflow-platform.md](../../../../requirements/workflow-platform.md).

> Numbered R15-x. This batch settled: the first-level console tree form, the Agent-layer intelligence wording, the task-template library's operation set, workflow platformization, and the global removal of the "loop" concept.

## R15.1 The console's first level = a Service-perspective tree

- display resources as a layer-by-layer tree Global/ServiceDesc → ServiceInstance → WorkService/Agent at the first level; **it must be a tree**.
- all rendering data comes from Scheme + the ops DB (no independent front-end state).

## R15.2 Agent-layer intelligence wording (correction)

- the original four-layer execution graph's Agent-layer wording "an LLM agent on the dsh base" was too narrow: **an agent is not necessarily dsh**; it is only an LLM agent that is the "intelligence" point and has binding inquiries. Intelligence belongs to the essence of an LLM agent, independent of the carrier.

## R15.3 The task-template library's operation set

- besides referencing, the builtin task-template library (`global/templates/task/`, parameterized) also needs **import and delete**.
- the builtin task library has internal templates (with a fixed origin), and one may adjust such a template — described in a Scheme manner, **including prompts**.
- **importing existing systems is very important** (bringing stock orchestration into the template library).

## R15.4 Workflow platformization

- **remove the "loop" concept**: globally switch to workflow (Loop is no longer retained as colloquial speech).
- a workflow is **executable and editable**: one can display the current workflows (draw a diagram, view events, submit flow); different systems hook up different workflows; besides the workflow itself there is also a **data flow**.
- a workflow has a default document: R&D system → modification/release → automatic verification. An entry event (error logs, new requirements etc.) triggers this **fully automatic workflow**; describe it with a complete workflow, with every step adjustable.
- a workflow lives in global; **third parties may also edit** workflows (edit/manage/import/set how it is triggered).
- there is a dedicated **apply-workflow agent**: implement the flow in code, also calling the R&D system, using custom connectors, and writing code for each layer's calls (a closed loop; also monitor whether it runs normally — what core_system's built-in workflow does). It can be enabled/disabled.

## R15.5 Landing points

- concepts: concepts/workflow.md (platformized rewrite), concepts/task-scheme.md (the template-library operation set), concepts/permission.md etc.
- runtime: the instance repo's runtime/workflow-runtime.md (the engine pipeline + editing + display + data flow + the landing agent), acceptance/console/console-ui.md (the first-level tree), runtime/execution-model.md (the Agent-layer correction), runtime/bootstrap.md (migrated in from self-loop/).
- history (annotations / concept-review / the requirements archive) is not rewritten — it is the record itself.
