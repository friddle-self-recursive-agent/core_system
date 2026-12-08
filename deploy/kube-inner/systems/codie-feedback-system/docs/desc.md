---
name: desc
docType: Desc
scope: codie-feedback-system
ownerRefs: [{kind: ServiceDesc, name: codie-feedback-system}]
---
# Desc — codie-feedback-system 是什么

## overview

codie-feedback-system 是内部售后/客户反馈系统：Go（Gin + GORM + MySQL 双库 main/common）后端 + React 18（AntD + Zustand + Tailwind）前端。核心功能：多渠道工单聚合（Zoho Desk OAuth2 轮询兜底、Discord Gateway WebSocket 监听、邮件收发）、售后 Dashboard（待回复监控/达标与超时报表/排名绩效/自动化配置三页签 + Settings 配置 tab）、自动化回复（auto_reply_new / auto_reply_reminder / csat_survey）。核心表：feedback_tickets（ticket_no 唯一）、email_messages（message_id 唯一索引，direction inbound/outbound）、reply_requests。认证走 LDAP + Redis Session；部署为 Docker + K8s + CI。

## boundaries（是什么/不是什么）

**是**：
- 售后工单与消息聚合、待回复口径判定、售后报表与自动化配置的唯一实现处；
- 发送结果落库口径的权威源（`sent` = SMTP 会话完整成功）。

**不是**：
- 不是 ERP/激活系统（归 codie-erp-system）；
- 不是 BI 看板系统（经营指标归 codie-bi-system）；
- 不回填/修改既有工单历史数据（查询时推导，零改动约束）；
- 不负责 MySQL/Redis/Zoho/Discord 等外部依赖自身的运维。

> 注：本描述基于仓库 docs/ARCHITECTURE.md、PLAN.md 与部署面信息整理。
