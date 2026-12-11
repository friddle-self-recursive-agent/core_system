# Concern — 业务域关注项（指针页）

| 项 | 值 |
|---|---|
| Kind | Concern（scheme.yaml 注册；business/<system>/concerns/<name>.yaml | systems/<s>/concerns/<name>.yaml；domains=[business]，builtin: false） |
| K8s 对照 | AlertRule CR（声明式关注） |
| 状态 | 定稿 |

## 1. 权威指针

概念权威与全文 = **CBS 仓 `docs/concerns.md`**（ScopeSystem §4 同账）；core 侧只保留 scheme 契约与 ScopeBinding 承载（见 [ScopeSystem.md](ScopeSystem.md) §4、[DoctypeScope.md](DoctypeScope.md)）。

## 2. 一句话

业务域关注项：盯什么（target+watch）、什么算触发（condition）、触发了做什么（action）、谁来裁决（gate）。**只声明不执行**——执行落 workflow；声明与执行分离是本 kind 的核心纪律。
