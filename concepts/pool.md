# Pool — 候选资源池

| 项 | 值 |
|---|---|
| K8s 对照 | Service + EndpointSlice（逻辑名对应一组可互换候选） |
| 形态 | 对象：`global/pools/<name>.yaml` 或 `systems/<s>/pools/<name>.yaml` |
| 作用域 | Global / System（就近遮蔽，[scope.md](scope.md)） |
| 状态 | 定稿（终态制，rule/rule.md） |

## 1. 定义

Pool 回答 **"从哪儿选"**：一类可互换候选资源的声明式集合。它本身不干活也不挑——挑选是 [Selector](selector.md) 的事；它只声明三件事：**候选是谁、成员怎么进、出了事怎样降级**。

用户形态两句定性：

- **Pool 就是池子**——同类资源的命名集合；
- **Pool 是一个 Ref**——与 [ref.md](ref.md) 同构：声明"要什么类型的候选"，地址、模型、凭据一律不写在 spec 里；成员是对象 ref，解析结果由 owning 面回写 status。

**运行时有状态**：Provider 本身是纯声明文档，但"现在哪个成员健康、在途多少、上次成功是谁"是运行态——这份状态归 Pool.status（Spec/Status 分工：声明面唯一，观测由引擎回写），Selector 据此分流。Pool 不复制成员 spec，不成为第二真相源。

## 2. 边界

**是**：同类候选的 ref 清单 + 健康观测锚 + 降级策略。

**不是**：

- 不是负载均衡器（分流策略住 Selector，Pool 侧禁止隐藏排序/过滤）；
- 不是 Provider 的替代（成员直指对象 ref，不复制账号/模型配置——[provider.md](provider.md)）；
- 不是机器连接池/进程池（那是代码侧实现；这里是声明面）；
- 不是标签选择器（label 无选择语义——[scope.md](scope.md) 边界；筛选归 Selector）；
- 不写物理地址/模型名（同 Ref 规则 1——地址是解析结果，不是声明）。

## 3. 对象结构

LLM 池（用户例句 `Pool[type=Provider]`——成员是 Provider，模型档位在成员自己身上）：

```yaml
apiVersion: core/v1
kind: Pool
metadata:
  name: llm-pool
  scope: global
  labels: {domain: llm}
  ownerRefs: [{kind: Agent, name: root-agent}]
spec:
  type: Provider                         # 成员对象 kind（Provider|ServiceInstance|Agent|ConnectorOps，必须已注册）
  members:                               # 候选清单——kind 必须 = type；subProvider（模型）不在此写
  - {ref: provider/llm-main,  weight: 60}
  - {ref: provider/llm-backup, weight: 40}
  healthPolicy:                          # 观测驱动出池（观测数据唯一权威）
    probe: call-result                   # call-result=调用结果自然观测 | connector-probe=OpsConnector Probe 探活
    unhealthyAfter: 3m                   # 连续失败/探活超时的摘除窗口
    minHealthy: 1                        # 健康成员数低于此值必发 Event(warn)，不静默
  fallback: last-known                   # 全员不健康：last-known（用上次成功成员）| empty（拒绝并 Event(error)）
status:                                  # 引擎回写（运行时状态；运行态非文档导出面）
  observedAt: 2026-12-17T00:00:00Z
  members:
  - {ref: provider/llm-main,  healthy: true,  inflight: 2, lastError: ""}
  - {ref: provider/llm-backup, healthy: false, inflight: 0, lastError: "429 rate limited"}
  lastPicked: provider/llm-main
```

机器池（Agent 选机器；成员=部署侧机器运行实例，与 R14.1 `agent_pool` 机器同源）：

```yaml
apiVersion: core/v1
kind: Pool
metadata: {name: machine-pool, scope: global}
spec:
  type: ServiceInstance                  # 机器运行实例的声明引用；真实地址归部署侧（provider.md 规则 6）
  members:
  - {ref: systems/agent-pool/instances/agent-pool-01, weight: 1, labels: {zone: inner}}
  - {ref: systems/agent-pool/instances/agent-pool-02, weight: 1, labels: {zone: inner}}
  healthPolicy: {probe: connector-probe, unhealthyAfter: 5m, minHealthy: 1}
  fallback: empty
```

