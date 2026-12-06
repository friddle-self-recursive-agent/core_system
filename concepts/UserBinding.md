# UserBinding — 人↔身份↔渠道绑定协议

| 项 | 值 |
|---|---|
| K8s 对照 | Identity/Secret 引用绑定（#169 用户提报对象化） |
| 声明面 | scheme.yaml `kind: UserBinding`（global/user-bindings/<name>.yaml） |
| 作用域 | Global |
| 状态 | 定稿（#169 登录协议落地轮） |

## 1. 职责边界

把「登录方式/渠道与 User 的绑定」账面化：dsh-token/ldap/sso/web-session 每种渠道绑定各占一对象，agent/workflow 派发主体 bind 与本账对齐，ldap-user-system provider 绑定走同一对象。

**是**：被绑用户锚（user 必填）、渠道词形 kind、渠道引用 ref（凭据零明文）、绑定主体留痕 boundBy、生命周期 status（active/boundAt/revokedAt）。

**不是**：
- 不承载凭据（ref 只存 secret: 引用或 provider 目录条目名）；
- 不做认证判定（执行面在 gate/user-system）；
- 不授权（授权在 Role）。

## 2. 声明面词形（spec，摘自 scheme.yaml）

```yaml
spec:
  user: "!ref"                             # 被绑用户锚（global/users/<name>）
  kind: "dsh-token|ldap|sso|web-session"   # dsh-token=builtin 唯一登录方式；ldap/sso=演进带
  ref: "?string"                           # dsh-token=secret: 引用词；ldap/sso=provider 目录条目
  boundBy: "?string"                       # igniter/console/agent——审计留痕
status: {active: bool, boundAt: timestamp, revokedAt: "?timestamp"}
rules: [一个渠道一种绑定（同 user+kind 在册即拒绝新建，冲突显式拒绝）]
```

## 3. 与运行时关系

- 登录判定按 (user, kind) 查本账；同 user+kind 在册即拒绝新建（写面闸）；
- 撤销=置 status.revokedAt（不删行——审计回链）；
- web-session 绑定由控制台会话面维护，与 dsh-token 并行不互斥。

## 4. 规则引用

- 凭据零明文（provider.md 规则 2）；
- 绑定唯一性规则（scheme.yaml rules 段，写面主体纪律）；
- 审计：boundBy 留痕，撤销不删行。

## 5. 反例

- 同一 user 建两条 kind=dsh-token 绑定——唯一性闸显式拒绝；
- ref 写 LDAP 密码明文——拒绝；
- kind 写 oidc（词形外）——枚举闭合集，checker 拒绝。
