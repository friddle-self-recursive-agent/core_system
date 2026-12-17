# 标准 Workflow 设计规范（template —— 设计新 workflow 时复制本模板起步）

> 依据：core_system_instance:runtime/workflow.md（执行单元三型+判断分叉+自动审批+派发 join）、workflow 引擎运行状态闭合集（workservice internal/workflow）、当前口径（plan session / 子 workflow 引用 / 内置对齐）。
> 权威形态存放：`core_system_instance/examples/workflows/<name>.yaml`；实例化=apply 到 docsRoot。**全部为文档配置，不含 builtin 代码**。

## 0. 什么时候写 Workflow（vs WorkflowDesign）

| 你要做的事 | 载体 |
|---|---|
| 可执行编排（引擎按它跑 run） | **Workflow 对象**（本模板） |
| 给人看的功能流设计（不可执行） | WorkflowDesign docType 文档（service 侧） |

## 1. 引擎运行状态对齐（设计前必读）

**run 状态闭合集**（六值，不得发明新词）：`triggered | running | suspended | converged | failed | canceled`

**相位词闭合集**（builtin 九相位，对象可自声明但建议复用）：
`Idle → Analyzing → Planning → AwaitingApproval → Executing → Verifying → Deploying → Reporting`（+ 侧轨终态 `Failed`——状态词不是相位词，不进相位链）

**挂起原因（suspendWhy，设计节点时知道 run 会停在哪）**：

| suspendWhy | 停在 | 恢复信号 |
|---|---|---|
| （缺省形态） | AwaitingApproval 人工审批闸 | ApprovalGranted / ApprovalRejected 事件 |
| `self-approve` | mode=agent 自动审批实际判决中 | ApprovalVerdictDone（判决续行/终态/回退人审） |
| `service` | unit=service 节点执行 session 进行中 | ServiceSessionCompleted（心跳终结） |
| `connectops` | unit=connectops 节点 op 调用中 | 进程内回执（connectops-resume / connectops-error） |
<<<<<<< HEAD
| `deployment-agent` | executor=inner 轻量 agent 判定中 | InnerDone（inner-resume 轨迹行） |
=======
| `inner-agent` | executor=inner 轻量 agent 判定中 | InnerDone（inner-resume 轨迹行） |
>>>>>>> origin/docs/memory-insertion-334-335
| （fanout） | unit=workflow 派发节点 | 全部子 run 终态→fanout-complete |

**设计红线**：相位流转 ≠ 执行完成——每个执行节点必须有真实载体（session/commit/回帖），`sessionId` 空运行推进=实现缺陷（runs 41-43 空运行实证）。

## 2. 执行单元形态（节点 unit 四型 + executor）

| unit | 语义 | 关键字段 | 执行通路 |
|---|---|---|---|
| `connectops` | 连接器 op 调用（发布/推送/审计/回帖） | `connector` + `op` + `params` | ops 桥：注册表 Invoke→回执续行 |
| `agent` | 判断/汇总执行单元（点进即配 LLM） | `op` + `provider` + `modelTier` + `executor: dsh\|inner` | dsh=重型真 session；inner=内置轻量 LLM（低智商润滑剂，零启动） |
| `service` | 调目标系统（内部用该系统自己的 agent 执行） | `service` + `op` + `contextPassing` + `permissionRole` | session 启动：挂起→拉会话→心跳终结续行 |
| `workflow` | 子流程：fanout 派发 **或** 内联引用 | `fanout: {from, key}` 或 `workflow: <name>` + `entryNode` + `join` | fanoutBridge / 嵌套 run（parentRun 锚+join） |
| `gate` | 控制节点（非执行单元）：审批闸等 | `op: approval-check` + approval 声明 | 闸锚挂起→批准/驳回信号 |

**plan session 入模板**：执行链在动手改代码前声明 **plan session 节点**——`{unit: agent, op: plan-design, executor: dsh, outputs: [PlanDoc, ImplDoc]}`：apply 后先出 PlanDoc+设计文档且 run 视图可见（对话过程+产物原文双下钻）。

## 3. 迁移表声明规范（transitions）

1. **advance 默认边**：与 advance 边共存的其他边=判断边（`on: <判断词>`，如 `release`/`skip-release`/`retry-develop`/`defer`/`ignore`/`worth_fixing`）；
2. **判断词回流三通路**：①service 会话结论末行 `[decision:词]` ②connectops op result JSON `decision` 字段 ③注入面 `POST /v1/events` `decision` 字段。resume 查表命中即沿判断边走，未命中机械 advance 兜底；
3. **entry 边**：入口边写 `on: "entry:<EventType>"`，from 恒=首相位 `Idle`（表行 from 写其他相位查不中）；
4. **闭环完整性**：每个声明相位必须有出边（advance 或判断边）或**有意收束**（序列尾=converged；注释说明「无 advance 行=有意」）；
5. **审批边**：AwaitingApproval 相位自动物化 `ApprovalGranted→后继` / `ApprovalRejected→Failed`（MaterializeTransitions），声明面不必手写；
6. **引用循环禁止**：A 引 B、B 引 A=Apply 拒绝（scheme 准入静态检查）。

## 4. YAML 权威骨架（复制后逐段填）

