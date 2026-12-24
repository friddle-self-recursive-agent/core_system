# Group · 如何让一组人共用授权

组把变化频繁的成员名单与较稳定的岗位权限分开。成员变动时调整归属，职责变动时调整角色。计算有效权限时，系统把组上引用的角色与主体直接持有的角色一起展开。

## 落地示范 · 让值班组可以读报告

为值班组引用一个已经登记的只读角色。下面是组对象的 spec 片段。

```yaml
roles: [role/report-reader]
```

- 新成员加入组后，检查组成员关系和 report-reader 的读取范围。若引用悬空，组名本身不能产生读权限。
- 把 permissions 直接放进组的 spec，授权对象装载会拒绝这种写法。要增加批准能力，应先定义权限合适的角色，再决定哪个组持有它。
- 从外部目录同步的组还带有来源、稳定 ID 和直接成员信息。组改名时按来源与 ID 核对，避免用重名的另一组替换。

## 系统对照与职责边界

类似企业目录组配合应用角色。成员关系决定谁属于这组，角色说明这组人可以做什么。目录变更和角色策略变更可以各自追溯。

[User](User.md) 关联组，[Role](Role.md) 提供权限，[用户体系](user-system.md) 同步目录。排查成员退出后仍然有权限的情况，还要检查直接角色和其他组。

[Group 类型定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/setup/default_scheme.yaml#L389-L394) · [组对象示例](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/kinds/Group.md) · [目录快照](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/usersys/directory_groups.go) · [角色装载](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/permission/objects.go) · [概念索引](README.md)
