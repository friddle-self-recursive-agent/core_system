---
name: goal
docType: Goal
scope: codie-erp-system
ownerRefs: [{kind: ServiceDesc, name: codie-erp-system}]
---
# Goal — codie-erp-system

## intent

提供内部 ERP（企业资源计划）能力：产品激活（机器/APP 产品激活、基于 Redis 的激活频次保护）、用户产品管理（产品列表、激活历史）、订单与物流（订单↔运单 1:N、SKU↔运单 1:1、全部运单送达才算订单完成）、Shopify 订单同步、LDAP 企业目录认证等。后端为 Go + Gin + MySQL + Redis + MinIO，前端为 React 18 + TS + Vite + AntD + Zustand。

## acceptance（可验收条款）

- A1. 产品激活可靠：机器/APP 产品可激活，10 分钟内最多 10 次的激活频次保护生效，激活历史可查。
- A2. 订单状态正确：订单「已完成」当且仅当其下全部运单 delivered；订单↔运单查询一律走 order_id 关联，无双写漂移。
- A3. 上游同步稳定：Shopify 订单同步按期执行，同步异常可观测、可运维（有运维问题分析文档与处置路径）。
- A4. 认证可用：企业用户经 LDAP 认证登录，会话由 Redis 管理。
- A5. 前后端 API 契约一致：RESTful 接口与 docs 下 API 文档（订单、按用户统计等）对齐，测试可跑通（make test）。
- A6. 服务在集群内以 Deployment + Service + Ingress 形式常驻（service 命名空间），健康检查通过。
