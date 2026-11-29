---
lang: en
translation_of: "../../../../requirements/background.md"
translation_date: 2026-11-29
authoritative: false
authoritative_language: zh
non_authoritative_notice: >-
  Non-authoritative English translation. The Chinese source at
  ../../../../requirements/background.md is authoritative; consult it before
  relying on any wording here.
glossary: ../GLOSSARY.md
---

# Raw requirements archive: background (2026-11-20)

> **Non-authoritative translation** of
> [background.md](../../../../requirements/background.md).

> This file is an organized archive of the user's original draft, serving as the foundation for establishing core_system. Changes go through Apply; a semantic change counts as a requirement change. The R0-x numbering is for reference by Goal/Rule.

## R0.1 What we want to do

Use Kubernetes' logic, relying on a loop to align intent with reality. Make the declaration into a **management document** and let it be the control plane of the whole project. Not a design doc written and tossed aside, but the one the runtime truly relies on.

## R0.2 Documents manage three things at once

1. **the project itself**: intent and constraints all land in documents; changing a document is changing what this project should become;
2. **data flow**: where data comes from/goes and under what permissions it flows is written into documents rather than scattered across code — only what is written down can be reviewed and constrained;
3. **Agent**: an Agent runs against documents, which tell each agent what intent to converge to and what boundaries it may touch. Managing an agent does not rely on watching it but on changing the document bound to it.

## R0.3 The core of the loop is compression

Compress reality back into documents and compress scattered context into documents. Replace "repeatedly pasting context" at its root — context does not live in chat history, code or people's heads, but lives in documents under continuous compression. Turn the context engineering that the whole industry treats as a craft into a constraint the system keeps.

## R0.4 Vision: documents as protocol

Every system's intent, constraints and data flow land on the same kind of document surface; systems align using their respective documents without human wiring. The documents themselves become the protocol.

## R0.5 Follow the AI trend

Piling up agents, drawing workflows and relying on guardrails/human review as a backstop essentially patch model deficiencies; when a model gets stronger these patches become redundant. Declarative is the opposite: intent and constraints stay fixed, and the stronger the model, the faster and cheaper the loop converges, the larger the autonomy space and the less imperative scaffolding must be written by hand. The stronger AI gets, the smoother this mechanism becomes.

## R0.6 The bet

Bring Kubernetes' logic over: don't win by making a single agent stronger, but by winning at the layer above it — declare the expectation, then use a loop to continuously pull reality toward it. Cloud-native people did the deployment half; the half that reconciles intent is still empty. That layer will eventually grow in the form of a document.

## R0.7 The core is the K8s conceptual model applied to managing documents

Base concepts (the original draft's list; expanded in concepts/):
1. Agent — the one that does the work and runs tasks
2. ServiceDesc — the system description
3. ServiceInstance — the system instance
4. Core — the core system
   ---- global ----
5. Connector — glue in code, connecting existing systems and workloads
6. Ref — a third-party link, the concept of a temporary pointer
7. Builtin — an internal base-system configuration marker
8. Scheme — a description
9. Event — an event
10. APPLY — a call between systems

Under ServiceDesc, the core is documents (saved by folder when there is no system): Goal(mandatory)/Desc(mandatory)/Rule/WorkflowDesign/Metrics/Auth/DataDesign/DataMetrics/DeployDesign/CodeDesign. Builtin has default/mandatory/optional document types.

Under Agent: Connector (type→corresponding code, e.g. DSH), Ref, BIND, ParentAgent/SubAgent, builtinRoot.

Under ServiceInstance: Agent, DOCS (how ServiceDesc is implemented/constrained/guaranteed), MetricsInfo (a collection system, not a document).

WorkService (a system actually running, e.g. gitlab/jenkins under developer_system): Desc + Connector.

Loop: an automatic system event → an event loop (see dsh) → a service agent handles it (optionally bound to a human) → analysis against documents → a plan → execute the fix → verification passes → update the system status → agent processing → aggregation → observation.

Requirements: a directory structure manages these documents; extend with standard software thinking; concept boundaries do not conflict; every concept has ≥3 questions placed in another document; fill in missing concepts; basically follow K8s concept boundaries and naming habits; consider feasibility for each concept.
