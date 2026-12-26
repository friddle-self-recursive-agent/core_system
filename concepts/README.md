# 核心概念与职责边界

[首页](../README.md) · [完整设计哲学](../philosophy.md) · [设计原则](../principles.md) · [系统架构](../architecture.md)

按系统、会话、工作流、资源和权限查找概念。Kind 栏用于查找可注册或可引用的类型。概念也可以描述一种机制或关系，例如 Apply 是写入过程，Context 是当次选材结果。Kubernetes 一栏只对照职责。

## 从具体问题读起

| 想弄清楚的事 | 建议沿着这条线读 | 最后核对什么 |
| --- | --- | --- |
| 一句“改一下验收标准”怎样变成持久修改 | [会话](session.md) → [模式](chat-modes.md) → [提交](apply.md) → [版本](revision.md) | 怎样区分草稿、确认动作与已提交版本 |
| 一次发布怎样从 A 走到 B | [交付流程](workflow.md) → [准备工作区](workflow-nodes/node-execute.md) → [开发](workflow-nodes/agent.md) → [审批](workflow-nodes/gate.md) → [发布](workflow-nodes/connectops.md) → [检查](workflow-nodes/service.md) → [汇总](workflow-nodes/subworkflow.md) | 逐边核对信号、来源和产物类型 |
| 同一个系统为何有两种运行结果 | [声明](servicedesc.md) → [实例](serviceinstance.md) → [规则验证](rule-verification.md) → [证据](VerifyReport.md) | 哪个实例、哪个版本、哪一项尚未达标 |
| 已登录，为什么仍不能批准 | [用户](User.md) → [组](Group.md) → [角色](Role.md) → [权限条目](permission-entry.md) | 可见范围和 approve 动作是否同时满足 |
| 如何添加一类能力 | [类型](scheme.md) → [接口](Interface.md) → [连接器](connector.md) → [流程节点](workflow.md) | 需要的是已有操作、新实现，还是新的控制语义 |

页面中的 **spec 片段** 用来解释字段关系，引用名只在相应对象存在时有效。标明 **出厂对象** 的地方给出初始化值。**离线示例** 可在代码仓内检查结构。运行行为以当前对象版本、准入结果和本次回执为依据。

## 核心概念

| 文档 | Kind | 一句话 | Kubernetes 对照 |
| --- | --- | --- | --- |
| [控制面](core.md) | 机制 | 读取声明、组织校验、处理事件并调度工作 | Control plane |
| [类型与约束](scheme.md) | Scheme | 定义可识别的对象、字段、引用和默认策略 | Scheme、资源类型 |
| [文档类型](doctype.md) | DocType | 定义文档用途、结构、校验和保留方式 | 资源定义 |
| [系统声明](servicedesc.md) | ServiceDesc | 用一组文档说明系统要交付什么 | 期望状态 |
| [系统实例](serviceinstance.md) | ServiceInstance | 说明某个具体实例怎样实现声明 | 实例与观测状态 |
| [声明变更](apply.md) | 机制 | 按基线和权限校验并提交变更 | Apply、Admission |
| [版本与并发](revision.md) | 机制 | 定位修改版本并识别并发冲突 | resourceVersion |
| [事件](event.md) | 机制 | 记录发生的事实，提示系统重新检查 | Event、Watch |
| [工作流](workflow.md) | Workflow | 根据相位、回执与迁移边组织工作和复验 | Controller 的调谐循环 |
| [执行者](agent.md) | Agent | 提供运行能力并交回本次工作结果 | 工作负载 |
| [作用域](scope.md) | Scope | 界定名称解析、可见性和授权范围 | Namespace |
| [模板](template.md) | Template | 按参数生成可检查的初始声明 | 对象模板 |

## 上下文、会话与方案

| 文档 | 类型或机制 | 负责什么 |
| --- | --- | --- |
| [上下文](context.md) | Context | 按任务、权限和版本选择本轮所需资料 |
| [会话](session.md) | Session | 组织一次对话或工作中的装配、产出与写回 |
| [共享会话方案](sessionscheme.md) | SessionScheme | 复用规则、文档、记忆和装配模板 |
| [对话策略](chatmodescheme.md) | ChatModeScheme | 限定可选模式、三段动作和提交确认条件 |
| [单轮模式](chat-modes.md) | ChatMode | 提供单轮提示、工具、能力和流程引用 |
| [节点工作方案](agentworkscheme.md) | AgentWorkScheme | 定义工作指令、可用工具和应交付的产物 |
| [记忆选择](memorymode.md) | MemoryMode | 提供共享会话可以引用的记忆类型 |
| [记忆方案](memoryscheme.md) | MemoryScheme | 控制来源、预算、有效期和写回 |
| [规则方案](rulescheme.md) | RuleScheme | 组合规则资料、工具限制和输入输出要求 |
| [已有对话方案](chatscheme.md) | ChatScheme | 保留已有策略引用和导入方式 |
| [已有工作方案](workscheme.md) | WorkScheme | 保留既有工作定义和依赖 |
| [会话记录](SessionLog.md) | SessionLog | 记录一次实际交互的原始内容 |

