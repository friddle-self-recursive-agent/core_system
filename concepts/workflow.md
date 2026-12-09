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

## 2. 契约（类型定义，权威词形见 [core/scheme.yaml](../core/scheme.yaml) kind: Workflow）

1. **触发源**：事件（Event）、定时（timer）、Apply 写入、人工（ManualRun）、对象源（object 声明表）；`spec.enabled` 可启停。
2. **相位机**：phases 声明式序列（+显式 transitions 表可表达判断分叉/挂起恢复边）；执行单元四词形 `unit=connectops|nodeExecute|agent|service`（gate=控制节点非执行单元；旧 session 词形退役）。
3. **审批闸**：`approval {mode: human|auto|agent}` + 审批判决文档（DocumentDiff，小内置 agent 生成）。
4. **刹车与治理**：冷却门、拍面变更上限、runGovernance 可配（时效闸声明化，不拍死长任务）。
5. **内置集**：builtinSet=[core-system-developer-loop, default-task]（出厂声明）；其余 workflow=实例/业务声明，落实例仓。

## 3. 与其他概念的关系

- **Event**：触发入口；dispatch 表 {on, for, dispatch} 路由到 workflow（表序首行胜出）。
- **ConnectorOps / NodeExecuteOps**：执行承载（工具调用面/节点执行面）。
- **TaskScheme**：确定性步骤图（四层执行第三层），Workflow 编排其上。
- **WorkflowPlan**：批量执行计划实体（batch-judge 产出，fanout launcher 读源）。
- **Proposal**：审批双路入口之一；Workflow 无「跑完」终态，收敛失败走 Escalate。

## 4. 权威文档指针

- 概念（本篇）：定义/边界/契约。
- 具体规则与全文：`core_system_instance:runtime/workflow.md`（相位规则、内置 workflow 权威 YAML、模板、逐层询问、熔断闸、手动触发、修改路径三段式、反模式复盘）。
- 引擎运行时：`core_system_instance:runtime/workflow-runtime.md`（管线/编辑/展示/数据流/落地 agent）。
