---
name: devops-usage-plugin
docType: CodeDesign
scope: devops
ownerRefs: [{kind: ServiceDesc, name: devops}]
---
# CodeDesign — devops usage 追踪 plugin（magpie session 统计深链）

**是**：devops 系统的**一个小 plugin 模式**——magpie usage 追踪（developer 开发产物 → workflow 节点 session → magpie 网关 session 统计的 token/模型/usage 深链）。**可开启可关闭**（开关面见 §3），关闭=整套读侧与页面片不渲染、零请求。**不进 core_system**：builtin-developer-system 与其余 builtin 边界不动；本 plugin 只在 devops scope 内消费既有产物（developer-system ServiceInstance 作业列表、run `history[].sessionId`）。

## 1. 能力（三片）

1. **developer 产物片**：devops console 列 developer-system 开发的程序（ServiceInstance 作业：程序名 / issue 锚 / commit / 状态）；
2. **节点 session 片**：scope=all 的 workflow 详情（`#/wf/:name/r/:n`）节点行展示 `history[].sessionId`，点击进会话视图（复用既有 run→session 透链，零新机制）；
3. **usage 深链片**：节点行与会话视图头部 usage 卡——经 `connectops-magpie`（模具=connectops-gh，只读 op：`session-list` / `session-get` / `session-usage`；`mode: http`，`provider: openai-default`，token 引用式 `env:MAGPIE_GATEWAY_KEY`）拉取该 session 的 token（prompt/completion/total）、模型、耗时渲染；`usageRef` 缺席=诚实空态「usage 锚未回填」，不冒充数据。token 值永不落本系统账本（只走 magpie 只读面）。

## 2. 落地口径（doc apply，不发请求）

声明源=instance 仓 `runtime/usage-plugin.md`（含 ConnectorOps 声明 YAML 终稿）；本仓只留设计。Apply 前零网络行为；usageRef 回填约定：developer 作业 session 落档时若 magpie 网关回执携带 session 锚，则写 run `history[].usageRef`（devops 侧 plugin 消费，不改 developer-system 契约）。

## 3. 开关

- ServiceDesc 声明：`pages[]` 条目 `devops-usage`（`defaultOn: false`）——页/片开关即 plugin 开关；
- 关闭语义：usage 卡不渲染、connectops-magpie 不挂载、零 magpie 请求；developer 产物片与节点 session 片（本系统自有数据）仍可独立保留；
- 开启=页面上 `[开启 usage 追踪]` 一次 Apply（agent 可代执行，走既有草稿→Apply 通道）。

## 判据

- plugin 关（缺省）：console 无 usage 卡、无 magpie 出网请求（可审计）；
- plugin 开：`#/wf/:name/r/:n` 节点行 sessionId 可点进会话视图，usage 卡渲染 token/model/耗时；无锚=空态；
- 全链零明文 secret、零写放（只读三 op）、builtin 零改动。

终态制：本文档只展示最终结果，变更历史只在 git 历史（rule.md）。
