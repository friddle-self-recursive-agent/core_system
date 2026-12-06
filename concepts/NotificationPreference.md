# NotificationPreference — 用户级通知偏好

| 项 | 值 |
|---|---|
| K8s 对照 | 用户级配置对象（非 CR 对等物；#169 用户提报） |
| 声明面 | scheme.yaml `kind: NotificationPreference`（global/user-notify-prefs/<name>.yaml）+ concepts/notification.md §3 |
| 作用域 | Global |
| 状态 | 定稿 |

## 1. 职责边界

notification route.to 解析到人后的第二道裁剪：按用户启用的渠道、等级下限、静默时段过滤通知。Notification 声明「发什么」，本对象声明「这个人收什么」。

**是**：用户锚（user 必填）、启用渠道清单 channels、用户级 minLevel、quietHours 静默窗。

**不是**：
- 不声明通知来源（事件/等级订阅在 Notification.on）；
- 不做投递执行（渠道执行在 provider/channel 桥）；
- 不替代系统级 minLevel（两级下限取更严者，低于任一即 filtered 计数可见）。

## 2. 声明面词形（spec，摘自 scheme.yaml）

```yaml
spec:
  user: "!ref"                             # 偏好所属用户锚
  channels: "![]{kind: im|email|webhook, route: ?string}"   # Notification channel.kind 同词汇
  minLevel: "debug|info|warn|error|fatal (=info)"           # 低于下限不投
  quietHours: "?{from: string, to: string}"                 # HH:MM–HH:MM；窗口内只留 error|fatal
status: {updatedAt: timestamp}
```

## 3. 与运行时关系

- 投递前裁剪链：Notification.route（dedup 窗口/minLevel）→ 解析 role-holders → 本对象逐人裁剪 → 渠道投递；
- filtered/deduped 计数可见（不静默丢弃）；
- quietHours 窗口内仅 error|fatal 放行。

## 4. 规则引用

- 渠道词形与 Notification.channel.kind 同词汇表（单点词表，不另造）；
- 通知只由相位终态事实触发（notification.md 规则 5）——偏好不改变触发时机，只裁剪投递；
- minLevel 缺省 info（scheme 声明缺省制）。

## 5. 反例

- channels[].kind 写 sms——词表闭合集外，checker 拒绝；
- 一 user 建两份偏好——账面歧义，同锚唯一（写面拒绝）；
- quietHours from>to 且未跨日标注——格式校验拒绝。
