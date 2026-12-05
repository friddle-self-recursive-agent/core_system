---
name: annimation-manage-desc
docType: Desc
scope: annimation-manage
ownerRefs: [{kind: ServiceDesc, name: annimation-manage}]
---
# Desc — annimation-manage

## overview

动画管理平台：Go 后端（Gin，MySQL + Redis + MinIO）+ React 前端，另有独立 grpc/命令行辅助组件（ct01-grpc、cmd/animation_catalog）。docs/ 下保留大量设计决策记录（架构、上下文契约 v5、发布管理、TSCN 集合导入、ACL 生产迁移等）。部署为 test/prod 双环境清单，prod 对外经 artplatform 内部网关域名（本文脱敏）。

## boundaries

**是**：动画资产数据源（source of truth）、编目/标签/契约/发布管理、相关导入导出工具。
**不是**：不负责 MinIO/MySQL/Redis 存储运维、不负责 3D 制作软件本身（只做其资产的导入导出与契约）、不承载对外消费者系统的业务逻辑（消费方按契约自取）。
