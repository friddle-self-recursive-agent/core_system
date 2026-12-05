---
name: codie-version-manager-desc
docType: Desc
scope: codie-version-manager
ownerRefs: [{kind: ServiceDesc, name: codie-version-manager}]
---
# Desc — codie-version-manager

**是**：版本/发布/OTA 管理系统（Go + React 单体）：版本记录与 OTA 升级管理、MinIO 产物存储、inner_auth 保护的内部接口（OTA 版本下拉等）、SSO/LDAP 登录。

**不是**：不做 bug 工单管理（已拆出为独立系统）；不直接向兄弟系统开放数据库（只暴露 inner_auth 内部接口）；不是通用制品库（制品归 OneDev 包管理）；不负责 MySQL/Redis/MinIO 等依赖基础设施自身的运维。

边界：数据边界为版本/OTA 域；集成边界为 inner_auth 共享密钥内部接口（消费方：bug 管理系统等）；外部依赖为 MySQL、Redis、MinIO、SSO、LDAP；配置经 env 注入（含多库模板）。
