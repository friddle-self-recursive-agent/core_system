# Apply · 一份草稿何时成为正式版本

Apply 是受管理对象提交变更的入口。它把候选内容、目标对象、写入者和读到的基线放在一起检查。通过这一步，多个会话和自动任务可以安全地更新同一份声明，后续流程也能区分一次真实变更与重复提交。

## 落地示范 · 两个人同时改验收要求

甲乙都从版本 7 打开文档。甲提交“必须附报告”，乙在草稿中补充“报告要可复现”。乙看到预览时，甲已经写成版本 8。

| 动作 | 系统要检查的事实 | 结果 |
| --- | --- | --- |
| 甲提交 | 对象合法、写入主体可追踪、有权限且基线仍为 7 | 有实质变化时生成新版本 |
| 乙提交旧稿 | 草稿的 BaseRV 仍为 7 | 报冲突，保留新正文 |
| 乙重读并合并 | 版本 8 的要求是否完整保留 | 重新提交同时包含两条要求的正文 |
| 对当前版本重复提交相同规范内容 | 是否有实质变化 | noop，不制造新版本与重复变更事件 |

这个例子假设两人都拥有写权限。若结构非法或缺少写权限，应该先处理准入失败。把重试次数调高无法解决这两类问题。

## 失败后如何恢复

先看是否存在正式版本，再查请求的对象键、fieldManager、基线和失败原因。创建时也要区分“目标应当不存在”与“修改已有对象”。审批过的候选稿仍受提交时的并发检查。批量任务发生冲突时还需要核对写入范围，处理方式见[任务调度](task-scheduler.md)。

## 系统对照与职责边界

与版本控制中的条件更新类似。提交携带读到的基线，旧版本写入可能冲突。这里还对 Scheme、作用域和权限做检查，保留 fieldManager 以便追查来源。

[Session](session.md) 管起草与确认，[Revision](revision.md) 管版本和历史，[Event](event.md) 提醒订阅方重查。调用 [连接器](connector.md) 产生的外部副作用另查操作回执，文档写入本身不能证明远端成功。

[提交入口](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/apply/apply.go) · [域校验](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/apply/scope_admit.go) · [仓储接口](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/repository/repository.go) · [设计文档写入](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/apply/designdoc_apply.go) · [实例命令行](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/cli.md) · [概念索引](README.md)
