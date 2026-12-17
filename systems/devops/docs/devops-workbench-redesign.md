---
name: devops-workbench-redesign
docType: CodeDesign
scope: devops
ownerRefs: [{kind: ServiceDesc, name: devops}]
tags: [domain:devops, page:devops-sre, redesign:20261204]
---
# devops 工作台重设计（2026-12-04 用户令：按个人用的维度）

> 定位：`devops` 是**服务器与服务状态的监控面**，不是审批流水面。本文定页面结构与
> 「巡检→处置→自愈」三条流程；页面已落地（`web/src/screens/devops-sre.js` +
> `devops-sre-health.js`），流程部分待审批后物化。

## 1. 为什么要重设计（旧四区的实拍问题）

| 旧区 | 问题 |
|---|---|
| 运行状态总览 | 「服务在线 1 / 服务相位 1」两个常数并列——常数不是状态 |
| runtime | 只有一行「已运行时长 0 最新值」，独占整卡高度 |
| 异常告警 | 铺的是全局审批/升级事件流水（ApprovalNeeded / Escalate），不是服务异常 |
| 资源占用 | 「本机 CPU 24.7%」与「CPU 占用 1589999.17 均值」并列，两套数打架 |

根因两条：① 页面按「六指标四区」声明拼装，而不是按「一个人打开这一页想知道什么」；
② 数据面（`service-*`）由 cored 自观测探针产生，语义是"cored 自己"，却被当成"服务器与服务"。

## 2. 页面结构（已实现）

一屏三问 → 五块：

| 块 | 回答 | 数据面 |
|---|---|---|
| ① 体检条 | 现在到底有没有事 | 由 ②③④ + verifyGate 合成，结论四级（一切正常 / N 项需处置 / N 项危急 / 无法判定） |
| ② 这台机器 | 机器本身还好吗 | `GET /v1/host-metrics`（CPU/内存/**磁盘**/网络/负载/运行时长，10s 刷新） |
| ③ 运行面 | 它跑的东西有没有事 | `runs/summary` + `runs?source=store&limit=200`（在跑/挂起/失败 + 近期失败按 workflow 归组） |
| ④ 需处置 | 我该动哪一下 | `events?level=error&limit=20`（error/fatal，本地时刻；空≠没异常） |
| ⑤ 服务自报 | cored 自己怎么样 | `metrics/query × 6`（service-up/status/runtime/cpu/memory/abnormal，带单位与口径） |

判定阈值单一真源：`web/src/screens/devops-sre-health.js` 的 `THRESHOLDS`
（磁盘 ≥85 危/≥75 警、内存 ≥90 危/≥80 警、load1>核数×1.5 警、verify gate 关=警、
有 error 事件=警、近期有失败 run=警）。读数全缺=「无法判定」，**不许显示一切正常**。

⑤ 的口径说明必须展示：第三方服务（容器/k8s/中间件）在接上指标生产者之前不会出现——
**空不是正常，是没接**。

## 3. 流程重设计：从「A/B 双路 + judge」压成三条个人可跑的流程

### 3.1 现状盘点（为什么不能沿用）

`builtin-devops-core` 声明了 5 个入口事件（inspection-hang / ServiceAbnormal /
MetricThreshold / ReconcileTick / SrePageRequested）、judge 分叉、A/B 双路、回灌 maxRounds=3。
实际：入口事件没有生产者，judge 无输入，整条链空运行；真正每天在跑的是
`core-system-developer-loop`（自递归开发循环）。对个人使用者，这张图的成本远大于收益。

### 3.2 三条流程（建议新默认）

| 流程 | 触发 | 做什么 | 副作用 |
|---|---|---|---|
| `devops-patrol`（巡检，新） | `ReconcileTick` 每 5 分钟 | 读 host-metrics + runs summary，按 §2 阈值判定；越线才产事件 `MetricThreshold`（scope=devops，dedup=`<metric>:<window>`）或 `ServiceAbnormal` | **零**（只读 + 发事件） |
| `devops-respond`（处置，新） | `ServiceAbnormal` / `MetricThreshold` / `inspection-hang` | 分类：磁盘→「清理清单提案」；失败 run 多→「失败归因提案」；cored 不在→只告警（进程都没了，workflow 也跑不了） | 诊断只读；**危险动作（删/重启/改配置）必过审批闸** |
| `inspection-hang` 自愈（保留） | 会话未启动（grace 10m） | 启动 → watch×3 全 ok 则收口 | 仅启动会话 |

