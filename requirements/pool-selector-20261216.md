# 原始要求存档：Pool/Selector 与消费方选择通路（2026-12-16 第六批）

> 编号 R17-x。本批记录 Pool/Selector 新概念设计的用户需求原文、裁决边界与判据；对象化载体=概念文档 `concepts/pool.md` + `concepts/selector.md`（同批落库）。
> 原则：原文口语不改写；本存档只补裁决与判据。
> 会话背景（非设计需求）：本 dsh 会话审批策略已改为 never ask（用户预授权自主推进，不再逐问）。

## R17.1 原文（2026-12-16）

> Pool和Selector
> Pool就是池子 Selector是选规则
> 还是 设计文档 Schme 实现
>
> 那这个是什么了。Pool是一个Ref Selector是筛选方式
> 其中用来干啥了
> Agent->直接选择Provider 模型
> 也可以 Agent-> Pool[设置为Type是Provider。subProvider为模型。]+Selector[Default](默认type来自loadbalance。然后filter规则)
>
> 另外Provider非常灵活。Provider本身是文档。现在运行时有状态
>
> 1. 这一套基础能实现一套通用简单的loadbalance规则
> 2. 另外这个至少是Agent 1. 能选择模型。2.能选择机器  以这个需求设计概念

同轮追加：

> Workflow也可以选择Agent

## R17.2 裁决：概念定位

- **Pool = 一类候选资源的声明式集合**（用户词形「Pool 就是池子」「Pool 是一个 Ref」）——借 Ref 的声明形态：说"要什么类型的候选"，不写地址在哪；成员=对象 ref 清单。
- **Selector = 筛选规则**（用户词形「Selector 是筛选方式」「Selector 是选规则」）——filter→strategy→fallback 纯规则；无状态、不持有候选、不执行动作。
- 两者都是文档（设计文档+scheme 实现，律一/律二）；运行时有状态的部分（健康/负载观测）回写 **Pool.status**，Selector 保持纯规则——"Provider 本身是文档。现在运行时有状态" 落为 Spec/Status 分工：声明面唯一，观测态由引擎回写 status。

## R17.3 裁决：默认通路（用户例句直译）

- **直选（现状保留）**：`Agent-> 直接选择 Provider/模型`——`spec.providers` 直挂 Provider ref，模型映射归 Provider 自身 `modelTiers/defaultModel`（provider.md 既有裁决），零改动。
- **池选（新增）**：`Agent-> Pool[type=Provider] + Selector[Default]`——`spec.selections = [{pool, selector}]`；selector 缺省 `default`（出厂内置：filter 只看 healthy + strategy 缺省 roundRobin，即用户词形「默认 type 来自 loadbalance。然后 filter 规则」）。「subProvider 为模型」= 池选解析到 Provider 成员后，具体模型仍由该 Provider 的 modelTiers/taskModelMapping 承载——池不写模型名。
- **双轨判据**：单一固定资源=直选；要分流/换源/降级=池选。selections 是叠加不是替换。

## R17.4 裁决：两条需求即设计目标

1. **通用简单 loadbalance**：Selector.strategy（roundRobin/leastBusy/weighted/latencyFirst…）在 Pool 成员间分流，观测数据唯一来源=Pool.status.observation（调用量自然观测+失败窗口摘除+半开回池）；fallback=按策略序取下一候选（重试天然换资源）。
2. **Agent 能选模型、能选机器**：选模型=type=Provider 池（模型档位在成员 Provider 内）；选机器=type=ServiceInstance 池（部署侧机器运行实例，R14.1 agent_pool 机器同源；Agent.spawn 的 machine-instance 落点）。spawn 子 agent 时从机器池取实例。

## R17.5 裁决：Workflow 也可以选择 Agent

- Workflow 的 unit=agent 节点在选择词形上与 Agent 同轨：既可直挂 `agent: ref`（现状），也可 `{pool, selector}` 从 Agent 池选执行 agent（如按 labels/负载/空闲选 headless agent）。
- 机制层正交：**消费方（Agent/Workflow/未来其他）× 成员类型（Provider/ServiceInstance/Agent/…已注册 kind）** 两维自由组合，不为组合新增概念。

## R17.6 落点（按三仓规则）

- 概念/定义 → core_system：`concepts/pool.md` + `concepts/selector.md`（核心基础概念，文档名小写开头，README 命名纪律）+ core/scheme.yaml 注册（律二）+ 本文存档。
- 实现形式与具体规则（观测周期数值、pick 执行器、控制台页面）→ core_system_instance（后续批次，本批不做）。
- 代码 → core_system_workservice（本批不做）。
