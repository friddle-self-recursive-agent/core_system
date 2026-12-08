# VerifyReport — 验收/审计报告实体

| 项 | 值 |
|---|---|
| K8s 对照 | 评测报告 CR（形状声明式） |
| 声明面 | scheme.yaml `kind: VerifyReport`（global/verify-reports/<name>.yaml） |
| 作用域 | Global（默认；模板 builtin-verify-report） |
| 状态 | 定稿（2026-12-04 用户令「这个优化成为 scheme 模式」） |

## 1. 职责边界

验证类输出（页面审计、验收检查）不再裸 JSON，改由 scheme 声明形状并落成对象：逐页/逐项 verdict 与 findings 词表闭合，拼错 apply 拒绝；summary 计数与明细同源，不另造口径。

**是**：产出 run 锚、被验对象 target、形状模板引用 template、逐项结论 pages/verdict/findings、汇总 summary。

**不是**：
- 不是验收判定器（mode/conditions 声明在 Workflow.verification；本对象是报告载体）；
- 不是证据存储（screenshot/evidence 存引用路径，不内嵌大对象）。

## 2. 声明面词形（spec，摘自 scheme.yaml）

```yaml
spec:
  run: "?int"                    # 幂等锚 verify-report-run<N>
  target: "?string"              # site | workflow/<name> | page-set 说明
  template: "?ref"               # 缺省 VerifyReport/global/builtin-verify-report
  pages: "?[]{route: string, screenshot: ?string,
          verdict: ok|fail|evidence_missing|design_missing,
          findings: ?[]{dimension: string, severity: P0|P1|P2, what: string,
                        evidence: ?string, designRef: ?string, acceptance: ?string}}"
  summary: "?{pages, ok, fail, p0, p1, p2}"   # 与 pages 同源计数
status: {}
```

## 3. 与运行时关系

- 验证节点（unit=nodeExecute/agent）产出后按本词形落对象；页面审计等走同模式；
- verdict/findings 词表闭合：ok|fail|evidence_missing|design_missing、P0|P1|P2——拼错=apply 拒绝（checker）；
- 报告在关注/验收视图现读展示。

## 4. 规则引用

- 2026-12-04 用户令（验证输出 scheme 模式化）；
- 词表闭合纪律（R-TYPE 枚举闭合集）；
- summary 与 pages 同源（不另造口径——单一真相）。

## 5. 反例

```yaml
# ✗ verdict 写 pass——闭合集外（ok|fail|evidence_missing|design_missing），apply 拒绝
# ✗ severity 写 high——只收 P0|P1|P2
# ✗ summary.ok 与 pages 中 verdict=ok 计数不符——同源纪律违反
```
