# ConnectorOps · 让外部操作可以被调用

ConnectorOps 把外部服务的一组工具动作提供给工作流或 Agent。声明给出所属服务、调用方式、动作范围和能力引用。真正执行时需要找到相应实现，交给它经过授权的参数，再按操作约定检查结果。

## 落地示范 · 只允许查构建状态

即使构建平台支持触发、取消和查询，负责检查的连接器也可以只暴露查询。下面是示意的 spec 片段。

```yaml
workservice: workservice/build
mode: http
provider: provider/build-reader
ops: [build.status]
```

检查节点拿着构建编号请求 build.status。先对照 WorkService 的工具目录，再核实连接器声明与实际实现支持这个操作。收到“仍在构建”时，查询操作本身可以成功，发布条件仍然没有满足。若调用 build.cancel，不能因平台具备该能力就绕过本连接器的操作限制。

## 实现怎样接入

对于进程内 OpsConnector，Type 和 Version 标识实现，Ops 列明操作，Probe 只检测通道，Invoke 执行一次动作。实现通过 RegisterOpsConnector 注册，调用端按类型查找。注册驱动、保存 ConnectorOps 对象、为工作流绑定操作是三个不同动作。采用外部 CLI 或 HTTP 时还要核对执行端是否已安装及协议是否一致。

## 把远端界面挂到控制台

需要在控制台展示或操作用户界面时，ConnectorOps 可以在 `spec.surfaces` 显式标注支持的界面类型（`terminal|web|screen|document|model|link|custom`）、适配器入口、能力与受限目标；`spec.reverseHost.enabled` 允许该连接器的执行机宿主出站注册到 cored。反向宿主不在线时，cored 可用 `config.surfaceBridgeBinary`（缺省 `connectops-surface-bridge`）经机器通道以 `--stdio` 拉起 Host Bridge。未标注的种类不会被打开，而是明确返回 `unsupported_kind`。界面是运行态资源而非文档对象，展示与输入流量都经 Surface Bridge 的 SBP 通道转发；认证类界面只允许用户操作，外部链接与弹窗受转发策略约束。详见 [Surface](surface.md)。

## 系统对照与职责边界

类似数据库驱动把统一调用转换成某种协议。这里还要区分只读查询和有副作用的操作。例如请求发布后连接中断，应先核对原操作编号和状态，再按幂等约定决定能否重发。

[WorkService](workservice.md) 管工具语义，[Interface](Interface.md) 约定替换条件，[Provider](provider.md) 提供连接与认证，[connectops 节点](workflow-nodes/connectops.md) 消费本次结果并交给迁移边。

[ConnectorOps 类型定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/setup/default_scheme.yaml#L172-L188) · [工具接口](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/connectors/opsconnector.go) · [消息封装](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/connectors/envelope.go) · [节点适配器](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/connectops.go) · [完整对象示例](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/kinds/ConnectorOps.md) · [概念索引](README.md)
