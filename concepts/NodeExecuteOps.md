# NodeExecuteOps · 为一个节点定义可重复执行的动作

当准备工作区或检查文件等动作可以独立定义时，把运行方式、依赖和允许的动作名放在 NodeExecuteOps 中。流程节点只选择这一次要用的对象和操作。多个流程因此可以复用同一项检查，又分别处理检查结果。

## 落地示范 · 为交付流程准备工作区

[离线节点集](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/examples/nodes.yaml) 中的 checkout 引用 `NodeExecuteOps/demo/repository`，动作为 checkout。若用命令行程序提供实现，下列 spec 片段展示对象侧还需要哪些信息。示例命令需由执行端提供。

```yaml
name: repository
schemeMode: optional
requiresCommands: [workspace-tool]
implementation:
  type: cli
  cli: {command: workspace-tool, args: [checkout]}
ops: [checkout]
```

流程需要 workspace，执行器就要交回能关联本次输入版本的产物。找不到命令、没有允许的动作、退出失败或缺少工作区产物时，应分别定位依赖、声明、执行和交接环节。仅有退出码零不能让下一步读到 base。

## 五种实现分别检查什么

| implementation.type | 用途与约束 |
| --- | --- |
| builtin | 选择已注册的内置动作，声明动作名无法凭空增加实现 |
| generated | 由 specRef 指向生成依据，执行时核对产物来源 |
| script | 声明脚本内容或入口、运行方式和适用的沙箱 |
| cli | 必须提供 command，参数与工具依赖要相符 |
| bootstrap | 指定远端机器和初始化配置，不能同时指定容器 |

凭据文件只在支持它的执行路径中按引用恢复，不能把凭据正文作为节点输出。

## 系统对照与职责边界

类似构建工具里可复用的一条动作定义。调用点只传任务相关的输入。这里还要遵守方案引用、执行位置和产物交接要求。schemeMode 有 required、optional、skip，选 required 时应提供 schemeRef。

[nodeExecute 节点](workflow-nodes/node-execute.md) 管调用和回执，[Workflow](workflow.md) 决定何时推进。若要对外提供一组有业务语义的服务操作，应同时核对 [ConnectorOps](connector.md) 与 [Interface](Interface.md) 的职责。

[NodeExecuteOps 类型定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/setup/default_scheme.yaml#L510-L522) · [对象示例](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/kinds/NodeExecuteOps.md) · [校验与运行](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/nodeexecute/nodeexecute.go) · [初始化动作](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/nodeexecute/bootstrap.go) · [离线适配器](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflowcontract/node_execute.go) · [概念索引](README.md)
