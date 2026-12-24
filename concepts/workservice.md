# WorkService · 怎样让系统理解一个外部服务

接入一套构建平台时，团队先要知道它能做什么、哪里能看到结果、哪些操作会产生副作用。WorkService 把这些跨任务复用的知识放在一个服务描述中。工作流和执行者通过引用使用它，避免每个节点各写一份工具手册。

## 落地示范 · 把构建平台接到发布系统

发布系统承诺交付可恢复的版本。构建平台负责从指定提交产生制品。以这项外部依赖为例，按六个方面拆开描述。

| 字段 | 要回答的问题 | 构建平台示例 |
| --- | --- | --- |
| connector | 怎样接入 | 提供命令或接口、调用协议和使用说明 |
| observation | 怎样观察 | 采集构建耗时、失败率与日志 |
| data | 哪些实体有业务含义 | 构建记录、源码提交和制品 |
| flows | 这些操作通常怎样配合 | 触发构建后查询状态，再读取制品 |
| runtime | 运行需要哪些条件 | 工具版本、依赖与资源要求 |
| tools | 有哪些可调用动作 | 发起构建、查进度、取结果，标记重试与撤销语义 |

同一平台可以同时服务多个发布实例。若仅替换一个调用账号，先看该实例引用的 Provider。若平台取消了“取结果”操作，应同步核对 tools、连接器支持的操作和依赖它的节点。仅修改提示词无法补回缺失的调用。

## 系统对照与职责边界

类似服务目录加 API 说明。服务目录回答有哪些可用服务，API 描述如何调用，这里还要说明可观测数据、运行要求和操作后果。服务可达并不表示已经交付指定版本的制品。

[ServiceDesc](servicedesc.md) 定义发布系统的承诺，[ServiceInstance](serviceinstance.md) 承担具体交付，[ConnectorOps](connector.md) 暴露可调用动作，[Provider](provider.md) 给出账号与连接引用。

[WorkService 类型定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/setup/default_scheme.yaml#L133-L159) · [服务描述实现](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workservice/workservice.go) · [工具接口](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/connectors/opsconnector.go) · [连接器定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/connectors/connectorscheme.go) · [完整对象示例](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/kinds/WorkService.md) · [概念索引](README.md)
