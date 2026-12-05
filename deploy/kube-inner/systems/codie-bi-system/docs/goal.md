---
name: goal
docType: Goal
scope: codie-bi-system
ownerRefs: [{kind: ServiceDesc, name: codie-bi-system}]
---
# Goal — codie-bi-system

## intent

为企业内部提供 BI（商业智能）能力：消费 Kafka 业务事件流与各业务库数据，计算中间表与统计维度，通过动态看板（Dashboard）与专用页面 API 向内部用户呈现经营与质量指标（含 AI 错误率/ASR 归因、按用户统计等）。系统为单二进制 Go 服务（Gin HTTP + gocron 定时任务 + Kafka 消费 + 静态前端资源伺服），旁路 CLI 支持中间表手工回补。

## acceptance（可验收条款）

- A1. Kafka 消费 at-least-once 落库：11 个业务 topic 事件可靠写入 PG raw 表，重启不丢不重（幂等可重放）。
- A2. 定时计算按计划执行：中间表计算、维度同步、账单同步等 cron 任务按期完成，失败可观测、可用旁路 CLI（middlecalc）回补。
- A3. 看板可用：用户可访问动态看板与专用页面 API，指标口径与 DATA.md/统计口径文档一致。
- A4. 数据链路可查：每张看板指标可追溯到 raw→中间表的链路与表字典（DATA.md）。
- A5. 服务在集群内以 Deployment 形式常驻，健康检查通过，日志可检索。
