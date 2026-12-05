---
name: codie-version-manager-goal
docType: Goal
scope: codie-version-manager
ownerRefs: [{kind: ServiceDesc, name: codie-version-manager}]
---
# Goal — codie-version-manager

## intent

版本管理系统（Codie Backend Management）：对内部系统的版本/发布/OTA 升级做统一管理。Go 后端 + React 前端单体，依赖 MySQL、Redis、MinIO（对象存储）、SSO、LDAP。对外提供 inner_auth 保护的内部接口（如 OTA 版本下拉 `GET /v1/api/internal/ota/versions/dropdown`）供 bug 管理等兄弟系统集成；bug 管理系统已从本系统拆出独立。

## acceptance

- A1. 版本/发布数据可管理：版本记录、OTA 升级链路入库（MySQL），构建产物经 MinIO 存取。
- A2. inner_auth 内部接口可用且被密钥保护：兄弟系统凭共享密钥调用 OTA 版本下拉等内部接口；密钥与消费方（bug 管理）保持一致。
- A3. 登录与权限接入 SSO/LDAP；配置经 env（数据库/Redis/MinIO/SSO/LDAP）注入，支持多库 env 模板。
- A4. 前端管理界面可用：版本管理操作经 React 前端完成；本地/集群均有构建路径（make build 前后端）。
- A5. 部署面在 kube-inner 集群运行，与 bug 管理系统通过内部接口集成而非共享数据库。
