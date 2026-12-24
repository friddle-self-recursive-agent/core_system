# MemoryMode · 记忆选择

SessionScheme 通过 memoryModeRef 选择记忆配置。MemoryMode 是可接受的对象类型，与 [MemoryScheme](memoryscheme.md) 共享记忆字段和校验。

## 与其他对象的边界

同一有效方案只允许一份记忆。改变记忆预算不改变文档权限，也不会让历史内容成为当前执行证据。

[会话中的位置](session.md) · [字段、校验与实例](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/schemes/MemoryMode.md) · [实现](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/sessionpolicy/policy.go)
