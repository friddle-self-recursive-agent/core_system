# DocumentDiff — 审批判决文档

| 项 | 值 |
|---|---|
| K8s 对照 | 审计事件对象（审批辅助产物） |
| 声明面 | scheme.yaml `kind: DocumentDiff`（global/docdiffs/<name>.yaml） |
| 作用域 | Global |
| 状态 | 定稿（2026-11-28 用户裁定 ops_core_inner_agent） |

## 1. 职责边界

人审挂起时，小内置 agent（ops_core_inner_agent，调 LLM）把待审变更整理成「改了什么/为什么/影响面/风险」判决文档落库；run/审批视图现读展示。generated-declared：正文由 agent 生成，schema 声明形状。

**是**：审批对象键 target、触发 run 序号、判决 agent/provider 词形、变更概量 changed、判决正文 verdict。

**不是**：
- 不是审批决策本体（批准/拒绝动作在审批闸；DocumentDiff 只是判决参考文档）；
- 不是 diff 工具输出（verdict 是人话整理，changed 只是概量行数/新对象）。

## 2. 声明面词形（spec，摘自 scheme.yaml）

```yaml
spec:
  target: "!string"                        # 审批对象键 kind/scope/name（必填）
  run: "?int"                              # 触发 run 序号
  agent: "?string (=ops_core_inner_agent)" # 判决小 agent 词形
  provider: "?string (=openai-default)"    # LLM 账号包（low 档模型）
  changed: "?string"                       # 变更概量（行数对比/新对象）
  verdict: "?string"                       # 判决正文（人话）
status: {}
```

## 3. 与运行时关系

- Workflow.spec.approvalDiff（enabled/agent/provider）声明生成行为；挂起即生成；
- inner 通路（executorPerNode=inner 同款）：引擎内直调 Provider 不拉 session，低智商环节零拉起开销；
- run/审批视图每次现读对象展示，无缓存面。

## 4. 规则引用

- 2026-11-28 用户裁定：审批裁定走小内置 agent 整理 DocumentDiff；
- R-TYPE：target 必填（checker）；provider 缺省 openai-default；
- inner agent 词形 ops_core_inner_agent 与 Workflow.executorPerNode 同词汇。

## 5. 反例

```yaml
# ✗ target 缺失——必填（!string），apply 400
# ✗ verdict 写成裸 diff 原文——判决正文是人话整理；原文留痕归 SessionLog
```
