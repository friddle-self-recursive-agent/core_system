# DocumentDiff — 审批判决文档

| 项 | 值 |
|---|---|
| K8s 对照 | 审计事件对象（审批辅助产物） |
| 声明面 | scheme.yaml `kind: DocumentDiff`（global/docdiffs/<name>.yaml） |
| 作用域 | Global |
| 状态 | 定稿（ops_core_inner_agent 生成） |

## 1. 职责边界

人审挂起时，小内置 agent（ops_core_inner_agent，调 LLM）把待审变更整理成「改了什么/为什么/影响面/风险」判决文档入库；run/审批视图现读展示。generated-declared：正文由 agent 生成，schema 声明形状。

**是**：审批对象键 target、触发 run 序号、判决 agent/provider 形态、变更概量 changed、判决正文 verdict。

**不是**：
- 不是审批决策本体（批准/拒绝动作在审批闸；DocumentDiff 只是判决参考文档）；
- 不是 diff 工具输出（verdict 是人话整理，changed 只是概量行数/新对象）。

## 2. 声明面形态（spec，摘自 scheme.yaml）

```yaml
spec:
  target: "!string"                        # 审批对象键 kind/scope/name（必填）
  run: "?int"                              # 触发 run 序号
  agent: "?string (=ops_core_inner_agent)" # 判决小 agent 形态
  provider: "?string (=openai-default)"    # LLM 账号包（low 档模型）
  changed: "?string"                       # 变更概量（行数对比/新对象）
  verdict: "?string"                       # 判决正文（人话）
status: {}
```

## 3. 与运行时关系

- Workflow.spec.approvalDiff（enabled/agent/provider）声明生成行为；挂起即生成；
- inner 通路（executorPerNode=inner 同款）：引擎内直调 Provider 不拉 session，低智商环节零启动开销；
- run/审批视图每次现读对象展示，无缓存面。

### 3.1 被审物（subject）读取链——词形分派

判决与人审兜底共用同一份「被审物」文本（2026-11-28 用户裁定「原始 issue 是什么。我怎么没看到」），按对象键词形分派：

| 词形 | 取数面 | 说明 |
|---|---|---|
| `Repository/<repo>#<n>` | GitHub 公共 REST（title+body） | 凭据缺席降级；作者白名单判定同词形 |
| `DesignDoc/<repo>/<path>.md` | 设计文档面 HEAD 现读（`--design-repo` 白名单仓） | 对象库无 `DesignDoc` kind 现值——apply 触发的 ref-dev-flow 运行目标走此路，不落占位 |
| `DesignDoc/<repo>/<path>.md.metadatainfo` | 侧车口面（只收 `<md>.metadatainfo`） | 侧车词形与本体分路；缺席不冒充现值 |
| 其余 kind | 对象库现值 | `repo.Get` 同口径 |

三路全空=显式「（被审物不可读 / 缺席）」占位——R-ENG-9 §3 的不可得占位不变；修复方向是**补取数链**（可得的词形接到真实读面），不是展示侧造数兜底（R-ENG-9 §4）。run 1168「应用 rule_ctx.md」/1170「应用 rule_ctx.md.metadatainfo」实证：DesignDoc 词形此前对象库无现值即落占位，而文档本体在 docrepo HEAD 完好——补读面后锚+首段可取，context.find 全文按查。

## 4. 规则引用

- 审批裁定走小内置 agent 整理 DocumentDiff；
- R-TYPE：target 必填（checker）；provider 缺省 openai-default；
- inner agent 形态 ops_core_inner_agent 与 Workflow.executorPerNode 同词汇。

## 5. 反例

```yaml
# ✗ target 缺失——必填（!string），apply 400
# ✗ verdict 写成裸 diff 原文——判决正文是人话整理；原文留痕归 SessionLog
```
