---
title: session-stats 代码协议（OpsProtocol）
digest: interface session-stats/v1 的字面契约——api 通道词形、回执规范化、错误码（issue #214）
docType: OpsProtocol
metadata:
  interface: "Interface/builtin/connector/session-stats"
  appliesTo: Interface
tags:
  - {tag: opsprotocol, tag_type: doc}
  - {tag: magpie, tag_type: domain}
---
# session-stats 代码协议

## channels

| 通道 | invocation | 词形映射 | 鉴权 |
|---|---|---|---|
| api | api | magpie 网关 usage/devops 面（connectops-magpie mode=http——Provider openai-default 同源端点，#202 同源） | Bearer（tokenEnv 引用式，声明面零明文） |

## protocol

- 回执规范化（session-summary 窗口汇总）：`{sessions:int, tokens:{in:int,out:int}, byModel:{model:tokens}, durationP50:ms, durationP95:ms, stopReasons:{reason:count}}`。
- 回执规范化（session-usage 用量分组）：`{groupBy:string, groups:[{key:string, sessions:int, tokens:{in,out}, durationMs}]}`——groupBy ∈ model|day|stopReason（缺省 model）。
- 入参：`window ∈ 1h|24h|7d|30d（缺省 24h）`；`scope` 可选（系统/服务过滤词形）。
- 只读纪律：两 op 零写零探测（usageplugin V4 同闸）；关=零 magpie 出网（usage plugin 缺省关，system 三态 disable=不开启统计能力）。
- 错误码：`404 窗口/锚不存在`、`401 token 缺失/失效`、`429 限流`——错误一律 `{error: string}` 信封，诚实缺席不编造。

## acceptance

- connectops-magpie 声明 implements 本接口后，session-summary/session-usage 两 op 机械对账（Lint R1，ops 面 ⊇ interface.ops）。
- console 会话统计视图走本接口词形（用户视角）；巡检简报 optional 消费（缺席=诚实「统计未启用」）。
