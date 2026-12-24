# VerifyReport · 什么证据足以支持验收结论

验证报告按目标、运行和检查项组织结果。它让读者区分已符合设计、观察到失败、缺少证据和缺少判断标准。每个结论都应能回到本次检查的对象，汇总数字来自明细。

## 落地示范 · 报告页通过，恢复页没有截图

下面的 spec 片段展示两个页面的检查结果。截图标识用于说明引用关系。

```yaml
run: 42
target: release-console
pages:
  - {route: /reports, screenshot: evidence/reports-42, verdict: ok}
  - {route: /recovery, verdict: evidence_missing}
summary: {pages: 2, ok: 1, fail: 0}
```

虽然 fail 为零，仍有一页缺少证据。补采同一版本的恢复页后才能重新判断。如果已有截图却找不到该页应满足的设计，用 design_missing 表达。确实观察到不符合要求时才用 fail，附上检查维度、严重度、现场依据和验收条件。

## 系统对照与职责边界

类似测试报告里的逐项结果。一个检查没跑、一个断言失败和一个断言通过，应分别统计。这里还专门保留找不到设计依据的情况，帮助把缺口交回设计环节。

[规则验证](rule-verification.md) 定义怎样检查，[SessionLog](SessionLog.md) 可以解释过程，[Workflow](workflow.md) 根据回执决定后续动作。报告中一项 ok 的适用范围限于该目标和本次证据。

[VerifyReport 类型定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/setup/default_scheme.yaml#L465-L475) · [页面检查](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/pageaudit/pageaudit.go) · [报告样例](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/kinds/VerifyReport.md) · [验证回执](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflow/connector_verification.go) · [概念索引](README.md)
