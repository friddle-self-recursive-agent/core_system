# 概念文档总索引（终态制）

> 每个概念一份文档，统一模板：定义 / 边界 / 对象结构 / 生命周期 / 关系 / 设计规则 / 可行性 / 待决问题。
> 终态制（[rule.md](../rule/rule.md)）：本表与各文档只展示最终结果；被删除/合并的概念不留墓碑，历史只在 git 历史。

## 核心概念

| 文档 | Kind | 一句话 | K8s 对照 |
|---|---|---|---|
| [core.md](core.md) | — | 控制面（dsh plugin 承载） | apiserver+etcd+controller-manager |
| [scheme.md](scheme.md) | Scheme | 类型注册表 + 事件路由表 | scheme/CRD 注册 |
| [agent.md](agent.md) | Agent | 执行与收敛单元（dsh 会话；AUTOLEVEL） | Pod/Job + controller |
| [servicedesc.md](servicedesc.md) | ServiceDesc | 系统声明=一组文档 | Deployment Spec |
| [serviceinstance.md](serviceinstance.md) | ServiceInstance | 声明的现实化 | Pod + status |
| [workservice.md](workservice.md) | WorkService | 外部系统完整管理描述（六面体） | Node + exporter |
| [connector.md](connector.md) | ConnectorOps | 工具调用面 | 已装工具入口 |
| [ref.md](ref.md) | Ref | 声明式逻辑引用（要什么，不写在哪） | Service 名/DNS |
| [builtin.md](builtin.md) | Builtin | 起源标记（core_system 自带开发） | kube-system（仅自带类比） |
| [event.md](event.md) | Event | 短生命周期信号（log 式 Level；dsh 队列） | Event/watch |
| [apply.md](apply.md) | — | 文档面唯一写路径 = 系统间调用 | kubectl apply |
| [workflow.md](workflow.md) | Workflow | 循环本体（触发→整理→处理→回归；Workflow=其实例） | Controller/Reconciler + 相位机 |
| [proposal.md](proposal.md) | Proposal | 需求提案（多主体提需求→审批双路→派工的一等对象；对话为主入口，机制层/审计层留存） | Issue/Enhancement 提案 |
| [task-scheme.md](task-scheme.md) | TaskScheme | 确定性步骤图（四层执行第三层） | Job spec |
| [template.md](template.md) | Template | 统一模具×五层 appliesTo（要求语义/Resolver/逐层询问；含 workflow 层与下探层序） | Helm Chart |
| [business-system.md](business-system.md) | — | 企业业务系统层（common-business-system 约束库：状态/财务/业务/监控/事务五域纪律，零新机制） | K8s 之上应用语义层 |
| [provider.md](provider.md) | Provider | 外部能力账号包（auth.secret 内化） | Secret+ConfigMap+Endpoint 聚合 |
| [notification.md](notification.md) | Notification | 通知渠道（一 Scheme 一 Instance） | Alertmanager route |
| [user-system.md](user-system.md) | User | 用户目录（builtin 本地表） | — |
| [permission.md](permission.md) | Role/Group | 权限系统（scope 域；只绑 role；灵活判定） | RBAC |
| [skill.md](skill.md) | Skill | 工具使用缓存（会话层经验） | — |
| [doctype.md](doctype.md) | DocType | 文档类型注册（本系统的 CRD） | CRD 机制 |
| [docs.md](docs.md) | — | 文档管理内核（D/R/A 类别 + 温度 + 分页 + 冷化 + 清理） | —（存储分层 + informer 缓存） |
| [scope.md](scope.md) | — | 四层作用域（目录即 scope） | Namespace |
| [revision.md](revision.md) | — | 版本管理（乐观锁/审计/语义 diff） | resourceVersion + audit |
| [context.md](context.md) | — | 上下文装配（索引/检索/压缩/缓存/背景会话） | —（informer 缓存 + 调度 predicate） |
| [attention.md](attention.md) | — | 关注报告（读侧派生：值得关注/不值得关注+证据链，默认主界面） | —（告警摘要的人话归并） |
| [cli.md](cli.md) | — | 命令行（桌面同源控制面；`corectl loop` 事件点火） | kubectl |
| [rule-verification.md](rule-verification.md) | — | 规则验证（code→scheme→ConnectorOps；agent→丢规则给 agent） | admission/policy audit |
| [task-scheduler.md](task-scheduler.md) | Task | 多任务并发调度（无关并行 agent，相关串行；并发度可调） | Job/queue controller |
| [engineering.md](engineering.md) | — | 高性能与工程化建议基线（lint 族基线含 R-ENG-7/读侧性能/库选型/RuntimeStore） | —（工程基线） |

## 扩展概念

