# Interface — builtin 系统能力契约

| 项 | 值 |
|---|---|
| Kind | Interface |
| 形态 | `systems/builtin/<s>/interfaces/<name>.yaml` |
| 作用域 | System（builtin 系统内） |
| 状态 | 定稿 |

## 1. 定义

Interface 是 **builtin-system 的内容**：内置系统创建并拥有能力契约（op 集+语义+版本）；core_system 调用 builtin 直接调接口；外部接入只需用 ops 实现同一契约（provides 版本化，ops 可多不可少）。

## 2. 契约要素与协议规则

调用方式词形 `invocation: cli|web|api`、依赖标注三态 `requires {level: must|optional|disable}`、实现标注 `implements`（ops 面 ⊇ interface.ops，Lint R1 对账）、代码协议 OpsProtocol（通道词形/回执 JSON/错误码）——**协议与类型完整性规则权威 = [../rule/ops-interface.md](../rule/ops-interface.md)**，本页只留概念边界，不复制规则。
