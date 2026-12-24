# Role · 怎样把一项职责授给不同主体

角色把一组访问范围与允许动作命名，使多个用户、组或执行者可以复用同一份授权。还可以用 on 说明角色挂在哪些对象上，便于确定某个对象涉及的职责。角色持有人与角色授予的动作分开记录。

## 落地示范 · 让复核者可以批准，不能直接改正文

下列 spec 片段为交付域授予读取和批准。要让某个主体实际使用它，还需把对应角色关联到该主体或所属组。

```yaml
permissions:
  - scope: systems/delivery/*
    actions: [read, approve]
```

只看这份角色，读取 delivery/canary 和批准 delivery 内的请求可以匹配。直接写正文缺少 write，查看另一个系统也超出范围。实际判定还需核对其他角色和调用路径是否有限制。若要列出谁能审批，应反查用户与组的关联。

## 系统对照与职责边界

可与 [Kubernetes RBAC](https://kubernetes.io/docs/concepts/security/rbac-good-practices/) 对照，授权规则和持有者关系分别管理。这里按 scope 与 actions 判定，on 提供对象挂载信息。给对象挂一个角色不会自动把所有访问者加入该角色。

[权限条目](permission-entry.md) 解释单行匹配，[组](Group.md) 复用角色，[权限系统](permission.md) 计算本次请求。内置管理员也通过角色快照提供权限。

[Role 类型定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/setup/default_scheme.yaml#L396-L403) · [角色声明](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/kinds/Role.md) · [快照装载](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/permission/objects.go) · [动作检查](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/permission/permission.go) · [概念索引](README.md)
