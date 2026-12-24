# ChatMode · 一轮对话能做什么

同一会话里，“解释这条规则”“改写这条规则”“提交一次检查”需要的工具不同。ChatMode 为一轮交互提供提示、工具、能力及可引用的工作流。路由时要核对策略允许的集合、模式启用状态和路由条件，再扣除规则禁用的工具。没有可用模式时应报告选择失败。

## 六种模式怎样分工

| ChatMode 名称后缀 | 默认集合 | 工具 | 初始化后的用途 |
| --- | --- | --- | --- |
| talk | 包含 | context.find | 问答和资料检索 |
| direct | 包含 | context.find, credential.input | 直接交互和受控凭据输入 |
| task | 包含 | task.submit, context.find | 只绑定 Workflow/global/default-task，明确委派才提交 |
| doc-edit | 包含 | document.edit, workflow-authoring, context.find | 连续修订草稿，安装了 main-codex-development 时可引用其模板 |
| install | 可选 | context.find, credential.input | 安装引导 |
| debug | 可选 | context.find | 检查记忆及上下文装配 |

## 落地示范 · 从查询走到提交

| 请求 | 选中的对象 | 应看到什么 |
| --- | --- | --- |
| 查阅复核规则 | `ChatMode/global/chat-mode-talk` | 查找资料并回答，保留依据 |
| 将复核条款改成必须附报告 | `ChatMode/global/chat-mode-doc-edit` | 形成草稿，在默认确认策略下先看差异 |
| 请发起复核任务 | `ChatMode/global/chat-mode-task` | 明确委派后通过 task.submit 获取任务回执，再跟踪 Run |

初始化的 task 只绑定 `Workflow/global/default-task`。doc-edit 在安装对应流程后可以引用开发模板。看到引用只说明模式能使用这份定义。要确认任务有没有启动，应查提交结果和运行记录。

## 对照与边界

像编辑器里分别用于搜索、编辑和运行的命令。这里每条命令还受会话策略和规则共同约束。默认策略允许 talk、direct、task 和 doc-edit。即使调试模式对象已经启用，也需要 [ChatModeScheme](chatmodescheme.md) 或 [ChatScheme](chatscheme.md) 允许 debug。模式名 direct 与文档提交选项 designApply 相互独立。

[会话](session.md) · [模式定义](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/schemes/ChatMode.yaml) · [出厂配置与选择条件](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/chat-modes-instance.md) · [模式适配器](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/sessionchat/modeadapter.go)