Agent 池（Workflow 选 Agent——用户令「Workflow 也可以选择 Agent」）：

```yaml
apiVersion: core/v1
kind: Pool
metadata: {name: repair-agents, scope: global}
spec:
  type: Agent
  members:
  - {ref: agent/ci-repair-agent, labels: {domain: ci}}
  - {ref: agent/ops-repair-agent, labels: {domain: ops}}
  healthPolicy: {probe: call-result, unhealthyAfter: 10m, minHealthy: 1}
  fallback: empty
```

## 4. 生命周期

登记（Apply；成员含 Provider=钥匙暴露面变化，走人审）→ 被 selections / workflow 节点引用 → 引擎周期观测回写 status.members → 成员持续失败：摘除（半开探活可自动回池）→ 健康成员低于 minHealthy：Event(warn) 给 owner → 全员不健康按 fallback 降级 → 无引用 Pool 告警 → 确认无引用后注销。

## 5. 与其他概念的关系

- **Ref**：Pool 是"要什么类型候选"的声明（同构）；成员本身就是对象 ref；Pool 自己可被 `pool/<name>` 引用。
- **Selector**：消费方 `Pool + Selector` 成对出现；Selector 的候选输入 = `pool.type` 同 kind 成员（带观测位；healthy 裁剪是 Selector 默认 filter）。
- **Provider**：`type=Provider` 时，模型分档（`modelTiers`/`defaultModel`）留在成员 Provider 内——用户形态「subProvider 为模型」由此兑现，池本身不写模型名。
- **Agent**：`spec.selections` 挂池（选模型/机器）；子 agent `spawn: machine-instance` 的机器来自 `type=ServiceInstance` 池。直选 `providers` 保留两轨并存。
- **Workflow**：节点 `unit=agent` 可 `{pool, selector}` 从 Agent 池挑执行体；与 Agent 用法同机制（用户令 R17.5）。
- **Event / 观测**：`healthPolicy` 阈值触发 Event；观测数据是运行态（随 SessionLog 留痕"当时选了谁"），不进声明面。

## 6. 设计规则

1. **一池一类型**：`members[].ref` 指向的 kind 必须等于 `spec.type`，混型=Scheme 校验拒绝；类型必须是已注册 kind。
2. **spec 不写物理地址/模型名/凭据**：地址是解析结果（Ref 规则），模型是 Provider 内部档位（provider.md），凭据只在 Provider.auth.secret 引用式取值。
3. **Pool 不挑**：选择语义（过滤/排序/权重结算）只住 Selector；Pool 侧的 members.weight 是静态先验，不是运行时排序器。
4. **status 只由引擎回写**：观测/在途/上次选中是运行态事实，消费方不得Apply；导出面不出真实地址/凭据（R-PUB-1）。
5. **不静默**：健康成员数低于 minHealthy 必发 Event；全员不健康按 fallback 明确降级，不假装正常。
6. **摘除可恢复**：不健康只是窗口内摘除；probe 恢复后半开回池，不永久拉黑。
7. **就近遮蔽**：Pool 名字按 Instance→System→Global 解析；子域覆盖同名池只能是更受限候选集（Scope 规则 2）。

## 7. 可行性分析

| 风险 | 等级 | 说明 | 缓解 |
|---|---|---|---|
| 观测开销 | ⚠️ 低 | 每请求探活不划算 | 默认 call-result 自然观测；probe 仅周期+窗口 |
| 空池/全不健康 | ⚠️ 中 | 消费方拿不到资源 | fallback 双档 + minHealthy Event + owner 可见 |
| 与 Provider 职责混淆 | ⚠️ 中 | 把模型名写进池成员 | 规则 2 锁死：池=候选，模型=Provider 内部 |
| 成员膨胀 | ⚠️ 低 | 池越挂越多 | 命名规范 `<type>-<用途>` + 无引用告警 |

**结论：可行。纯声明+回写状态的两面结构，与 Ref/Provider 同构，零新机制。**

## 8. 待决问题

见 [open-questions.md#pool--selector](../open-questions.md#pool--selector)（观测周期数值、聚合视角）。
