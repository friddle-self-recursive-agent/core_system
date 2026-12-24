# ChatMode · 单轮对话模式

描述一次交互的提示、工具、能力和可引用的资料或工作流。对话策略先限制可选范围，路由再确定这一轮用哪个模式。

## 与其他对象的边界

talk 用于问答，direct 用于直接交互，task 用于提交任务，doc-edit 用于修订文档，debug 用于检查上下文，install 用于安装引导。引用工作流不会自动创建 Run。

[会话中的位置](session.md) · [字段、校验与实例](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/schemes/ChatMode.md) · [实现](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/sessionchat/modeadapter.go)
