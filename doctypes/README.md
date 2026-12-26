# 文档类型注册表（内置首批）

> 机制见 [concepts/doctype.md](../concepts/doctype.md)。本表是首批内置 DocType 的登记与治理属性。
> 强制级别：**required**（不齐不许建系统）/ **default**（默认建议，缺了 权限系统 警告）/ **optional**。
> 原稿清单的变更已按 A1–A4 处理，见文末对照。

## 0. 文档门类与约束级别（role）

DocType 注册项新增 `role` 字段，与 `category`（design|runtime）正交：

| role | 含义 | 默认状态 | 同步行为 |
|---|---|---|---|
| `rule` | 规则必须 | active | 文档即目标/验收依据，改动按系统状态进入 ChangePlan |
| `reference` | 参考 | reference | 可读、可检索、可进上下文，不触发同步，不作为验收依据 |
| `auxiliary` | 辅助 | reference | 帮助理解和排障的资料/运行记录，不参与必填与同步 |

按门类梳理的类型：

| 门类 | DocType | role | 说明 |
|---|---|---|---|
| 设计 | Goal / Desc / CodeDesign / DeployDesign / DataDesign / Rule 等 | rule | 系统目标、行为、结构与约束 |
| 验收 | InternalAcceptance / ExternalAcceptance / UIAcceptance | rule | 对内实测、对外联调与界面验收（对应默认文件 acceptance.md / integration-acceptance.md / ui-acceptance.md） |
| 环境 | EnvironmentDoc | reference | 环境依赖、接入、域名与资源约定，可带 environment/environments 元数据 |
| 技巧性 | SkillDoc | reference | 可复用的技巧、排查顺序与工具经验，等价 Skill 概念；可 `providerRef: Provider/<scope>/<name>` 引用 Provider |
| 注意事项 | NotesDoc | auxiliary | 易错点、限制与操作禁忌 |
| 开发细节 | DevDetailsDoc | auxiliary | 构建、测试、迁移和本地运行细节 |
| 运行时文档 | DriftReport / BugDoc / DocumentDiff / VerifyReport / AcceptanceDoc / AttentionReport / CodeDiffReport 及 kind=Report 的运行报告 | auxiliary（category: runtime） | 记录目标与实际的差异、验证/运行事实；`*Report` 恒为运行时，不导出、不进必填校验 |

运行时报告（`kind: Report`，如 DiffReport / BugReport / AssistantReport / StageReport）与文档分开：报告没有文档版本/状态，也不作为最终文档。何时处理、怎么处理由 ChangePlan 决定并引用报告；处理步骤需要 agent 工作流节点执行。

## 媒体附件（图片）分级

| 文档类别 | 图片 | 说明 |
|---|---|---|
| VerifyReport / AcceptanceDoc（验收报告） | **默认允许且要求内嵌可见** | 前端 verify 的截图证据必须以可渲染形态进入报告（附件/引用可点开即看），不允许只给文件路径或口头描述；每屏改动至少一张真实截图（R-VLM-2） |
| ImplDoc（实现文档） | 允许（可选） | 架构图/流程截图按需附 |
| 设计文档（concepts/、Goal/Desc/Rule/DesignDoc 等 declared 类） | **默认不允许** | 设计是文字契约；确需图（架构图/白板）时在文档头部声明 `media: images-allowed` 并在正文说明用途，未声明即视为无图 |

- 判据：验收报告对象内截图引用必须可解析、可渲染（前端详情页直接显示图片，非纯路径）；设计文档出现未声明的图片=lint 红（checker 待补，先走 doc-final-state 人工审）。

## 1. 声明侧（ServiceDesc 下）

