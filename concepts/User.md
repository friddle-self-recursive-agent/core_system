# User — 用户与授权锚

| 项 | 值 |
|---|---|
| K8s 对照 | User / ServiceAccount（认证主体） |
| 声明面 | scheme.yaml `kind: User`（global/users/<name>.yaml）+ concepts/user-system.md |
| 作用域 | Global |
| 状态 | 定稿（2026-11-27 裁决：builtin=单用户+token 授权；#169 登录协议） |

## 1. 职责边界

User 是认证与授权链的锚对象：Role.on / Group.roles / NotificationPreference.user / UserBinding.user 全部回指它。builtin 阶段恒一个内置用户（builtin-user，不可删——防锁死，与 role/global/admin 同款）。

**是**：显示名、授权方式声明（auth.mode=token，tokenRefs=secretstore 引用清单）、联系方式与飞书账号标识、角色/组挂载。

**不是**：
- 不是凭据本体（tokenRefs 只存引用，值只进不出——provider.md 规则 2 同闸）；
- 不是权限定义（权限在 Role，User 只挂载）；
- 不做认证执行（gate/dsh token 机制是运行面，User 只声明引用）。

## 2. 声明面词形（spec，摘自 scheme.yaml）

```yaml
spec:
  display: "!string"
  auth: "{mode: token|idp (=token), tokenRefs: ?[]string}"   # idp=ldap/sso 落地轮启用
  contact: "{im: {provider, userId}, email}"                 # builtin 阶段休眠不预埋
  feishuAccountId: "?string"                                 # 语义随 feishuAccountType
  feishuAccountType: "?open_id|user_id|email (=open_id)"     # 发送时映射 receive_id_type
  feishuNotify: "?bool (=true)"                              # false=只登记不发
  roles: "[]ref"
  groups: "[]ref"                                            # builtin 阶段恒空
status: {lastSeen: timestamp}
builtinSet: [builtin-user]
```

## 3. 与运行时关系

- permission.LoadObjects 按 roles/groups 投影授权面（Role.status.holders 反向投影来自 user-system）；
- notification route.to=role-holders 解析到人后按 NotificationPreference 裁剪渠道；
- tokenRefs 前缀集合 secret:<name>/env:<VAR>——凭据零明文，值只进不出。

## 4. 规则引用

- 内置单用户不可删（builtinSet 防锁死）；
- 凭据零明文（provider.md 规则 2；R-PUB-1 lint 公开仓不暴露标识）；
- contact 完整结构 ldap/sso 阶段才启用——builtin 阶段休眠不预埋（诚实缺席）。

## 5. 反例

- auth.tokenRefs 写裸 token 明文——准入拒绝；
- 删除 builtin-user——内置集不可删；
- 在 User 上定义 permissions 字段——权限只住 Role（Group 只绑 Role 同款分立纪律）。
