# Alias · 一个稳定名字指向一个实际对象

别名把"被谁引用"和"指向什么"分开。Agent、Workflow 等引用别名，别名指向一个实际对象（Provider、Pool、Selector 等）。更换实际对象时只改别名的目标，所有引用方在下一次装配时自动跟随，不需要逐个修改引用方。别名只是名字，不授予任何权利。

## 落地示范 · 模型账号池的稳定入口

```yaml
kind: Alias
metadata: {name: short-drama-models, scope: global}
spec:
  target: Pool/global/short-drama-opencode-pool
```

Agent 通过别名引用这个池：

```yaml
selections:
  - purpose: model
    pool: Alias/global/short-drama-models
    selector: Selector/global/default
```

扩容账号时新建第二个池，把别名的 target 改向新池，所有引用方下次装配即跟随。别名也可以指向单个 Provider，作为一层间接；同一别名可以被任意数量的引用方共享。

## 边界

- 单一目标：`spec.target` 恰好一个引用，指向 Provider、Pool、Selector、ConnectorOps 等实体 kind。
- 禁嵌套：别名不能指向别名，apply 与装配双闸拒绝。要调整层级，直接改 target，不引入别名链。
- 装配期展开：运行期只见到目标引用与版本。版本同时钉住别名与目标，任一变化都使装配失效并重新装配。
- 不授权：凭据、模型配置与权限仍按目标对象校验，读得到别名不等于获得目标的能力。健康观察记在目标引用上，审计身份一致。

## 系统对照与职责边界

类似 DNS CNAME 的"名字→对象"一层间接，但解析发生在装配期并钉版本，不承载流量。与 [Ref](ref.md) 的区别：Ref 把逻辑名经 Provider 解析成外部地址，别名把稳定名映射到平台内的对象。与 [Pool](pool.md) 的关系：别名可以指向池，成员如何挑选仍归 [Selector](selector.md)；别名不参与健康观察与轮转。

[Alias 类型定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/setup/default_scheme.yaml) · [装配期展开](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/cmd/cored/alias_resolve.go) · [模型池装配](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/cmd/cored/model_pool.go) · [概念索引](README.md)
