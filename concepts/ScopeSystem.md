# ScopeSystem · 一个职责域怎样接入控制面

给一批对象取同样的前缀，仍然没有说明由谁处理事件、同一种对象需要哪些字段、会话该从哪里取得模式要求。ScopeSystem 把这些关系组织成注册信息。一个域只指定一个宿主系统，同一宿主可以承接多个域。域名表达职责，宿主可以随接入方式调整。

## 落地示范 · 让 develop 的声明遵守共同要求

下面摘取 [Scope 示例](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/kinds/Scope.md) 的关键字段。这里展示绑定关系，安装前应核对已有条目。

```yaml
name: develop
system: core-scope-management-system
isolation: soft
bindings:
  - kind: ServiceDesc
    required: [goalRef, descRef]
    defaults: {permissionRole: role/develop-maintainer}
```

1. 注册表能识别 core、business、shared、devops、develop 等内置域。对新增域先核实宿主，避免两个系统同时声称拥有同一域。
2. 系统的 scopeRef 和 Agent 的 eventScopes 在写入时分别检查。对 `develop/*` 这类订阅，先核对首段是否在册。
3. 对象写入时用对象自身的范围与 Kind 选取字段绑定。先核验 required，再处理 defaults。具体区别见[域内字段](DoctypeScope.md)。
4. 解析对话模板时，调用方可以根据注册宿主找到已安装的系统声明，从而应用它的模式要求。

## 默认工作流放在哪里

系统可以用 defaultWorkflows 标记 builtin-default、business-template 或 instance，区分初始来源和适用层次。实际启动时还要找到已安装、已启用的定义。[Concern](Concern.md) 是由业务系统自行定义的扩展示例，执行路径由工作流定义。

## 系统对照与职责边界

可把它与服务目录对照。目录把稳定的名字指向提供方，这里还记录隔离方式与字段约束。soft 和 hard 表达域隔离策略，不能据此认定主体已经获得访问权。

[Scope](scope.md) 负责对象寻址，[ServiceDesc](servicedesc.md) 记录系统提供的能力，[Template](template.md) 规定所需模式。订阅范围、可读资料和可执行动作要逐项核对。

[Scope 类型定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/setup/default_scheme.yaml#L41-L51) · [宿主查找](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/scheme/scope_registry.go) · [准入](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/apply/scope_admit.go) · [模式装配](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/sessionchat/mode_template.go) · [概念索引](README.md)
