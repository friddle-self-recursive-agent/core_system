# nodeExecute · 准备工作区的结果怎样交给下一步？

适合能明确列出动作和产物的步骤。节点选定操作对象与动作名，便于把准备工作区、构建或检查各自作为一次可追踪的派发。

## 落地示范 · Preparing

进入 Preparing，checkout 选择 repository 上的同名动作。成功时它交出 workspace，类型是 Workspace@1。边把它放入 develop 的 base 输入，开发者无需知道检出动作在哪里运行。

以下对象来自 [delivery 的离线节点集](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/examples/nodes.yaml)。注册键 `nodeExecute/v1` 将 `NodeExecuteNode` 交给对应适配器。

```yaml
apiVersion: core/v1
kind: NodeExecuteNode
metadata: {scope: demo, name: checkout}
spec:
  nodeExecute: NodeExecuteOps/demo/repository
  op: checkout
  outputs:
    advance: {workspace: Workspace@1}
```

[迁移表](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/examples/delivery.yaml) 中从 `Preparing` 出发的边如下。`bind` 左边是下一节点的输入名，右边是这次输出名。

```yaml
- {from: Preparing, on: advance, to: Developing, bind: {base: workspace}}
```

## 如何核对回执

回执必须显式提供为零的 ExitCode。进程退出正常只通过这一层检查。拿不到声明的 workspace 或类型不匹配仍无法完成交接。

## 对照与边界

类似构建系统的一条构建规则。下游依赖有名称和类型的产物，换了执行机也必须能核对来源。

[NodeExecuteOps](../NodeExecuteOps.md) 决定实现和可用操作，节点选择本次要执行的动作。[agent](agent.md) 需要工作的指令与会话结论。

## 从设计到实现

[节点定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/docs/node-execute.md) → [NodeExecuteNode Scheme](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/schemes/node-execute.yaml) → [适配器](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/node_execute.go) · [字段与交接](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/workflow-nodes/node-execute.md)

这份 strict-v1 示例用于离线检查。运行中的流程按 [内联节点与绑定范围](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/workflow-runtime.md) 执行。回到 [Workflow 的完整相位表](../workflow.md)。
