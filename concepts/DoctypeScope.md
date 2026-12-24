# DocType 与 Scope · 同一类型在不同范围有什么要求

当多个系统都使用 ServiceDesc，但只有一个域要求额外记录负责人时，复制出多种 ServiceDesc 会让消费者难以复用。系统把通用结构放在 Kind，把某个范围内的附加要求放在 ScopeBinding。文档章节的要求另由 DocType 表达。

## 落地示范 · 让开发域显式选择管理角色

假设通用 ServiceDesc 允许省略 permissionRole，而 develop 中的声明必须明确指定。以下是 Scope 的 spec 片段。

```yaml
name: develop
bindings:
  - kind: ServiceDesc
    required: [permissionRole]
    defaults: {serviceGroup: delivery}
```

| 交给准入的对象 | 此绑定怎样处理 |
| --- | --- |
| develop 中缺 permissionRole 的 ServiceDesc | 列出缺失字段，要求补齐 |
| 已有 permissionRole，未填 serviceGroup | 普通 YAML 可补入 delivery |
| 已明确 serviceGroup | 保留声明值 |
| 同域的 Workflow | 不套用 ServiceDesc 的约束 |

这张表只说明绑定的效果，通用类型校验和授权仍然适用。代码先检查必需字段，再注入缺省值。带 frontmatter 的文档仍检查 required，为保留围栏和正文格式不会重排并写回 defaults。

## 系统对照与职责边界

类似数据库的表结构和特定业务场景的约束。所有使用者共用字段定义，只有命中相应范围的对象才附加这一组要求。加字段规则也不会自动创建执行业务动作的程序。

[DocType](doctype.md) 组织章节，[ScopeSystem](ScopeSystem.md) 登记领域及绑定，[Scheme](scheme.md) 管通用字段，[Apply](apply.md) 负责提交时执行相应检查。

[Scope 类型定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/setup/default_scheme.yaml#L41-L51) · [字段视图](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/scheme/scope_registry.go) · [调用顺序](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/apply/scope_admit.go) · [声明样例](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/kinds/Scope.md) · [概念索引](README.md)
