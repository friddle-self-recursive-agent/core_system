---
name: codie-bug-management-desc
docType: Desc
scope: codie-bug-management
ownerRefs: [{kind: ServiceDesc, name: codie-bug-management}]
---
# Desc — codie-bug-management

**是**：独立 Bug 工单管理系统（Go 单体 + React 前端）：工单/附件/状态/优先级/时间线、评论+webhook、多标签、OTA 版本下拉关联、LDAP+session 权限码体系。

**不是**：不做版本发布/OTA 管理本身（属版本管理系统）；不直读版本管理系统数据库（仅走其 inner_auth 内部接口）；不是通用 issue/项目管理平台；不负责 LDAP/Redis/MariaDB 等依赖基础设施自身的运维。

边界：数据边界为 bug 工单域（工单/评论/标签/时间线）；部署边界为 kube-inner test/service 两 namespace，8080 端口，Ingress 暴露（test 与 service 各一 host）；外部依赖为 MariaDB（库 codie_bug_management）、Redis、LDAP、版本管理系统内部接口；与版本管理系统共享 INNER_SECRET。
