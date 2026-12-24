# Interface · 更换实现时什么必须保持一致

Interface 是调用者和提供方共同依赖的能力契约。它说明一组操作的语义、参数、版本和幂等性。用稳定的契约描述能力后，系统可以在多个实现之间切换，调用方也知道替换前需要验证哪些行为。

## 落地示范 · 换一个发布工具，保留回滚能力

下面是接口的 spec 片段。两个实现可以使用不同命令，但要对同一个动作给出兼容的结果。

```yaml
version: "1"
semantics: 将实例恢复到指定版本
invocation: api
protocolDoc: ref/recovery-protocol
ops:
  - op: deploy.rollback
    params: {instance: string, revision: string}
    idempotent: true
```

用同一个实例和目标版本连续调用两次。第二次调用应保持已恢复的状态。若某个工具每次都会再往前回退一个版本，即使命令也叫 rollback，它仍不满足这个契约。应先改实现，或显式区分操作和版本。

## 版本变化怎么判断

先对照 protocolDoc 核对输入、输出、错误和重试语义，再检查实现覆盖的操作集。保留已有行为并新增可选操作时，可让旧消费者继续使用原来的部分。删除操作、改变必需参数或改变幂等承诺时，应明确新版本并逐个检查消费者。

## 系统对照与职责边界

类似 Go 的接口，调用方只依赖约定的方法。业务接口还要写清参数之外的行为承诺，例如重复调用的后果。检查操作名齐全只能证明覆盖了名称。

[ServiceDesc](servicedesc.md) 用 provides 和 requires 描述供需，[ConnectorOps](connector.md) 声明实现的能力。工作流的 [NodeAdapter](workflow.md) 是离线编译和回执解码用的 Go 接口，二者有独立的注册点。

[Interface 类型定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/setup/default_scheme.yaml#L161-L170) · [声明示例](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/kinds/Interface.md) · [依赖校验](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/scheme/requires.go) · [工具实现契约](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/connectors/opsconnector.go) · [节点接口](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/adapter.go) · [概念索引](README.md)
