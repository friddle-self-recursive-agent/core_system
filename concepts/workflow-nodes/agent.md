# agent · 谁执行，交付什么，谁决定下一步？

需要根据上下文作判断、产出变更或解释证据时，用一个节点把执行者和工作方案配对。两个节点可以使用同一执行者，分别承担开发与复核。

## 落地示范 · Developing

在 Developing 读取上游的 base，按 development 方案工作。完成后返回 source 供审批。若工作明确受阻，blocked 分支直接到 Failed，无需虚构一份源码快照。

以下对象来自 [delivery 的离线节点集](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/examples/nodes.yaml)。注册键 `agent/v1` 将 `AgentNode` 交给对应适配器。

```yaml
apiVersion: core/v1
kind: AgentNode
metadata: {scope: demo, name: develop}
spec:
  agentRef: Agent/demo/developer
  agentWorkRef: AgentWorkScheme/demo/development
  inputs: {base: Workspace@1}
  outputs:
    advance: {source: SourceSnapshot@1}
    blocked: {}
```

[迁移表](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/examples/delivery.yaml) 中从 `Developing` 出发的边如下。`bind` 左边是下一节点的输入名，右边是这次输出名。

```yaml
- {from: Developing, on: advance, to: AwaitingApproval, bind: {source: source}}
- {from: Developing, on: blocked, to: Failed}
```

## 如何核对回执

要有会话标识和 completed 状态。done 要配 advance，blocked 要配 blocked。把 done 和 blocked 混用会被拒绝，不能因为模型回答了“完成”就发布源码。

## 对照与边界

类似 CI 中由指定 runner 执行的作业。这里多了一层会话结论与迁移信号的一致性检查。

[Agent](../agent.md) 描述运行能力，[工作方案](../agentworkscheme.md) 描述工作内容。示例的端口是工作方案解析后的投影。[gate](gate.md) 接手审批。

## 从设计到实现

[节点定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/docs/agent.md) → [AgentNode Scheme](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/schemes/agent.yaml) → [适配器](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/agent.go) · [字段与交接](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/workflow-nodes/agent.md)

这份 strict-v1 示例用于离线检查。运行中的流程按 [内联节点与绑定范围](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/workflow-runtime.md) 执行。回到 [Workflow 的完整相位表](../workflow.md)。
