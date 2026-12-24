# 控制面的职责与数据流

| 模块 | 接收 | 负责 | 交付 |
| --- | --- | --- | --- |
| 文档与对象存储 | 正文、元数据和对象声明 | 读取、权限、版本与并发冲突 | 带来源与版本的内容 |
| [Scheme](concepts/scheme.md) | 类型、约束和默认方案 | 注册、字段校验与组合检查 | 有效声明或拒绝原因 |
| [Session](concepts/session.md) | 引用、规则和调用输入 | 组装资料、回答或工作、写回 | 草稿、任务回执或工作产物 |
| [Workflow](concepts/workflow.md) | 事件、对象和回执 | 准入、派发、等待、选边和汇聚 | Run 的状态和证据 |
| [Apply](concepts/apply.md) | 已授权变更与基线 | 预检、提交和审计 | 新版本与事件 |

## Core 管理自身

设计变更提交后产生可追溯的事实。路由、启用状态、权限和执行条件共同决定是否受理工作。开发、验收和部署分别提交证据。下一次核对根据对象及观测结果决定继续、等待或收敛。每次执行保留输入版本，避免用新文档解释旧回执。

[实例的存储与版本](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/docs.md) · [开发循环的分支](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/workflows/core-system-developer-loop-design.md)
