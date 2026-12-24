# Proposal · 怎样把一个想法变成可审查的工作

Proposal 固定一项变更的目标、理由、影响、验收条件和提出者。它让参与者能够先讨论是否值得做，再决定落到哪份文档或哪个任务。一个提案可以经历多轮讨论，获批之后仍要追踪实际交付。

## 落地示范 · 发布失败时能否自动恢复

提议“改进恢复体验”还难以验证。可以把它改写为以下 spec 片段，以原版本可用性和重复请求的处理为验收条件。

```yaml
title: 发布失败时恢复上一版
summary: 健康检查失败后恢复已验证版本，并保留操作记录
acceptance:
  - 恢复后原有读取能力通过检查
  - 同一发布的重复失败信号不会造成重复恢复
impact: 涉及发布流程与状态查询
priority: high
proposer: release-reviewer
status: submitted
```

提交后，监听器按配置决定需要审批还是可以自动批准。获批后可以产生派单记录，实际执行还取决于下游是否已接入并受理。若只更新了设计，验收仍需要另查目标版本的恢复记录。

## 如何读状态

draft 供起草，submitted 表示进入处理。approved 保留批准结论，rejected 结束当前提案的派发路径。landed 描述提案已有落点，可沿 landing.target 和 ref 检查对应文档或任务。若目标是一个任务，还须查该任务的运行和验收。

## 系统对照与职责边界

类似一份工程变更申请。它固定变更缘由和验收标准，后续实施可以拆成多个步骤。批准、派单和落地是不同的事实。

[DocumentDiff](DocumentDiff.md) 解释一份具体修改，[WorkflowPlan](WorkflowPlan.md) 拆分工作项，[Workflow](workflow.md) 管执行，[VerifyReport](VerifyReport.md) 提供结果依据。

[Proposal 类型定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/setup/default_scheme.yaml#L263-L281) · [提案状态](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/proposal/proposal.go) · [监听与派工](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/proposal/watcher.go) · [判断逻辑](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/proposal/judge.go) · [完整对象示例](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/kinds/Proposal.md) · [概念索引](README.md)
