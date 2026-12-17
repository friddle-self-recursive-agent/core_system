---
name: rule-type
docType: Rule
scope: core_system
ownerRefs: [{kind: ServiceDesc, name: core_system}]
---
# Rule — 规则类型（R-TYPE）

> 所属：[rule.md](rule.md) 规则目录。规则 ID 全局稳定，拆分不改号。

## R-TYPE-1 每条规则可带 type

Rule 文档内的每条规则条目可携带 `type` 字段（缺省 `policy`）：

| type | 含义 | 执行方式 |
|---|---|---|
| `policy`（缺省） | 设计/流程约束，需语义判断 | 人审 + Workflow 巡检 |
| `lint` | 可机械判定的约束（正则/结构可查） | **必须挂 checker 代码**，Apply/CI 时运行，违规即拒绝/报警 |

**一旦 type=lint，必须有代码实现**：checker 放 core_system（本仓 `lint/` 或 workservice `lint/`），体量大或跨仓共用时独立成仓。没有 checker 的 lint 规则=未生效，Apply 拒绝注册。

## R-TYPE-2 checker 契约

- 双向可追溯：规则条目写 `checker: lint/<name>.sh`，checker 头部注释回指 ruleId。
- lint 只做机械判定，判不准的留在 policy（可行性：正则/结构校验成本低；风险=规则改了 checker 没改，靠 ruleId 回指 + 巡检比对压住）。
- 已落地：**R-PUB-1 → [core_system_instance:tools/docs-lint/personal-info.sh](core_system_instance:tools/docs-lint/personal-info.sh)**（IP/内网域名/部署路径/凭据名/个人选型扫描）；**R-DOC-6 → [core_system_instance:tools/docs-lint/metadatainfo.sh](core_system_instance:tools/docs-lint/metadatainfo.sh)**（每篇文档侧车存在性与字段合法性）；**R-ENG-7 → [core_system_instance:tools/docs-lint/max-file-lines.sh](core_system_instance:tools/docs-lint/max-file-lines.sh)**（单文件 ≤800 行硬上限，rule/rule_eng.md）。

## R-TYPE-3 规则验证模式：code→scheme→ConnectorOps；agent→丢规则给 agent

1. **每条规则必须声明验证模式**：`code | agent | human`（缺省 `human`/policy）；不允许"无验证"的规则生效。
2. **code 三段链**：Rule 条目（`mode: code` + `checker`）→ Scheme `runtime.ruleChecks`（ruleId→checker/参数/severity 的机读注册表）→ **`connectops-code-audit` ConnectorOps 实现**（deploy-system 的 `connectops-code-audit` 仓，R-ENG-3 生命周期：声明→代码→build 生效→运行时，每次变更必提交）。三段 ruleId 双向可追。
3. **agent 就是丢规则**：`mode: agent` 的规则不做代码 checker；把规则原文（ref+hash）+ diff/上下文丢给指定 agent/服务 agent 验证，返回结构化 verdict + 证据；`unverified` 不算通过。
4. **Verify 节点必备**：dev-delivery 等代码开发流程的 `Verifying` 相位必须执行 code 规则审核（ConnectorOps）与 agent 规则验证；缺失=流程缺陷/unbound，不得跳过或默认通过。
5. **审核只读、验证≠批准**：`code-audit` 不改代码/不提交/不 Apply；验证通过不替代 Human/Gate 审批。
6. **失败显式**：checker 未注册/超时/崩溃、agent 不可用、verdict 不确定——显式失败或降级，不静默放行。

判据：Rule 条目有 mode；code 规则在 `ruleChecks` 有行且 checker 在册；Verify 输出含 code findings + agent verdict（或显式 unbound）；`error` finding/`fail` verdict 阻断 Deploy；同一 ruleId 在 Rule/Scheme/实现三处可追。

## R-TYPE-4 bundle 上游链 checker 契约（docChain，scheme v2.1 P1）

- **声明面**：Scheme kind spec 五可选指针 `conceptRef / defineRef / docRef / validateRef / templateRef`，形态 `core://<path>`（core_system 仓）| `self://<path>`（同 docsRoot）；语法沿用 `!/?/enum`（`?ref`），未知字段放行→加声明即解析（concepts/scheme.md §5 规则 9）。
- **checker**：workservice `scheme.DocChain`（判定原语）+ `repository.LintDocChain`（存量面应用点）+ `contextidx` definedBy trace（索引面应用点）。判据机械可验：指针声明了但目标文件/对象查无=**链断裂**；缺席=不判（可选字段不臆造缺口——判不准的不判）。
- **P1 严重度=warning**：chain 闸输出警告不阻断 apply（存量五指针迁移期警告不红灯，PLAN §1.2）；断裂在 cored-lint 输出 WARNING 行、console 详情页红字亮出，不静默。P2/P3 切读取源后再升红灯。
- **索引面**：五指针以 `definedBy` 形态入 R-DOC-9 trace 词族（与 implements/verifies 同构），stale 复用 designRev 派生机制，零写路径。

## 规则索引（type 标注）

