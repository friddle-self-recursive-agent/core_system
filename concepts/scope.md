# Scope · 怎样准确找到同名对象

要定位一份声明，系统同时看 Kind、scope 和 name。同一个名字可以在不同范围内复用。明确的作用域让读取、更新、授权和追溯指向同一个对象。判断“找不到”之前，先确定调用方使用了哪个键。

## 落地示范 · 两个都叫 review 的流程

假设全局和交付系统各保存一份 review。要重现一次审批，先查 Run 选择的来源和版本，再用完整键取定义。

| 位置 | metadata.scope 示意 | 含义 |
| --- | --- | --- |
| 内置 | `builtin` | 产品约定的内置对象位置 |
| 全局 | `global` | 多个系统可引用的公共定义 |
| 系统 | `delivery` | 指定系统的私有定义 |
| 实例 | `delivery/canary` | 只针对某个具体实例的对象 |

`Workflow/global/review` 和 `Workflow/delivery/review` 是两份不同的声明。将系统定义改为先复核后发布，不能假定全局引用也会跟着变。支持的存储位置由该 Kind 的注册决定，并非每种类型都支持表中所有位置。

对象键写 `delivery/canary`。若把导出路径 `systems/delivery/instances/canary` 当成 scope，形态检查会拒绝。只有明确支持简写或回退的调用点才可以省略范围。

## 系统对照与职责边界

[Kubernetes Namespace](https://kubernetes.io/docs/concepts/overview/working-with-objects/namespaces/) 也使同名资源可以分开管理。这里还有系统与实例的两段形式，以及用于注册职责域的 Scope 对象。不能从对象路径推导出读写授权。

[ScopeSystem](ScopeSystem.md) 说明哪个系统负责一个域，[Ref](ref.md) 说明怎样解析逻辑资源，[权限系统](permission.md) 核对主体及动作。还要区分存储键和权限条目中的路径模式。

[Scope 类型定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/setup/default_scheme.yaml#L41-L51) · [键结构](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/repository/repository.go) · [形态校验](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/apply/scope_admit.go) · [域注册](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/scheme/scope_registry.go) · [完整对象示例](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/kinds/Scope.md) · [概念索引](README.md)