| 类型 | 强制(global) | 必填段 | 写者 | 说明 |
|---|---|---|---|---|
| `Goal` | required | intent / acceptance | 人 | 系统必须干什么。**acceptance 必须可验证**（Verifying 的判据） |
| `Desc` | required | overview / boundaries | 人 | 系统是什么、不是什么（概念边界的文档化） |
| `SkillDoc` | optional（role: reference） | when / steps | 人/Agent | 技巧性文档（skill 概念），可 `providerRef` 引 Provider |
| `EnvironmentDoc` | optional（role: reference） | environments / access | 人/Agent | 环境文档；可带 environment/environments 元数据 |
| `NotesDoc` | optional（role: auxiliary） | notes | 人/Agent | 注意事项 |
| `DevDetailsDoc` | optional（role: auxiliary） | details | 人/Agent | 开发细节 |
| `InternalAcceptance` / `ExternalAcceptance` / `UIAcceptance` | default（role: rule） | checks / evidence | 人/Agent | 功能验收（内/外）与界面验收的文档类型，默认文件同 system_doc_scheme |
| `Rule` | default | rules[] | 人/owner | 约束（"必须每天备份"）。每条规则条目建议带 ruleId（供 Status.RulesHeld 引用），可带 `type: policy\|lint`——lint 型必须挂 checker 代码（core_system `lint/` 或独立仓，rule/rule_type.md R-TYPE） |
| `WorkflowDesign` | optional | flows[] | 人 | **给人看的功能流设计**（原稿 Workflow Desion，A2 改拼写）。不是可执行编排 |
| `Metrics` | default | indicators[] / thresholds[] | 人 | 监控设计。系统行为/健康指标与阈值 |
| `DataDesign` | optional | entities[] / flows[] | 人 | 数据设计：实体、从哪到哪、什么权限 |
| `DataMetrics` | optional | flows[] / slo[] | 人 | 数据流监控设计，区别于系统健康 |
| `Auth` | default（Builtin: required） | subjects[] / grants[] | 人（人审） | 授权设计：谁可干什么（设计层；钥匙见 Provider.auth.secret） |
| `DeployDesign` | optional | envs[] / rollout | 人 | 部署设计 |
| `CodeDesign` | optional | modules[] | 人 | 代码结构设计 |
| `StateModel` | default | objects[] / transitions[] | 人/owner | 业务对象状态词表+迁移表（闭合集+主体纪律；R-BIZ-1，common-business-system 约束层） |
| `Finance` | default | budget[] / gates[] | 人/owner | 预算科目+闸门规则；现状数字禁手填，只许从流水推导（R-BIZ-2） |

## 2. 实现侧（ServiceInstance 下）

| 类型 | 强制(instance) | 必填段 | 写者 | 说明 |
|---|---|---|---|---|
| `ImplDoc` | required | how / mapping | Agent（随实现生成） | "我怎么实现这些功能的"（原稿 DOCS 前半）：声明→实现对照 |
| `VerifyDoc` | required | guarantees / probes | Agent/owner | "怎么进行约束保障的"（原稿 DOCS 后半）：验证手段、探针、兜底 |
| `DriftReport` | auto | drifts[] / actions[] | Workflow 生成 | 每轮对账的差距与动作记录；也是下轮的压缩上下文 |
| `PlanDoc` | required | intent / steps | Agent | ：Agent 每次 PLAN 必须落档；含引用的 TaskScheme/Workflow |
| `SessionLog` | required | phases / docsLoaded / outcome | Agent/dsh 会话 | ：每完成一次 Session 记录；态机可回放、上下文可审计 |
| `Runbook` | optional | — | 人 | 人肉处理手册（Escalate 后人看的东西） |

> 记忆不走 DocType：记忆 = **CtxCache（热上下文缓存）+ session_writeback（运行时跨任务经验账，运行态非文档）**（concepts/session.md §1、concepts/context.md）。

## 3. 必带级别归属（A37：与 Builtin 无关）

三档（required / default / optional）由两层声明，**是 Scheme 与 Service 自己强调的事情**：