| 文档 | Kind | 一句话 |
|---|---|---|
| [doctype-scope.md](doctype-scope.md) | — | DocType@Scope：scope 自定义文档类型的承载原理（以 Concern 为例；scheme+原始概念+core 代码翻译） |
| [interface.md](interface.md) | Interface | builtin 系统能力契约（Ops 声明支持/scheme 有即实现/代码协议 cli·web·api） |
| [node-execute.md](node-execute.md) | NodeExecuteOps | workflow 节点执行面（独立概念，不复用 ConnectorOps） |
| [ops-interface.md](ops-interface.md) | OpsInterface | Ops 接口协议与类型完整性（session-stats 等 interface 的三态标注与实现者映射） |
| [ref-external-cache.md](ref-external-cache.md) | — | RefCache：对外 ref 自动缓存（缓存入文档存储、时长/scheme 可配、默认展示描述） |
| [scope-system.md](scope-system.md) | ScopeSystem | Scope 单轨模型（可注册 scheme 对象/scope-service 接缝/软硬两级隔离） |
| [session.md](session.md) | Session | 会话三段式（背景装配→预更新执行→属性回整；ref 冲突判定闸 R-SESSION-1） |
| [spawn-bridge-addr.md](spawn-bridge-addr.md) | — | spawn 桥地址解析（R-BRIDGE-1：地址文件即真相 + 交付前逐源 TCP 探活） |
| [workflow-close-loop.md](workflow-close-loop.md) | — | Workflow 交付闭环不变量（修复账/交付账分离，关闭证据=基线分支提交，八条不变量 I1–I8） |
| [design-five-laws.md](design-five-laws.md) | — | 设计五律（scheme 驱动设计的统一方法，R-ENG-22；先例索引 #394/#395/#396） |
| [Concern.md](Concern.md) | Concern | 业务域关注项（盯什么/触发条件/动作/裁决闸；只声明不执行） |
| [DocumentDiff.md](DocumentDiff.md) | DocumentDiff | 审批判决文档（ops_core_inner_agent 生成「改了什么/影响面/风险」） |
| [Group.md](Group.md) | Group | 组（只绑 Role，授权语义零自身） |
| [NotificationPreference.md](NotificationPreference.md) | NotificationPreference | 用户级通知偏好（渠道/等级下限/静默时段第二道裁剪） |
| [Role.md](Role.md) | Role | 权限唯一定义点（permissions + on 对象挂载） |
| [SessionLog.md](SessionLog.md) | SessionLog | raw session 原始对话落稿（run 全留痕） |
| [User.md](User.md) | User | 认证与授权链锚对象（builtin 单用户+token） |
| [UserBinding.md](UserBinding.md) | UserBinding | 人↔身份↔渠道绑定协议（dsh-token/ldap/sso/web-session） |
| [VerifyReport.md](VerifyReport.md) | VerifyReport | 验收/审计报告实体（scheme 声明形状，词表闭合） |
| [WorkflowPlan.md](WorkflowPlan.md) | WorkflowPlan | 批量执行计划实体（batch-judge 产出，fanout launcher 读源） |

> Kind 分册纪律：每 Kind 恰一份概念文档。ConnectorOps/TaskScheme/NodeExecuteOps 的 Kind 分册已并入 [connector.md](connector.md) / [task-scheme.md](task-scheme.md) / [node-execute.md](node-execute.md)（终态制不留墓碑）。

## 边界矩阵（一屏总览）

| 概念 | 管意图还是现实 | 内部还是外部 | 唯一存在理由 |
|---|---|---|---|
| ServiceDesc | 意图 | 内 | 说清系统应该是什么 |
| ServiceInstance | 现实快照与证据 | 内 | 证明系统现在是什么 |
| WorkService | 外部系统的六面体描述 | 外 | 把外部系统（含代码仓库）纳入管控面 |
| Agent | — | 内 | 干活与收敛 |
| ConnectorOps | — | 边界 | 工具调用面 |
| Ref | 声明 | 外 | 说要什么；地址由 owning system 给 |
| Event | 现实边沿 | — | 触发"看一眼" |
| MetricsInfo | 现实序列 | — | 支撑判断与验证 |
| Core/Scheme | 机制 | 内 | 让以上一切成立 |
| common-business-system | 意图（约束） | 内 | 企业语义怎么落既有机制（状态/财务/业务/监控/事务五域纪律，零新机制） |
| AttentionReport | 现实（只读派生） | 内 | 回答"现在该看什么"（不是事实源、不是文档对象） |
| CLI（corectl） | 控制面投影 | 内 | 让同一控制面在终端可用（不是第二套 API） |
| RuleVerification | 意图验证 | 内 | 规则怎么验（code→scheme→ConnectorOps / agent→agent） |
| Docs | 机制（文档面生命周期） | 内 | 管住类别/温度/分页/冷化/清理，不替任何概念定义意图 |
| TaskScheduler | 执行调度 | 内 | 多任务怎么并行/排队（无关并发、相关串行、可调） |
