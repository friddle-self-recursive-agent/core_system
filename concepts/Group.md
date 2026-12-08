# Group — 组（只绑 Role）

| 项 | 值 |
|---|---|
| K8s 对照 | Group（RBAC Subject 组） |
| 声明面 | scheme.yaml `kind: Group`（global/groups/<name>.yaml） |
| 作用域 | Global |
| 状态 | 定稿（组只绑 Role 的分立纪律） |

## 1. 职责边界

Group 是用户的集合载体，授权语义零自身：只声明 roles 挂载，权限一律在 Role 上定义。授权判定展开链=User.groups → Group.roles → Role.permissions。

**是**：roles 引用清单。

**不是**：
- 不定义权限字段（禁权限字段——scheme.yaml spec 注释明文）；
- 不是通讯组/展示分组（通知到人走 NotificationPreference，不走组）。

## 2. 声明面词形（spec，摘自 scheme.yaml）

```yaml
spec: {roles: "[]ref"}     # 禁权限字段
```

## 3. 与运行时关系

- user-system 投影：User.groups 引用组；授权面按组展开 Role 挂载；
- 组删除时悬挂引用由 Lint 对账暴露（不静默）。

## 4. 规则引用

- 权限与挂载分立（Role 管权限+对象挂载；Group 管人集合）；
- R-TYPE：roles 条目出现即校验形状（ref 词形）。

## 5. 反例

```yaml
# ✗ spec 加 permissions——组禁权限字段，授权面拒绝
# ✗ roles 引用不存在的 Role——Lint 对账暴露悬挂引用
```
