# Concern · 哪些变化值得系统持续关注

一个业务系统会产生许多指标和事件。Concern 把其中值得跟进的情况写成一份声明，说明关注谁、依据什么观察、何时需要行动、由谁把关。它使业务负责人可以调整目标与阈值，并让执行方清楚触发的依据。

## 落地示范 · 待处理订单持续积压

以下是业务域的一段 spec 示意。假设订单系统已经提供 backlog 指标，目标流程也已登记。期望在连续三次观测超过 100 时提出处理建议。

```yaml
target: {system: order, entity: order}
watch: {metrics: [backlog]}
condition: {op: gt, limit: 100, consecutive: 3}
action:
  - {kind: workflow, target: Workflow/global/review-backlog}
gate: human
```

| 观测值 | 按这条规则怎样理解 |
| --- | --- |
| 120、98、130 | 中间一次未越线，连续条件未满足 |
| 110、120、130 | 条件满足，可以进入声明的人工把关步骤 |
| 110、缺样、130 | 数据不足，不能把缺样当成越线 |

这里演示规则含义。Core 的出厂 Scheme 登记了 business 域的 Concern 结构。要证明实际触发，还须确认业务系统已接入指标采集、连续条件判定和动作分发，并找到对应运行记录。只保存声明不会启动这条示例流程。

## 系统对照与职责边界

类似监控系统里的告警规则。规则选择信号并给出触发条件，这里还可以声明通知、报告草稿、任务或流程等不同后续动作。阈值本身无法说明故障原因。

[WorkService](workservice.md) 提供实体与观测，[ScopeSystem](ScopeSystem.md) 确定职责域，[Event](event.md) 记录事实，[Notification](notification.md) 负责告知，[Workflow](workflow.md) 安排实际处理。

[Concern 类型定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/setup/default_scheme.yaml#L546-L558) · [声明校验](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/scheme/scheme.go) · [业务域绑定](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/scheme/scope_registry.go) · [事件分发](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/eventbus/eventbus.go) · [完整对象示例](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/kinds/Concern.md) · [概念索引](README.md)
