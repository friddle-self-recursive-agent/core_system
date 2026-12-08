---
name: sybran-kol-contract-desc
docType: Desc
scope: sybran-kol-contract
ownerRefs: [{kind: ServiceDesc, name: sybran-kol-contract}]
---
# Desc — sybran-kol-contract

## overview

KOL 合同管理系统，单服务形态：Go 单二进制（go:embed 前端产物）监听 8080，依赖 MySQL、Redis、LDAP。核心模块：LDAP 认证与会话、组权限模型（system_group_permissions，组名即 LDAP 组名）、合同业务模块、公开签署入口、国际化（en/ja/zh，英文兜底，语言持久化于前端 localStorage）。CI/CD 由 OneDev 承担，镜像入内部 registry；测试与生产双套 K8s 部署清单，生产走 service 命名空间 + 内部网关域名对外（域名以 Ingress 清单为准，本文脱敏），另带 webhook 入口与 uploads PVC。

## boundaries

**是**：合同业务逻辑、合同签署流程、其自身的登录与权限面。
**不是**：不负责 LDAP 目录本身（外部 provider）、不负责 MySQL/Redis/SMB 存储的运维、不负责 CI 构建（OneDev）、不承载其他系统的登录（ERP 等各自独立部署）。
