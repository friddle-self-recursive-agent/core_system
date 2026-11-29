---
name: devops-service-design
docType: WorkflowDesign
scope: devops
ownerRefs: [{kind: ServiceDesc, name: devops}]
tags: [domain:devops, workflow:sre, audit:20261129]
---
# devops 服务 + builtin-devops-core 完整设计（2026-11-29 用户裁决定稿）

> 状态：定稿（用户已过 PLAN：第四域 / A+B 双路 / agent-judge scheme 详细化 / builtin 页面默认开启 / 站模板可切 / 安装后询问 fork）。
> 权威：本文；机制对齐 `core_design/concepts/scope.md`（四层 scope）、`common_bussiness_system/specs/scope-domains.md`（域切面）、`core/scheme.yaml`（Workflow/agentJudge/approvalGate/MetricsInfo）。

## 1. 定位与域

- **devops = 第四域**，与 `core` / `business` / `shared` 并列（用户裁决，override 早前 system-scope 提议）。
- `scope: devops` 作为该域默认归属；`labels.domain: devops` 域切面。目录 `systems/devops/`（域即目录）。
- scope-service = `devops` 本体（`scopeRole: scope-agent`，绑 `agent/devops-agent`），一 scope 一 service 一 agent，沿用 `scope-domains.md` §2 三 lint。
- 控制台按域软隔离：`devops` profile 默认看 devops 域，shared 只读投影；`view=all` 过渡。

## 2. builtin-devops-core workflow

**层级**：`builtin-default`（core 出厂，immutableNodes 可配但不默认锁死）。

**入口**：`inspection-hang`（scope=devops）、`ServiceAbnormal`、`MetricThreshold`、`ReconcileTick`、`SrePageRequested`。

### 2.1 A/B 双路并存 + agent-judge 交叉分支（用户裁决「A 和 B 都要，judge 可以做分支进行交叉」）

```
                        ┌─ [proposal] → /proposal → core-system-developer-loop.approval-gate
event-bind(entryEvents) ─┤                                   ↓ (ApprovalGranted)
                        │                              Planning → developer-system → verify → deploy
                        └─ [up] → builtin agent 拉起服务
                                   ↓
                              [watch] ×3（连续 3 次全 ok → finish）
                                   ↓ 不 ok
                              重走 agent-judge（六重闸复核）→ 回 A 或 B
```

- A 路（声明/配置/代码变更）：`event-bind → agent-judge(分支=proposal) → /proposal → core-system-developer-loop 的 approval-gate → 后续 developer 链`。**提案必经审批闸，不直接落库**。
- B 路（服务拉起/自愈）：`event-bind → agent-judge(分支=up) → up（默认内置 agent 拉服务）→ watch`。
- **交叉**：judge 输出可同时含 proposal 与 up 两个分支（如「改配置+重启」），两路并行/串接由 judge 在输出里声明 `branches: [proposal, up]` 与 `order`。watch 失败回灌 judge，形成 `judge→up→watch→judge` 闭环，最多 N 轮后 Escalate（N 可配，缺省 3）。
- 复用现成闸：`core-system-developer-loop.yaml:94` 已有 `approval-gate`（AwaitingApproval，`ApprovalGranted→Planning`），`scheme.yaml:527` 有 `approvalGate` adapter（human/agent/auto + fallback），**无需新建审批节点**。
- `event-bind` 不是新 unit：`scheme.yaml:157` 的 unit 枚举只有 `connectops|agent|service|gate`，用节点 `entryEvents` + 首个 `gate` 控制节点表达，零新机制。

### 2.2 agent-judge scheme 详细化（用户裁决「scheme 做详细点，能配置详细点，然后做」）

现有 `scheme.yaml:526` 只有 `agentJudge: "{unit, llm, criteria, outputs:[worth_fixing,ignore]}"`，扩为：

```yaml
agentJudge:
  unit: agent|session (=agent)
  agentBinding: ?ref                     # 绑定专用 agent（缺省内置 ops_core_inner_agent）
  llm:
    provider: ?ref (=openai-default)
    model: ?string
    tier: low|standard|high (=high)
    prompt:
      system: !string                    # 可配置系统提示词（不再是硬编码字面量）
      userTemplate: ?string              # 输入模板（变量插值）
      ruleRefs: ?[]ref                   # 规则正文注入（如 rule/issue-judge）
      fewShot: ?[]{input,output}
  outputs: []{id, kind, to}              # 可扩展输出词形（不再固定两值）
    # id: worth_fixing|ignore|proposal|up|close|blacklist|bind|defer
    # to: 目标节点/终态（声明式路由）
  branches: ?{cross: bool (=true), maxParallel: int (=2), order: []string}
  criteria: ?string
  outputsLegacy: ?[worth_fixing, ignore] # 兼容旧 workflow
  attachments: ?[]{kind: DocumentDiff|Issue|Metric, field: string}
```

