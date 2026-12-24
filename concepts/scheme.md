# Scheme · 类型与约束

Scheme 规定系统识别哪些对象、怎样解释字段和引用、接受哪些事件以及采用哪些初始策略。对象使用 apiVersion、kind、metadata 和 spec 表达一份具体选择。引用用类型、作用域和名称定位对象。

| 层次 | 回答的问题 | 例子 |
| --- | --- | --- |
| 概念 | 谁负责什么，交接边界在哪里 | [会话](session.md)、[对话策略](chatmodescheme.md)、[工作流](workflow.md) |
| 类型定义 | 有哪些字段，什么组合合法 | [源定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/scheme_define/session.yaml) · [逐类型定义与校验](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/session-policy.md) |
| 方案对象 | 用哪份记忆、哪些模式、哪组规则 | [默认对话对象](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/schemes/ChatModeScheme-default.yaml) |
| 执行 | 如何装配和校验，回执由谁消费 | [策略解析](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/sessionpolicy/compose.go)、[流程执行](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflow/run.go) |

[基础声明快照](../core/scheme.yaml)保留通用类型、事件与默认值。服务启动还会注册运行时类型，单读这份文件会漏掉会话策略。名称中带 Scheme 的策略对象由各自的类型约束。修改说明文档不会修改正在使用的策略。

共用知识归 [SessionScheme](sessionscheme.md)，对话策略决定模式集合，工作方案决定任务约束。流程控制权归 Workflow。要复核一次执行，查该次实际选中的引用、版本和输出。
