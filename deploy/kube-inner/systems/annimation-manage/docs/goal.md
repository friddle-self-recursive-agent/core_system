---
name: annimation-manage-goal
docType: Goal
scope: annimation-manage
ownerRefs: [{kind: ServiceDesc, name: annimation-manage}]
---
# Goal — annimation-manage

## intent

动画资产管理平台（对外域名 artplatform）：动画资产的编目、上下文标签、版本/发布管理与多端消费。后端 Go（Gin + MySQL + Redis + MinIO 对象存储），前端 React + TypeScript + AntD，中文界面。平台作为动画数据的 source-of-truth：资产目录（catalog）、上下文契约（context tag/contract）、导入导出与发布管理都在此收敛，并支持远程执行打包/发布任务。

## acceptance

- A1. 资产编目：动画资产可入库、检索、分类，元数据与文件（MinIO）一致可追溯。
- A2. 上下文契约：上下文标签体系版本化（当前 v5 契约），导出消费方按契约取数。
- A3. 发布管理：资产可走发布流程（含远程执行修复路径），发布状态可见。
- A4. 权限：生产环境走 ACL 迁移后的权限面，未授权操作被拒。
- A5. 红线：数据库/Redis/MinIO 凭据零明文入仓；对外域名以部署清单为准，文档脱敏。
