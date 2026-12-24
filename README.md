# Core System · 概念与设计

Core 用文档说明目标和约束，用 Scheme 定义可检查的声明，用代码执行并记录证据。授权的变更进入下一次核对，系统也用这套机制管理自身。

| 想了解什么 | 从这里开始 |
| --- | --- |
| 系统目标与职责 | [目标](goal.md) · [功能](desc.md) · [架构](architecture.md) · [概念索引](concepts/README.md) |
| 对话怎样工作 | [Session](concepts/session.md) · [共享上下文](concepts/sessionscheme.md) · [对话策略](concepts/chatmodescheme.md) · [ChatScheme](concepts/chatscheme.md) |
| 工作怎样交接 | [AgentWorkScheme](concepts/agentworkscheme.md) · [Workflow 六类节点与相位](concepts/workflow.md) · [设计模板](template/standard-workflow.md) |
| 哪些声明可以执行 | [Scheme](concepts/scheme.md) · [实例仓定义、校验和默认对象](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/session-policy.md) · [流程实例](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/workflow.md) |
| 怎样核对正在使用的版本 | [内置说明](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/apiserver/builtin_docs/README.md) · [版本与同步](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/docs.md) |

## 文档边界

本仓维护概念、职责和通用约束。实例仓维护字段定义、合法示例和每条流程的实现方式。代码仓维护实际校验器、执行器及随构建发布的帮助文档。同一个概念只有一份定义，其他页面引用它。运行时对象可被授权覆盖，核对一次执行时以该次记录的引用和版本为准。

每种类型从设计页指向自己的 Scheme 和实现。流程设计还须列出入口、判断、相位移动、交接物与失败出口。设计正文直接展示当前有效的约束与验收条件。agent-core 在运行时关联原始需求、讨论、技术债、实测报告及证据，按任务和版本检索。部署参数、Provider、Secret 和本地编辑由各实例分别保存。
