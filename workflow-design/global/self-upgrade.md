# self-upgrade —— 自我升级 workflow 设计（2026-12-17 用户裁决）

## 定位

发版（deploy/release）与发版之后的全部内容（restart/探针/收尾/自我观察回灌）统一独立成链。
core-system-developer-loop 与 builtin-devops-core 到验收通过即收束，不再自带升级段——
研发链与升级链解耦：研发快迭代，升级独立窗口。

## 触发

1. **timer 每天 08:00**（cron `0 0 8 * * *`）；
2. **chat/控制台手动触发**（ManualRun；Workflow 页「手动触发」或 chat 内触发）。

## 相位链

1. **fire**（Idle，gate）：触发受理；
2. **release**（Deploying，deploy-system）：pull→build→换装→restart；
3. **watch**（Upgrading，devops watch-sample）：连续 3 次采样全 ok→收尾；否则回灌 release（≤3 轮）；
4. **archive**（Reporting，inner agent）：总结 + BugDoc 生命周期 + 回写 InSync。

## 审批

mode=agent 自审批；maxRiskLevel=high（2026-12-17 裁决：审批级别=智能档，只有非常棘手的问题转人工——
生产配置变更/删数据/权限类仍转人工）。

## 默认态

enabled=true（默认开启，用户裁决）。
