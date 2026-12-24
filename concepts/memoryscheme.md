# MemoryScheme · 记忆方案

规定是否读取历史、上下文缓存和会话写回，控制长度、轮数、有效期、经验数及写回开关。

## 与其他对象的边界

记忆是可过期的上下文。文档版本、授权和工作结果分别以本轮实际读取和执行的记录为准。共享层和调用方要避免重复选择记忆。

[会话中的位置](session.md) · [字段、校验与实例](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/schemes/MemoryScheme.md) · [实现](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/sessionpolicy/policy.go)
