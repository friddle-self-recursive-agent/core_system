# DocType — 文档类型注册（本系统的 CRD）

| 项 | 值 |
|---|---|
| K8s 对照 | CustomResourceDefinition：文档类型 = 自定义资源类型 |
| 形态 | doctypes/ 注册表（core/scheme.yaml 的 docTypes 段展开） |
| 作用域 | Builtin（注册表本身），类型可被各层使用 |
| 状态 | 定稿（终态制，rule/rule.md） |

## 1. 定义

"文档皆对象"（P1）的实现机制：每一种文档都是一个 Kind，必须先注册才能入库。注册内容：必填段、scope 规则、强制级别（按系统类别）、谁可写、准入档位。**新增一种文档类型 = 注册一个 DocType，不需要改任何代码**——这就是本系统的扩展模型，与 K8s 加 CRD 不加代码同构。

## 2. 边界

**是**：文档类型的元定义（schema 引用 + 治理属性）。

**不是**：
- 不是 Scheme（Scheme 是注册中心总表，DocType 是其中文档类型的定义条目展开；关系=CRD 机制与单个 CRD 的关系）；
- 不执行校验（校验是 权限系统 按 DocType 登记的 schema 引用做）；
- 不限制散文内容：只约束**必须存在的结构段**（如 Goal 必须有"验收条款"段），段内是自然语言——结构化骨架+自然语言血肉。

## 3. 结构

```yaml
# doctypes/goal.yaml（一个 DocType 注册项）
apiVersion: doc.core/v1
kind: DocType
metadata:
 name: Goal
spec:
 appliesTo: {kinds: [ServiceDesc], scopes: [global, builtin]}
 category: declared # declared | runtime | audit（固定；决定存储/导出/保留，见 docs.md 与 R-DOC-11）
  exportDefault: true # D 类=true（release 节点导出 git）；R/A 类=false
  retention: # 仅 R/A 声明；D 类省略（永不冷化）
    after: terminal
    idle: 30d
    policy: archive # invalidate | archive | delete
    keepRef: true # ref+hash+摘要留在 DocIndex
  required: # 必填段（权限系统 校验）
 - intent # 意图陈述
 - acceptance # 验收条款（可验证）
 writers: [human, bind-role:owner] # 默认写者（Agent 默认无权）
 admission: normal | strict
 mandatory: required # 必带级别（DocType 注册级，：与 Builtin 无关）；Service 可加严
 lifecycle: versioned # 变更走 Apply，generation 联动
```

## 4. 生命周期

注册（Builtin 级准入）→ 生效（权限系统 据此校验入库文档）→ 演进（只加不改；**兼容期/迁移方式可配置——默认自动生成、自动修改、自动演进**，全程留记录：迁移动作进 ops DB）→ 废弃（tombstone，存量文档只读）。

**类别固定、温度动态**：`category`（declared / runtime / audit）在注册时定死，改类别=新版本走 Builtin 级准入；温度（hot/warm/cold）由引擎按 `retention` 声明机械判定，Agent 不参与分类（R-DOC-11；机制文档=core_system_instance `runtime/docs.md`）。

## 5. 与其他概念的关系

- ServiceDesc 的文档集、Instance 的实现侧 Docs，类型全部来自这里。
- 权限系统 是它的执法者；Scheme 是它的登记处。
- 内置首批类型清单见 doctypes/README.md（Goal、Desc、Rule、WorkflowDesign、Metrics、DataDesign、DataMetrics、Auth、DeployDesign、CodeDesign、ImplDoc、VerifyDoc、DriftReport、Runbook）。
- core_system_instance `runtime/docs.md` 消费本注册的 `category` / `exportDefault` / `retention`：类别决定存哪、导出与否、何时冷化/清理；Scheme 的 `aspect: docs` 分册是其机读落点。

## 6. 设计规则

1. 每个类型必须声明 `writers`，默认最窄（人/owner）。
2. 必填段控制在 ≤3 个：文档类型的职责是"防缺关键段"，不是"格式化写作"。
3. 同一语义不允许两个类型（ 教训：Prometheus 型被并入 Metrics 型就是本规则的应用）。
4. `acceptance` 类可验证段是 Workflow 的 Verifying 依据——**没有验收条款的 Goal 不予入库**（servicedesc.md 可行性的核心缓解）。
5. **跨层 DocType 的 1:N `[metadata 关联]` 追踪（R-DOC-9）**：`appliesTo: ServiceDesc` 的设计类 DocType（`Goal` / `Desc` / `Rule` / `CodeDesign` / `DataDesign` / `WorkflowDesign`）与 `appliesTo: ServiceInstance` 的实现/验证类 DocType（`ImplDoc` / `VerifyDoc`）是 **1:N 映射关系**。所有 `ImplDoc` / `VerifyDoc` 必须通过 `metadata.trace.implements` / `verifies` 绑定上游设计文档（及可选章节锚点与 `designRev`），由 `DocIndex` 与 `.md.metadatainfo` 侧车反向聚合为设计文档的 `trace.implemented_by` / `verified_by`（1 对 N 追踪列表），支持设计变更时的下游过期（`stale`）自动标记与孤儿设计（`orphan`）对账。
6. **生命周期字段注册化（R-DOC-11）**：每个类型必须声明 `category` 与 `exportDefault`；R/A 类另声明 `retention`（`after/idle/policy/keepRef`），D 类省略且永不冷化。禁止在 Go 代码中写死类型判断——导出与清理都读注册声明，走 workflow 节点。
7. **类别固定、温度动态**：注册后不得改类别（改=新版本）；`policy` 只允许 `invalidate` / `archive` / `delete`，删除前必查活引用与 D 类 `trace`，A 类账本永不删除。
- 终态制：本文档只展示最终结果，变更历史只在 git 历史（[rule.md](../rule/rule.md)）。

## 7. 可行性分析

| 风险 | 等级 | 说明 | 缓解 |
|---|---|---|---|
| 自然语言段无法机器校验 | ⚠️ 中 | 段存在≠段合格 | 分级校验：结构段 权限系统 硬校验；语义质量由 Workflow 分析阶段评估并计入 drift |
| 类型 proliferation | ⚠️ 低 | 人人想加新类型 | 注册=Builtin 级人审，天然高门槛 |
| 模板僵化 | ⚠️ 低 | 必填段过死 | 规则 2 限段数；labels 与正文其余段落可放自由内容 |
| 类别漂移 | ⚠️ 低 | 运行中改类别导致导出/清理口径翻转 | 规则 7 类别固定；改类别=新版本走 Builtin 级准入 |

**结论：可行。结构化骨架+自然语言血肉的折中是本设计对"文档面向人又面向机"的核心回答。**

## 8. 待决问题

见 [open-questions.md](../open-questions.md#docs文档管理内核)。
