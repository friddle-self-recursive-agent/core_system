# Selector · 谁能入选，这一轮又该选谁

Selector 描述如何从候选集合选出一个成员。先筛掉不符合条件的对象，再用策略决定本轮结果。排查一次选择时，需要知道当时的池成员、健康状态、标签、次序、权重与轮次。仅凭最终选中的名称无法复现整个过程。

## 落地示范 · 两个健康账号按 2 比 1 轮转

沿用[候选池](pool.md)中按 A、B 排列的两个成员。以下为与模型账号路径兼容的 spec 片段。

```yaml
target: provider
filter:
  healthyOnly: true
  matchLabels: {purpose: review}
strategy: roundRobin
weights: from-pool
```

| 当时的输入 | 轮次 | 结果 |
| --- | --- | --- |
| A 权重 2，B 权重 1，都符合 | 0、1、2、3 | A、A、B、A |
| A 不健康，B 符合 | 任一轮 | B |
| A 不健康，B 标签不匹配 | 任一轮 | 无候选，交由调用方处理 |

可以按总权重 3 取轮次余数。0 和 1 落在 A 的区间，2 落在 B 的区间。候选发生变化时要重新计算区间。

## 为什么要核对消费方

通用 Scheme 列出了多种策略。节点的 SelectPoolMember 在缺少在途观测时，leastBusy 会退到轮转。模型账号调用点限制更严，只接受受支持的目标、健康与标签过滤、roundRobin 或 weighted 和池内权重。声明中出现一个策略名并不能证明所有调用点都实现了它。

## 系统对照与职责边界

[Kubernetes 标签选择器](https://kubernetes.io/docs/concepts/overview/working-with-objects/labels/) 用条件筛出一组对象。这里还要从集合中挑出一项。因此把 matchLabels 改得更精确会影响谁能参选，调整权重只改变入选后被选中的顺序。

[Pool](pool.md) 维护集合，[Provider](provider.md) 给出成员配置，[任务调度](task-scheduler.md) 决定哪些任务能开始。选择器不负责启动任务。

[Selector 类型定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/setup/default_scheme.yaml#L316-L327) · [节点选择实现](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflow/nodepool.go) · [模型账号限制](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/cmd/cored/model_pool.go) · [算法测试](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/workflow/nodepool_test.go) · [选择规则示例](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/kinds/Selector.md) · [概念索引](README.md)
