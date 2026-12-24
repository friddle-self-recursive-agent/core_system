# UserSystem · 从登录身份到可授权主体

用户体系维护登录来源、用户目录、身份关联、组成员和登录会话。它使同一个人在切换认证入口后仍可被正确识别，也让访问检查能查到当前角色的来源。系统可以用内置身份启动，也能接入目录或单点登录。

## 落地示范 · 一名复核员离开值班组

目录中一名成员由值班组调到普通组。第一次登录时，认证入口确认身份，系统用目录中的稳定标识关联用户和组。同步直接成员后，按组上的角色计算访问范围。

| 变化 | 需要检查的记录 |
| --- | --- |
| 用户显示名变了 | 稳定身份和来源是否仍匹配 |
| 目录移除了成员 | 最新成员快照中是否已移除该账号 |
| 仍可读取报告 | 是否还有直接授予的角色或其他组的角色 |
| 需要终止已登录的会话 | 另查有效登录会话及撤销结果 |

组同步只解决成员来源问题。验证访问变化时重新核对当前身份与授权快照，避免只凭上一次登录页面作判断。

## 系统对照与职责边界

类似企业目录和应用授权的配合。目录提供用户与成员关系，应用用本地角色定义动作。外部组名本身不能直接代替一个有效权限条目。

[UserBinding](UserBinding.md) 记录入口关联，[User](User.md) 表示访问主体，[Group](Group.md) 汇集成员，[Role](Role.md) 汇集动作。登录会话与执行任务的 [Session](session.md) 分开管理。

[User 类型定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/setup/default_scheme.yaml#L350-L366) · [认证与票据](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/usersys/usersys.go) · [目录身份](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/usersys/directory_identity.go) · [组同步](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/apiserver/user_group_sync.go) · [授权计算](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/permission/permission.go) · [身份绑定示例](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/kinds/UserBinding.md) · [概念索引](README.md)
