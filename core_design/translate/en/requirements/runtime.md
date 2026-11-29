---
lang: en
translation_of: "../../../../requirements/runtime.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../../requirements/runtime.md is authoritative; consult it before
  relying on any wording here.
glossary: ../GLOSSARY.md
---

# Raw requirements archive: runtime requirements (2026-11-20, second batch)

> **Non-authoritative translation** of
> [runtime.md](../../../../requirements/runtime.md).

> Numbered R1-x. This batch fixed the three-repo structure and the runtime skeleton, and is the direct basis for the v0.2 design.

## R1.1 Three-repo structure (Desc / Instance / WorkService self-demonstration)

- the root project is renamed **core_system** and is itself made into a SystemDesc matching its description; it holds the "concrete requirements" section.
- the first builtin service is **SelfRecursiveCore**. Develop the system according to this description and run the Loop according to this description.
- create **friddle-self-recursive-agent/core_system_instance**: holds the concrete implementation form, with most design here.
- create **friddle-self-recursive-agent/core_system_workservice**: holds the concrete core code.

## R1.2 Runtime rules

1. the base agent is **dsh**; the root agent can directly control the dsh agents below it; implement this with a **Plugin**.
2. **ServiceDesc is by default a document**.
3. ServiceInstance has DOCS documents corresponding to a ServiceDesc (describing the correspondence); but at execution time one may define a custom **Scheme** and then apply basic scheduling to common tasks (configurable). The default hierarchy is the four layers **user intent → Agent → Scheme → code**. Because a long-running system absolutely cannot rely on Agent improvisation.

## R1.3 Internal base systems (builtin, code and connector built in)

- **builtin_developer_system**: by default local build.
- **builtin_deploy_system**: by default the current machine.
- **builtin_storage_system**: documents are by default stored in a local service (a local folder with git).

## R1.4 Install-service flow

install service → go to https://github.com/friddle-self-recursive-agent and find a **template** → after finding it read its description → continue to find a **WorkServiceTemplate** → ask the user and install.

**WorkServiceTemplate** (at the Scheme level) describes required resources (e.g. an image file address). The Scheme is defined by the design side; the WorkServiceTemplate is a builtin Scheme.

## R1.5 Functional design

1. after dsh there is a **master-control Plugin UI**: every resource type must be clickable one by one in the UI; everything related to a resource must be clickable; **the resource perspective is the first layer**.
2. the second layer is the **information-flow perspective** (monitoring, status, data events).
4. by default **git manages documents** and **a database manages the ops history log of document operations**.

## R1.6 The first design object

- do the **design of developer_system** (not the implementation): how to use existing **onedev**, how to develop, how to satisfy the starting loop.
- storage_system has **nas and oss**.
- the above is also the **feasibility report**; the feasibility report is placed in the instance repo.

## R1.7 Supplementary concepts

(the original draft left this blank — to be filled in by the design side: see concepts/plugin.md, concepts/task-scheme.md, concepts/template.md and annotations.md A18–A24.)

---

# Raw requirements archive: the service console and cross-agent (2026-11-20, third batch)

> Numbered R2-x. This batch comes from the MVP development session; the Desc side stores only requirements, with implementation design in the instance repo (acceptance/console/console-ui.md, runtime/cross-agent.md, mvp/).

## R2.1 builtin semantic clarification

The meaning of builtin is **the most basic loop-invocation code**. For example, using the agent dsh necessarily requires built-in base code for calling dsh. These basic built-in items may in the future be **replaced by complex real systems** (installable). → Merged into concepts/builtin.md under the terminal-state convention (A55).

## R2.2 Cross-agent calls

- study deep cross-agent calls (deepseek-agent cross-agent calls), see whether there is an existing mechanism; see whether it can be done based on the dsh plugin.
- the conclusion lands in the instance repo (research: dsh's `ctx.agents` registry + a typert remote channel).

## R2.3 Console service-attention area (the default workspace)

- the default workspace changes to the **service-attention area**: click down layer by layer to open the corresponding service.
- a service's detail page shows: **documents / resources / status / agent status / cross-system requests / events**.
- each item on the detail page can start a conversation session using **that service's agent** (jumping directly to the corresponding agent of the corresponding service), where one can see the corresponding session and talk directly.
- if the plugin mechanism cannot achieve such customization → **fork dsh** and make a complete plan to implement this batch of custom functions.

## R2.4 Database initialization

When implementing, remember ops-database initialization (an idempotent script that travels with the code; see rule/rule_eng.md R-ENG-2).

## R2.5 Default code language

Default **Go / TS** for code (Go for control-plane services, TS for dsh plugins/front end). Written into the rules (rule/rule_eng.md R-ENG-1).

---

# Raw requirements archive: workflow regularization and timer drive (2026-11-20, fourth batch)

> Numbered R3-x.

## R3.1 Feed system documents to the Agent as a default skill

When the root agent is invoked, in some task feed **the system itself to the Agent as a default skill**: the agent calls the corresponding commands to obtain documents and document information, and its execution is monitored. → concepts/agent.md "Default Skill", concepts/builtin.md.

## R3.2 workflow = a rule (configurable)

- a workflow can be **enabled/disabled** (`spec.enabled`).
- one can configure **which services are involved and how** (`spec.services`).
- one can configure **which LLM is used** — in the workflow configuration (`spec.llm`).
- the workflow being designed is described by an LLM, and a corresponding **diagram** may show the workflow flow (rule 7: spec→an LLM plain-language description + a mermaid diagram, generated on demand and not stored).
→ concepts/workflow.md, the core/scheme.yaml Workflow kind.

## R3.3 Core timer drive and upstream aggregation

There should in principle be a **core timer drive**: a system's agent periodically handles events and reports, forwarding them to upstream global (events/reports are handled locally within builtin); upstream then runs a loop for analysis. → concepts/workflow.md design rule 6; implementation in the instance repo loop/loop.md.

## R3.4 git pre-install assumption

Assume by default that **git is already installed on the machine** (the premise of document storage = a local folder with git). → core/scheme.yaml runtime.storage.
