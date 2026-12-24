# gate · 审批针对的是哪一份变更？

控制节点用来标明入口、等待决定或记录终点。严格契约用 start、approval、success、failure 区分四种角色，只有审批门需要对本次输入作出决定。

## 落地示范 · AwaitingApproval

AwaitingApproval 接收待审的 source。批准时将获批的原始产物交给发布节点，驳回时走 Failed 且不带 source。起点 Idle 和终点 Reporting 同样使用 gate，作用由 mode 区分。

以下对象来自 [delivery 的离线节点集](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/examples/nodes.yaml)。注册键 `gate/v1` 将 `GateNode` 交给对应适配器。

```yaml
apiVersion: core/v1
kind: GateNode
metadata: {scope: demo, name: review}
spec:
  mode: approval
  inputs: {source: SourceSnapshot@1}
  outputs:
    ApprovalGranted: {source: SourceSnapshot@1}
    ApprovalRejected: {}
```

[迁移表](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/examples/delivery.yaml) 中从 `AwaitingApproval` 出发的边如下。`bind` 左边是下一节点的输入名，右边是这次输出名。

```yaml
- {from: AwaitingApproval, on: ApprovalGranted, to: Publishing, bind: {source: source}}
- {from: AwaitingApproval, on: ApprovalRejected, to: Failed}
```

## 如何核对回执

审批回执需要有决定人，InputDigest 还须匹配当前命令的审批摘要。若审批期间换了快照，旧批准不能放行新内容。没有收到决定和收到明确驳回也应分开。

## 对照与边界

类似代码合并前针对某次变更的审批。这里批准的输入还会通过显式绑定交给下游。

[DocumentDiff](../DocumentDiff.md) 帮助解释改动，[connectops](connectops.md) 执行发布。审批门只决定本次输入能否继续。

## 从设计到实现

[节点定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/docs/gate.md) → [GateNode Scheme](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/schemes/gate.yaml) → [适配器](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/gate.go) · [字段与交接](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/workflow-nodes/gate.md)

这份 strict-v1 示例用于离线检查。运行中的流程按 [内联节点与绑定范围](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/workflow-runtime.md) 执行。回到 [Workflow 的完整相位表](../workflow.md)。
