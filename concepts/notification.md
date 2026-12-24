# Notification · 哪条消息应该交给谁

通知把系统中已经发生的事实转成接收者可以理解和响应的消息。它描述关注哪些事件、哪些等级、怎样定位接收者、使用哪个渠道，以及如何减少重复提醒。有效投递还需要运行中的订阅、可用的通道和真实接收地址。

## 落地示范 · 将待审批请求送给复核员

以下 spec 片段选择审批或升级事件，通过即时消息通知角色持有人。实际账号、接收人和发送实现需要预先配置。

```yaml
channel: {kind: im, provider: provider/team-chat}
'on': {events: [ApprovalNeeded, Escalate], levels: [warn, error]}
route:
  to: role-holders
  dedup: {window: 10m}
```

假设同一审批在五分钟内产生两条使用相同去重键的提醒。在配置了对应去重窗口的投递路径上，接收者可以只看到一次提醒。换成不同的审批请求，应保留独立标识，避免误合并。

没有收到消息时，按顺序查事件是否已产生、运行时是否订阅、角色能否解析到人、偏好是否允许该渠道、连接器是否返回送达或失败。示例对象与运行时 notify 配置各有作用，不能只查一份 YAML。

## 系统对照与职责边界

类似告警管理器的路由和去重。这里还需要把角色解析为人，并核对个人渠道。收到消息、决定批准、流程离开审批相位是三个可分别验证的结果。

业务系统可以像 [Concern 示例](Concern.md) 那样定义触发条件，[事件](event.md) 记录发生了什么，[个人偏好](NotificationPreference.md) 限制接收方式，[gate](workflow-nodes/gate.md) 处理经过确认的审批结果。发送失败也不代表审批被驳回。

[Notification 类型定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/setup/default_scheme.yaml#L339-L348) · [订阅配置](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/scheme/notifyfaces.go) · [启动装配](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/cmd/cored/startup_core.go) · [渠道调用](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/cmd/cored/outbound_connector.go) · [对象示例](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/kinds/Notification.md) · [概念索引](README.md)