### 3.3 页面 ↔ 事件 ↔ 流程 映射

| 页面位置 | 数据来源 | 由谁产出 |
|---|---|---|
| ② 这台机器 | host-metrics | `builtin-deploy-metric`（直接采样，不经 workflow） |
| ③ 运行面 | runs summary/window | 引擎运行账（只读聚合） |
| ④ 需处置 | events level≥error | `devops-patrol` 越线 + 引擎 Escalate + `devops-respond` 结论 |
| ① 体检条 | 上四者合成 | 前端 `healthChecks`（阈值同源） |

### 3.4 与既有声明的关系

- `builtin-devops-core` 降为 **legacy**（不默认开启；保留声明供追溯，A/B 双路与 judge 分叉
  在个人部署里不再作为默认路径）。
- **双流拆分（终态口径，workflow.md §9e 同账）**：研发流归 **develop 域**
  （`builtin-developer-core` / `dev-delivery`），运维流归 **devops 域**
  （`devops-patrol` / `devops-respond` / `inspection-hang` 自愈）——本文档 §2/§3 的三流程
  即运维流的全部；devops 域不承载研发段。
- 新流程只把「事件」当接口：巡检只产事件，处置只消费事件，页面只读事件与运行账——
  三者零耦合，任一环节缺席页面仍诚实（空态说明"没接"而不是"正常"）。

## 4. 验收（可机读）

1. `devops-sre` 五块顺序固定，旧四区形态零残留（`服务在线 1|服务相位 1|已运行时长 0 最新值`）。
2. 阈值只在 `THRESHOLDS` 一处；页面与测试同读。
3. 读数全缺 → 结论「无法判定」；单块读失败只影响本块，不拖垮整页。
4. `devops-patrol` 每 5 分钟一拍，产物只有事件（`/v1/events?scope=devops` 可查），零写面。
5. `devops-respond` 的提案进审批页；危险动作无批准不执行（审批闸 fail-closed）。
6. ⑤ 自报区每项带单位与口径，非 k8s phase 形态显示「未上报」，不谎称相位。

## 5. 工作台首页（2026-12-04 补充：与主首页一致 = Chat + 能干啥）

路由 `#/devops-home`（`pages.devops-home`），版型与 sys 首页同构，差别只有两处：

| 差异 | 做法 |
|---|---|
| 会话身份 | 建会话时带 `{agent: devops-core-agent, scope: devops}`——**scheme 调用**，不是无约束闲聊 |
| 入口卡 | devops 域四个面：这台机器（devops-sre）/ 工作流运行 / LLM 指标 / usage 追踪 |

页面结构：体检条（结论先说，与 §2 同源阈值）→ 大 composer（示例问题取 Agent 的 `defaultTasks`）
→ 知识内核条（流程/规则/文档/事件域各几个 + 流程名）→ 能干啥四卡。

### 5.1 知识内核（注入什么、从哪来）

`Agent/global/devops-core-agent` 是唯一真源，cored 在建会话时按声明装配并注入 **system 段**
（不进用户可见转录）：

| 声明字段 | 注入内容 | 目的 |
|---|---|---|
| `globalRuleRefs` | `rule/rule_eng`、`rule/rule_ux`、`rule/rule_ctx` | 回答守本仓规则，不是通用闲聊 |
| `refs`（`Workflow/…`） | `builtin-devops-core`、`devops-patrol` | 涉处置时按域内流程走，不现编流程 |
| `refs`（其余） | 工作台重设计、SRE 指标契约 | 页面与指标口径的唯一真源 |
| `docsPolicy.read` | `devops/**` | **为了做区分**：默认只把 devops 当上下文 |
| `eventScopes` | `devops` | 只消费本域事件，不接管全局审批流水 |

「不限死」= `docsPolicy.onDemand: true`：域外文档不禁，而是按需检索，不开场灌满上下文。
声明缺席/解析失败/锚全空 → 会话照建，但 `Knowledge.Error` 与页面「知识内核未接入/为空」显式提示，
**不假装已注入**。

### 5.2 已知口径

- 会话持久化在会话 JSON 里（`Session.Knowledge`），页面刷新后仍显示同一份注入账。
- 首页不静态 import 页面模块：`DEVOPS_HOME_ROUTE` 常量放 `devops-sre-status.js`，
  否则整页依赖会被拖进 entry 包，破首屏体积预算（实测踩过）。
