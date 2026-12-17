---
name: rule-doc
docType: Rule
scope: core_system
ownerRefs: [{kind: ServiceDesc, name: core_system}]
---
# Rule — 文档规则（R-DOC）

> 所属：[rule.md](rule.md) 规则目录。规则 ID 全局稳定，拆分不改号。

## R-DOC-1 终态展示

概念文档（concepts/*.md）**只展示最终结果**：定义、边界、结构、生命周期、关系、设计规则、可行性、待决问题。

**不展示**：版本号（v0.x）、修正轮次（R1–R12）、A-编号引用、"原始设计标注"等任何变更叙事。读者拿到的就是当前有效的设计，不需要拼装演进史。

## R-DOC-2 历史的唯一去处

变更历史只在 **git 提交历史**（概念文档无登记表文件；裁决记录随提交信息留痕）。概念被删除/合并时不留墓碑文件，直接从 concepts/ 移除。

## R-DOC-3 按概念落规则

每个概念文档的"设计规则"一节末行固定携带本条：

> 终态制：本文档只展示最终结果，变更历史只在 git 历史（rule.md）。

## R-DOC-4 适用范围

- **适用**：concepts/ 全部概念文档、concepts/README 索引。
- **不适用**：requirements/（原稿存档）、open-questions.md（活问题清单）、git 历史（唯一历史）。

## R-DOC-5 双仓承载与目录分层

每一份设计**两仓承载、缺一不可**：

| 仓 | 承载 |
|---|---|
| **core_system**（GitHub `core_system`） | 概念与规则：concepts/、rule/、core/scheme.yaml（声明面权威） |
| **core_system_instance** | 机读落地口径：runtime/*.md（流程/接口/判据）、acceptance/<主题>/ 设计/验收基线（如 console-ui） |

- 改设计=**两仓同步提交并 push**（触发 loop 下轮 pull 对账收录）；只改一侧=未完成。
- 概念文档与 runtime/acceptance 文档头部互相回链（概念→落地口径；落地→概念依据）。
- **目录按用途分层**（可多文件夹区分）：`runtime/`=机制与接口；`acceptance/<主题>/`=设计/验收基线（入库）；`acceptance/` 根=运行时验收报告（loop-*.md，不入库，见 R-PUB-3）。
- **实现面文档一律放 core_system_instance，不入 core_system**：实现设计/界面与验收基线/实现状态登记表（如 console-ui.md、chat/style/审计批→`acceptance/console/`，runtime 流程判据→`runtime/`）；core_system 只保留概念、规则、scheme 声明面与 R-DOC-10 临时对账文档（bug.md 类，终态即删）。判定问一句：**这篇讲"系统是什么/该是什么"（core_system）还是"具体怎么做/做到没有"（core_system_instance）**。

## R-DOC-6 元数据侧车与 0–100 全局统一标度

每一份文档 `<name>.md` 在其同目录携带 `<name>.md.metadatainfo`（严格同名 + `.metadatainfo` 后缀），作为系统内部索引元数据（SQLite `docs DB` / `DocIndex`）的**导出快照与外部索引载体**：

| 字段 | 形态 | 说明 |
|---|---|---|
| `tags` | `[{tag, tag_type, relevance?}]` | 至少 1 个；每个 tag 归属唯一 tagType（R-CTX-3）；可选 `relevance`（int 0–100，文档对该 tag 的相关度，缺省 80） |
| `importance` | int 0–100 | 重要度分，满分 100（由基准分 + 界面人类评论因子 `human_score` + 跨任务多样性经验分合成，见 R-CTX-4） |
| `human_score` | `?int 0–100` | 可选；界面审核时人工给出的评论/重要度锚定分（有值时优先锚定 `importance`） |
| `trace` | `?{requires?, implements?, verifies?, implemented_by?, verified_by?}` | 可选；`ServiceDesc` 设计文档与 `ServiceInstance` 实现/验证文档之间的 **1:N `[metadata 关联]` 双向设计追踪**（见 R-DOC-9） |

- **系统内部权威 + 侧车导出**：正文以 `.md`（或 SQLite `doc.content`）为准（单一真相）；tag / relevance / importance 在系统内部维护并随第三段总结 Session 的 Rerank（经独立审核 Agent 与人类评论因子裁决）动态更新；侧车是导出至 Git 工作树/GitHub 镜像时的元数据载体（R-DOC-7 定时导出时同步刷新侧车，不会反向触发写放大）。
- **导出保留**：GitHub 导出/镜像必须带侧车；侧车随文档同目录、同提交；搬文档=搬侧车。
- **生成与校验**：由 DocIndex/打标/导出流程生成或校正；缺侧车、字段非法、孤儿侧车=红，checker=`core_system_instance:tools/docs-lint/metadatainfo.sh`。
- **全系统统一 0–100 标度**：文档 `importance`、`tagRelevance`、`affinity`、事件分诊 `importance`（event.md 规则 16）、以及全局相关性函数 `Relevance(A, B)` **一律统一为 `0–100` 标度**（消灭旧 1–5 与 0–1 混用）。
- **初始 tag_type 词表**：`domain` / `mech` / `surface` / `lifecycle` / `doc`（开放；只增不改名，沿 R-CTX-3）。
- 判据：全仓 tracked `.md` 均有合法侧车；`tags` 非空且每项有 `tag`+`tag_type`（`relevance` 若出现必为 0–100 整数）；`importance`（及可选 `human_score`）为 0–100 整数。

## R-DOC-7 文档库默认 sqlite；git=导出/公开

1. **默认权威=sqlite**：文档内容权威=docs DB（`--docs-backend sqlite` 缺省；`doc` 表 `(kind,scope,name)` + `resourceVersion` 乐观锁），本地 storage 承载文件/产物；新建部署不再以 git 为权威。
2. **git=导出/公开格式**：git 布局只作**导出/公开**（output/public）：从 sqlite 导出工作树（含 `.md.metadatainfo` 侧车）→ commit → push 远程；git 历史=导出快照，**不是逐次写账本**。**导出推送不再是常驻定时器功能，也不是独立配置面**（旧 `docs_export_config` 表 + `GET/PUT /v1/docs-export/config` + Run 定时轮已删）——导出=release 域 workflow 节点执行面（`connectops-docs` 连接器 `git-push` / `release-publish` op；gh-release 节点=docs git push + release 一步走），节点执行时拍一发一（幂等=水位无变化零提交零推送）；导出过滤=scheme.yaml `docTypes` 声明唯一真相源（`category: runtime` 缺省排除，零运行期可写口）。
3. **root 不得选 git**：core_system（root）部署固定 sqlite + 本地 storage，启动参数不得出现 `--docs-backend git`；兼容期非 root 部署可显式 `--docs-backend git`，迁移后同上。
4. **逐次内容历史=doc_history**：`apply_log` 有操作流水（谁/何时/哪个 rv/结果）；逐次正文快照由 `doc_history` 表承载（rv 内容可回溯，`GET /v1/rev-content` 按其返回），冷存策略随 A 类账本（只增不删、到期冷存）。
5. **导出不阻塞写路径**：导出/推送失败=op 执行显式失败（run history `connectops-error` 行留痕，缺口可见不静默），不回滚 sqlite 写；导出目标（dir/remote）=ConnectorOps `connectops-docs` spec.config 声明值，规则写在本仓、实际值不入公开仓。
6. **迁移**：`--docs <旧git布局根>` 对空库一次性种子导入，保留各对象 `resourceVersion`；非空库不导入（幂等）。
7. 判据：cored stderr 有 sqlite 后端锚（`文档库已挂载 db=…（sqlite 后端…）`）；首启种子导入行；同一 apply 全周期（create→noop→409）在 sqlite 全绿；root 启动参数无 `--docs-backend git`；导出任务产出 git commit 且 push 成功（失败可见）。

## R-DOC-8 Scheme 单文件单对象与细粒度 Aspect

1. **禁止多 Scheme 在一个文件（自己保存的权威文件）**：系统自身保存的任何 Scheme / TaskScheme 文件（含 git 导出布局与 docsRoot 下的 `.yaml`），**严格一文件一 Scheme 对象**（禁止在单文件内用 `---` 拼接多个 Scheme，也禁止把多个独立 Scheme 塞入同一文件）。
2. **导入例外（仅限导入输入源）**：外部导入（`import`）允许接收多 Scheme 聚合文件作为输入包，但**导入入库/保存时必须自动拆分为单文件单 Scheme**（每对象独立 `(kind, scope, name)` 与独立存储路径）。
3. **按 `aspect: <xxx>` 细粒度拆分**：Scheme 与 TaskScheme 支持声明 `aspect: <xxx>`（如 `aspect: kinds` / `docTypes` / `eventTypes` / `dispatch` / `runtime` / `context` / `build` / `verify` / `reconcile` 等），按方面细粒度拆分管理與触发（见 concepts/scheme.md §5 规则 7–8）。
4. **type: lint**：checker=`core_system_instance:tools/docs-lint/single-scheme.sh`（扫描全仓 `.yaml` 中 `kind: Scheme` / `kind: TaskScheme` 文档数，单文件出现 >1 个 Scheme 对象即红）。

## R-DOC-9 ServiceDesc 与 ServiceInstance 设计↔实现文档 1:N `[metadata 关联]` 追踪

1. **1:N 映射关系**：`ServiceDesc` 下的 1 篇设计文档（`Goal` / `Desc` / `Rule` / `CodeDesign` / `DataDesign` / `WorkflowDesign` 等）在落地上往往对应 **N 篇** `ServiceInstance` 侧的实现文档（`ImplDoc`）或验证文档（`VerifyDoc`）（跨多实例或同一实例内跨多模块/子仓）；反之 1 篇 `ImplDoc` 亦可关联多篇设计文档的指定章节（`N:M`，以设计→实现 `1:N` 为主轴）。
2. **`[metadata 关联]` 双端结构（frontmatter `metadata.trace` + 侧车 `<doc>.md.metadatainfo` `trace` 段 + SQLite `DocIndex`）**：
   - **实现/验证文档端（`ImplDoc` / `VerifyDoc`，N 端主动声明）**：
     - `trace.implements: [{doc: "<设计文档 URI/路径>", sections?: ["<章节/条款锚点>"], designRev?: "<对齐时的设计 rv/sha>"}]`
     - `trace.verifies: [{doc: "<设计或实现文档 URI/路径>", sections?: ["<条款锚点>"], targetRev?: "<rv/sha>"}]`
   - **设计文档端（`ServiceDesc` 文档，1 端自动聚合）**：
     - 可选声明 `trace.requires: [ImplDoc, VerifyDoc]`（声明必须具备下游实现/验证覆盖）；
     - `DocIndex` 与定时导出器自动反向聚合生成 `trace.implemented_by: [{doc, instance, sections?, status: synced|stale}]` 与 `trace.verified_by: [...]`（完整呈现 1 对 N 实现矩阵）。
3. **版本漂移（Suspect Link）与孤儿设计（Orphan）自动检测**：
   - 当 1 端设计文档更新（`resourceVersion` / `blobSha` 推进），系统沿 `trace.implemented_by` 将关联的全部 N 篇下游 `ImplDoc` / `VerifyDoc` 标为 `status: stale`（并在 `Relevance(A,B)` 中赋予结构耦合先验满分 `100`），驱动 Workflow 对账生成 `DriftReport`；
   - 声明了 `trace.requires` 但 `implemented_by` 为空的设计文档/章节，对账自动报警为「孤儿设计（Orphaned Design）」。
4. **工作台可视**：通用对象工作台（R-UX-7）打开任一设计或实现文档时，直接展示 `1:N` / `N:1` 的 `trace` 关联树与 `synced | stale` 状态徽章，点击即可跨 `ServiceDesc ↔ ServiceInstance` 跳转。
5. **`definedBy` 形态扩展（R-TYPE-4，scheme v2.1 P1）**：Scheme bundle 入口 spec 的五上游指针（`conceptRef/defineRef/docRef/validateRef/templateRef`，形态 `core://`|`self://`）以 `definedBy` 关系入同一 trace 词族（与 implements/verifies 同构）——DocIndex 解析、stale 复用 designRev 机制派生（指针目标 rv 推进→stale）、零写路径；断裂判定与展示见 concepts/scheme.md §5 规则 9。

## R-DOC-10 Bug 文档为中间临时产物（验证 OK 后 invalidate 失去效应）

1. **Bug 的本质定位**：正式设计采取终态制（R-DOC-1），任何正式设计中不一致、矛盾或实现未对齐的地方就是 Bug。`bug.md`（及 `acceptance/bugs/bug.md`）属于**中间临时产物（临时文档，`Temporary / Ephemeral Doc`）**，仅用于驱动「发现不一致 → 对齐设计 → 代码修复 → 验证验收」这一过渡闭环。
2. **验证 OK 即 invalidate（失去效应/失效标记，不物理删除）**：
   - BugDoc 的终态=**`invalidate`**：当某项 Bug 对应的任务完成且经 Verify 验证 OK 后，该 Bug 条目**标记失效（失去效应）**——不再进入任何待办/对账/导出视图，**不物理删除**（账面留痕可审计）；
   - `bugDocPolicy` 缺省 `invalidate`，`cleanTempBugDoc: false` 不变；历史修复过程查 git 历史与 doc_history 即可，正式设计仓库始终只保留收敛一致的终态设计。

3. **可行性总表同属中间临时产物**：
   - 集中的可行性总表（如 instance 仓 `feasibility.md`）的生命周期与 bug.md 同类：可行性判断是**驱动的中间产物**——条目随实现收敛逐条耗尽，loop 完成后整表无意义，**直接删除（含侧车），不做永久保留**；
   - **保留的可行性分析只有两处**：概念文档内的「可行性分析」小节（设计组成，裁决时人审用，随概念终态更新）与 runtime/ 验收判据（机械可验）；不再新建集中可行性总表常驻文档；
   - instance `feasibility.md` 已经终态核验后删除。

## R-DOC-11 文档生命周期内核：类别 / 分页 / 冷化 / 清理

> 机制文档：core_system_instance `runtime/docs.md`（实现面；本条为声明面红线）。四条口径：类别固定/温度动态；冷层独立 sqlite 且 ref 统一；R 类两路清理；A 类账本冷存不删。

1. **类别固定、温度动态**：DocType 注册 `category: declared | runtime | audit` 与 `exportDefault`，R/A 另注册 `retention {after, idle, policy, keepRef}`；类别不可在运行期改（改=新版本，走 Builtin 级准入），温度由 `retention` 声明机械判定。D 类永不冷化、永不自动清理。
2. **两种爆炸分开治**：条目数靠分页 + 冷化 + 清理；单篇体积靠 storage-system 文件层，docs 只留 `ref + hash + 摘要`。分页不解决大正文，冷化不解决大文件。
3. **分页 keyset 游标 + 水位快照**：List 契约 `(kind, scope, selector?, cursor?, limit, rv?, temperature?)`；游标不透明，内部 `(sortKey, lastRv, scopePath, temperature)`，**禁用 OFFSET**；一次对账/导出固定 `highWaterRv`，分页全程不漂移；列表投影不带 `content`，正文走 `Get(ref)`、冷层走 `Expand(ref)`。
4. **冷层独立 sqlite、ref 统一**：冷层与 docs 主线一致性域隔离（对齐 event.md 规则 21③）；`(kind, scope, name)` / `ref + hash` 全层通用；冷化幂等（水位无变化零动作）；仍被活 ownerRef / D 类 `trace` 指向的对象不得成为悬空引用（否则 R-DOC-9 误判孤儿）。
5. **清理是 workflow 节点**：读 DocType `retention` 声明执行，**绝不在 Go 代码中写死类型判断**（同 R-DOC-7 把导出改成 release 节点的口径）；`invalidate` / `archive` / `delete` 三语义分立；删除前过活引用闸、权限闸（P7）、高危 dry-run 人确认；每次动作落 `cleanup_log`，失败在 run history 留痕，不静默。
6. **R 两路清理、A 冷存不删**：中间产物（BugDoc / 可行性表）验证 OK 后 `invalidate` 失去效应（R-DOC-10——失效标记不物理删除）；有审计价值的运行时产物（SessionLog / Proposal / DriftReport / 审批）`archive` 冷存；A 类账本（event_log / apply_log / cleanup_log / 属性回整账）到期只冷存、永不删除。
7. **五条不变量**：P2 运行时不进权威写路径；P3 冷化/分页后仍能全量对账；P4 维护操作幂等；P6 R/A 不改 D 的 Spec；P7 冷数据读同样过权限域（冷层不是 bypass）。
8. **落地顺序与并发前提**：① 注册字段 + lint → ② 分库 + 游标 → ③ 冷化 + Expand → ④ cleanup 节点 + 清理账 → ⑤ 索引按水位增量、冷数据不进热索引；每步独立可验。多 cored 共库须单写者归属 + DB 轮询代际通知（防分页快照与冷化水位打架）。

判据：DocType 注册项含类别/导出/保留字段；List 响应含 `nextCursor` / `highWaterRv` 且投影无 `content`；冷层独立 sqlite 且 ref 可展开；cleanup 由 workflow 节点执行且动作入 `cleanup_log`；A 类无任何删除路径。

## R-DOC-12 bug 处置文档先行（2026-12-09 用户令）

> 权威源=本条。一切 bug 处置面（gh-issue-trigger 判定 agent、chat 会话修 bug 请求、developer-system 修复链、cored-bug-report 提单模板）同源引用本条；规则原文随 LLM 提示词下发（`internal/promptrule.BugFirstDocRule()`，chat 前缀/ContextPack/任务文件同一真相源——R-SESSION-1 同款注入口径）。

**顺序铁律：有 bug → 先查设计文档/规则 → 文档过关后再改代码。**

1. **第一步核对文档**：领到 bug 报告，先核对对应域的设计文档/规则文档是否在册、是否与现象矛盾。矛盾=**修文档**；缺席=**先补文档框架**（哪怕只是占位骨架+已知判据）；文档判定过关（或显式注记「文档无需改：<doc>」）后才允许开始改代码。代码与文档同错的，文档修正先行落定，代码随文档走。
2. **留痕三段式**：领单 → 文档核对注记（在 run/提交说明写「文档已核/已修 <doc>」或「文档无需改 <doc>」） → 文档修正 commit（如有） → 代码 commit——顺序可审计可回放；PR/提交说明必须带文档核对注记。
3. **提单同口径**：bug 单描述须含「设计文档核对结果」（在册文档名 + 结论：修正/补充/无需改）；缺席不阻断领单，但 agent 领单后第一步自补该注记（提单模板与 trigger 判定提示同句式）。
4. **文档定位先判仓**（R-ENG-23/R-DOC-5）：概念/规则层（是什么/该是什么）→ core_system `rule/**`；实现/流程判据（怎么做/做到没有）→ core_system_instance `runtime/**`、`impl/**`；ConnectOps 驱动面 → 各 connectops 仓声明文档。修文档=改对仓，两仓承载的按 R-DOC-5 双仓同步。
5. **与本仓其他规则的关系**：修文档本身走 Apply/两仓 publish 纪律（R-DOC-5/R-ENG-23），不是 bug 例外通道；BugDoc 临时文档生命周期仍按 R-DOC-10（invalidate 失去效应）；issue 判定 agent 的安全闸（issue-judge §2）在本顺序之前照常生效——文档先行是修法顺序，不改变闸判定。

判据：bug 修复链的 run/commit 面可查到「文档已核/已修/无需改 <doc>」注记且注记先于代码 commit；判定 agent 的 system prompt 含本条规则原文（promptrule 单测锚）；提单模板含「设计文档核对结果」句式。

终态制：本文档只展示最终结果，变更历史只在 git 历史（[rule.md](rule.md)）。
