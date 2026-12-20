---
name: devops-goal
docType: Goal
scope: devops
ownerRefs: [{kind: ServiceDesc, name: devops}]
---
# Goal — devops（第四域 scope-service）

## intent

给 core-system 增加第四个域 `devops`，把 SRE 运维的"发现—判定—处置—自愈—监控"闭环做成可声明、可审批、可对账的 scope-service：一 scope 一 service 一 agent，机制零新增（全部落在既有 Workflow 相位机 + gate + service + MetricsInfo + Apply 上），唯一扩展是 agent-judge 的 scheme 配置面与 LLM 输出 schema（配置声明，非执行机制）。权威设计=[docs/devops-service-design.md](docs/devops-service-design.md)。

前置依赖同设计 §6：宿主 core_system / common-business-system 基线同步、judge prompt 去硬编码与输出 schema 扩展、dedup 契约统一、10min 判据与重启丢会话修复同钟。

## acceptance（可验收条款）

- **A1. 域注册可见**：`corectl get ServiceDesc devops` 返回本 ServiceDesc；[ScopeSystem.md](../../concepts/ScopeSystem.md) §2 域表含 `devops/` 行（域即目录 `systems/devops/`）；控制台存在 devops profile，默认看 devops 域、shared 为只读投影，`view=all` 过渡可用。
- **A2. scope 身份唯一且可 lint**：`scopeRole: scope-agent` 与 `agentBinding: agent/devops-agent` 双向唯一；三条 lint（域前缀 / 每 scope 至多一 scope-service / 每 agent 至多绑一 scope-service）全部通过；`R-DEVOPS-1`（`type: lint`、`checker: devops-scope-gate`）可被机读指认。
- **A3. scheme 引用名一致、零双源**：`concepts.kinds` 的 `ServiceStatus`/`ServiceMetric` 与六项 `metrics`（`service-up`/`service-status`/`service-runtime`/`service-cpu`/`service-memory`/`service-abnormal`）在设计 §2/§4、[scope.md](../../concepts/scope.md) 四层口径与本文 [desc.md](desc.md) 三处同名同义；`pages` 含 `id: devops-sre`、`defaultOn: true`；不新建 `BusinessMetrics`、不另造状态机（`Status` 取 k8s phase）。
- **A4. A/B 双路与 judge 交叉成立**：`inspection-hang` 事件 scope=devops 并触发 `builtin-devops-core` 的 agent-judge（judge）；A 路 `proposal/worth_fixing → Planning → approval-gate → 开发 → 验收`，**不直接落库**，验收通过即收束 InSync（发版/收尾/观察已拆至 `Workflow/global/self-upgrade`——2026-12-17 用户裁决）；B 路 `up → watch` 连续 3 次全 ok → finish（watch 已随裁决迁 self-upgrade 链）；judge 可声明 `branches: [proposal, up]` 与 `order`，`maxParallel` 有界；不 ok 回灌 judge 形成闭环，最多 N 轮（缺省 3）后 Escalate。
- **A5. 宽限与 dedup 按契约**：以 cored ready 时刻起算 10min 内 session 未拉起不判异常，超时才交 judge；dedup 键为 `<workflow>:<reason>`（scheme.yaml:418），同因刷新不新建；run 号进 payload 列表。
- **A6. SRE 页面四区有数**：安装 `builtin-deploy-service` 后 `devops-sre` 默认可见且可关；四区（运行状态 / runtime / 异常告警 / 资源占用）各自绑定六指标并可指认数据来源；`/v1/metrics`、`/v1/metrics/query` 由空数组变为有 MetricsInfo 对象的数据面；`Status` 取 k8s phase（`Running/Pending/Failed/Unknown`）。
- **A7. 模板切换与 fork/rebind**：同 scope 可把默认 `builtin-deploy-service` 切到 `stand-deploy-service`（k8s/docker + 文档）；安装后 agent 主动询问 fork，并把绑定 rebind 到用户仓库。
- **A8. 对账与留痕**：Status/数据面/文档三态一致；dedup 按 A5 契约；judge 判定与审批闸全量留痕（100%），可被审计查询。

> 每项均可用数据或机读配置判定，无"凭感觉验收"；归属其他批次的落地项（scheme 注册、workflow 本体、前端面板、事件 scope）以 A3/A4/A6 为对接判据，本域只持有声明与验收口径。
