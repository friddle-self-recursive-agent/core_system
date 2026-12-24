# NotificationPreference · 同一条提醒为何有人收到有人没收到

通知策略先选出应该收到提醒的人，个人偏好再对其中一个用户检查渠道、最低等级和静默时间。这样，值班组可以共用一条订阅，同时让不同成员保留各自的接收安排。

## 落地示范 · 夜间只在即时消息中接收紧急事件

以下 spec 片段假设上游已选中 reviewer。示例时间取路由判定使用的时钟。

```yaml
user: user/reviewer
channels: [{kind: im}]
minLevel: warn
quietHours: {from: "23:00", to: "07:00"}
```

| 渠道 | 等级 | 时刻 | RouteAllowed 的判断 |
| --- | --- | --- | --- |
| im | info | 15:00 | 低于最低等级 |
| im | warn | 15:00 | 允许 |
| im | warn | 23:30 | 在静默时段内被过滤 |
| im | error | 01:00 | 允许 |
| email | fatal | 01:00 | 渠道未启用 |

静默时段只保留 error 和 fatal，还要先满足最低等级。完全没有偏好记录时，这一层默认放行。保存了偏好却传入空渠道列表会被拒绝。

## 系统对照与职责边界

类似手机的勿扰模式，调节消息何时、从哪里出现。这里的决定发生在个人路由环节，不能替代上游订阅，也无法证明远端通道实际送达。

[User](User.md) 确定接收主体，[Notification](notification.md) 定义事件与投递策略，[Role](Role.md) 帮助定位持有人。修改接收偏好不会改变审批权限或流程等待期限。

[NotificationPreference 类型定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/setup/default_scheme.yaml#L379-L387) · [偏好对象](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/kinds/NotificationPreference.md) · [保存与路由判定](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/usersys/usersys.go) · [用户入口](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/apiserver/routes_users.go) · [概念索引](README.md)
