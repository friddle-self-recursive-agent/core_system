# ServiceInstance · 怎样证明一项承诺在某处成立

实例把系统的共同声明落到一次具体实现。它关联执行者、实施说明、验证资料和度量来源，让控制面能针对某一个对象比较目标和观察结果。实例可以独立升级、失败、修复或重新验收。

## 落地示范 · 同一条发布规则，两个验收结果

设 canary 和 stable 都引用发布系统的要求。canary 已经提供恢复报告，stable 只能查到发布日志。先把差距定位在 stable，保留 canary 已有证据。下面按出厂定义展示 stable 的对象片段。注意 v1 的实现关联放在 fields，观察结果放在 status。

```yaml
spec: {}
fields:
  agentRefs: [agent/deploy-exec]
  docs: {impl: ref/stable-impl, verify: ref/stable-verify}
status:
  observedGeneration: 4
  phase: Drifting
  drift: {summary: 缺少本版恢复报告, reportRef: ref/stable-drift}
```

若目标已到第 5 代，第 4 代报告只能解释旧状态。补齐证据后，应核对检查对象、版本与结果，再更新观察记录。工作流已经结束，也可能仍然缺这份报告。

## 系统对照与职责边界

可类比 [Kubernetes 中的期望与观察](https://kubernetes.io/docs/concepts/overview/working-with-objects/kubernetes-objects/)。这里一份系统声明可关联多个实例，实例还要指向实现与验证文档。InSync、Drifting、Remediating、Failed、Escalated 描述实例对齐情况，与某次 Run 的相位分开记录。

[ServiceDesc](servicedesc.md) 维护共同意图，[Workflow](workflow.md) 决定何时复查或修复，[VerifyReport](VerifyReport.md) 给出检查明细。实例自己的失败不能降低验收标准。

[ServiceInstance 类型定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/setup/default_scheme.yaml#L90-L103) · [实例示例](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/kinds/ServiceInstance.md) · [状态处理](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/scheme/system_state.go) · [生命周期](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/lifecycle/system_state.go) · [概念索引](README.md)
