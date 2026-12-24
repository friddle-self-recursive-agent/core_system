# MemoryMode · 会话使用哪一份记忆

同一套程序既可用于短问答，也可用于跨多轮复核。装配会话时，系统需要先选定一份记忆配置，才能知道向哪些来源读取、何时截断。`MemoryMode` 是 `memoryModeRef` 接受的两种对象类型之一，与 [MemoryScheme](memoryscheme.md) 共用字段和 `CheckMemory` 校验。

## 落地示范 · 追一条实际引用

下面是 [SessionScheme/global/default](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/schemes/SessionScheme-default.yaml) 的 spec 片段。

```yaml
memoryModeRef: MemoryScheme/global/full
```

1. 从 [对话策略](chatmodescheme.md) 的 `sessionSchemeRef` 找到共享会话。
2. 这里的目标 Kind 为 MemoryScheme，名称为 full。按 [full 的声明](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/schemes/MemoryScheme-full.yaml) 核对 historyTurns 和 maxChars，得到 10 轮、12,000 字符两个上限。
3. 若另一套会话只要短记忆，可让它引用 `MemoryScheme/global/default`，上限变成 6 轮和 5,000 字符。无需改变执行者或对话工具。

出厂没有另建名为 full 的 MemoryMode 对象。解析全局 default 和 full 时有内置缺省值，能解析出配置也不能据此推定库里有同名对象。沿导入链只能选到一份有效记忆，多路引入时应先消除重复。

## 对照与边界

类似应用里选择一个配置预设。引用选择对象，预算由目标声明。`mode: full` 是对象内部的行为选项，`MemoryMode` 是引用里的类型名。调整预算不能取得额外文档权限，召回的经验也不能替代本轮验收证据。

[共享会话](sessionscheme.md) · [本轮上下文](context.md) · [类型定义](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/schemes/MemoryMode.yaml) · [校验](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/schemes/MemoryMode.md) · [解析实现](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/sessionpolicy/compose.go)
