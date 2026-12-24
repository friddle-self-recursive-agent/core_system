# User · 如何确认执行动作的是谁

User 是可追溯的访问主体。登录记录、角色来源、组成员关系和通知偏好都需要能指回这个主体。名字用于识别对象，display 帮助人阅读，目录同步还需要保留来自哪个目录以及稳定标识。

## 落地示范 · 姓名相同，权限来源不同

下面是一名复核员的 spec 片段。假定这些角色与组已经登记。

```yaml
display: 发布复核员
roles: [role/report-reader]
groups: [group/release-reviewers]
```

1. 复核员通过直接角色获得读报告的能力。若组绑定了审核角色，还可能在指定范围获得 approve。
2. 成员退出组后，组带来的权限应按最新成员关系重新计算。直接角色仍需独立核对。
3. 另一位同名人员登录，不能因为 display 相同就继承这个对象的引用。应查目录身份或绑定，再决定主体是谁。

## 系统对照与职责边界

类似业务系统以稳定账号标识关联操作记录，显示名可以修改。User 还为授权、通知和身份绑定提供共同的关联点。lastSeen 只能说明近期登录情况。

[UserBinding](UserBinding.md) 说明如何关联登录来源，[Role](Role.md) 定义允许动作，[NotificationPreference](NotificationPreference.md) 影响个人接收方式。业务权限不写在显示名与联系方式里。

[User 类型定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/setup/default_scheme.yaml#L350-L366) · [用户入口](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/apiserver/routes_users.go) · [身份匹配](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/usersys/directory_identity.go) · [角色绑定](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/apiserver/user_role_bindings.go) · [完整对象示例](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/kinds/User.md) · [概念索引](README.md)
