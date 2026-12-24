# Agent · 哪个执行者承担这次工作

Agent 描述可被派发的执行能力，包括运行方式、可用 Provider、操作、规则和权限范围。它使长期职责与单次工作指令分开维护。系统可以更换执行者而保留工作要求，也可以让同一个执行者承担多种职责。

## 落地示范 · 同一个执行者先开发，后复核

假设系统有一个能处理仓库资料的 Agent。下面是两个工作节点的引用关系示意。如果制度要求独立复核，就为第二行另选身份和权限符合要求的复核者。

| 节点 | agentRef | agentWorkRef | 交付条件 |
| --- | --- | --- | --- |
| 开发 | `Agent/demo/developer` | `AgentWorkScheme/demo/development` | 交付可定位的变更 |
| 复核 | `Agent/demo/developer` | `AgentWorkScheme/demo/review` | 列明检查项、发现和证据 |

将第一行放进[交付示例](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/examples/nodes.yaml)，上游 workspace 按边绑定为 base。执行者读取获准资料，进行工作，回交源码或受阻原因。如果取得了会话编号却未拿到对应产物，应保留本次派发记录并查执行状态，不能据此宣布完成。

## 阅读一份 Agent 定义

| 先看哪组字段 | 能回答的问题 |
| --- | --- |
| runtime、defaultProvider、providers、selections | 怎样运行，依赖哪个能力来源或候选池 |
| connectorOps、globalRuleRefs、docsPolicy | 能用哪些操作，要参考哪些规则和资料 |
| roles、eventScopes | 具有什么角色，关注哪些事件范围 |
| permission.mode、authLevel | 如何处理敏感操作，是否需要进一步确认 |

只替换模型账号时，执行者身份和权限不应随账号轮转。需要更换责任主体时，显式调整 Agent 引用并重新核对有效授权。

## 同一任务被派发两次怎么办

假设第一次调用已取得会话号，连接随后中断。先用原派发查远端是否仍在执行、是否已有结果。若确需重试，保留两次尝试各自的输入、会话、产物和回执。第一次迟到的输出不能补上第二次缺失的产物。

- 会话号说明已经建立关联，适合定位 [原始交互](SessionLog.md)。
- 已完成的会话还要核对工作要求、结果结构和判断词。若需要 source，要能取得对应版本的源码快照。
- 审批或验收有自己的依据。即使执行者报告成功，仍需核对 [验证记录](VerifyReport.md) 与本次输入。

## 系统对照与职责边界

可类比 CI 的 runner。runner 提供执行能力，作业给出动作。这里的 Agent 还可能通过会话作判断，因此要额外检查输入版本、判断词和可复核证据。

[AgentWorkScheme](agentworkscheme.md) 管工作要求，[agent 节点](workflow-nodes/agent.md) 负责一次派发，[Workflow](workflow.md) 选择下一相位，[权限系统](permission.md) 限制动作。不同执行者共享设计，也要独立记录每轮结果。

[Agent 类型定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/setup/default_scheme.yaml#L105-L131) · [声明示例](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/kinds/Agent.md) · [执行会话](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflow/agent_session.go) · [派发桥接](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/cmd/cored/agentcli_bridge.go) · [权限模式](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/permission/mode.go) · [概念索引](README.md)
