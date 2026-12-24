# Core System · 用文档管理 AI Agent 的控制面

> 先把我们如何理解世界写成概念，再把我们希望世界变成什么样写进文档。系统负责让现实持续向它靠拢。

假设负责发布的人换了，执行发布的 Agent 也换了。下一次发布时，谁知道该发哪个版本、什么条件下可以发布、怎样证明发布成功？

在 Core System 里，这些知识属于**发布系统**。目标、规则和验收条件写在系统的文档里。人和 Agent 接手工作时，从系统取得这次需要的上下文，做完后把结果和证据交回系统。下一轮工作从那里继续。

[完整设计哲学](philosophy.md) · [设计原则](principles.md) · [概念表](concepts/README.md) · [架构](architecture.md) · [English](translate/en/README.md)

## 解决什么问题

组织里的知识散落在聊天和个人经验里，设计写完后容易过期，换一位执行者又要从头交代。Core 把职责、判断条件和交接方式留在系统中。换人时可以接着做，规则变化时可以找到受影响的实现，执行结束后可以核对实际结果。

## 我的设计哲学

| 序号 | 我相信什么 | 在 Core System 里怎样落地 |
| --- | --- | --- |
| 0 | **先有落地的概念，才能理解这个世界。** | 给事物命名，说清它的边界、关系和判断依据。把系统的设计与一次具体运行分开，才知道偏差发生在哪里。 |
| 1 | **从意图到文档，再到 Scheme 和代码，含义必须一致。** | 文档说清要什么，Scheme 规定如何表达和校验，代码执行同一份约束。每条承诺都应能找到实现和验收依据。 |
| 2 | **让 Workflow 持续把现实带回文档所描述的状态。** | 借鉴 Kubernetes 的控制循环，反复观察、比较、执行、验证。一次任务结束后，新的偏差仍能触发下一轮核对。 |
| 3 | **系统是组织的基本单位。** | 人决定目标并承担责任。系统长期保存职责、上下文、文档和证据，让不同的人和 Agent 可以接续工作。 |
| 4 | **通过 Scheme 让系统做到“言出法随”。** | 已有能力可以用声明重新组合。新增一种能力，就给它独立的设计、类型定义、校验与实现，让后续调用者直接复用。 |

## 一个意图怎样变成实际行为

以“只有验收通过的版本才能发布”为例。

| 层次 | 这条规则在这里意味着什么 |
| --- | --- |
| 意图与文档 | 发布系统写清验收标准，以及怎样确定报告对应的版本。 |
| Scheme | 约定版本、验收结果与证据如何表达，哪些输入必需，允许哪些分支。 |
| 代码 | 校验报告与待发布版本是否一致。缺少证据、版本不符或验收未通过时，阻止发布。 |
| Workflow | 验收节点交回结果，流程按当前相位和判断词选择下一步。通过才进入发布，受阻时保留原因。 |
| 现实与证据 | 发布后重新读取实际版本和健康状态。只有证据符合目标，才能说这次变更已经生效。 |

这里有两种一致性。**强一致性**要求同一版本的意图、文档、Scheme 与代码对同一件事给出相同判断。**最终一致性**允许现实暂时落后于目标，由 Workflow 持续发现偏差、推进工作、复核结果。

## 人如何使用它

| 你做的事 | 系统接下来做什么 |
| --- | --- |
| **表达意图** | 在对话里找到负责的系统和文档，形成可核对的草稿、差异或任务。 |
| **作出决定** | 当目标冲突、需要授权或执行受阻时，呈现可选动作、影响范围和已有证据。 |
| **检查结果** | 从关注报告或任务回执进入具体运行，查看用了哪版规则、走了哪条边、留下了什么证据。 |

## 系统如何运转

| 分工 | 核心对象 | 回答的问题 |
| --- | --- | --- |
| 文档 | [ServiceDesc](concepts/servicedesc.md)、[DocType](concepts/doctype.md)、[Rule](rule/rule.md) | 系统应当做到什么？ |
| 控制 | [Core](concepts/core.md)、[Scheme](concepts/scheme.md)、[Apply](concepts/apply.md)、[Workflow](concepts/workflow.md) | 哪些声明有效，什么时候可以推进？ |
| 执行 | [Agent](concepts/agent.md)、[ConnectorOps](concepts/connector.md)、[WorkService](concepts/workservice.md) | 谁来执行，使用什么能力？ |
| 观测 | [Event](concepts/event.md)、[SessionLog](concepts/SessionLog.md)、[VerifyReport](concepts/VerifyReport.md) | 实际发生了什么，凭什么确认？ |

### 熟悉 Kubernetes 的读者可以这样理解

| Kubernetes 中的思路 | Core System 中的对应设计 |
| --- | --- |
| 期望状态与观测状态 | 设计文档给出目标，实例和执行证据说明现实。 |
| Controller 的调谐循环 | Workflow 组织检测、处理和复验。事件提示系统重新检查，是否行动取决于当前差异。 |
| 资源类型与准入 | Scheme 规定可表达的类型和字段，校验器与权限系统决定能否接受这次变更。 |

## Core 怎样管理自己

Core 自己也是一个被管理的系统。它的概念、声明、实现和内置文档遵循相同的规则。一次设计变更是否要进入开发、由谁执行、怎样验收，由实际启用的流程和授权决定。

| 仓库 | 负责什么 | 从哪里开始 |
| --- | --- | --- |
| **core_system** | 设计哲学、概念、职责、通用约束 | [目标](goal.md) · [功能](desc.md) · [完整概念表](concepts/README.md) |
| [core_system_instance](https://github.com/friddle-self-recursive-agent/core_system_instance) | 逐类型定义、实例示例、相位表和验收条件 | [会话策略](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/session-policy.md) · [开发循环](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/workflows/core-system-developer-loop-design.md) |
| [core_system_workservice](https://github.com/friddle-self-recursive-agent/core_system_workservice) | 类型生成、校验、运行引擎和随程序发布的内置说明 | [Scheme 源定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/scheme_define/session.yaml) · [内置文档](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/apiserver/builtin_docs/README.md) |

## 核心概念一览

| 概念 | 一句话理解 |
| --- | --- |
| [ServiceDesc](concepts/servicedesc.md) / [ServiceInstance](concepts/serviceinstance.md) | 一个系统承诺什么，以及它在某个具体实例里怎样实现。 |
| [Context](concepts/context.md) / [Session](concepts/session.md) | 这次工作需要哪些知识，以及如何把它们交给执行者。 |
| [SessionScheme](concepts/sessionscheme.md) | 对话和节点工作共用哪些记忆、规则和文档。 |
| [ChatModeScheme](concepts/chatmodescheme.md) / [ChatMode](concepts/chat-modes.md) | 对话可选哪些模式，每个模式能做什么。已有方案见 [ChatScheme](concepts/chatscheme.md)。 |
| [AgentWorkScheme](concepts/agentworkscheme.md) / [Agent](concepts/agent.md) | 分别定义要交付什么、由谁执行。 |
| [Workflow](concepts/workflow.md) | 六类节点如何协作，判断词如何选择下一相位，产物怎样交给下一步。 |
| [Ref](concepts/ref.md) / [权限](concepts/permission.md) | 怎样定位所需资源，以及当前执行者能做什么。 |

公开设计保留当前有效的约束与验收条件。agent-core 按任务和版本关联讨论、实测报告及证据。部署参数、Provider、Secret 和本地编辑由各实例分别保存。
