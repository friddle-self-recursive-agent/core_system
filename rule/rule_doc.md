---
name: rule-doc
docType: Rule
scope: core_system
ownerRefs: [{kind: ServiceDesc, name: core_system}]
---
# Rule — 文档规则（R-DOC）

> 所属：[rule.md](rule.md) 规则目录。规则 ID 全局稳定，拆分不改号。

## R-DOC-1 设计仓只展示当前有效的设计

读者应能从当前正文直接确定对象的用途、输入输出、约束、权限、失败处理和验收条件。保留适用边界和可验证的不变量。协议版本和兼容条件属于接口契约。立项论证、风险评级和方案评估由运行时保存。

## R-DOC-2 过程与证据归运行时

agent-core 在运行时按系统、工作流、任务和派发轮次关联原始需求、讨论、备选方案、待决问题、技术债、失败记录、实测报告与附件。记录引用对应的设计版本。Git 保存公开设计的版本差异。运行记录遵循访问权限、保留期和审计规则，不随公开仓导出。

## R-DOC-3 设计变更

发现实现偏离现行设计时，记录缺陷和验证依据，按设计修复。设计本身需要变更时，提交 Proposal，批准后用新结论替换原文，同时更新引用、机读声明和验收条件。派生缓存可按引用版本自动重建，无需发起文档审批。

## R-DOC-4 适用范围

两个仓库中的首页、概念、规则、系统定义、接口、流程、示例、验收基线、翻译和元数据都遵循同一边界。验收基线描述输入、操作、预期结果和拒绝条件。单次验收的时间、截图、日志、缺陷状态和修复进度由 agent-core 保存。

## R-DOC-5 两仓分工

| 仓库 | 当前设计 |
| --- | --- |
| `core_system` | 目标、概念、规则、系统边界和 Scheme 类型契约 |
| `core_system_instance` | 实现约束、接口、流程、默认模板、可执行示例和验收标准 |

同一份设计通过引用连接声明与实现。跨两层的变更同步更新、提交并推送两仓，保留概念与实现间的双向引用。实际部署的可编辑文档、Workflow、Provider、Secret、权限和设置由各实例独立保存。产品默认内容只用于初始化缺失的首版。

## R-DOC-6 元数据侧车与 0–100 全局统一标度

每一份文档 `<name>.md` 在其同目录携带 `<name>.md.metadatainfo`（严格同名 + `.metadatainfo` 后缀），作为系统内部索引元数据（SQLite `docs DB` / `DocIndex`）的**导出快照与外部索引载体**：

| 字段 | 形态 | 说明 |
|---|---|---|
| `tags` | `[{tag, tag_type, relevance?}]` | 至少 1 个；每个 tag 归属唯一 tagType（R-CTX-3）；可选 `relevance`（int 0–100，文档对该 tag 的相关度，缺省 80） |
| `importance` | int 0–100 | 重要度分，满分 100（由基准分 + 界面人类评论因子 `human_score` + 跨任务多样性经验分合成，见 R-CTX-4） |
| `human_score` | `?int 0–100` | 可选；界面审核时人工给出的评论/重要度锚定分（有值时优先锚定 `importance`） |
| `trace` | `?{requires?, implements?, verifies?, implemented_by?, verified_by?}` | 可选；`ServiceDesc` 设计文档与 `ServiceInstance` 实现/验证文档之间的 **1:N `[metadata 关联]` 双向设计追踪**（见 R-DOC-9） |

- **系统内部权威 + 侧车导出**：正文以 `.md`（或 SQLite `doc.content`）为准（单一真相）；tag / relevance / importance 在系统内部维护并随第三段总结 Session 的 Rerank（经独立审核 Agent 与人类评论因子判定）动态更新；侧车是导出至 Git 工作树/GitHub 镜像时的元数据载体（R-DOC-7 定时导出时同步刷新侧车，不会反向触发写放大）。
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

## R-DOC-10 缺陷记录生命周期

