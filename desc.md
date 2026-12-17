---
name: desc
docType: Desc
scope: core_system
ownerRefs: [{kind: ServiceDesc, name: core_system}]
---
# Desc — core_system 是什么

## overview

core_system 是自递归（self-recursive）控制面的根声明：一套用文档声明意图、用 Workflow 对齐现实的机制（概念全集见 concepts/）。宪法口径：**一切设计是文档，一切文档是管理的对象；运行态数据非文档**（运行时缓存、运行时 scheme 参数、事件、kv-cache 是运行态，不是文档；文档=声明面设计意图）。它管理的第一个对象是它自己——本仓的三仓拆分就是 Desc/Instance/WorkService 三个概念的第一次落地：

| 仓 | 对应概念 | 内容 |
|---|---|---|
| core_system（本仓） | ServiceDesc | 根声明：requirements 存档、Goal/Rule、概念定义（Scheme 层）、builtin 服务声明、A-清单裁决登记表 |
| core_system_instance | ServiceInstance | 实现形式：ImplDoc（怎么实现/怎么保障）、运行时设计（四层执行模型、dsh 插件、总控界面、ops 日志）、Workflow 管线与 bootstrap、developer_system(onedev)/storage(nas+oss)/deploy 设计、可行性报告 |
| core_system_workservice | 代码 | 核心代码：Igniter、Core 进程、dsh 插件宿主、内置 Connector |

## boundaries（是什么/不是什么）

**是**：
- 声明的唯一权威源（Spec 在这里，Status 在 instance 仓）；
- 概念（Scheme）的定义处：26 个概念、文档类型、WorkServiceTemplate/TaskScheme 等 builtin Scheme；
- 复审裁决随提交记录留痕；活问题清单见 open-questions.md。

**不是**：
- 不含实现细节（怎么点火、界面长什么样 → instance 仓）；
- 不含代码（→ workservice 仓）；
- 不是只读归档：改这里就是改系统（经 Apply + 权限系统）。

## 自举最小集（builtinServices）

| 服务 | 默认实现 | 职责 |
|---|---|---|
| self-recursive-core | 核心进程（workservice 仓） | 控制面：Apply/Event/Workflow 引擎/Scheme/权限系统（R1.1） |
| builtin-developer-system | 本地目录+本地 git+本地 build | 开发流水线；远程 SCM=节点绑定变体（builtin 零外部依赖） |
| builtin-deploy-system | 本地启动（当前机器） | 安装执行器：Template 落地者；builtin=本地启停回滚，多渠道=部署侧变体 |
| builtin-storage-system | 本机目录（docs/files/snapshots/templates） | 文档存储与备份、产物/镜像归档（builtin 无 NAS/OSS；远端=可选外接） |
