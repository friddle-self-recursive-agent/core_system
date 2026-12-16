# Selector — 选择规则

| 项 | 值 |
|---|---|
| K8s 对照 | Service selector + LB 分流策略（声明式规则面，不是控制器） |
| 形态 | 对象：`global/selectors/<name>.yaml` 或 `systems/<s>/selectors/<name>.yaml` |
| 作用域 | Global / System（就近遮蔽，[scope.md](scope.md)） |
| 状态 | 定稿（终态制，rule/rule.md） |

## 1. 定义

Selector 回答 **"怎么挑"**：把候选清单变成"选中谁 + 下一个是谁"的**纯规则**。用户词形两句定性：「Selector 是筛选方式」「Selector 是选规则」。

三段式（用户词形「默认 type 来自 loadbalance。然后 filter 规则」由此定型）：

1. **filter（筛选）**——按 label/健康/trustLevel/tier 等条件裁剪候选；
2. **strategy（分流）**——在存活候选间排序：roundRobin（默认，来自 loadbalance）/leastBusy/random/weighted/latencyFirst/pin；
3. **fallback（降级）**——选中失败/池空时的下一步：下一个候选 → 次级池 → 按 tier 降档 → Ask/Escalate（逐层询问词形同 Template）。

**纯规则三不**：无状态（不持有候选、不记轮询游标在自身 spec）、不执行动作（执行者是消费方/Cored 内置 resolve 机制）、不做语义判断（"哪个模型更聪明"不归它——档位归 Provider）。游标/在途等运行时计数落 Pool.status（观测面），Selector 只读。

## 2. 边界

**是**：filter + strategy + fallback 的声明规则集；可命名、可复用、可被多个 Pool/消费方挂。

**不是**：

- 不是 Workflow（无触发源、无相位机）；
- 不是权限（选中成员当次进消费方权限面——P7 并集不变；Selector 不得放大权限）；
- 不是标签本身（label 只作 filter 的输入维度——scope.md 明确 label 无选择语义，语义在这条规则里）；
- 不是缓存（解析结果记录归消费方 SessionLog / Pool.status.lastPicked）。

## 3. 对象结构

```yaml
apiVersion: core/v1
kind: Selector
metadata:
  name: default                          # 出厂内置（Selector[Default]）
  scope: builtin
spec:
  target: any                            # 可服务的池类型（any|provider|serviceinstance|agent|connectorops）
  filter:                                # 与关系（全部条件同时满足）
    healthyOnly: true                    # 只看 Pool.status 健康成员（默认）
    matchLabels: {}                      # 成员/Pool 成员条目 label 子集匹配
    trustLevel: trusted                  # 仅 Provider 池：trusted|external（外部内容需 trustGate——provider.md 规则 9）
    tier: standard                       # 仅 Provider 池：low|standard|high（Provider.modelTiers 的键）
  strategy: roundRobin                   # 默认=roundRobin（通用简单 loadbalance 的默认 type）
  weights: from-pool                     # 权重来源：from-pool（members[].weight）| equal（忽略权重）
  fallback:                              # 按顺序尝试
  - next-member                          # 下一个候选（天然换资源重试）
  - {secondary-pool: pool/llm-backup}    # 次级池（可选）
  - {tier-down: 1}                       # 降档（仅 Provider 池；档位低一档）
  - ask                                  # 询问（headless 双工具：通知+审批；agent.md）
status: {}                               # 无状态规则对象
```

自定义示例（Workflow 选 Agent——按 domain 标签过滤、最少在途优先）：

```yaml
apiVersion: core/v1
kind: Selector
metadata: {name: least-busy-ci, scope: global}
spec:
  target: agent
  filter: {healthyOnly: true, matchLabels: {domain: ci}}
  strategy: leastBusy                    # 取 Pool.status.inflight 最小者
  weights: equal
  fallback: [next-member, ask]
```

## 4. 生命周期

登记（Apply；内置 default 随 Scheme 出厂）→ 被 Agent.selections / Workflow 节点 / 未来其他消费方引用 → 规则变更走 Apply（纯声明，非钥匙面，不需人审）→ 无引用告警 → 注销（确认无引用后删）。Selector 自身无运行态、无需缓存失效。

## 5. 与其他概念的关系

- **Pool**：Selector 的输入是 Pool 的候选集+观测位；两者成对引用 `{pool, selector}`——Pool 说"从哪选"，Selector 说"怎么选"。
- **Provider**：`tier` filter 引用 Provider.modelTiers 的档位键；"subProvider 为模型"经此传递（选中 Provider 后按档位取模型），Selector 不写模型名。
- **Agent**：`spec.selections` 挂 `{pool, selector, tier}`；选模型/选机器统一此通路。
- **Workflow**：`phases[].unit=agent` 节点可挂 `{pool, selector}` 从 Agent 池挑执行体（用户令：Workflow 也可以选择 Agent）。
- **Permission**：filter 的 `trustLevel`/scope 与权限系统同向收敛——Selector 只收窄不放大；选中成员并入消费方权限面（P7 并集）。
- **Event**：filter 全空（候选被裁剪光）时由消费方发 Event(warn)，Selector 自己不发（纯规则）。

## 6. 设计规则

1. **纯规则无状态**：Selector 的 spec 不含游标/在途/选中记录；同候选+同观测快照+同 request=同序结果（可离线重放）。
2. **默认缺省链**：消费方不写 selector → `selector/default`；不写 strategy → `roundRobin`；不写 filter → `healthyOnly: true`。即"默认 type 来自 loadbalance，然后 filter 规则"。
3. **权限不放大**：filter 只能裁剪 Pool 候选，不能捞入池外成员；池成员权限面 ⊆ 消费方应有面（P7）。
4. **词表闭合**：strategy 与 filter 字段注册进 Scheme；未知策略=注册闸拒绝（400），不静默退化成 fixed。
5. **固定机制（律四）**：pick 由 Cored resolve 机制解释（与 Ref.resolve 同一执行家族）；消费方不手写分流代码。
6. **request 约束只收不宽**：请求给 `tier: high` 只能从 filter 结果再裁剪；不允许把 trusted 请求放宽成 external。
7. **失败必留痕**：重试换候选/降档/Ask 的每一次选择记入消费方 SessionLog（"当时选了谁、为什么"可审计）；Pool.status.lastPicked 供即时读。

## 7. 可行性分析

| 风险 | 等级 | 说明 | 缓解 |
|---|---|---|---|
| filter 谓词失控 | ⚠️ 中 | 表达式越写越像编程语言 | 词表闭合（规则 4）+ 只与不或；复杂需求拆多 Selector |
| 分流与观测漂移 | ⚠️ 低 | 各自采数导致口径不一 | 观测唯一数据源=Pool.status（pool.md 规则 4） |
| sticky 亲和与分流冲突 | ⚠️ 低 | 粘滞破坏均衡 | 第一版不做 sticky；确有 cache 亲和需求再加独立词形 |
| 直选/池选双轨心智负担 | ⚠️ 低 | 两种写法并存 | 判据写死：固定资源=直选；要分流/换源/降级=池选 |

## 8. 待决问题

见 [open-questions.md#pool--selector](../open-questions.md#pool--selector)（filter 聚合视角、sticky 词形）。