配套：
- `runner.go:136` 的硬编码 sys prompt 改为读取 `llm.prompt.system` + `ruleRefs` 注入（**解 #93/本设计前置**）；
- 输出 schema 从 `fix|defer` 扩到含 `proposal/up/close/blacklist/bind`，devops judge 与 issue-judge 共用这套扩展；
- 前端 workflow-config 增加 agent-judge 配置面板（绑 agent、模型、提示词、输出分支）。

## 3. inspection-hang 接入（scope=devops）

- `inspection-hang` 事件 scope 从 `global` 改为 `devops`，EventBind 指向 `builtin-devops-core` 的 agent-judge。
- **10min 宽限期**：以 cored ready（重启完成）时刻起算，10min 内 session 未拉起不判异常（避开正常拉起，防冲突）；超时仍未拉起 → judge 判分支 → 走 A/B。
- dedup 按 `<workflow>:<reason>`（scheme.yaml:418 契约），同因刷新不新建；run 号进 payload 列表（解 #88）。

## 4. SRE 监控页面（scope=devops metrics）

- `builtin-deploy-service` 安装时**默认开启页面导入**（用户裁决：builtin 默认页面开启），`defaultOn: true`，可关。
- 页面四区：运行状态 / runtime / 异常告警 / 资源占用；数据取 scope=devops 的 MetricsInfo（service-up / status / runtime / cpu / memory / abnormal）。
- `Status` 直接取 k8s phase（Running/Pending/Failed/Unknown），不另造状态机。
- 现有数据面已就位：`/v1/metrics`、`/v1/metrics/query`、`scheme.yaml:78 metricsInfo`；当前为空（`{"metrics":[],"total":0}`），建 MetricsInfo 对象即可，零新机制。

## 5. 模板与派生（与 #98 对齐）

- builtin 默认绑定 = `builtin-deploy-service`（页面默认开）。
- 未来可换用户自建 deploy-service（同 scope 契约，换 Ref）。
- 同 scope 安装可切 `stand-deploy-service` 模板（支持 k8s/docker + 文档）。
- 安装后 agent 主动询问 fork → 重新 bind 到用户自己仓库目录；细节已提 #98。

## 6. 前置依赖

1. **#93**：judge prompt 硬编码 + 输出 schema 只有 fix/defer —— 本设计 §2.2 一并解；
2. **#97**：宿主 core_design / common_bussiness_system 落后 GitHub main 一个提交、docs DB 无 business-scope —— 落库前先 fetch/pull + Apply 最新基线；
3. **#88**：Escalate dedup 契约不一致 —— §3 已按 `<workflow>:<reason>` 设计；
4. **#90/#82**：batch 252 挂死根因（重启丢 service 会话 + 缺 lazy 恢复）—— 与 §3 的 10min 判据同一时钟，需一致。

## 7. 落地阶段与验收

| 阶段 | 内容 | 验收 |
|---|---|---|
| P0 | #97 宿主同步 + #93 judge schema 扩展 | core_design 与 GitHub main 一致；outputs 含 proposal/up/close/blacklist |
| P1 | devops 域/scope/scope-service 注册（system.yaml 本文） | `corectl get ServiceDesc devops` 可见；控制台 devops profile |
| P2 | builtin-devops-core A/B 双路 + judge 交叉 | inspection-hang 触发 judge；proposal 进 approval-gate；up→watch 三连判 |
| P3 | SRE 页面 + MetricsInfo | 安装 builtin-deploy-service 后页面默认可见，四区有数 |
| P4 | stand 模板切换 + fork/rebind（#98） | 同 scope 切模板；安装后 agent 询问 fork 并 rebind |
| P5 | 漂移/去重/审批留痕对账 | 三态一致；dedup 按契约；判定留痕 100% |

## 8. 可行性结论

全部落在既有机制（Workflow 相位机 + gate + service + MetricsInfo + Apply + 审批闸）上，**唯一需要扩的是 agent-judge 的 scheme 配置面与 LLM 输出 schema**（本设计 §2.2），属于配置/声明扩展而非新执行机制；风险集中在「judge 交叉分支的幂等与回灌防环」——用 `maxParallel`、`maxRounds`、history 去重锚控制。
