# Surface · 在控制台展示和操作远端界面

Surface 表示一块由执行机提供、交给用户在控制台查看或操作的实时界面：终端、网页、屏幕、文档、3D 模型或受控外部链接。控制面只管理界面的身份、绑定、策略与生命周期；真正的页面、终端和输入字节由桥接层转发，控制台与执行机不直接对话。

## 解决什么问题

执行机上的 Agent 经常需要用户看一眼或动一下：在终端完成登录、查看本机开发服务页面、点击授权按钮、预览 Office/Blender/3D 产物。执行机可能在另一台机器或容器里，用户只能访问 cored；直接把远端 `127.0.0.1` 地址或带 token 的页面链接交给浏览器既不可达也不安全。Surface 把这种需求统一成受控的运行时资源，而不是为 gotty、浏览器自动化或手机投屏分别增加特例。

## 组成与数据路径

| 角色 | 负责什么 |
| --- | --- |
| Surface | 运行态记录：种类、绑定、能力、策略、控制者与 TTL；不是文档对象，不写文档库 |
| Surface Manager | 准入、票据、权限、策略求值、生命周期与审计事件 |
| Surface Bridge | cored 数据面：校验票据、按控制器过滤输入、多路复用通道、代理 HTTP/WS、维护宿主连接 |
| Host Bridge | 执行机桥：加载声明的适配器，拉起或接入本地资源，把原生协议转成 SBP 通道 |
| Adapter / Renderer | 执行机侧原生适配（pty、本地 HTTP、屏幕、文件）与控制台侧渲染器（xterm、iframe、screen、document、model3d、link） |

浏览器只访问 cored 源。终端和屏幕走 WebSocket；网页走 cored 的受控代理地址并在 sandbox iframe 中打开（HTTP 与 WebSocket 升级均经代理）；外部链接只经服务端票据 302 跳转；文档与模型经 `/v1/surfaces/{id}/artifact/` 文件流读取。所有远端展示和输入流量都经过 SBP：优先使用已在线、主动出站连接 cored 的宿主；没有反向宿主时，cored 经既有 ConnectorOps 机器通道以 stdio 拉起 `connectops-surface-bridge --stdio`（二进制取 ConnectorOps `config.surfaceBridgeBinary`，缺省 `connectops-surface-bridge`）。两者都不可用才返回 `host_offline`。

## 屏幕、文档与模型

- 屏幕（`screen`）：宿主按 `capture` 命令周期采集 PNG/JPEG 帧（每帧含编码、宽高与图像字节），经 WebSocket 推送；用户的指针、键盘、滚轮与文本事件以语义事件回传，可在宿主配置 `input` 命令注入。只读票据的服务端输入会被丢弃。
- 文档（`document`）与模型（`model`）：宿主暴露一个本地文件，或在打开时运行转换命令（环境变量 `SURFACE_INPUT`、`SURFACE_OUTPUT_DIR`，产出文件落在输出目录）。控制台按内容类型以 iframe、文本或内置 3D 查看器展示；模型查看器支持 OBJ、文本/二进制 STL、GLB 与内嵌缓冲的 glTF，不支持的格式诚实提示并允许下载。

## 生命周期与控制权

界面按 `requested → starting → ready → active ↔ detached → closed/expired/failed` 变化。创建请求可带幂等键，同一 key 不重复拉起进程。绑定运行、节点或会话的界面随运行清理而关闭；持久资源（例如 tmux 会话）可在重连后复用。

一个界面可以有多个观察者，但同一时刻只有一个控制者。交互式界面支持“交给我/交回助手”；只读模式在服务端丢弃输入。认证类界面标记为仅用户可操作，Agent 不能自动输入或读取用户输入。界面到期、宿主离线或关闭时状态显式呈现，不以空白或假页面代替。

## ConnectorOps 的显式能力声明

只有 ConnectorOps 在 `spec.surfaces` 中标注了的种类才允许通过该连接器打开：

```yaml
spec:
  surfaces:
    - kind: terminal        # terminal|web|screen|document|model|link|custom
      adapter: pty
      entry: codex-resume   # CLI op / HTTP path / 适配器入口
      capabilities: [view, control, resize, reattach]
      persistent: true
      targets: [loopback]   # web 代理等受限目标枚举
  reverseHost: {enabled: true}  # 允许该连接器的宿主反向注册
```

未声明返回明确的 `unsupported_kind`，不猜测、不静默降级。旧字段 `config.terminalOp` 兼容为一条 `terminal/pty` 声明。`reverseHost` 开启后，宿主可凭机械凭据注册并经出站 WebSocket 接入；需要 cored 主动拉起时使用 Pull 模式。

## 远程打开页面的策略

界面请求统一由 Surface Manager 求值，策略默认安全优先：

- 默认只出卡片，用户在会话、询问、收件箱或协助页点击后打开；自动弹窗仅限受信连接器、当前活跃会话和本轮新请求，重开会话不重弹。
- `trustLevel: external` 的连接器不自动弹窗，也不自动打开外部链接。
- 外部链接只接受允许的协议（默认 https），拒绝内嵌凭据与私有网段/回环地址；公开读面只给目的域，不出现 URL 原文或 token。
- 网页代理优先使用独立源并配合 sandbox iframe 与路径限定的票据 Cookie，控制台会话 Cookie 不转发给远端；目标只能是宿主声明的本地入口。
- 界面完成或宿主上报的事件进入审计与运行信号；展示成功不等于业务完成，恢复仍走既有工作流/提问/协助通路。
- 策略位于 Scheme `spec.runtime.surfaces`：`enabled`、`ttl`、`ticketTTL`、`maxActivePerRun`、`singleController`、`allowTakeover`、`allowedKinds`，以及 `open.{default,autoPopup,requireUserGesture,allowedExternalSchemes,allowOrigins,blockPrivateNetwork,displayDestination}` 与 `trust.externalConnector.autoPopup`。标量叶子已进入 `/v1/scheme/tunable` 白名单并显示在控制台运行配置，修改后下一次请求即生效（热读）。

## 与现有概念的关系

Surface 不是 [Interface](Interface.md)（程序调用契约），也不是文档对象；它是为了让人查看和操作而存在的运行态资源。它由 [ConnectorOps](connector.md) 声明能力，由 [Agent](agent.md) 或连接器在运行中请求，完成信号可参与 [Workflow](workflow.md) 的恢复与 [Session](session.md) 的交互。具体帧协议、接口与适配器见 [runtime/surfaces.md](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/surfaces.md)；概念索引见 [README](README.md)。
