---
name: codie-financial-system-goal
docType: Goal
scope: codie-financial-system
ownerRefs: [{kind: ServiceDesc, name: codie-financial-system}]
---
# Goal — codie-financial-system

## intent

内部财务系统：对内部使用的各类 AI 平台/API 渠道做统一记账——渠道（provider/key）档案、用量（usage）与成本（cost）数据的采集、汇聚与展示；对无计费 API 的渠道，通过独立的浏览器抓取服务（chrome-driverless + Playwright 脚本）定时刷新使用量/费用并落库。Go (Gin+GORM) + React 单体，监听 8080，部署于 kube-inner（test/service 两环境，Ingress 暴露）。

## acceptance

- A1. 渠道档案可增删改查：provider、key、备注、启停状态入库（MySQL，幂等迁移建表）。
- A2. 有计费 API 的渠道：用量/成本经 API 定时拉取并更新到 DB；前端渠道列表可见最新 cost/usage。
- A3. 无计费 API 的渠道：通过 MCP 调用浏览器抓取服务执行 `scripts/{provider}_scraper.js`（status/scrape 两模式），结果 JSON 解析后落库；抓取脚本新增只需放脚本文件即可扩展。
- A4. 前端渠道列表提供手动"刷新"入口（BrowserRefresh）触发单渠道刷新。
- A5. test/service 两套部署清单（Deployment/Service/Ingress/Secret 引用）齐备，推送 master 可经 CI 自动发布对应环境。
