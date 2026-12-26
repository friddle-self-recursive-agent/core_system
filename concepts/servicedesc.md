# ServiceDesc · 一个系统长期承诺什么

系统声明给一项长期职责命名，把目标、功能、依赖、对外能力和实例清单连在一起。更换执行者或增加实例时，其他系统仍能按同一份承诺理解它。阅读时先循 goalRef 找到可观察的结果，再沿 descRef 查看实现这一结果需要满足的行为。

## 落地示范 · 两个发布实例共用一项承诺

发布系统约定“每次发布都能查到目标版本，失败时给出恢复依据”。以下 spec 片段把两个实例放在同一个声明下。示例中的引用需要分别解析。

```yaml
goalRef: ref/goal-deploy-system
descRef: ref/desc-deploy-system
permissionRole: role/deploy-operator
instances:
  - {name: canary, agentRefs: [agent/deploy-exec]}
  - {name: stable, agentRefs: [agent/deploy-exec]}
```

canary 的一次失败应写回该实例的状态和证据。若两个实例都需要新增“提供恢复耗时”的承诺，就要更新目标、功能定义和验收条件，再分别复验。一个实例通过不能代表另一个实例也通过。

## 读依赖时要找什么

- provides 说明向外提供哪个接口、版本和实现方式。requires 区分命令、连接器和接口依赖，标明 must、optional 或 disable。
- scopeRef 关联职责域。parent 声明上级系统并把系统组织成树（默认最多 6 层），挂在该系统的资料、工作流作用域、规则与权限覆盖它和全部后代；系统树不能代替访问权限。
- 只涉及某一实例的实施步骤、观测数据和恢复记录留在实例侧。跨实例都应成立的条件写回共同设计。

## 系统对照与职责边界

在 [Kubernetes 对象模型](https://kubernetes.io/docs/concepts/overview/working-with-objects/kubernetes-objects/) 中，spec 表达期望，status 呈现观察。这里把长期目标放在系统声明及其引用文档里，每个实例有自己的材料和观察记录。

[ServiceInstance](serviceinstance.md) 负责一次具体实现。[WorkService](workservice.md) 描述被接入的外部服务。[Interface](Interface.md) 规定消费者可以依赖的操作语义。

[ServiceDesc 类型定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/setup/default_scheme.yaml#L63-L88) · [对象示例](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/kinds/ServiceDesc.md) · [依赖检查](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/scheme/requires.go) · [生命周期](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/lifecycle/system_state.go) · [概念索引](README.md)
