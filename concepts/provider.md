# Provider · 一项能力由哪个账号和连接提供

同一种工具可以通过多个账号、模型服务或机器提供。Provider 把这些依赖的身份、连接参数、信任范围和认证引用集中在一处。执行者通过明确的引用使用能力，切换账号时也能追查当次到底用了哪份配置。

## 落地示范 · 给复核任务选择只读账号

下面的 spec 片段示意一个通用能力来源。账号名和密钥引用都是示例，声明本身不会创建账号或授权。

```yaml
kind: generic
trustLevel: trusted
auth:
  scheme: bearer
  account: build-reader
  secret: {source: "secret:build-reader-key"}
```

构建平台可能有只读账号和发布账号。给状态查询连接器绑定只读账号后，先检查凭据引用能否解析，再用已知构建验证查询。更换凭据时保留逻辑引用，核对更新后的连接结果。若业务要求禁止发布，还要检查连接器动作、调用权限和外部账号本身的权限。

## 系统对照与职责边界

[Kubernetes Secret](https://kubernetes.io/docs/concepts/configuration/secret/) 可用于保存敏感数据。Provider 负责选择能力来源和引用凭据，还能描述模型、机器等资源。能够读取 Provider 的非敏感配置，不等于获得使用密钥的权利。

## 状态复查附带的请求头

有些网关要求每次推理请求带会话或路由标识，缺少时直接拒绝。平台自己复查账号状态时，按 Provider 的 `config.probeHeaders` 附带请求头。真实执行由执行者的客户端决定请求头，不读取这里。

```yaml
config:
  baseUrl: https://gateway.example/v1
  defaultModel: flash
  probeHeaders: {x-session-id: status-check}
```

请求头的值是明文字面量，不放密钥引用。认证、内容类型和连接控制相关的请求头由平台决定，声明了也不会发送。未声明时不附带任何额外请求头。复查何时发生见 [Pool](pool.md)。

## 系统对照与职责边界

[ConnectorOps](connector.md) 定义调用方式，[Pool](pool.md) 组织同类来源，[Selector](selector.md) 选择候选，[Agent](agent.md) 是执行主体。更换模型账号不会自动改变执行主体的角色。

[Provider 类型定义](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/setup/default_scheme.yaml#L283-L300) · [模型提供方](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/docs/model-providers.md) · [模型账号选择](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/cmd/cored/model_pool.go) · [健康状态](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/internal/providerhealth/status.go) · [凭据接口](https://github.com/friddle-self-recursive-agent/core_system_workservice/blob/master/connectors/secret.go) · [完整对象示例](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/examples/kinds/Provider.md) · [概念索引](README.md)
