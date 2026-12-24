# Workflow · 节点、相位与交接

Workflow 描述一项工作从入口到完成、失败或重新处理的路径。Run 是一次执行。phase 表示工作当前的位置，unit 决定谁执行该位置的动作。暂停或等待描述运行状态，不能据此推断已经移到另一相位。

## 六类节点

| unit | 职责 | 定义 | 实现 |
| --- | --- | --- | --- |
| [gate](workflow-nodes/gate.md) | 等待信号、审批或记录终点 | [GateNode](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/schemes/gate.yaml) | [GateAdapter](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/gate.go) |
| [connectops](workflow-nodes/connectops.md) | 调用连接器上的操作 | [ConnectOpsNode](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/schemes/connectops.yaml) | [ConnectOpsAdapter](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/connectops.go) |
| [nodeExecute](workflow-nodes/node-execute.md) | 执行 NodeExecuteOps 声明的操作 | [NodeExecuteNode](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/schemes/node-execute.yaml) | [NodeExecuteAdapter](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/node_execute.go) |
| [agent](workflow-nodes/agent.md) | 由 Agent 执行工作方案 | [AgentNode](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/schemes/agent.yaml) | [AgentAdapter](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/agent.go) |
| [service](workflow-nodes/service.md) | 调用服务操作或接收作业回执 | [ServiceNode](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/schemes/service.yaml) | [ServiceAdapter](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/service.go) |
| [workflow](workflow-nodes/subworkflow.md) | 启动并汇聚子流程 | [SubWorkflowNode](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/schemes/subworkflow.yaml) | [SubWorkflowAdapter](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/subworkflow.go) |

每种类型有自己的职责文档、严格 Scheme 和适配器。严格契约用于离线检查。运行中的流程仍使用内联节点，见[执行边界](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/workflow-runtime.md)。

## 从 A 到 B

1. 受理触发事件，选择流程和版本。按入口条件选择第一相位。
2. A 收到已授权的输入。执行者返回判断词和产物。只接受与本次派发匹配的回执。
3. 用当前相位和判断词匹配 `from + on`。命中边的 `to` 指向下一相位。没有匹配时不移动。审批、重试、失败和子流程汇聚各自使用声明的出口。
4. 按边的 `bind` 将 A 的输出交给 B 的输入。缺少必需产物时停止交接，不能用历史运行或其他节点的同名值补齐。
5. B 按自己的工作方案执行。Run 到达终点后保留结果和证据。若需继续处理，由明确的回边或下一次符合条件的事件启动。

例如 A 在 Preparing 生成 workspace，B 在 Building 需要 base。声明 `Preparing + advance → Building` 且 `bind: {base: workspace}`。如果 A 返回 blocked，只有声明了对应出口才能走该分支。

## 三种独立进度

会话的 S1 到 S3 描述一次调用。Workflow 边描述一次 Run 的相位移动。变更计划按交付阶段核对证据。写回会话、完成某个 Run、完成整个计划分别有自己的条件。

[流程设计模板](../template/standard-workflow.md) · [具体迁移表](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/workflow.md)

## 复用已定义的节点

可以引用同一作用域或全局工作流中已有的具名节点。引用固定来源和版本，当前流程负责为各出口接线。通过准入后保存展开的快照，来源变化不会改写已经保存的版本。若需要运行整条子流程，使用 workflow 单元并明确汇聚条件。
