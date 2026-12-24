# workflow · 启动并汇聚子流程

父 Run 保留当前位置，按子流程结果和汇聚条件消费 fanout-complete。子流程有独立的相位。

节点只负责产生本次结果。[Workflow](../workflow.md) 定义结果可到达哪些位置，以及下一步可以读取哪些输出。

[字段与适配器](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/workflow-nodes/subworkflow.md)
