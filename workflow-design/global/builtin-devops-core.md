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


---

## 变更（2026-12-17 用户裁决，chat 提交）

1. **删除相位 7「设计图像认证」**（设计图 vs 实拍逐屏 VLM 比对）——chrome-driverless 通道转入验收取证用；
2. **验收改为改动真实性核对**：对照 issue、需求、diff 逐项判断是否真的改了；必要时 chrome-driverless 浏览器截图取证；
3. **发版/收尾/自我观察拆出**：deploy-system、report-archive、service-up、watch 相位整体迁至新 workflow
   `Workflow/global/self-upgrade`（默认开启；timer 每天 08:00 + chat 手动触发）——本流程到验收通过（InSync）即收束。
