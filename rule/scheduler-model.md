# Scheduler / Fanout / Join — 收敛模型（概念层，2026-12-09 定稿）

实现与现行参数：core_system_instance runtime/scheduler-params.md（互指，R-ENG-23）。

## 相位机
run 沿声明相位序列推进（Idle→Analyzing→AwaitingApproval→Planning→Executing→Verifying→Deploying→Reporting；声明缺席=零投影，不稀释）。终态 only via 显式锚（Failed/Approved/RunFailed 词汇即锚语义）。

## Fanout / Join
- 父 run 派生嵌套子 run；join=父不冒充，子终态聚合判定。
- 子挂起超时：`childStaleJoinTimeout=25min`（实现 internal/workflow/fanout.go）——超时子按 failed 参与 join（留痕可见，不静默丢弃）。
- fanout-deferred：子 run 受理限速（如 1 分钟 30 个上限）触发时不冒充 join，父 run escalate 挂起待人裁决或限速窗口过后 EscalateResume（#30664 实例）。

## 刹车（brakes）
- 声明面：`brakes: {cooldown, maxMutationsTick}`——同 tick 变更上限与冷却窗，超限=defer 不硬顶。

## 失败语义红线
- 显式失败不假收敛（#174/#228 口径：外部世界零变化不得 converged）——本模型一切判定以留痕为准，空态/缺席=诚实缺口词形。
