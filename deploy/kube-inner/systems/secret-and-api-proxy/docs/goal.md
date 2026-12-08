---
name: secret-and-api-proxy-goal
docType: Goal
scope: secret-and-api-proxy
ownerRefs: [{kind: ServiceDesc, name: secret-and-api-proxy}]
---
# Goal — secret-and-api-proxy

## intent

密钥与 API 代理服务：集中托管内部系统使用的密钥/凭据与第三方 API 的代理调用，消费方按引用取用而非各自保存明文。后端 Go（自研 framework + MySQL + Redis），内嵌 React 前端管理台；部署于 service 命名空间，管理面对外走内部管理域名（本文脱敏）。

## acceptance

- A1. 密钥托管：密钥可录入/分组/授权，存储落库不落明文日志，读取走鉴权。
- A2. API 代理：消费方经代理访问第三方 API，代理侧完成鉴权注入与转发，调用可审计。
- A3. 管理台：内嵌前端可管理密钥与代理配置，操作留痕。
- A4. 红线：本系统自身数据库/Redis 凭据零明文入仓；被托管的密钥只在加密存储与授权读取路径中出现。
