# TaskScheduler · 两个任务能否同时开始

调度器读取待执行任务的依赖、预计写入范围、互斥要求和资源上限，决定哪些任务可以启动。工作已经准备好却没有空位，与尚未满足依赖，需要不同的恢复方式。判断排队原因时先看任务的声明，再看本轮调度结果。

## 落地示范 · 三个任务和一个冲突

假设构建 A 写发布仓库，检查 B 只访问独立的文档仓库，验证 C 依赖 A。再加入一个修改发布仓库的任务 D。设并发总额为 2，同一仓库上限为 1，A 和 B 已先获得名额。

| 任务 | 本轮状态 | 何时再判断 |
| --- | --- | --- |
| A 构建 | 运行 | 完成时释放仓库名额 |
| B 独立检查 | 可与 A 同时运行 | 单独报告结果 |
| C 验证 | 依赖 A，处于 blocked | A 变为 done 后 |
| D 修改同一仓库 | ready 但排队 | 前序冲突解除或容量增加后 |

即使 B 先完成，也不能满足 C 对 A 的依赖。A 失败时检查受影响的下游，避免把无关任务一起标为失败。

## 漏报了写入范围怎么办

两项任务都认为自己只写独立目录，却修改了同一份配置。后提交的一方可能遇到版本冲突。先确认是否有实际内容重叠，再判断重读后重试还是阻塞处理。持续按旧基线重发只会重复冲突。任务应保留依赖、选中理由和冲突对象，便于下一轮重新判定。

## 系统对照与职责边界

类似构建系统的依赖图加作业并发限额。这里还检查预计修改的仓库、路径、对象和独占键。计划期无法发现的碰撞仍可能在提交时出现。

[TaskScheme](task-scheme.md) 描述任务步骤，[Workflow](workflow.md) 描述运行内部相位，[Revision](revision.md) 和 [Apply](apply.md) 在真正写入时防止覆盖。

[Task 类型定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/setup/default_scheme.yaml#L221-L245) · [任务示例](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/kinds/Task.md) · [候选与并发](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/scheduler/plan.go) · [写入冲突](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/scheduler/conflict.go) · [调度参数](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/task-scheduler.md) · [概念索引](README.md)
