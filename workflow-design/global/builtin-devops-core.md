# builtin-devops-core —— 工作流设计

> 本文件由 workflow-design 设计面补全（2026-12-17），并随 2026-12-17 用户裁决重写（对齐 Workflow/global/builtin-devops-core rv16；裁决原文见文末「变更」段）。权威声明=`Workflow/global/builtin-devops-core` 对象；本文是设计说明，不替代对象声明。

## 目的与入口

开发流程唯一权威声明：**落稿 → 计划/设计 → 审批 → 开发 → 验收 → 收束（InSync）**，仅在本 workflow 写一次；上游（core-system-developer-loop / gh-issue-trigger）以子流程引用承接，不复制开发段。

入口两条（对象 `spec.entryPoints`）：

1. **入口 1（主入口，`doc-apply`，Planning）**：对话/控制台 docApply 落库触发 `DocApplied` —— 设计文档无问题就生成 BugDoc，直接切入开发流程，跳过判断与巡检（当前实例态 `enabled: false`，由引用面 `entry:DocApplied` 边承接同一落点）；
2. **入口 2（`judge`，Analyzing）**：devops 域异常/阈值/巡检（`MetricThreshold` / `ReconcileTick`）——先过判断（六重闸），proposal 并入入口 1 的开发段，up 走服务拉起分支；Escalate 以 cored ready 起算 10min 宽限，dedup=`<workflow>:<reason>`。

2026-12-17 断环注记：`entry:Escalate` 入口边已删——Escalate 自触发=产线风暴放大器（引擎 stall 闸兜底）。

## 相位与节点

| 节点 | 相位 | 执行单元 | 说明 |
| --- | --- | --- | --- |
| event-bind | Idle | gate | 0. 入口绑定（控制节点，非执行单元） |
| judge | Analyzing | agent | 1. 判断（异常六重闸：proposal/up/close/blacklist/bind/ignore） |
| doc-apply | Planning | agent(inner) | 2. Doc Apply 落稿（设计无问题→BugDoc；计划项→修复要点） |
| plan-design | Designing | agent(dsh) | 3. 计划与设计（PlanDoc + 设计文档，人可见可评） |
| approval-gate | AwaitingApproval | gate | 4. 审批闸（mode=agent 自审批 + DocumentDiff 判决留痕；超险转人工） |
| developer-system | Executing | service | 5. 开发（developer-system agent：拉代码/worktree/编辑/build/commit） |
| verify | Verifying | service | 6. 验收（改动真实性核对；lint/测试/活体探针；必要时 chrome-driverless 截图取证；fail=打回开发） |
| converge | InSync | gate | 7. 收束（验收通过状态回写 InSync） |

相位链：`Idle -> Analyzing -> Planning -> Designing -> AwaitingApproval -> Executing -> Verifying -> InSync`。

判断分支边（judge 输出词 ↔ 迁移表同源）：`proposal|worth_fixing|advance → Planning`；`close|blacklist|bind|ignore → InSync`。验收 `retry-develop` 回 Executing。

## 已拆出（不再本链）

- **发版（deploy-system）/ 收尾（report-archive）/ 自我观察（service-up / watch）** → `Workflow/global/self-upgrade`（默认开启；timer 每天 08:00 + chat 手动触发）。本流程到验收通过（InSync）即收束——研发链与升级链解耦：研发快迭代，升级独立窗口。
- **设计图像认证（image-certify / Certifying 相位）** → 2026-12-17 用户裁决删除。chrome-driverless 截图通道转入**验收取证用**（verify 节点 reality-check 条件的取证手段）；判定口径本体保留于 [systems/builtin/developer-system/verify-design-image.md](../../systems/builtin/developer-system/verify-design-image.md)（R-DIM），作为 verify 验收时的取证/比对口径，不再是独立相位。

## Scheme 声明

- 对象：`Workflow/global/builtin-devops-core`（scope=global，labels.domain=devops，rv 见控制台现读）
- 相位链：见上「相位与节点」（对象 `spec.phases` 为权威，8 节点）
- 判定/审批：见对象 `spec.approval`（mode=agent）与节点 `op`；systemone 判定走 `NodeExecuteOps/global/core-development-judge`。

## 验收口径

- 运行从入口事件受理，沿 transitions 到终态；终态后同状态回执不延长耗时。
- 设计文档与对象声明不一致时以对象为准，并更新本文。

---

## 变更（2026-12-17 用户裁决，chat 提交）

1. **删除相位 7「设计图像认证」**（设计图 vs 实拍逐屏 VLM 比对）——chrome-driverless 通道转入验收取证用；
2. **验收改为改动真实性核对**：对照 issue、需求、diff 逐项判断是否真的改了；必要时 chrome-driverless 浏览器截图取证；
3. **发版/收尾/自我观察拆出**：deploy-system、report-archive、service-up、watch 相位整体迁至新 workflow
   `Workflow/global/self-upgrade`（默认开启；timer 每天 08:00 + chat 手动触发）——本流程到验收通过（InSync）即收束。

### 裁决落地面（2026-12-17 developer-system #1100 补记）

上述三项裁决已全部物化进权威对象 `Workflow/global/builtin-devops-core`（rv16）：8 节点相位链（无 image-certify / deploy-system / report-archive / service-up / watch）；`Verifying --advance--> InSync` 收束；上游引用面（core-system-developer-loop `entryNode: plan-design`、gh-issue-trigger `entryNode: developer-system`）与对象 `entryEvents` 一致，引用链活体可跑。本文档正文已按 rv16 重写（本段即「以对象为准，并更新本文」的执行留痕）。

## Core Agent 的 Codex 执行配置

本实例的计划和开发节点指定 `connectops-codex`，引用 `Agent/global/core-codex-developer`。执行节点接收触发信息、判断依据、修复计划与上游产物，使用独立的 Codex 授权。权限审批、服务验收和仓库发布各自保留现有职责。没有可执行计划的配置变更只做检查。缺代码、权限或验证证据时返回 blocked，不能作为交付或关单依据。

使用 `core-agent-codex-check` 校验模型及连接器的只读回执。计划和开发在新启动的运行中读取本配置。已启动的运行沿用原节点。普通聊天消息仍使用 HTTP 模型。
