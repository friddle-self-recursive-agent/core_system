---
name: desc
docType: Desc
scope: codie-erp-system
ownerRefs: [{kind: ServiceDesc, name: codie-erp-system}]
---
# Desc — codie-erp-system 是什么

## overview

codie-erp-system 是中文界面的内部 ERP 系统：Go（Gin）后端 + React 18 前端的单体应用。核心模块包括产品激活（JWT 认证 + Redis 激活频次限制）、用户产品管理、订单与物流运单（logistics_shipments：订单↔运单 1:N、SKU↔运单 1:1、全部 delivered 才算订单完成）、Shopify 订单同步、器件绑定导入、模型上传等页面。存储为 MySQL 5.7+ / Redis 6+ / MinIO；认证支持 LDAP 企业目录；部署为 K8s Deployment + Service + Ingress（service 命名空间）。

## boundaries（是什么/不是什么）

**是**：
- ERP 领域的唯一实现处：激活、用户产品、订单/运单、上游订单同步、相关管理页面；
- 订单完成判定与订单↔运单关联口径的权威源（见 docs/CLAUDE.md 口径说明）。

**不是**：
- 不是 BI 统计系统（统计/看板归 codie-bi-system）；
- 不是工单/售后系统（归 codie-feedback-system）；
- 不负责 MySQL/Redis/MinIO/LDAP 中间件自身运维。

> 注：本描述基于仓库 README/CLAUDE.md/docs 与部署面信息整理。
