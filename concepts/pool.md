# Pool · 哪些成员可以相互替代

一个池把同类型、可用于同一目的的资源列成候选集合。声明保存成员引用、权重、标签和降级要求。健康状态和最近一次选择来自观察。把两类信息分开，可以暂时排除故障成员，也能保留它原来的配置。

## 落地示范 · 给复核工作准备两个模型账号

下面是 Provider 池的 spec 片段。两个账号都带 review 标签，A 的权重是 B 的两倍。

```yaml
type: provider
members:
  - {ref: Provider/global/a, weight: 2, labels: {purpose: review}}
  - {ref: Provider/global/b, weight: 1, labels: {purpose: review}}
fallback: empty
```

两者都健康时可按权重轮转。若 A 暂时不可用，按健康过滤后只剩 B。两者都不可用时选择函数会返回无候选，调用方再按实际接入的降级逻辑处理。仅凭成员列表无法断言有可用账号。

## 这两个账号怎样交给 Agent

在模型账号选择路径中，Agent 需要显式选用模型池。下列是 Agent 的 spec 片段，前提是两个账号都已在其可用范围内。

```yaml
defaultProvider: Provider/global/a
providers: [Provider/global/a, Provider/global/b]
selections:
  - purpose: model
    pool: Pool/global/review-models
    selector: Selector/global/review-models
```

这里的 model 表示“选择模型账号”。上面池成员标签里的 review 表示“供复核使用”。只修改池成员无法给 Agent 新增一份凭据。装配时还要检查账号的授权、模型配置、连接方式和有效版本。

## 异常成员怎样回到池里

真实调用失败只说明成员当下不可用。池停止向异常成员派发调用后，这个成员的观察不会再更新，即使额度窗口已经重置。实例在根 Scheme 的 `runtime.pool.statusCheckInterval` 声明巡检周期后，每轮复查到期的异常成员。巡检是池的通用能力：成员类型实现状态复查接口并按类型注册，巡检轮按接口调用；没有注册实现的成员类型照旧只随真实调用更新。复查成功，成员回到健康状态，随下次选择重新入池。未声明周期时不复查，观察只随真实调用更新。

```yaml
healthPolicy:
  unhealthyAfter: 30m
```

已禁用的成员和管理员手动标记为异常的成员不参加复查，手动决定保持有效。健康成员的观察只在陈旧后刷新，复查不改变权重和轮转顺序。网关要求会话或路由标识时，由 [Provider](provider.md) 声明复查附带的请求头。复查方式与消耗见[模型 Provider 说明](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/docs/model-providers.md)。

## 系统对照与职责边界

类似负载均衡器的后端集合。池告诉选择器有哪些成员，成员权重何时起作用取决于选择算法。这里还要区分资源类型，轮换 Provider 和切换 Agent 会产生不同的身份影响。

[Provider](provider.md) 保存具体账号配置，[Selector](selector.md) 给出过滤与选取方式。[Agent](agent.md) 的 selections 决定工作是否使用这个池。连接地址、密钥和模型参数保留在能力来源一侧。

[Pool 类型定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/setup/default_scheme.yaml#L302-L314) · [选择函数](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflow/nodepool.go) · [模型池装配](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/cmd/cored/model_pool.go) · [健康观察](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/providerhealth/status.go) · [状态复查接口](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/poolstatus/poolstatus.go) · [模型池示例](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/kinds/Pool.md) · [概念索引](README.md)
