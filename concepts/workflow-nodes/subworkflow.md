# workflow · 三个检查只回来两个，父流程能走吗？

把可独立运行的一段流程作为父流程的一步。父 Run 等待汇聚，子 Run 各自移动相位。single 只等一个子运行，fanout 可为多项输入分别启动工作。

## 落地示范 · Verifying

Verifying 接收 inspection，按示例的 allSucceeded 汇聚。假设要检查三项，成功两项还有一项未结束时继续等。三项成功后 results 交给 Reporting。两项成功一项失败则走 Failed。

以下对象来自 [delivery 的离线节点集](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/examples/nodes.yaml)。注册键 `workflow/v1` 将 `SubWorkflowNode` 交给对应适配器。

```yaml
apiVersion: core/v1
kind: SubWorkflowNode
metadata: {scope: demo, name: verify}
spec:
  workflow: Workflow/demo/verify-item
  mode: fanout
  join: allSucceeded
  inputs: {inspection: Inspection@1}
  outputs:
    fanout-complete: {results: CheckSet@1}
    children-failed: {}
```

[迁移表](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/examples/delivery.yaml) 中从 `Verifying` 出发的边如下。`bind` 左边是下一节点的输入名，右边是这次输出名。

```yaml
- {from: Verifying, on: fanout-complete, to: Reporting, bind: {results: results}}
- {from: Verifying, on: children-failed, to: Failed}
```

## 如何核对回执

由父侧统计 Expected、Succeeded 和 Failed。总数不符或预期为零不能形成有效汇聚。allSucceeded 遇到失败会清空输出。allTerminal 即使保留结果，有失败仍返回 children-failed。

## 对照与边界

类似并行测试结束后的汇总任务。这里每个子项还能拥有独立的迁移图和终态，父流程只消费汇总结果。

[Workflow](../workflow.md) 的 nodeRef 可以复用单个节点，workflow 单元则启动独立的子运行。[gate](gate.md) 接受控制信号，不能替父流程汇总子项。

## 从设计到实现

[节点定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/docs/subworkflow.md) → [SubWorkflowNode Scheme](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/schemes/subworkflow.yaml) → [适配器](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/subworkflow.go) · [字段与交接](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/workflow-nodes/subworkflow.md)

这份 strict-v1 示例用于离线检查。运行中的流程按 [内联节点与绑定范围](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/workflow-runtime.md) 执行。回到 [Workflow 的完整相位表](../workflow.md)。
