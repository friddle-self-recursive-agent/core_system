# 安全与秘密 — 模型（概念层，2026-12-09 定稿）

实例配置/轮换手册：core_system_instance impl/secretstore-ops.md（互指）。

## secret:// 引用词形
- 对象/声明面**永不落明文凭据**：`secret://<domain>/<key>` 引用（如 secret://gh/token、secret://feishu/app-id）。
- 解析唯一入口=secretstore.Resolve；命中=凭据在账；缺席=显式未就绪（#321 错误二分口径），不降级不猜。

## 明文防线
- envelope（connectors/envelope.go）：env:/vault:/keychain: 引用式来源，真实值只在部署侧环境变量，进程 env 透传出站命令——日志/事件/对话零明文回显（#406 验收红线）。
- credscan（patrol）：仓内明文凭据扫描。
- 脱敏闸（export）：含未脱敏对象导出必须记 SkippedUnsanitized（#428 同代闸词形）。

## certauth
- 内部 mTLS 证书面（internal/certauth）：签发/校验收敛单一面，外部不自签。
