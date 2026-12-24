---
name: rule-pub
docType: Rule
scope: core_system
ownerRefs: [{kind: ServiceDesc, name: core_system}]
---
# Rule — 开发规范（R-PUB，公开暴露面）

> 所属：[rule.md](rule.md) 规则目录。规则 ID 全局稳定，拆分不改号。

## R-PUB-1 公开仓不暴露个人信息

本仓及姊妹仓（core_system_instance / core_system_workservice / core_system_dsh_plugin 等一切公开仓库）**禁止出现**：

| 类别 | 禁止内容 | 公开文档写法 |
|---|---|---|
| 网络位置 | IP 地址（含 RFC1918 内网段）、内网主机名/内网域名 | "一台内网机器"、`<内网域名>` |
| 部署路径 | root/home 开头的真实绝对路径（如 root 下部署目录） | `<部署根目录>/` |
| 凭据 | key/token 取值、真实 provider baseURL、绑定个人账号的 env 变量名 | `<PROVIDER>_API_KEY` + 来源声明（env/EnvironmentFile） |
| 个人选型 | 具体厂商/模型选型（哪家用什么模型） | "任一 provider 的 X 档"（P8：机制不假设模型能力） |

- **判据**：读者不需要知道"部署在哪、用谁家的什么"即可理解设计。
- 例外：产品名/包名/服务名（dsh-core-agent、@deepseek-ai/dsh）、GitHub org 名——公开身份，保留；文档示例统一用 example.com 段（203.0.113.x / api.example.com）。
- 占位符约定固定四个：`<内网域名>`、`<部署根目录>`、`<PROVIDER>_API_KEY`、"X 档"表述，实际值只存在于 R-PUB-2 的决策登记表。

## R-PUB-2 实例数据

环境选型、机器、Provider 和账号配置由实例管理，敏感值由 Secret 存储持有。公开文档只使用示例数据和引用。

## R-PUB-3 发布范围

公开仓仅发布当前设计、实现契约、可复用样例和验收标准。agent-core 在运行时保存操作流水、技术债、运行报告、截图、评审讨论和原始请求。默认文档目录、搜索、上下文来源与公开导出只包含已发布的设计。影响设计的结论通过 Proposal 审核后直接更新正文。
