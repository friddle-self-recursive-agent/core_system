---
name: desc
docType: Desc
scope: codie-bi-system
ownerRefs: [{kind: ServiceDesc, name: codie-bi-system}]
---
# Desc — codie-bi-system 是什么

## overview

codie-bi-system 是内部 BI 系统：Go 单进程服务，同一进程内包含四类角色——HTTP Server（Gin，BI 动态看板 + 专用页面 API + 内部 API）、Cron Scheduler（gocron，中间表计算/维度同步/账单同步）、Kafka Consumer（11 个 topic → PG raw 表，at-least-once）、静态资源伺服（React + TS + Vite + ECharts + AntD 前端产物）。存储为 PostgreSQL（pgx）为主 + MySQL/MariaDB（GORM）+ Redis；旁路二进制 cmd/middlecalc 用于手工回补中间表，另有 machine-watch、sync-users 等辅助命令。

## boundaries（是什么/不是什么）

**是**：
- 内部 BI 数据链路与看板呈现：事件消费、中间表计算、看板/专用页 API、内部 API；
- 统计口径的唯一实现处（与 DATA.md、统计口径文档对齐）。

**不是**：
- 不是业务事件的生产方（topic 由各业务系统产出，本系统只消费）；
- 不承载各业务系统的核心事务（订单/激活/工单等归各自系统）；
- 不负责 Kafka/PG/Redis 等中间件自身的运维（只做使用方）。

> 注：本描述基于仓库 README/docs（FRAMEWORK.md、DATA.md）与部署面信息整理。
