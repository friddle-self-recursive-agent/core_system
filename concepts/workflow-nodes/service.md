# service · 异步作业结束时，怎样找到等它的节点？

将一个服务操作交给具名服务，保留本次派发的地址，等待相符的完成回执。适用于服务自己管理内部队列、检查过程和作业重试的场景。

## 落地示范 · Inspecting

Inspecting 将 target 中的部署交给 inspector 的 inspect。服务完成后，报告以 report 输出，下游从 inspection 接收这份 Inspection@1。

以下对象来自 [delivery 的离线节点集](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/examples/nodes.yaml)。注册键 `service/v1` 将 `ServiceNode` 交给对应适配器。

```yaml
apiVersion: core/v1
kind: ServiceNode
metadata: {scope: demo, name: inspect}
spec:
  service: ServiceDesc/demo/inspector
  op: inspect
  inputs: {target: Deployment@1}
  outputs:
    advance: {report: Inspection@1}
```

[迁移表](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/examples/delivery.yaml) 中从 `Inspecting` 出发的边如下。`bind` 左边是下一节点的输入名，右边是这次输出名。

```yaml
- {from: Inspecting, on: advance, to: Verifying, bind: {inspection: report}}
```

## 如何核对回执

Ticket 必须与本次命令 ID 相等，Status 必须是 completed。重试后旧作业才返回，即使报告内容正确，也不能替代当前派发的完成记录。

## 对照与边界

类似异步队列用关联标识把回复交给正确的请求方。这里还要提供目标输入需要的报告。

[ServiceDesc](../servicedesc.md) 描述服务承诺。[connectops](connectops.md) 核对外部操作确认，[子流程](subworkflow.md) 跟踪独立子运行。Kubernetes Service 负责网络访问，不能用它解释这里的作业完成条件。

## 从设计到实现

[节点定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/docs/service.md) → [ServiceNode Scheme](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/schemes/service.yaml) → [适配器](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/service.go) · [字段与交接](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/workflow-nodes/service.md)

这份 strict-v1 示例用于离线检查。运行中的流程按 [内联节点与绑定范围](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/workflow-runtime.md) 执行。回到 [Workflow 的完整相位表](../workflow.md)。
