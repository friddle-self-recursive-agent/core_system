# service · 调用服务操作或接收作业回执

核对服务与操作，等待对应作业的结束证据。提交成功只表示已受理。

节点只负责产生本次结果。[Workflow](../workflow.md) 定义结果可到达哪些位置，以及下一步可以读取哪些输出。

[字段与适配器](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/workflow-nodes/service.md)
