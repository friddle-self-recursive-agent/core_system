# Permission · 一条授权怎样匹配一次请求

权限条目是 Role.spec.permissions 中的一项。它把允许的动作限定在一个范围。判定一次访问时，范围和动作必须在同一个条目中同时匹配。即使一个人拥有多项权限，也不能把一条的范围和另一条的动作拼成新权限。

## 落地示范 · 为什么能在 A 批准，却只能在 B 查看

假设下面是该主体唯一的角色。第一条允许读取交付系统及其子范围，第二条允许批准审计系统里的申请。

```yaml
permissions:
  - {scope: "systems/delivery/*", actions: [read]}
  - {scope: "systems/audit/*", actions: [approve]}
```

| 请求范围 | 动作 | 按这两条的结果 |
| --- | --- | --- |
| delivery/canary | read | 第一条匹配 |
| delivery | approve | 第一条缺动作，第二条范围不符 |
| audit | approve | 第二条匹配 |
| audit-copy | approve | 前缀相似，路径段不同 |

对象范围在匹配时会转换成相应的路径。`systems/delivery/*` 包括基域与其子域。全域通配和动作通配会扩大授权，使用前要核对所有调用方。

## 系统对照与职责边界

类似访问控制列表的一条允许规则。业务上还可区分“哪些数据能看”和“哪些操作能调”。当前通用 Role 装载器使用 scope/actions。数据目录里的实体名和操作目录里的 op 本身不会变成授权。

[Role](Role.md) 汇总条目，[WorkService](workservice.md) 描述数据和操作，[Interface](Interface.md) 定义协议。涉及细粒度数据时，还需要核对目标系统是否实际执行了相应检查。

[Role 类型定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/setup/default_scheme.yaml#L396-L403) · [条目装载](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/permission/objects.go) · [范围与动作匹配](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/permission/permission.go) · [权限条目示例](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/kinds/Role.md) · [概念索引](README.md)
