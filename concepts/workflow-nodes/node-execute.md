# nodeExecute · 执行 NodeExecuteOps 声明的操作

按引用和 op 找到执行动作。判断节点返回分支值，目标相位由流程决定。

节点只负责产生本次结果。[Workflow](../workflow.md) 定义结果可到达哪些位置，以及下一步可以读取哪些输出。

[字段与适配器](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/workflow-nodes/node-execute.md)