## 工作流中的六类节点

| 文档 | unit | 交接职责 |
| --- | --- | --- |
| [控制节点](workflow-nodes/gate.md) | gate | 等待控制或审批信号，按声明处理出口 |
| [连接器操作](workflow-nodes/connectops.md) | connectops | 调用操作并交回结果与产物 |
| [节点操作](workflow-nodes/node-execute.md) | nodeExecute | 解析操作引用，返回执行结果或判断词 |
| [Agent 工作](workflow-nodes/agent.md) | agent | 按工作方案执行，交付产物、证据与判断 |
| [服务操作](workflow-nodes/service.md) | service | 接收服务作业的完成回执 |
| [子流程](workflow-nodes/subworkflow.md) | workflow | 等待子运行满足汇聚条件 |

每个节点说明自己交付什么。[Workflow](workflow.md) 说明结果怎样决定下一相位、哪些产物可交给下一步。具体示例见[流程与相位表](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/workflow.md)。

## 扩展概念

| 文档 | 类型或机制 | 负责什么 |
| --- | --- | --- |
| [变更提案](proposal.md) | Proposal | 提交、审查和跟踪一项意图变更 |
| [文档差异](DocumentDiff.md) | DocumentDiff | 为待审变更提供摘要和审查意见 |
| [工作计划](WorkflowPlan.md) | WorkflowPlan | 记录研判结果、计划项与运行来源 |
| [验证报告](VerifyReport.md) | VerifyReport | 保存检查项、结论和证据 |
| [规则验证](rule-verification.md) | RuleVerification | 说明一条规则由谁、用什么依据检查 |
| [任务方案](task-scheme.md) | TaskScheme | 描述可复用的任务步骤 |
| [任务契约](task-template.md) | TaskTemplate | 约定下发输入与回执输出的字段格式 |
| [多任务调度](task-scheduler.md) | TaskScheduler | 处理依赖、冲突、排队和并行 |
| [节点操作定义](NodeExecuteOps.md) | NodeExecuteOps | 定义节点操作的输入、输出和调用方式 |
| [能力契约](Interface.md) | Interface | 定义可替换实现必须满足的接口 |
| [外部服务](workservice.md) | WorkService | 声明受管理的外部服务和操作 |
| [远程界面](surface.md) | 机制 | 通过桥接把远端终端、网页、屏幕与文件界面安全呈现给用户 |
| [连接器](connector.md) | ConnectorOps | 提供工具调用接口 |
| [能力提供者](provider.md) | Provider | 选择能力来源及认证引用 |
| [资源引用](ref.md) | Ref | 按逻辑名称解析资源 |
| [外部引用缓存](RefExternalCache.md) | RefCache | 管理外部引用的缓存和刷新 |
| [候选池](pool.md) | Pool | 保存同类候选与观测结果 |
| [选择规则](selector.md) | Selector | 从候选池筛选并选择可用资源 |
| [别名](alias.md) | Alias | 用稳定名字指向一个实际对象，改目标全体跟随 |
| [技能](skill.md) | Skill | 记录可复用的工具经验，区分来源与失效状态 |
| [内置来源](builtin.md) | Builtin | 标识由系统初始化的内容 |
| [作用域体系](ScopeSystem.md) | ScopeSystem | 约束域注册、服务绑定与隔离 |
| [文档类型与域](DoctypeScope.md) | DoctypeScope | 说明文档类型在各作用域的适用范围 |
| [用户体系](user-system.md) | UserSystem | 组织身份、认证与用户目录 |
| [用户](User.md) | User | 标识访问主体 |
| [用户绑定](UserBinding.md) | UserBinding | 关联用户身份与绑定目标 |
| [组](Group.md) | Group | 组织成员和授权关系 |
| [角色](Role.md) | Role | 汇集权限与对象挂载 |
| [权限系统](permission.md) | 机制 | 根据主体、范围和操作判断是否允许 |
| [权限条目](permission-entry.md) | Role 的条目 | 把允许动作限定到指定范围 |
| [关注项](Concern.md) | 业务扩展示例 | 演示业务系统如何声明关注条件和动作 |
| [通知](notification.md) | Notification | 组织订阅与投递 |
| [通知偏好](NotificationPreference.md) | NotificationPreference | 表达个人接收渠道与偏好 |

## 边界矩阵

| 要区分的对象 | 前者负责 | 后者负责 |
| --- | --- | --- |
| ServiceDesc 与 ServiceInstance | 定义系统承诺 | 说明具体实例怎样履行承诺 |
| SessionScheme 与 AgentWorkScheme | 决定共用哪些资料 | 决定本次工作交付什么 |
| ChatModeScheme 与 ChatMode | 限定可选模式 | 提供选定模式的能力 |
| Agent 与 Workflow | 完成一次派发 | 决定相位移动与产物交接 |
| 设计文档与运行记录 | 写清应当满足的条件 | 证明某个版本实际做到了什么 |
