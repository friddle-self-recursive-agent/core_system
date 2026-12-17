# Workflow — 循环本体（概念声明与契约）

> 本仓是纯概念声明面：只声明「必须有 Workflow、它的概念与类型契约是什么」。
> 具体规则、内置 workflow 全文、相位规则、模板与反模式复盘等**实现面文档**在 core_system_instance `runtime/workflow.md`（可展示可 publish）；运行时引擎落地在其 `runtime/workflow-runtime.md`。

| 项 | 值 |
|---|---|
| Kind | Workflow |
| K8s 对照 | Controller / Reconciler + 相位机 |
| 作用域 | Global / System / Instance |
| 状态 | 定稿（终态制，[rule.md](../rule/rule.md)） |

## 1. 定义

Workflow 是**循环本体**：收敛不是一次跑完，而是触发→整理→处理→回归的持续循环；系统不存在第二个循环概念（无 Loop），一切循环皆 Workflow。Workflow 没有「跑完」，只有 `InSync`（此刻一致）。

## 2. 契约（类型定义，权威形态见 [core/scheme.yaml](../core/scheme.yaml) kind: Workflow）

1. **触发源**：事件（Event）、定时（timer）、Apply 写入、人工（ManualRun）、对象源（object 声明表）；`spec.enabled` 可启停。
2. **相位机**：phases 声明式序列（+显式 transitions 表可表达判断分叉/挂起恢复边）；执行单元四形态 `unit=connectops|nodeExecute|agent|service`（gate=控制节点非执行单元；旧 session 形态退役）。
3. **审批闸**：`approval {mode: human|auto|agent}` + 审批判决文档（DocumentDiff，小内置 agent 生成）。
4. **刹车与治理**：冷却门、轮面变更上限、runGovernance 可配（时效闸声明化，不轮死长任务）。
5. **内置集**：builtinSet=[core-system-developer-loop, default-task]（出厂声明）；其余 workflow=实例/业务声明，落实例仓。
6. **scope=节点执行权限的上限收敛面**（2026-12-10 用户裁定）：workflow 不携带/继承权限（无 workflow.role、无创建人投影）——节点 agent 在本 workflow 内的有效权限=`agent 自身 role ∩ workflow.scope`。scope（Global/System/Instance，存储路径天然携带）从归档信息升为判定用上限：只许收敛不许放大（[scope.md](scope.md) 就近遮蔽规则复用）。权限授予仍走 agent 绑 Role（规则 5/P7 一次性人审动作）；创建界面按创建人 role 预填候选清单=纯 UI 语法糖，机制层无"创建人"概念。
<<<<<<< HEAD
=======
7. **loop 分类学（2026-12-11 用户裁定）**：循环按供给源分环，各环独立 workflow、互不依赖——
   - **issue 环**（gh-issue-trigger）：GitHub Issue 触发 → batch-judge → 派发修复 → 回帖；
   - **doc 环（doc-insync-loop）**：**doc-apply → dev-flow → report-archive** 三段——文档写入（Apply）即入环：dev-flow 消化实现、report-archive 归档报告回 InSync。提案批准走 doc 写入的（如 landing: doc）天然从本环消化，**不依赖 issue 环开关**；
   - **chat 环**：对话中对齐后 → **直接进 doc-insync-loop**（chat 产出=文档草稿，写入即入 doc 环；chat 自身不派工）。
   - 判据：文档面变更的消化只看 doc 环；issue 环只管 Issue 供给源；chat 只生产文档不入工单。
   - 引擎落地（core_system_workservice#476）：doc-insync-loop 为 builtinSet 在册内置对象（undeletable；发行面 builtin-optional——出厂 enabled=false，manual 显式意图放行带形态；与 issue 环 gh-issue-trigger 的 spec.enabled 互不牵连）。接线=dispatch 表 DocApplied 双行：`{for: owner:* → owner-workflow}`（issue 环对账锚）+ `{for: any → workflows/doc-insync-loop}`（doc 环入口）多目标路由各拉各的；chat 环=chat 落草稿 → Apply 必发 DocApplied → 即入本环（零旁路，apply.md rule 1 同一总线主干）。
>>>>>>> origin/main

## 3. 与其他概念的关系

- **Event**：触发入口；dispatch 表 {on, for, dispatch} 路由到 workflow（表序首行胜出）。
- **ConnectorOps / NodeExecuteOps**：执行承载（工具调用面/节点执行面）。
- **Permission**：scope 上限收敛面（契约第 6 项）——节点有效权限=`agent.role ∩ workflow.scope`，两域条目形（data/operator）同受此收窄；见 [Permission.md](Permission.md)。
- **TaskScheme**：确定性步骤图（四层执行第三层），Workflow 编排其上。
- **Agent / Pool+Selector**：`unit=agent` 节点既可直挂 `agent: ref`，也可挂 `{pool, selector}` 从 Agent 池选执行体（[pool.md](pool.md)/[selector.md](selector.md)，R17.5 用户令「Workflow 也可以选择 Agent」——机制与 Agent.selections 同轨）；LLM 侧同理可经 Provider 池分流。
- **WorkflowPlan**：批量执行计划实体（batch-judge 产出，fanout launcher 读源）。
- **Proposal**：审批双路入口之一；Workflow 无「跑完」终态，收敛失败走 Escalate。

## 4. 权威文档指针

- 概念（本篇）：定义/边界/契约。
- 具体规则与全文：`core_system_instance:runtime/workflow.md`（相位规则、内置 workflow 权威 YAML、模板、逐层询问、熔断闸、手动触发、修改路径三段式、反模式复盘）。
- 引擎运行时：`core_system_instance:runtime/workflow-runtime.md`（管线/编辑/展示/数据流/落地 agent）。
