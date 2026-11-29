---
name: devops-desc
docType: Desc
scope: devops
ownerRefs: [{kind: ServiceDesc, name: devops}]
---
# Desc — devops（第四域 scope-service / SRE 运维域）

## overview

devops 是 `core`/`business`/`shared` 之外的**第四域**，以 `systems/devops/` 作为域目录（目录即域，权威=[business-scope.md](../../concepts/business-scope.md) §2）。它在本域内自包含：scope-service、默认 workflow、规则、SRE 页面与指标，全部以 `scope: devops` / `labels.domain: devops` 归属。

- **身份**：`scope=devops` 本体即唯一 scope-service（`scopeRole: scope-agent`、`agentBinding: agent/devops-agent`），遵守一 scope 一 service 一 agent 的三条 lint（① 域前缀 ② 每 scope 至多一个 scope-service ③ 每 agent 至多绑一个 scope-service）。
- **职责**：把 SRE 运维的"发现—判定—处置—自愈—监控"闭环声明为可对账的文档与 workflow，不写执行代码、不新增执行机制。
- **权威设计**：[docs/devops-service-design.md](docs/devops-service-design.md)（定稿：第四域 / A+B 双路 / agent-judge scheme 详细化 / SRE 页面四区）；本文只落契约与边界，不复制正文。

## boundaries（是什么/不是什么）

**是**：
- 第四域的**约束/接缝层**：声明 scope-service 身份、两对接口、概念词表、六项指标与页面，供 core 按契约无硬编码接入；
- 内置 `builtin-devops-core`（`builtin-default`）的**声明宿主**：A 路（声明/配置/代码变更→proposal→复用 `core-system-developer-loop.yaml:94` 的 `approval-gate`）与 B 路（服务拉起/自愈→up→watch×3）并存，judge 交叉分支与回灌闭环（最多 N 轮，缺省 3）；
- SRE 监控页面的**数据契约**：四区（运行状态 / runtime / 异常告警 / 资源占用）取 `scope=devops` 的 MetricsInfo；
- 规则 `R-DEVOPS-1`（lint，checker=`devops-scope-gate`）的宿主。

**不是**：
- 不写 WorkService 实现代码、不绑具体厂商/实例（能力声明归本域，实现归实例层/ops）；
- 不新建执行机制：A/B 双路、judge、审批闸、watch、MetricsInfo 全部落在既有 Workflow 相位机 + gate + service + MetricsInfo + Apply 上；唯一扩展是 agent-judge 的 scheme 配置面与 LLM 输出 schema（设计 §2.2，属配置声明而非新机制）；
- 不另造状态机：`Status` 直接取 k8s phase（`Running/Pending/Failed/Unknown`），`ServiceStatus` 只是该相位的只读投影词形；
- 不修改 `core/scheme.yaml`（全局禁改）：域注册项随本 ServiceDesc 声明，需 scheme 落库的部分由主 agent 统一处理（见本文末"未决/交接"）；
- 不是 business 域的业务逻辑层，也不是 core 机制层；与二者仅通过 `scope-contract` 接缝交互。

## 契约面（contracts）

| 面 | 值 | 说明 |
|---|---|---|
| scope 身份 | `scope: devops`、`domains: [devops]`、`scopeRole: scope-agent` | 一 scope 一 service 一 agent；`agent/devops-agent` 双向唯一 |
| 默认 workflow | `builtin-devops-core` @ `builtin-default` | 内置默认；未来可换用户自建 deploy-service（同 scope 契约，换 Ref） |
| 接口 A | `scope-contract`（v1，`impl: ops`） | core 在册契约；ops 集 ⊇ `domain-resolve` / `concept-list` / `workflow-bind` / `rule-check`（见 `systems/builtin/self-recursive-core/interfaces/scope-contract.yaml`） |
| 接口 B | `sre-metrics`（v1，`impl: ops`） | SRE 指标查询/投影契约；Interface 注册项待主 agent 统一落库（见末节） |
| 概念 kinds | `ServiceStatus`、`ServiceMetric` | 业务层词形；`ServiceStatus` 投影 k8s phase，不另造状态机 |
| 指标六项 | `service-up`、`service-status`、`service-runtime`、`service-cpu`、`service-memory`、`service-abnormal` | 对应设计 §4 的 `service-up / status / runtime / cpu / memory / abnormal`，统一 `service-` 前缀词形；落 `MetricsInfo`（scheme.yaml:78） |
| 页面 | `devops-sre`（`kind: native`、`selfControlled: true`、`defaultOn: true`） | 安装 `builtin-deploy-service` 默认开启、可关；四区取上述六指标 |
| 规则 | `R-DEVOPS-1`（`type: lint`、`checker: devops-scope-gate`） | scope 归属/三 lint 的机读校验 |

## 与 scope.md 四层口径的一致性

四层归属（`Instance → System → Global → Builtin` 就近遮蔽，[scope.md](../../concepts/scope.md) §1–§2）不变；devops 只新增顶层域切面：

| 层 | devops 域内的落点 |
|---|---|
| Builtin | `builtin-devops-core` 的 `builtin-default` 层级 = core 出厂/起源标记，不是系统对象寻址键 |
| Global | Event（`inspection-hang` 等）/ Role / Provider / 底座 Workflow，devops 域只读投影 |
| System | `scope=devops` → `systems/devops/`，即本 scope-service 本体（`<system-name>` 层） |
| Instance | 用户 fork 后的 workflow 副本 / `stand-deploy-service` 模板实例，只改绑定值与审批档 |

`scope=devops` 是 System 层取值，与 `labels.domain=devops` 的顶层域切面正交叠加，不冲突。

## 未决/交接（本域不改，交主 agent）

- `sre-metrics@v1` Interface 尚无注册文件；`core/scheme.yaml` 亦未登记 `ServiceStatus`/`ServiceMetric` kind 与六项 metrics 词形（全局禁改，本域不自改）。
- `B/specs/scope-domains.md` 的域表由 S1 占用，需补第四域 devops 行（本 agent 不触碰 B 仓）。
- agent-judge scheme 扩展（`scheme.yaml:531`）、`inspection-hang` 事件 scope 改 devops、`builtin-devops-core` workflow 本体分别属其他批次；本域仅声明引用名。

## 验收条款

见 [goal.md](goal.md) `acceptance`；数据面判据见 [docs/sre-metrics.md](docs/sre-metrics.md)。