BugDoc由 agent-core 在运行时管理。记录问题、受影响的声明版本、可复现条件、责任范围与证据。复验通过后将临时条目标记为 `invalidate`，移出待办与默认检索，保留可审计的记录。验证失败或证据缺失时保持未通过。可复用的回归条件写入验收基线。

## R-DOC-11 文档生命周期内核：类别 / 分页 / 冷化 / 清理

> 机制文档：core_system_instance `runtime/docs.md`（实现面；本条为声明面红线）。四条口径：类别固定/温度动态；冷层独立 sqlite 且 ref 统一；R 类两路清理；A 类账本冷存不删。

1. **类别固定、温度动态**：DocType 注册 `category: declared | runtime | audit` 与 `exportDefault`，R/A 另注册 `retention {after, idle, policy, keepRef}`；类别不可在运行期改（改=新版本，走 Builtin 级准入），温度由 `retention` 声明机械判定。D 类永不冷化、永不自动清理。
2. **两种爆炸分开治**：条目数靠分页 + 冷化 + 清理；单篇体积靠 storage-system 文件层，docs 只留 `ref + hash + 摘要`。分页不解决大正文，冷化不解决大文件。
3. **分页 keyset 游标 + 水位快照**：List 契约 `(kind, scope, selector?, cursor?, limit, rv?, temperature?)`；游标不透明，内部 `(sortKey, lastRv, scopePath, temperature)`，**禁用 OFFSET**；一次对账/导出固定 `highWaterRv`，分页全程不漂移；列表投影不带 `content`，正文走 `Get(ref)`、冷层走 `Expand(ref)`。
4. **冷层独立 sqlite、ref 统一**：冷层与 docs 主线一致性域隔离（对齐 event.md 规则 21③）；`(kind, scope, name)` / `ref + hash` 全层通用；冷化幂等（水位无变化零动作）；仍被活 ownerRef / D 类 `trace` 指向的对象不得成为悬空引用（否则 R-DOC-9 误判孤儿）。
5. **清理是 workflow 节点**：读 DocType `retention` 声明执行，**绝不在 Go 代码中写死类型判断**（同 R-DOC-7 把导出改成 release 节点的口径）；`invalidate` / `archive` / `delete` 三语义分立；删除前过活引用闸、权限闸（P7）、高危 dry-run 人确认；每次动作落 `cleanup_log`，失败在 run history 留痕，不静默。
6. **R 两路清理、A 冷存不删**：中间产物（BugDoc）验证 OK 后 `invalidate` 失去效应（R-DOC-10——失效标记不物理删除）；有审计价值的运行时产物（SessionLog / Proposal / DriftReport / 审批）`archive` 冷存；A 类账本（event_log / apply_log / cleanup_log / 属性回整账）到期只冷存、永不删除。
7. **五条不变量**：P2 运行时不进权威写路径；P3 冷化/分页后仍能全量对账；P4 维护操作幂等；P6 R/A 不改 D 的 Spec；P7 冷数据读同样过权限域（冷层不是 bypass）。
8. **落地顺序与并发前提**：① 注册字段 + lint → ② 分库 + 游标 → ③ 冷化 + Expand → ④ cleanup 节点 + 清理账 → ⑤ 索引按水位增量、冷数据不进热索引；每步独立可验。多 cored 共库须单写者归属 + DB 轮询代际通知（防分页快照与冷化水位打架）。

判据：DocType 注册项含类别/导出/保留字段；List 响应含 `nextCursor` / `highWaterRv` 且投影无 `content`；冷层独立 sqlite 且 ref 可展开；cleanup 由 workflow 节点执行且动作入 `cleanup_log`；A 类无任何删除路径。


<a id="r-doc-12"></a>

## R-DOC-12 设计与实现一致性

变更前对照职责、字段与实际执行路径。缺少契约时先补定义。修改后验证引用、默认行为、错误路径和已有对象的兼容性。提交记录和运行证据独立保存。
