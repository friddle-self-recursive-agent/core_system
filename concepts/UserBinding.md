# UserBinding · 一种入口怎样对应到一个用户

同一位用户可以经过不同入口访问系统。每一项绑定说明入口类别、指向的用户、关联引用及由谁建立，便于单独核对和撤销。保存关联时用引用标识敏感材料，避免把可直接登录的内容留在设计或历史记录中。

## 落地示范 · 从旧入口迁移到单点登录

下面是合成的关联片段。kind 支持 dsh-token、ldap、sso 和 web-session。具体入口还要有自己的认证实现。

```yaml
user: user/reviewer
kind: sso
ref: directory-subject-42
boundBy: console
```

迁移时先确认新来源能识别同一个 reviewer，再核对原先的直接角色、目录组和访问结果。撤销旧入口时保留原绑定的状态与撤销记录。若目标还包括终止存量登录会话，需要另外检查会话撤销。

## 系统对照与职责边界

可类比账号系统中的外部身份关联表。关联描述哪一条身份属于谁，认证过程还要验证入口提供的凭据。创建一行绑定记录不会自动完成认证。

[User](User.md) 对应主体，[用户体系](user-system.md) 管会话和目录，[权限系统](permission.md) 按角色判定动作。撤销某一入口不会自动删除用户和其他入口。

[UserBinding 类型定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/setup/default_scheme.yaml#L368-L377) · [绑定示例](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/kinds/UserBinding.md) · [创建与撤销](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/usersys/usersys.go) · [认证入口](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/apiserver/routes_auth.go) · [概念索引](README.md)
