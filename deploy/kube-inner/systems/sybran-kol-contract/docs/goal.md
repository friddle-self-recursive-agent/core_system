---
name: sybran-kol-contract-goal
docType: Goal
scope: sybran-kol-contract
ownerRefs: [{kind: ServiceDesc, name: sybran-kol-contract}]
---
# Goal — sybran-kol-contract

## intent

KOL（合作达人）合同管理系统：合同全生命周期的创建、审批、归档与公开签署。架构、LDAP 登录、会话与权限模型与内部 ERP 脚手架一致（Go + Gin + GORM + Redis 后端，React + AntD 前端）。登录限定市场 KOL 管理组；合同按语言（中/英/日）展示，公开签署页无需登录即可按签署链接访问。

## acceptance

- A1. 登录：用户以 LDAP 账号登录，仅指定管理组成员可进入系统，会话由 Redis 托管并有超时。
- A2. 合同管理：可创建/编辑/流转合同，附件与上传文件持久化（SMB PVC 卷），可追溯版本与状态。
- A3. 公开签署：合同生成对外签署链接，签署方免登录访问并完成签署动作，按合同语言呈现（英文兜底）。
- A4. 权限：权限码按「LDAP 组 → 权限表」映射，前端按权限渲染；未授权操作被后端拒绝。
- A5. 红线：数据库/Redis/LDAP 凭据零明文入仓，全部经环境变量/Secret 注入。