| ruleId | type | checker |
|---|---|---|
| R-DOC-1..5 | policy | —（终态制靠人审+R-DOC 尾注存在性可 lint，暂缓） |
| R-DOC-6 | **lint** | core_system_instance:tools/docs-lint/metadatainfo.sh（全仓 tracked `.md` 侧车与 0–100 分值） |
| R-DOC-7 | policy | —（sqlite 默认/git 导出；启动参数与导出任务由部署验收探针判定） |
| R-DOC-8 | **lint** | core_system_instance:tools/docs-lint/single-scheme.sh（禁止单文件多 Scheme；导入入库必拆单文件单 Scheme；细粒度 `aspect`） |
| R-DOC-9 | policy | —（`ServiceDesc` ↔ `ServiceInstance` 设计/实现文档 1:N `[metadata 关联]` `trace` 双向追踪与过期检测） |
| R-DOC-10 | policy | —（Bug 文档为中间临时产物；任务完成且 Verify 验证 OK 后直接删除对应条目或整个 `bug.md` 临时文档） |
| R-DOC-11 | policy | —（category/exportDefault/retention 注册 + cleanup workflow 节点水位幂等由部署验收判据判定；checker 暂缓） |
| R-TYPE-4 | **lint**（warning 级） | workservice `repository.LintDocChain`（cored-lint chain 闸——五指针断裂检出，P1 警告不阻断；判定原语=scheme.DocChain，索引面=contextidx definedBy trace） |
| R-DOC-12 | policy | —（bug 处置文档先行：核对注记先于代码 commit，规则原文随提示词下发 promptrule；判定 agent/修复链/run 留痕由巡检与单测锚判定，机械 checker 暂缓） |
| R-ENG-1..4 | policy | —（R-ENG-4 Scheme 值修改免改代码 vs 契约改动必触发代码构建） |
| R-ENG-5 | policy | —（多任务并发调度：无关才并发/默认保守/隔离工作区/每任务一 session/失败隔离/可观测；判据进部署验收与任务中心巡检） |
| R-ENG-6 | policy | —（并发分支 `agent/<name>` 前缀 + worktree 放 `worktrees/<repo>/<slug>`；`git worktree list`/`git branch` 可机查，checker 暂缓） |
| R-ENG-7 | **lint** | core_system_instance:tools/docs-lint/max-file-lines.sh（单文件≤800 行——代码/标记语言全适用；**tracked `dist/` 构建产物=违规拒绝**（不豁免），豁免仅剩 lockfile 形态） |
| R-ENG-8 | **agent** | 临时/验证文件一律仓内 `tmp/` + `.gitignore` 永不提交（agent 侧自查；验收证据长期留存走 acceptance/<主题>/ 分层例外） |
| R-ENG-9 | policy | —（数据零编造：查不到/未就绪/失败必须显式，不编造数字与结论） |
| R-ENG-10 | policy | —（实现对账六判据：实现 vs 设计逐条对账，偏差显式列出） |
| R-ENG-11 | policy | —（仓库外补丁目录禁止：仓外零 `_fix*`/`patch*` 形态目录，修改直接落各自主仓） |
| R-ENG-23 | policy | —（仓库分工与 publish 纪律：先判仓再动手——声明面 core_system/实现面 core_system_instance/代码 workservice；分开提交、形态同源、运行时数据不进公开仓；脚本恒在 instance tools/docs-lint；checker=人工评审+publish 前对照 README 仓库分工节） |
| R-ENG-12 | policy | —（功能拆解按模块归属：实现落所属模块实现面，不落调用方模块） |
| R-BIZ-1..7 | pointer | 业务域规则寄居于 [systems/common-business-system/rule/biz-rules.md](../systems/common-business-system/rule/biz-rules.md)（R-BIZ-1 状态闭合集=lint、R-BIZ-2/3/5/6/7=policy、R-BIZ-4 流必须声明=lint；索引不复制正文） |
| R-SESSION-1 | pointer | [concepts/session.md](../concepts/session.md) §4.1（回答≠直接入库：ref 冲突判定闸，规则正文随 session 概念承载） |
| R-BRIDGE-1 | policy | —（spawn 桥地址解析：地址文件即真相 + 交付前逐源 TCP 探活，见 [spawn-bridge-addr.md](spawn-bridge-addr.md)） |
| R-VLM-* | policy | —（设计图像图片认证 verify 规则，见 systems/builtin/developer-system/verify-vlm-frontend.md；判定进 verify gate，checker 随 acceptance 探针） |
| R-TYPE-2（checker 契约落地） | **lint** | core_system_instance:tools/docs-lint/docsroot-admission.sh（docsRoot 存量对象净入 lint wrapper，回指 scheme.md 设计规则 6 应用点②） |
| R-PUB-1 | **lint** | core_system_instance:tools/docs-lint/personal-info.sh |
| R-PUB-2 | lint（部分） | personal-info.sh 扫 IP/绝对路径/个人标识（内网域名词表、企业词、provider 选型残留、个人邮箱形态）；**friddle_decision.md 登记表在排除清单内（不扫其残留）** |
| R-PUB-3 | policy | acceptance/ 根在 .gitignore、acceptance/<主题>/ 入库；checker 待补 |
| R-BRAND-*（rule/brand.md） | policy | —（品牌恒名：Fio 词条不进翻译键值；判据为人工审阅+巡检） |
| R-JUDGE-*（rule/issue-judge.md） | policy | —（九重安全闸：语义判定为主；判定留痕可审计，机械 checker 不适用） |
| R-TYPE-* | policy | —（R-TYPE-3 的 `ruleChecks`/`connectops-code-audit` 由 Verify/CI 判据；实现落地后可转 lint） |
| R-CTX-* | policy | —（tag 核心索引/两段会话/缓存为运行期机制；pack 记录可审计，lint 暂缓） |
| R-UX-* | policy | —（界面文案/结构判据进 prep 探针与 DOM 断言，见 core_system_instance acceptance/console/console-ui.md §13.4/§14.7） |

终态制：本文档只展示最终结果，变更历史只在 git 历史（[rule.md](rule.md)）。
