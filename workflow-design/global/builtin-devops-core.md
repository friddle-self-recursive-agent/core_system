# builtin-devops-core —— 工作流设计

> 本文件由 workflow-design 设计面补全（2026-12-17）。权威声明=Workflow/global/builtin-devops-core 对象；本文是设计说明，不替代对象声明。

## 目的与入口

入口声明：entryPoints:; entryEvents: [DocApplied, inspection-hang, ServiceAbnormal, MetricThreshold, ReconcileTick, SrePageRequested]}

## 相位与节点

| 节点 | 说明 |
| --- | --- |
| event-bind | — |
| judge | — |
| doc-apply | — |
| plan-design | — |
| approval-gate | — |
| developer-system | — |
| verify | — |
| image-certify | — |
| deploy-system | — |
| report-archive | — |
| service-up | — |
| watch | — |

## Scheme 声明

- 对象：`Workflow/global/builtin-devops-core`，rv 见控制台现读
- 相位链：Idle -> Analyzing -> Planning -> Designing -> AwaitingApproval -> Executing -> Verifying -> Certifying -> Deploying -> Reporting -> Upgrading -> Watching
- 判定/审批：见对象 `spec.approval` 与节点 `op`；systemone 判定走 `NodeExecuteOps/global/core-development-judge`。

## 验收口径

- 运行从入口事件受理，沿 transitions 到终态；终态后同状态回执不延长耗时。
- 设计文档与对象声明不一致时以对象为准，并更新本文。
