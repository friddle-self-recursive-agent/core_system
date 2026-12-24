# Builtin · 出厂内容由谁维护

Builtin 说明一项定义或能力由产品随代码提供。读这个词时先看它出现在哪里。标在类型上、对象作用域里、执行方式里，分别回答注册来源、对象位置和实现方式三个问题。

## 落地示范 · 为什么更新程序后工作流没有被改回去

[初始工作流](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/setup/builtins/core-system-developer-loop.yaml) 声明 enabled 为 false。某个实例初始化后修改了判断节点并启用了流程。此后程序升级，即使库里的示例也发生变化，已有对象仍应保留实例自己的调整。

| 要核对什么 | 看哪份资料 |
| --- | --- |
| 产品最初提供了什么 | 源码随附的工作流和会话模板 |
| 本次到底执行了什么 | 保存的对象、引用版本与 Run 快照 |
| 想采用新默认值 | 比对两份定义，保留定制部分，显式迁移并复验 |

同样，`SessionScheme/global/default` 来自初始化，但对象键包含 global。`implementation.type: builtin` 表示节点调用内置执行实现。不能仅从这个词推断对象可见范围、写权限或能否删除。

## 系统对照与职责边界

类似软件随包分发的默认配置。首次安装会取初值，后续要区分产品模板与自己的持久配置。关键对象的删除保护取决于具体约束。

[Template](template.md) 给出生成方式，[Scope](scope.md) 确定寻址，[权限系统](permission.md) 判断访问，[NodeExecuteOps](NodeExecuteOps.md) 描述实现来源。

[工作流模板](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/setup/builtin_workflows.go) · [初始化](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/cmd/cored/builtin.go) · [内置文档](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/docrepo/builtin.go) · [出厂对象清单](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/session-policy.md) · [概念索引](README.md)
