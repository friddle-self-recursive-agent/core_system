# WorkflowPlan — 批量执行计划实体

| 项 | 值 |
|---|---|
| K8s 对照 | Job 批处理计划（fanout 派单清单） |
| 声明面 | scheme.yaml `kind: WorkflowPlan`（global/workflow-plans/<name>.yaml） |
| 作用域 | Global |
| 状态 | 定稿（2026-11-28 用户令「issue 是一批的。judge 判断哪些要下发」） |

## 1. 职责边界

batch-judge 节点的产出物：把一批 issue/对象逐项判为 fix（下发修复链子 run）或 defer（回评链解释为什么不做）。同时是 fanout launcher 的读源与重启回读锚（幂等恢复不重派）。

**是**：产出锚（workflow/run/node/decision）、合判 summary、计划项清单 items（key=issue 号，involved=子 run 溯源锚）。

**不是**：
- 不是 run（每项的执行记录在子 run.history；Plan 是计划不是轨迹）；
- 不是审批文档（判决参考是 DocumentDiff）。

## 2. 声明面词形（spec，摘自 scheme.yaml）

```yaml
spec:
  workflow: "?string"              # 产出 workflow 锚名
  run: "?int"                      # 产出 run 序号（幂等锚 plan-run<N>）
  node: "?string"                  # 产出节点名（batch-judge）
  decision: "?string"              # 判断词（worth_fixing|ignore——分叉边驱动）
  summary: "?string"               # 合判一句话（子链 briefing 的 judge 输入）
  items: "?[]{key: string, title: ?string, action: string(fix|defer), reason: ?string,
          risk: ?string, involved: ?string}"   # involved=Repository/<repo>#<n> 溯源锚
status: {}
```

## 3. 与运行时关系

- fanout launcher 现读 items：action=fix 每项拉一子 run；defer 走回评链（reason 回评到 issue）；
- 重启回读：以 (workflow, run, node) 幂等锚对账，已派项不重派；
- decision 词形与 Workflow.transitions 分叉边同词汇（worth_fixing|ignore）。

## 4. 规则引用

- 2026-11-28 用户令（批量判断后下发）；
- 幂等锚命名 plan-run<N>（声明面注释；与 SessionLog session-raw-run<N>、VerifyReport verify-report-run<N> 同族词形）；
- involved 溯源词形 Repository/<repo>#<n>。

## 5. 反例

```yaml
# ✗ items[].action 写 maybe——fix|defer 闭合集外，checker 拒绝
# ✗ items[].key 空——key=issue 号必填（string 必填位），launcher 不可寻址
```
