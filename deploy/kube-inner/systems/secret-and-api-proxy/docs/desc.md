---
name: secret-and-api-proxy-desc
docType: Desc
scope: secret-and-api-proxy
ownerRefs: [{kind: ServiceDesc, name: secret-and-api-proxy}]
---
# Desc — secret-and-api-proxy

## overview

Go 单二进制（go:embed frontend/dist）监听 8080，目录结构与内部脚手架一致（framework/handler/infrastructure/service/model），依赖 MySQL（库名 secret_api_proxy）与 Redis；sql/ 下为库表迁移。handler 面：auth + 密钥/代理业务面。deployment/{test,service} 双环境 K8s 清单，生产对外域名挂在管理域名下（本文脱敏）。Makefile 承担构建与镜像产物，CI 由 OneDev 承担。

## boundaries

**是**：密钥集中托管、第三方 API 代理转发、自身管理台。
**不是**：不负责各消费系统内部的密钥使用逻辑（只管托管与代理）、不做通用网络代理、不负责 MySQL/Redis 运维、不替代各系统的登录认证（各自系统仍走各自认证面）。
