# core-system-developer-loop —— 工作流设计

> 本文件由 workflow-design 设计面补全（2026-12-17）。权威声明=Workflow/global/core-system-developer-loop 对象；本文是设计说明，不替代对象声明。

## 目的与入口

入口声明：entryPoints: # 多节点入口; entryEvents: [BugReport, MetricThreshold, ExternalChanged, ReconcileTick, LoopRequested]}

## 相位与节点

| 节点 | 说明 |
| --- | --- |
| log-event | — |
| agent-judge | — |
| approval-gate | — |
| doc-apply | — |
| dev-flow | — |
| report-archive | — |

## Scheme 声明

- 对象：`Workflow/global/core-system-developer-loop`，rv 见控制台现读
- 相位链：Idle -> Analyzing -> AwaitingApproval -> Planning -> Executing -> Reporting
- 判定/审批：见对象 `spec.approval` 与节点 `op`；systemone 判定走 `NodeExecuteOps/global/core-development-judge`。

## 验收口径

- 运行从入口事件受理，沿 transitions 到终态；终态后同状态回执不延长耗时。
- 设计文档与对象声明不一致时以对象为准，并更新本文。
