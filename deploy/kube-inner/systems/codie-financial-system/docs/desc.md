---
name: codie-financial-system-desc
docType: Desc
scope: codie-financial-system
ownerRefs: [{kind: ServiceDesc, name: codie-financial-system}]
---
# Desc — codie-financial-system

**是**：内部 AI 渠道记账系统（Go 单体 + React 前端）：渠道档案、用量/成本数据采集（API 拉取 + 浏览器抓取双通道）、CronService 定时刷新、渠道列表展示与手动刷新。浏览器抓取依赖集群内独立的 chrome-driverless 服务（集群内 svc 地址，MCP `pw/run_script_content`）， scraper 脚本按 `{provider}_scraper.js` 约定放置。

**不是**：不做支付/结算/开票等真实资金流；不是通用财务 ERP；不管理用户权限体系（复用集群既有 LDAP/session 机制由上层约定）；不负责 chrome-driverless 服务自身的运维。

边界：数据边界为渠道档案 + usage/cost 时序记录；部署边界为 kube-inner test/service 两 namespace，8080 端口，Ingress 暴露；外部依赖为 MySQL、浏览器抓取服务。
