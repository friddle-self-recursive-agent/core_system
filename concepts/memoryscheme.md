# MemoryScheme · 记忆方案

## 上轮讨论为什么没全部带进来？

记忆方案规定可读取的来源、历史轮数、字符与经验条数上限、时效和写回开关。装配器据此选择本轮材料。预算限制每次注入量，持久化记录的保存周期需要另行核对。

## 落地示范

一段对话已经进行了 12 轮。选择 default 时，historyTurns 把历史候选限制到 6 轮，maxChars 还会约束文本量。出厂共享会话实际引用 full，允许 10 轮，且 `lessonsInChat: false`。即便有 10 条经验的预算，也不能推断回答会包含这些经验。

| 出厂对象 | 历史轮数 | 字符上限 | 经验条数 | TTL（分钟） |
| --- | ---: | ---: | ---: | ---: |
| [default](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/schemes/MemoryScheme-default.yaml) | 6 | 5,000 | 5 | 10,080 |
| [full](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/schemes/MemoryScheme-full.yaml) | 10 | 12,000 | 10 | 43,200 |

```yaml
apiVersion: core/v1
kind: MemoryScheme
metadata:
    name: default
    scope: global
spec:
    enabled: true
    historyTurns: 6
    maxChars: 5000
    maxLessons: 5
    sources:
        - history
        - CtxCache
        - session_writeback
    ttlMinutes: 10080
    type: memory
    writeback: true
```

[出厂对象](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/schemes/MemoryScheme-default.yaml) · [类型定义](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/schemes/MemoryScheme.yaml) · [校验条件](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/schemes/MemoryScheme.md) · [策略校验](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/sessionpolicy/policy.go) · [组合解析](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/sessionpolicy/compose.go)

## 怎样判断配置是否正确

核对引用后再检查来源和时间。两个出厂对象都列出 history、CtxCache、session_writeback。把 `maxChars` 调成 0 会触发范围错误。需要关闭时检查 enabled，写回另由 writeback 控制。

## 对照与职责边界

类似带容量和有效期的缓存策略。会话装配还受本次任务、可见范围和材料相关性限制，缓存中存在的内容未必入选。

[MemoryMode](memorymode.md) 说明引用能指向哪种对象，[上下文](context.md) 是本轮实际选出的材料，[SessionLog](SessionLog.md) 保留原始交互。

[返回会话](session.md) · [概念索引](README.md)
