# AgentWorkScheme · 节点工作方案

定义交给 Agent 的工作目标、可用工具、资料和产物。Workflow 中 agentRef 选择执行者，agentWorkRef 选择工作要求。两者可独立复用。

## 与其他对象的边界

S1 装配上下文，S2 执行并给出输出和判断，S3 写回经验。节点的输出经过工作流迁移规则处理后才能交给下一相位。遇到阻塞时不能按成功交接。

[会话中的位置](session.md) · [字段、校验与实例](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/schemes/AgentWorkScheme.md) · [实现](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/sessionpolicy/policy.go)
