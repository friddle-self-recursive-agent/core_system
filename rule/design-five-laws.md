# 从设计文档到 Scheme 和代码

1. **定义对象。** 每类对象单独说明职责、输入输出、边界和失败条件。[Session](../concepts/session.md) 给出共享层、对话和工作的分工。
2. **声明字段。** 每类对象有独立 Kind 与类型定义。共用字段可复用。合法示例与类型声明分开，参见[策略目录](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/session-policy.md)。
3. **验证组合。** 先检查字段，再核对类型、作用域、依赖、版本和输出。提供成功与拒绝样例。
4. **连接实现。** 类型指向对应的校验器或适配器。复用公共逻辑时保留各类型入口。新增能力要验证实际运行路径。
5. **验证交接。** [工作流](../concepts/workflow.md)写清每条边的源相位、判断、目标、输入和输出。一次具体运行的证据独立归档。
