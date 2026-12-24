# Event · 何时值得重新检查

事件记录已经发生的事实，让关心这件事的流程有机会重读对象。对象保存持续状态，事件提供变化线索。写入、定时检查、外部观测和审批决定都能引起后续动作，具体消费者由事件类型、涉及对象、范围和订阅条件决定。

## 落地示范 · 连续收到两次文档变化

发布规则由第 7 版变为第 8 版。消费者排队期间，第 9 版也提交了。处理第一条通知时，先重读目标和已有验证记录。如果要做的是“检查最新设计”，应明确检查第 9 版。如果任务固定了第 8 版，则应取对应快照，禁止偷偷换成第 9 版。

| 字段 | 用来核对什么 |
| --- | --- |
| Type、Source、Involved | 发生了什么，由谁发出，涉及哪个对象 |
| Scope、Level | 哪些订阅者应看到，严重程度如何 |
| ID、At、DedupKey | 一次事件、发生时间和可合并的重复通知 |
| Run、Decision | 需要定向处理时，哪次运行要消费什么判断 |

短时间内的重复信号可按键聚合。若有两次审批同时等待，不能仅按标题认领一条批准消息。还要核对目标运行、当前相位和该次输入。

## 系统对照与职责边界

类似消息系统中的变更通知。接收方可能看到重复或延迟的消息。控制循环要有重读与去重能力，避免重复发布。一次通知已送达也不保证业务处理已经结束。

[Apply](apply.md) 负责持久化变更，[Workflow](workflow.md) 选择合法迁移，[Notification](notification.md) 把有关信息递送给人。发布事件的权限和修改对象的权限分开检查。

[事件总线](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/eventbus/eventbus.go) · [订阅实践](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/event-bus.md) · [工作流查表](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflow/run.go) · [概念索引](README.md)
