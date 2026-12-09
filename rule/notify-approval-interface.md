# 通知与审批 IM 域 — 接口定义（概念层，2026-12-09 定稿）

实现仓：connectops-feishu（通知寻址/出站，#439）、connectops-lark（审批交互域，#444）。本层只定义接口，不含任何实现参数。

## Interface/builtin/connector/feishu-notify（#439 用户裁定：scheme 化，connectOps 提供 function）
- ops：`notify-send`（involved→用户解析→IM 送达）、`resolve-user`（involved→open_id）、`address-bind`（req-approval-bind 词形注册）
- 寻址规则声明面化：involved 词形→目标解析规则在 ConnectorOps scheme 声明（provides 面可见），cored 零硬编码
- 凭据：secret://feishu/app-id|app-secret 引用（secret:// 词形见 security-secrets.md）

## Interface/builtin/connector/approval-im（connectops-lark，#444）
- ops：`approval-card-send` / `approval-verdict-writeback` / `approval-list`
- system 三态：通知 must/optional/disable 按 system template 勾选（rule/ops-interface.md 同构）

## 语义红线
- 通知失败=显式注记（involved 侧留痕），不阻塞主链收敛；审批写回失败=审批闸不得视为已决。
