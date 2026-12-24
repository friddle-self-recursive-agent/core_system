# TaskScheme · 一类任务怎样重复执行

同一种工作反复出现时，可以把触发条件、参数、调用顺序和失败处理整理成任务方案。它连接“要做什么”和“可以调用哪些操作”，供具体任务复用。每次执行仍要独立确定输入版本、授权和结果。

## 落地示范 · 每次构建都先取源码，再生成制品

以下为 TaskScheme 的 spec 片段，两个连接器及其操作需要预先定义。固定提交和构建标识便于重试时判断是不是同一次工作。

```yaml
aspect: build
params: [revision]
steps:
  - id: checkout
    connector: connector-ops/source
    op: repo.checkout
    args: {revision: demo-v7}
  - id: package
    connector: connector-ops/builder
    op: image.build
    args: {tag: demo-v7}
onFailure: {retry: 2, backoff: 30s, rollbackPolicy: by-step, then: escalate}
```

如果构建已完成但回执丢失，先按构建标识查现有制品，再决定是否重做。补偿要逐步定义，能清理临时目录不代表能安全撤回对外发布。按步骤配置回滚时明确逆操作、说明和不能自动处理的情形。

## 系统对照与职责边界

类似构建系统里的可复用目标。方案描述重复执行的步骤，一次作业记录实际参数和产物。审批等待、跨运行汇聚或回边需要能表达这些语义的流程。

[任务调度](task-scheduler.md) 负责何时运行，[ConnectorOps](connector.md) 声明可调动作，[AgentWorkScheme](agentworkscheme.md) 描述一次会话的工作要求，[Workflow](workflow.md) 才定义相位和迁移。

[TaskScheme 类型定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/setup/default_scheme.yaml#L416-L425) · [步骤示例](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/kinds/TaskScheme.md) · [声明校验](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/scheme/scheme.go) · [任务对象](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/scheduler/task.go) · [概念索引](README.md)
