# 原始要求存档：作用域梳理、文档库三栏、ref 正文注入（2026-12-03 第五批）

> 编号 R16-x。本批记录三条用户需求原文、裁决边界与落点；对象化载体=`Proposal/global/scope-docs-agentref-20261203`（docsRoot）。
> 原则：原文口语不改写；本存档只补裁决与判据。本批只记录，不改代码、不启服务、不做数据迁移。

## R16.1 作用域梳理：`self-recursive-core` 不是作用域

**原文**：

> 作用域梳理：self-recursive-core 这个作用域不存在——系统对象（ServiceDesc/ServiceInstance/ConnectorOps）归 builtin，8 个 Task 归 global；systems/ 前缀与 builtin- 前缀都属误形；stand-user-system 保持现名不改。

**裁决**：

1. `metadata.scope` 的合法值不含 `self-recursive-core`；`systems/<name>` 与 `builtin-<name>` 两族写法一律视为误形（`builtin/<name>` 变体同样不是合法 scope 值）。
2. 系统对象（ServiceDesc / ServiceInstance / ConnectorOps）的 scope=`builtin`，按「路径=scope」物化在 `builtin/` 桶。
3. 现存 8 个 Task（名称不变）scope=`global`，物化在 `global/tasks/<name>.yaml`：`align-docs-reality-20261127`、`console-audit-20261126`、`bugdoc-502-resolve-delete-20261128`、`concept-visibility-20261126`、`chat-revamp-20261126`、`gh-issue-trigger-impl-20261127`、`style-unification-20261126`、`workflow-fanout-selfapprove-20261128`。
4. `stand-user-system` 保持现名：不改名、不并入 `builtin-` 前缀；其相关引用不动。
5. **与现行声明的冲突（须随批准改终态）**：`concepts/builtin.md` §3 与 `concepts/scope.md` §1 现写「系统对象恒落系统 scope、不落 builtin scope」，`core/scheme.yaml` 的 storage 模板也按 `systems/<name>/...` 物化。本批是用户裁决性改写：批准后概念终态、instance `layout.md`、scheme storage 模板、角色匹配串必须同轮改，**不得只迁数据不改声明**。

**落点**：`concepts/scope.md`、`concepts/builtin.md`、instance 仓 `layout.md`、`core/scheme.yaml`（ServiceDesc/ServiceInstance/ConnectorOps/Task 的 storage）、`global/roles/admin.yaml` 的 scope 匹配串、相关测试与文档引用。

## R16.2 文档库 `#/docs` 三栏与 tag 相关度底色

**原文**：

> 文档库 #/docs：改成左-类型 list 点击过滤、中-文档清单、右-文档正文三栏；文档默认展示 tag，tag 框用背景色表示相关度（相关度越高越红）。

**判据**：

- 左栏=在册 kind 列表（点击即过滤中栏，选中态可见）；中栏=过滤后的文档清单（scope / system / 分类 / tag 检索保留为次级条件）；右栏=选中文档的渲染正文（深链可恢复选中，无选中不装假）。
- 文档行默认展示 tag；每个 tag chip 的背景色按该文档对该 tag 的相关度（`tagRelevance`，0–100 标度）映射，越高越红；无相关度数据=中性色并显式标注，不伪造。
- 数据面补齐：`/v1/context/index` 的 DocView 投影现只带 tags 列表，未带 `tagRelevance`；按 `concepts/context.md` §1.1 的 `map<tag,0-100>` 定义补投影。

**落点**：instance 仓 `acceptance/console/console-ui.md` §17.4、web 文档库屏与渲染器；`concepts/context.md` 的投影口径随行。

## R16.3 Agent 等 kind 的 ref 文档正文注入

**原文**：

> Agent 等 kind 支持通过 ref 文档注入正文（现在只有 rule/issue-judge 硬编码一处）。

**裁决**：

- 现状：正文注入只有 `core_system_workservice/internal/approvaldiff/w6rule_inject.go` 一处——常量 `rule/issue-judge` + 专用摘要/输出 schema，由 `JudgeSystemPromptWithRules` 单点接线；Agent 的 `spec.refs`/`globalRuleRefs`、workflow agent 节点的 `refDocs`/`refRules` 等只被投影，无正文消费者。
- 目标：ref→正文解析与注入成为按 kind 的通用能力：声明的 ref → docsRoot 正文优先、对象库兜底 → 注入执行 prompt/上下文；未声明=不注入；声明但读不到=安全关键 fail-closed、非安全关键显式「未注入」；路径只接受 docsRoot 内相对路径，拒绝穿越；注入清单（ref+hash+长度）留痕。
- issue-judge 迁到通用链：其专用摘要/判定 schema 可作为该 rule 的附加段保留，但删除「仅此一处」的硬编码分支且行为不回退。

**落点**：`concepts/agent.md`、`concepts/context.md`、instance 仓运行时装配文档、workservice 仓 approvaldiff/agent 运行时。

## R16.4 非目标

- 本批只记录需求与 Proposal：不改代码、不启服务、不做数据迁移。
- `stand-user-system` 不改名；除三条需求列出的对象外，不顺手重命名其他对象。
- 三条需求批准后按三条拆派工，不捆绑成一次代码提交。
