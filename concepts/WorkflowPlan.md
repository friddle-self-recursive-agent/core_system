# WorkflowPlan · 一批工作怎样分项处理

一次研判可能面对多个对象。WorkflowPlan 将针对每一项的判断和理由保存在同一份文档里，让下游按计划取项，也让恢复中的父流程有一份可以重读的依据。它记录特定运行的决定，流程定义则说明允许怎样执行。

## 落地示范 · 批量复核发现两处差距

批次中一项缺少回滚检查，另一项缺少可核实的复现输入。示例把两者分开，避免因为第二项资料不足而误报整批完成。

```yaml
run: 42
node: batch-judge
summary: 一个可立即修复，一个等待材料
items:
  - {key: check-recovery, action: fix, reason: 缺少恢复后检查}
  - {key: measure-delay, action: defer, reason: 缺少时间基线}
```

批量处理路径用 `plan-run42` 定位该 Run 的计划。恢复时先按运行查已有计划，再核对哪些项已经派发。fix 可以进入后续修复工作，defer 保留暂缓理由。两者都不代表已经验收。

## 系统对照与职责边界

类似批处理系统保存的一份任务清单。计划项有稳定的键，单独记录决策和风险。重试或汇聚时应按键与子运行关联，不能用列表位置猜测。

[Proposal](proposal.md) 表达变更意图，[子流程节点](workflow-nodes/subworkflow.md) 跟进子运行，[任务调度](task-scheduler.md) 处理冲突和并发，[验证报告](VerifyReport.md) 说明实际结果。

[WorkflowPlan 类型定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/setup/default_scheme.yaml#L454-L464) · [计划生成与恢复](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/approvaldiff/runner.go) · [派发与汇聚](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflow/fanout.go) · [计划样例](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/kinds/WorkflowPlan.md) · [概念索引](README.md)
