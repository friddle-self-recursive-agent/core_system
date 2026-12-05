---
name: codie-bug-management-goal
docType: Goal
scope: codie-bug-management
ownerRefs: [{kind: ServiceDesc, name: codie-bug-management}]
---
# Goal — codie-bug-management

## intent

独立的 Bug 工单管理系统（从版本管理系统拆出）：Bug 问题描述 + zip 等附件（URL 列表）、处理状态、优先级/严重程度、修复进展时间线；评论回复 + 手动 webhook 通知；自由多标签；通过版本管理系统的 inner_auth 内部接口拉取 OTA 版本下拉（不直接读其库）。权限走 LDAP bind + Redis session + 细粒度权限码（developer 组默认只读，核心组读写/分配/打标，管理组含设置管理）。Go (Gin+GORM) + React (Vite+AntD) 单体，监听 8080，部署于 kube-inner test/service 两环境。

## acceptance

- A1. Bug 工单全生命周期可管理：创建（描述+附件 URL 列表）、状态流转、优先级/严重程度（高中低）、时间线记录、评论与手动 webhook 通知。
- A2. 自由多标签可用（bug_tags + bug_tag_relations），研发可自行打标。
- A3. 版本关联下拉来自版本管理系统内部接口（inner_auth 共享密钥），本系统不直读对方数据库。
- A4. 权限码体系生效：按 LDAP 组给默认权限，支持按个人覆盖；库 codie_bug_management 由启动时 sql/migrations 幂等迁移自动建表。
- A5. test/service 两套部署清单齐备（Secret 引用 env、PVC、Deployment、Service、Ingress），推送 master 经 CI 自动发布。
