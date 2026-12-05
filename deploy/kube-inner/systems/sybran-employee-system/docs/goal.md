---
name: sybran-employee-system-goal
docType: Goal
scope: sybran-employee-system
ownerRefs: [{kind: ServiceDesc, name: sybran-employee-system}]
---
# Goal — sybran-employee-system

## intent

内部员工系统：面向公司员工的统一服务入口，覆盖员工认证（LDAP）、内部信息同步、研发平台联动与浏览器自动化辅助能力。后端 Go（Gin + GORM + MySQL + Redis），前端 React + TypeScript + Vite。集成面包括 OneDev（构建/项目数据）、飞书（通知/消息）与内部浏览器服务（浏览器自动化任务），并带定时 job 与数据同步能力。

## acceptance

- A1. 认证：员工以 LDAP 账号登录，会话安全可控；安全相关 handler 对敏感操作做二次校验。
- A2. 研发联动：可查询/触发 OneDev 项目与构建数据，凭据引用式注入、零明文。
- A3. 消息通知：关键事件可经飞书通道推送到达。
- A4. 自动化辅助：可调度浏览器自动化任务与后台 job，结果可查。
- A5. 红线：LDAP/数据库/Redis/第三方 token 零明文入仓；对外仅经内部网关域名暴露（域名以 Ingress 清单为准）。
