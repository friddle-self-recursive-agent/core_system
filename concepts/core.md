# Core · 系统怎样依据设计持续工作

当维护者离开一轮对话，系统仍要知道应该达到什么目标、上次执行停在哪里、下一步有没有权限做。Core 承担这些持续的协调职责。它读取有版本的声明，校验变更，分发事件，按工作流组织执行，并把结果留给下一轮检查。

系统自身也可以成为这种管理的对象。agent-core 的规则、会话策略和工作流都可以有自己的文档与版本。修改这些设计后，仍须经过对应的校验和执行路径。自我维护使用同样的边界。

## 落地示范 · 让设计变更触发下一轮复验

假设设计新增一条要求，发布前要有回滚证据。先将要求和验收方法写进所属系统的文档，提交后检查新版本。随后由已启用的流程检查获得授权的计划，找到缺少证据的交付项，再决定是否发起修复。

[按设计持续开发和复验](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/setup/builtins/workflow-design-loop.yaml) 给出了一个具体实现。初始模板整条流程关闭，定时器配置为 30 分钟。只看到间隔值无法判断循环已启动。

| 本轮相位 | 控制面关心的事实 | 交给谁 |
| --- | --- | --- |
| Idle | 定时或手动检查是否被受理 | 根据 advance 进入 Analyzing |
| Analyzing | reconcile 核对计划，给出启动或等待原因 | advance 到 Reporting，blocked 到 Failed |
| Reporting | 本轮检查得到了什么结果 | 后续轮次重新读取计划、实现与验证结果 |

即使发起了新的开发工作，这一轮报告也只能证明已经派发。只有目标版本的检查结果满足文档，才能说这项差距已经消除。

## 系统对照与职责边界

[Kubernetes 控制器](https://kubernetes.io/docs/concepts/architecture/controller/) 反复比较期望状态和当前状态。这里的期望还包括文档描述的行为与验收条件，观察结果可能来自测试、外部服务或审批。调谐有权限、重试和证据约束。

[ServiceDesc](servicedesc.md) 描述系统承诺，[Scheme](scheme.md) 确定合法声明，[Apply](apply.md) 管写入，[Workflow](workflow.md) 管相位。[Agent](agent.md) 完成具体派发，不能自行扩大目标。

[运行入口](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/cmd/cored/main.go) · [循环动作](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/nodeexecute/design_loop.go) · [写入检查](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/apply/apply.go) · [事件分发](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/eventbus/eventbus.go) · [实例中的开发循环](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/workflows/core-system-developer-loop-design.md) · [概念索引](README.md)
