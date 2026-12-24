# Workflow 设计模板

一份流程设计绑定一份明确版本的声明。写清目的、使用者、允许触发的事件、作用域和输入来源。区分出厂声明、实例覆盖和单次运行快照。

## 相位移动

| 当前相位 | 节点及类型 | 进入条件 | 判断或信号 | 目标相位 | 传递的产物 |
| --- | --- | --- | --- | --- | --- |
| Preparing | prepare / nodeExecute | 输入已核验 | advance | Building | workspace → base |
| Preparing | prepare / nodeExecute | 缺少必要资料 | blocked | Failed | 失败原因 |

为每个可执行相位列出全部出口，说明等待、驳回、超时、补偿、重试上限、汇聚条件和终态。逐条核对入口可达性。给出一条成功、一条失败轨迹，说明如何定位原始回执和确认副作用是否已发生。

[节点和交接规则](../concepts/workflow.md)