| 层 | 声明处 | 例子 |
|---|---|---|
| DocType 注册级（Scheme 层） | doctype 注册的 mandatory 字段 | Goal/Desc 全局 required；Rule 为 default |
| Service 自身声明级 | system.yaml 的 docs.required（只可加严） | developer-system 自要求 Auth 必带 |

Builtin 只是起源标记（core_system 自带开发，concepts/builtin.md ），**不携带任何必带文档要求**；builtin 起源的对象同样适用上述两层。

## 4. 类别与保留策略（R-DOC-11）

类别按类型固定、注册在 DocType；温度按状态动态（机制文档=core_system_instance `runtime/docs.md`）。本表是首批类型的归类；机读落点按 `aspect: docs` 分册（路径形态见 [concepts/scheme.md](../concepts/scheme.md)，随落地步骤①创建），**不得在 Go 代码中写死**。

| 类别 | 导出 | 保留策略 | 类型 |
|---|---|---|---|
| **D** declared（持久/声明） | `exportDefault: true`（release 节点导出 git） | 无 `retention`，永不冷化；删除走 Apply + 人审 | Goal / Desc / Rule / WorkflowDesign / Metrics / DataDesign / DataMetrics / Auth / DeployDesign / CodeDesign / StateModel / Finance；**ImplDoc / VerifyDoc**（Agent 撰写但属持久实现设计，参与 R-DOC-9 追踪）；全局对象 YAML（Agent / Workflow / Role / Group / WorkService / ConnectorOps / Scheme） |
| **R** runtime（运行时/可重建） | `exportDefault: false` | `retention.after: terminal` + `idle`；两路清理 | Ref（TTL + 运行时随手入册，`delete`）；中间产物 BugDoc（验证 OK 后 `invalidate` 失去效应，R-DOC-10）；审计价值产物 DriftReport / PlanDoc / SessionLog / Proposal（`archive` 冷存） |
| **A** audit（审计账本） | 不导出 | 只增不删；到期冷存，查询面照常可见 | `event_log` / `apply_log` / `cleanup_log` / 属性回整账（表族，非 DocType；保留期 30d / critical 1y 见 event.md 规则 4） |

判据：回答"系统该是什么/怎么实现"= D；回答"系统刚才发生了什么/算出了什么"= R；回答"谁在何时做过什么"= A。Ref 形状是声明对象、生命周期是运行时（TTL + 随手入册），按 R 管。名称以 `Report` 结尾的文档类型（AttentionReport / DriftReport / CodeDiffReport / VerifyReport）恒按运行时（R）处理；运行时报告对象 `kind: Report` 不是 DocType。

## 5. 全局对象文档（非 DocType，结构即 YAML）

Agent / ConnectorOps / WorkService / Ref / Role / Group / Workflow / Scheme 的对象定义就是文档本身（结构化 YAML，见各概念文档 §3），不走散文 DocType。其中 Ref 虽住 global/，生命周期按 R 类管（TTL + 运行时随手入册，见 §4）。

## 6. 原稿 → 本表 对照

| 原稿类型 | 处置 | 依据 |
|---|---|---|
| Goal 必须 | 保留，加 acceptance 必填段 | — |
| Desc 必须 | 保留 | — |
| Rule | 保留，升 default | — |
| Workflow Desion | 改名 WorkflowDesign，定界"设计文档非编排" | A2 |
| Prometheus 监控设计 | **删除**，并入 Metrics；Prometheus→WorkService | A1 |
| Metrics 监控设计 | 保留为 Metrics | A1 |
| Auth 授权配置 | 保留；Builtin 下升强制 | — |
| DataDesign | 保留 | — |
| DataMetrics | 保留，边界定为"数据流" | A4 |
| DeployDesign / CodeDesign | 保留 | — |
| （原稿无） | 新增 ImplDoc / VerifyDoc / DriftReport / Runbook | Instance 侧需要类型注册才能管理 |
