# Role — 权限 + 对象挂载

| 项 | 值 |
|---|---|
| K8s 对照 | ClusterRole/Role（RBAC） |
| 声明面 | scheme.yaml `kind: Role`（global/roles/<name>.yaml）+ permission.LoadObjects |
| 作用域 | Global |
| 状态 | 定稿（builtinSet：global/admin 全权限不可删） |

## 1. 职责边界

Role 是权限唯一定义点：permissions 条目（scope 域 × actions 动作集）+ on 对象挂载。持有人投影（holders）来自 user-system，不在 Role 上声明。

**是**：on 挂载对象、permissions 条目清单。

**不是**：
- 不声明成员（成员=User.roles/Group.roles 引用）；
- 不做准入判定执行（判定面在 apply 引擎权限步与各写面闸）。

## 2. 声明面词形（spec，摘自 scheme.yaml）

```yaml
spec:
  on: "?[]ref"                                 # 对象挂载
  permissions: "[]{scope: 'global|systems/<n>/*|core/*'!, actions: [read|write|approve|call|publish|*]!}"
    # 条目子字段必填=decl 后缀 !（先例 ref!）；publish=事件发布域动作（event.md 规则 8 v0.20
    # ——发布权限域与 apply 写权限域分立）；core/*=cored 资源域家族（v0.52 能力 A——
    # core/design-docs 写设计文档域，permission.domainPath core/ 前缀原样透传）
status: {holders: "[]User"}                    # user-system 投影
builtinSet: [global/admin]                     # 全权限不可删
```

## 3. 与运行时关系

- apply 引擎准入第二步权限判定按本对象 actions 放行/拒绝；
- workflow systemBindings.permissionRole 与 ServiceDesc.permissionRole 把权限随文档授予（P7）；
- core/* 域覆盖 /v1/design-docs apply 等设计文档写面（能力 A）。

## 4. 规则引用

- publish 与 write 权限域分立（event.md 规则 8）；
- 内置 global/admin 不可删（防锁死）；
- 条目结构完整性=授权面与写面闸门共同语义（permission.LoadObjects 同判）。

## 5. 反例

```yaml
# ✗ permissions 条目缺 scope 或 actions——子字段必填（!后缀），checker 拒绝
# ✗ 删除 role/global/admin——内置集不可删
# ✗ 用 write 冒充 publish 发布事件——发布域分立，发布闸拒绝
```
