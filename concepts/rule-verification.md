# RuleVerification · 谁来证明一条规则已经满足

一条可执行的规则至少应说清适用对象、观察方法、通过条件和缺证据时的处理方式。RuleVerification 描述这些关系。它帮助工作流把不同判断交给合适的检查者，并要求检查结论可以复核。

## 落地示范 · 把“发布必须可恢复”拆成三个问题

| 需要判断的事实 | 合适的检查者 | 应保留的依据 |
| --- | --- | --- |
| 发布清单中有没有上一版标识 | code，结构化检查 | 输入版本、检查项和工具结果 |
| 恢复步骤是否覆盖数据兼容问题 | agent，结合设计语义复核 | 设计条款、变更范围、发现与理由 |
| 是否接受剩余业务风险 | human，授权审批 | 决定人、本次审批输入和决定 |

三项检查回答不同的问题。第一项通过，无法证明恢复真的执行过。若验收条件要求恢复实测，就要补充同一目标版本的操作记录和复测结果。

在[连接器验证路径](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflow/connector_verification.go)中，复核时沿 Run、计划和版本找到对应输入，再检查每一项的 ID、通过标记和证据摘要。重复的检查 ID 或不匹配的运行不能构成这次成功的依据。

## 系统对照与职责边界

类似 CI 的自动检查与人工评审组合。可以确定性验证的约束交给工具，语义问题给出可复查理由，授权决定在审批处作出。具体哪些步骤能阻断流程由实际接入的校验器和迁移边决定。

[RuleScheme](rulescheme.md) 组织适用规则，[ConnectorOps](connector.md) 调用检查能力，[VerifyReport](VerifyReport.md) 保存发现，[工作流](workflow.md) 处理失败或等待。声明了一条规则，仍需检查其验证器是否接入。

[规则装配](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/sessionpolicy/compose.go) · [验证回执](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflow/connector_verification.go) · [交付证据](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/delivery/contract.go) · [报告结构](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/kinds/VerifyReport.md) · [概念索引](README.md)
