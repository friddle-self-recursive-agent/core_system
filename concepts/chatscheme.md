# ChatScheme · 兼容对话策略

ChatScheme 是一种对话策略对象，规定可用模式、三段处理和文档提交确认方式。已有会话可按保存的引用继续使用。新建策略优先使用 [ChatModeScheme](chatmodescheme.md)。

## 与其他对象的边界

[ChatMode](chat-modes.md) 描述单个模式。旧策略通过 imports 自己选择记忆，省略共享引用时不会自动补入 [SessionScheme](sessionscheme.md)。

[会话中的位置](session.md) · [字段、校验与实例](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/schemes/ChatScheme.md) · [实现](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/sessionpolicy/policy.go)