```yaml
apiVersion: core/v1
kind: Workflow
metadata:
  name: <kebab-case-name>          # 与实例化对象同名
  scope: global
  labels:
    core/origin: custom            # builtin 面写 builtin
spec:
  enabled: false                   # 出厂关断起步；实例按需 apply 翻 true（disabled 计数可见）
  immutableNodes: false            # 节点可加删（draft→apply）
  undeletable: false
  connector: connector-ops/<name>
  services:
    involved: [<ServiceDesc-ref>...]   # 本流程涉及系统
    mode: act
  llm:
    provider: openai-default
    model: reasoning-tier
    tier: high
    nodeMapping:                    # 逐节点智商分档（low=flash/standard=standard/high=reasoning）
      <node-name>: {tier: low, model: "flash-tier"}
  globalRuleRefs: [rule/rule_eng, rule/rule_doc]   # 按需挂 global 规则族
  triggers:                         # 事件源（类型+等级+定时兜底）
    events: {types: [<EventType>], minLevel: info}
    timer: {enabled: true, interval: 1h, resync: 1h}
  logSource:                        # 节点1：监听+收集（collector 缺失=autoDevelopOnMissing 拉开发任务）
    events: [<EventType>]
    minLevel: warn
    collector:
      connector: connectops-log-collector
      op: collect-logs
      autoDevelopOnMissing: true
  entryPoints:                      # 多入口（事件即时+定时全量）
    - {node: <first-node>, phase: Idle, enabled: true, events: [<EventType>], description: "入口说明"}
  ingest:
    dedup: {window: 10m}
  approval:                         # 自动审批缺省（builtin 四件 mode: agent）
    mode: agent                     # agent=LLM 按 autoCriteria 实际判决；human=人工闸
    autoCriteria: "<批准判据一句话：什么情况自动批、什么情况转人工>"
    maxRiskLevel: low               # 超险回退人工
  systemBindings:                   # 研发/发布系统绑定（default|install|import 逐层询问）
    developerSystem:
      service: developer-system
      resolution: default
      connector: connectops-developer
      op: develop
      permissionRole: role/<x>      # 权限随文档授予（P7）
      conventions: {branchPrefix: "agent/", worktreeDir: "worktrees/<repo>/<slug>", tmpDir: "tmp/", maxFileLines: 800}
    deploySystem:
      service: deploy-system
      resolution: default
      connector: connectops-deploy
      op: release
  verification:                     # 验收：code-audit 审计+CI 绿
    mode: both
    connector: connectops-code-audit
    op: audit
    onFail: retry-develop           # 重修循环（配 maxAttempts 刹上限）
    conditions:
      - {id: lint-rules, kind: code, title: "规则审核", command: "connectops-code-audit/audit", required: true}
  phases:                           # 节点表（相位词=落点锚；形态见 §2）
    - {name: <node>, phase: <Phase>, title: "<N. 人话一步>", unit: connectops, connector: <ref>, op: <op>, params: {}, provider: openai-default, modelTier: low}
    # …+ plan-design 节点（执行前）+ verify 节点 + service 节点（contextPassing 必传上一轮上下文）
  transitions:                      # 迁移表（§3 规范）
    - {from: Idle, on: advance, to: <next>}
    # 判断边示例：- {from: Verifying, on: release, to: Deploying} / on: retry-develop → Executing
  onEscalate: {action: pause, notify: bind-role}
  onFailed:
    backoff: 30s*2^n
    maxAttempts: 3                  # 循环/重试上限——防死循环（含 retry-develop 重修环）
    rollbackPolicy: by-step
    escalate: {to: root, notify: bind-role}
  trustGate:                        # 外部内容检验门（github 等外部系统必开）
    {enabled: true, mode: code, verifierRef: "connectops-code-audit/verify-external", onReject: ask}
  brakes:                           # 刹车三件套（可收紧不可关闭）
    {cooldown: 5m, maxMutationsPerTick: 8, avoidRepeatFix: true}
  regression:                       # 回归收尾
    {statusWriteback: true, bugDocPolicy: invalidate, targetPhaseOnConverge: InSync, postActions: [...]}
```

## 5. 设计检查清单（apply 前逐条过，机械可查）

- [ ] 每个执行节点有真实载体（session/op 调用/commit），无「纯查表空运行」节点
- [ ] 迁移表闭环：每相位有出边或注释声明有意收束；entry 行 from=Idle
- [ ] 判断词有回流通路（service 决策标记/op decision 字段/注入面至少其一）
- [ ] verify 节点挂 connectops-code-audit；onFail 的重修环配 maxAttempts 上限（防死循环）
- [ ] 外部系统节点有 trustGate；onFailed 有 backoff+上限+escalate
- [ ] approval.mode=agent 时 autoCriteria 一句话可判；maxRiskLevel 声明
- [ ] 执行链含 plan-design 节点（apply 后先 plan+设计文档，可见可下钻）
- [ ] unit=service 节点带 contextPassing（上一轮详细上下文字段清单）与 permissionRole
- [ ] 子 workflow 引用无环；fanout 节点声明 join 语义
- [ ] enabled=false 出厂关断起步；llm.nodeMapping 按智商分档（低智商环节 inner/low 档）

## 6. 反模式清单（出现即打回）

| 反模式 | 后果 |
|---|---|
| 相位链九相位 converged 但 sessionId 全空 | 相位机空运行，零真实执行（#5 实证） |
| mode=agent 声明了但引擎不接判决 | 85 run 挂 AwaitingApproval 无人批（#4 实证） |
| Failed 渲染成相位链节点 | 状态词谎称相位词（#25） |
| workflow 直挂 chat agent | 默认 workflow 只落 headless（拒绑校验） |
| retry 边声明了、发射方不存在 | 声明面在、通路死（#39） |
| 每 fix 必打 tag 发版 | 判断分叉口径：默认 advance=跳过发版，批完成才 release |
| 手填现状数字进文档 | R-BIZ-2：现状只许从流水推导 |
