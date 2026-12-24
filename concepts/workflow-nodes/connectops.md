# connectops · 请求发出后，什么能证明操作已经完成？

需要调用外部系统已经提供的操作时，节点选择连接器、动作和派发方式。它让工作流按相同的规则消费不同连接器的业务结果。

## 落地示范 · Publishing

Publishing 从上一步领取获批的 source，通过 HTTP 请求 releases 的 publish 操作。返回的 deployment 标识这次部署，检查服务从 target 读取它。

以下对象来自 [delivery 的离线节点集](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/examples/nodes.yaml)。注册键 `connectops/v1` 将 `ConnectOpsNode` 交给对应适配器。

```yaml
apiVersion: core/v1
kind: ConnectOpsNode
metadata: {scope: demo, name: publish}
spec:
  connector: ConnectorOps/demo/releases
  op: publish
  dispatch: http
  inputs: {source: SourceSnapshot@1}
  outputs:
    advance: {deployment: Deployment@1}
```

[迁移表](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/examples/delivery.yaml) 中从 `Publishing` 出发的边如下。`bind` 左边是下一节点的输入名，右边是这次输出名。

```yaml
- {from: Publishing, on: advance, to: Inspecting, bind: {target: deployment}}
```

## 如何核对回执

严格解码要求 OperationID 非空并且 Confirmed 为真。超时后先按操作标识查原操作，再决定是否重试。只拿到请求已送达的消息，仍缺确认和可检查的部署产物。

## 对照与边界

类似调用带操作编号的远程 API。请求是否送达、远端是否完成、产物能否交接是三个独立问题。

[ConnectorOps](../connector.md) 定义调用能力，[Provider](../provider.md) 管理账号引用，[service](service.md) 关联服务自身的作业回执。

## 从设计到实现

[节点定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/docs/connectops.md) → [ConnectOpsNode Scheme](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/schemes/connectops.yaml) → [适配器](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/connectops.go) · [字段与交接](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/workflow-nodes/connectops.md)

这份 strict-v1 示例用于离线检查。运行中的流程按 [内联节点与绑定范围](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/workflow-runtime.md) 执行。回到 [Workflow 的完整相位表](../workflow.md)。
