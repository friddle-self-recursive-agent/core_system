---
name: sybran-employee-system-desc
docType: Desc
scope: sybran-employee-system
ownerRefs: [{kind: ServiceDesc, name: sybran-employee-system}]
---
# Desc — sybran-employee-system

## overview

员工系统，单服务形态：Go 单二进制内嵌前端（8080），依赖 MySQL、Redis、LDAP。handler 层四大块：auth（登录/会话/security）、onedev（研发平台数据联动）、browser（浏览器自动化任务编排）、response（统一响应）。service 层含 feishu（飞书通知）、ldap、onedev、sync（数据同步）、job（定时任务）。测试与生产双套 K8s 部署清单（deployment/{test,service}），生产走 service 命名空间，双内部网关域名对外（本文脱敏）。

## boundaries

**是**：员工侧统一入口、内部集成编排（OneDev/飞书/浏览器自动化）、员工数据同步。
**不是**：不负责 LDAP 目录与账号生命周期管理（外部 provider）、不做 CI 构建执行（OneDev 承担）、不承载浏览器自动化引擎本身（内部浏览器服务是外部依赖）、不做其他业务系统的页面。
