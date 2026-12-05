---
name: goal
docType: Goal
scope: codie-feedback-system
ownerRefs: [{kind: ServiceDesc, name: codie-feedback-system}]
---
# Goal — codie-feedback-system

## intent

提供售后/客户反馈管理能力：聚合多渠道客服工单（Zoho Desk、Discord、邮件等），提供售后 Dashboard（待回复监控、达标率/超时报表、绩效与自动化配置）与工单详情；自动化回复/提醒/CSAT 调查按统一口径落库；既有表零改动、查询时推导口径、回填不做。技术栈 Go + Gin + GORM（MySQL 双库）+ Redis + LDAP 认证，前端 React 18 + TS + AntD + Zustand。

## acceptance（可验收条款）

- A1. 待回复口径唯一且可判定：一轮待回复 = 最早未回复来信 → 下一次有效回复（`sent` 状态才有效）；顺序判定用自增 id，展示用 email_date；已 resolved/closed 工单不在待回复监控体现。
- A2. 全部业务集中在售后 Dashboard 单入口（三个页内页签），配置 UI 在 Settings 新增 tab，不改其他现有页面/接口/发送链路。
- A3. 零改动约束：不 ALTER/UPDATE 现有表，不回填历史；数据库变更仅限权限 INSERT、automation_config 新 key、dashboard 两张新表。
- A4. 多渠道工单聚合可用：Zoho 轮询兜底 + Discord Gateway 监听正常，工单/消息有稳定标识（ticket_no、message_id 唯一）。
- A5. 发送结果如实落库：outbound `sent` 仅在 SMTP 会话完整成功后写入；无投递级回执时沿用现有成功口径。
- A6. 服务在集群内常驻，健康检查通过，接口与 docs 下 API 文档一致。
