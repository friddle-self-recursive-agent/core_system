---
name: rule-ctx
docType: Rule
scope: core_system
ownerRefs: [{kind: ServiceDesc, name: core_system}]
---
# Rule — 上下文与记忆（R-CTX）

> 所属：[rule.md](rule.md) 规则目录。规则 ID 全局稳定，拆分不改号。

> 文档先有 **index**，再分级别/分模块/打 tag/相关度；**动态调用工具取上下文，不读全量**；内置 RAG；类型对应缓存（类 Skill）+ 文档更新主动失效。（跨轮交接维持 `loop-next.md` 散文。）
> **tag 是这个 RAG 的核心**——tag 带 tagType；**文档 / scheme / provider / service 描述四族都打 tag**；词表无全局数量上限，**数量限制在会话装配面**（pack：每 tagType ≤5、总计 ≤20，可配）；**全系统分数统一 0–100**（`importance`、`tagRelevance`、`affinity`、全局相关性基元 `Relevance(A, B) ∈ [0, 100]`）；**双轨 Session**（权威见 [concepts/session.md](../concepts/session.md) §1）：**Chat Session 三段**=①背景装配→②预更新草稿（会话没有命令，产出只有 draft）→③属性回整（`DocApplied` 触发默认自动；判定裁决只闸内容类 Proposals）；**Worker Session**（workflow unit:service 执行体）=只读装配+结束写 `session_writeback`（filesTouched/verdict/lessons 结构账，运行态非文档）；**CtxCache 按 Tag 细粒度分片触发（`TagCtxShard`）+ 非对称覆盖率拼装**，缓存容量与单次提取大小（`takeBudget`）均可动态调整；文档更新按 `Relevance(UpdatedDoc, Target) ≥ rebuildThreshold` 控制关联重建（避免全量写放大雪崩）；**ctx 在 session 界面可视，可设缓存实效**。本规则组是**底层系统规则**。

## R-CTX-1 索引先行

任何检索/装配之前必须有索引（DocIndex）。索引是派生物、可丢弃可重建，**不入 git 权威**；未建索引=降级「按 path 直读」并显式标注（`degraded:true`），不得静默返回空。

## R-CTX-2 检索而非全量

agent 默认**不得整篇读设计文档**（尤其 >20KB 的单篇）；顺序恒为 `index 命中 → chunk 摘要 → 按需 expand 原文`。上下文装配走**通用接口**（`context.find / pack / expand`），不得各会话自建读法。

## R-CTX-3 Tag/TagType 核心与 0–100 统一分值（四族打标，词表开放、装配受限）

每个 tag 恰好归属一个 **tagType**（域注册，无全局数量上限）；**文档（Document）/ Scheme / Provider / ServiceDesc 四族对象都打 tag**（同一词表；Event 经 type→tags 入池，Session 经任务 tag 入池）。
- **全系统分数统一为 `0–100` 整数/定点数**：文档 `importance`（0–100）、`tagRelevance`（`map<tag, 0-100>`，文档×tag 相关度）、`affinity`（`tag↔tag` 亲和度 0–100）、事件 `importance`（0–100）、以及**全局相关性打分函数 `Relevance(A, B) ∈ [0, 100]`**（衡量任意两对象/任务/文档/缓存/提案 A 与 B 的相关性，唯一相关性测试基元）。
- **系统内部权威 + 侧车导出**：所有 tag/relevance/importance（含界面人类审核评分 `humanScore`）在系统内部（SQLite `docs DB` / `DocIndex`）维护并随 Rerank 动态演化；同目录 `<name>.md.metadatainfo` 侧车是内部元数据的**导出快照**（R-DOC-6/7），导出/GitHub 镜像保留。
- **数量限制只在会话装配面**：ContextPack 携带的 tag 集每 tagType ≤5、总计 ≤20（ContextPolicy 可配）。tag 亲和矩阵由 `connectops-context` 周期重算，**因子可配置、版本化后生效**。

## R-CTX-4 双轨 Session + 按 Tag 细粒度触发 CtxCache + 会话自复用

**Chat Session 三段**（兼顾 Prefix KV Prompt Caching 与属性自演化；权威=concepts/session.md §1）：

1. **第一段·背景装配**：
   - **最小底座预插入**：仅预插基础命令使用规范（查本系统的 CLI/Skill 工具说明）+ 相应顶层目录 Index（Catalog 一句话货架）；
   - **按 Tag 细粒度触发 CtxCache + 差量装配**：先识别目标 Tag 集，直接按单 Tag 触发细粒度缓存分片 **`TagCtxShard[tagType:tag]`**（或经非对称加权覆盖率 `TagCoverage(Task, ComboCache) ≥ 90` 命中组合缓存）；**已命中且未失效的分片直接提取（`takeBudget` 可动态调整）**；只对未命中/stale 的差量 Tag 调用命令拉取（四族对象、当前活跃/近期关联 Event、**近期相关 Session**、各对象 `importance` 与 `Relevance(A,B)`），装配产出 `ContextPack`。
2. **第二段·预更新草稿**：
   - **会话自复用（保 Prefix KV Cache）**：多轮对话**始终复用当前 Session 本身**（固定规范化前缀顺序，不每轮推翻重排头部），按需触发和拉取任务缓存（`CtxCache` 容量与 `takeBudget` 均可调）；
   - **动态增量更新（JIT）**：中途背景不足或跨模块时再次增量拉取并更新当前上下文集，忠实记录引用轨迹（`used_effective` / `queried_irrelevant` / `missed_in_phase1`）；
   - **会话没有命令**：产出只有**文档预更新 draft**（人 apply 才生效）。
3. **第三段·属性回整（`DocApplied` 触发，默认自动）**：
   - LLM 判断过程中哪些文档的 **ref / tag / importance / metainfo** 属性要改，**默认自动更新**（写 metadatainfo 侧车+索引投影）；缓存归因裁剪随回整自动；**判定裁决只闸内容类 Proposals**（查重 `Relevance ≥ 85` + 人审闸；必带 `ref+hash` 证据）；
   - **防同质刷分的 Importance / TagRelevance Rerank**：局部高频只调 `tagRelevance(doc, tag)`；全局 `importance` 必须叠加跨任务多样性折扣 $w_{	ext{div}}(T_i) = 1 - \max_{j<i}	ext{Relevance}(T_i,T_j)/100$（高相关同质任务不抬升全局 `importance`）+ **L0 宪法刚性保底（95–100）** + **界面人类审核/评论因子（`humanScore`）**。

**Worker Session**（Workflow unit:service 执行体）：**只读装配**（同第一段管线 + `contextPassing` 上一轮上下文注入；**没有 draft 流程**），会话终结写 **`session_writeback`** 结构账（`{filesTouched, verdict, lessons}`——运行态跨任务经验账，非文档、可丢弃可重建），供下轮同类任务装配注入。

## R-CTX-5 ref+hash 引用与可调预算压缩

pack 与 `CtxCache` 分片中每条摘要必须带 **`ref`（系统地址=`<repo>/<path>#<anchor>`）+ `hash`（commit/blob sha）**，可展开回原文；摘要与原文冲突以原文为准。**`CtxCache` 的存储容量（`cacheSizeLimit` / `shardMaxTokens`）与每次会话拿到的提取预算（`takeBudget`，缺省=窗口 30%，可按会话/按调用动态调整）均支持配置与按需伸缩**；超预算必压缩、截断标注 `truncated:true`。跨轮交接 `loop-next.md` 同纪律：pack 内只放其**压缩摘要**（ref+hash 指向原文），散文原文仍是唯一权威通道。

## R-CTX-6 细粒度 Tag 缓存 + 相关性阈值控制重建 + ctx 可视可控

三级缓存：L1 chunk 摘要 / L2 **按 Tag 细粒度分片缓存（`TagCtxShard[tagType:tag]`）与组合 ContextPack** / L3 **会话上下文缓存**（键含内容指纹、extractor/策略/矩阵版本）。
- **按相关性阈值抑制重建写放大**：`DocApplied` / 仓 commit 发生时，仅增量重算变更文档自身 chunk；对关联文档与下游 `CtxCache` 条目 $B$，先通过全局相关性算法计算 $\text{Relevance}(D_{\text{updated}}, B) \in [0, 100]$——**仅当 $\text{Relevance}(D_{\text{updated}}, B) \ge \theta_{\text{rebuild}}$（`ContextPolicy.cache.rebuildThreshold`，缺省 75，可调）时才标 `stale:true` 并触发失效与预热重建**；低相关条目不重建，依靠调整相关度算法与阈值消灭全量写放大雪崩。
- **ctx 在 session 界面可视且人类可评**：展示 tagSig / 命中的 `TagCtxShard` / chunks(ref+hash) / tokens / 来源 / 命中统计，支持手动失效、改 TTL、改提取大小，并在界面审核时提供**人类评论/评分因子（`humanScore` 0–100）**直接锚定文档/缓存重要度；写操作走写面门控，审计面（event_log）不受缓存影响。

## R-CTX-7 属性回整与经验账闭环

Chat Session 第三段由 `DocApplied` 触发（不是异步 `SessionClosed`）：压缩日志为 ContextNotes 并产出归因统计（`used_effective / queried_irrelevant / missed_in_phase1`）、`TagCtxShard` 增量更新与 Rerank 候选，属性类默认自动落账（免审但必须可见——属性变更账可查）；内容级 Proposal 走查重+人审闸。Worker Session 终结写 `session_writeback`（filesTouched/verdict/lessons），形成「检索 → 执行轨迹 → 归因回整 / 经验账 → 缓存与分值进化」的闭环。

## R-CTX-8 底座规则（按 Tag 装载四族上下文 + 近期 Session）

会话开启时**按 tag 装载 rule / provider / service 描述 / document 四族上下文（及近期相关事件与近期相关 session）**是**系统底层规则**：任何会话开工前必须经 CtxCache 按 Tag 触发复用或第一段差量侦察完成装配（多轮对话复用本会话自身上下文并按需触发任务缓存），装配失败必须显式降级（`degraded:true`）并可见，**不静默、不是可选优化**。

终态制：本文档只展示最终结果，变更历史只在 git 历史（[rule.md](rule.md)）。

<!-- doc-supplement: rule-gap · core/trigger-run=29400;core/trigger-event=evt-ServiceSessionCompleted-1796710808090247078;core/trigger-issue=Repository/global/core_system_workservice#346 -->

### 补充条款（rule-gap 自动提案）

- #346 验收证据=build/vet绿+Go锚测9/9（connector-install 1+install 5+setup 2+apiserver 1）+web锚测2/2+全量61包ok且2既知基线失败不在diff

<!-- doc-supplement: rule-gap · core/trigger-run=29550;core/trigger-event=evt-ServiceSessionCompleted-1796725420121039901;core/trigger-issue=Repository/global/core_system_workservice#365 -->

### 补充条款（rule-gap 自动提案）

- #365 验收证据=build/vet 绿+锚测 4/4（scopeDir 下划线仓名/concretePath 展开/不安全词形仍拒/下划线对象名读写闭环）+apiserver/cmd 全绿+全量失败集甄别（patrol 缺 deploy 软链/repository export sanitize/setup netcheck 三组在 main fdd113bc detached 基线同红，均非 #365 面）

<!-- doc-supplement: rule-gap · core/trigger-run=29712;core/trigger-event=evt-ServiceSessionCompleted-1796743990745324339;core/trigger-issue=Repository/global/core_system_workservice#317 -->

### 补充条款（rule-gap 自动提案）

- 甄别 lesson:锚测 doesNotMatch(/spawnSync/) 误伤历史注记词形——回退禁词形须锚调用形 spawnSync(

<!-- doc-supplement: rule-gap · core/trigger-run=29733;core/trigger-event=evt-ServiceSessionCompleted-1796746976849959541;core/trigger-issue=Repository/global/core_system_workservice#329 -->

### 补充条款（rule-gap 自动提案）

- （空——全部教训已在册：ghcred 锚词形按包甄别非文件名、go 工具链 PATH、setup 基线同红同形，零新增不重复记）

<!-- doc-supplement: rule-gap · core/trigger-run=32045;core/trigger-event=evt-ServiceSessionCompleted-1796862865523358322;core/trigger-issue=Repository/global/core_system_workservice#449 -->

### 补充条款（rule-gap 自动提案）

- 规则口径：provider.md 规则 8 文档实体不在本仓（仅代码注释引用），R-SESSION-1 比对以在册 rule-eng/ux/ctx + 代码内嵌规则 8 + issue 裁决为面，显式 disable 裁决与规则相容、无需 draft/apply

<!-- doc-supplement: rule-gap · core/trigger-run=33471;core/trigger-event=evt-ServiceSessionCompleted-1796949143049959594;core/trigger-issue=Repository/global/core_system_workservice#455 -->

### 补充条款（rule-gap 自动提案）

- #455 修复 c070b2a9 验收复核（agent/issue-455 父=main d1d61111）二次全绿：merge-tree 干净、build/permission -race/触及包 test 绿、回归锚两测 PASS、vet/gofmt 基线 diff 仅 server.go=main 侧 #453 文件非本支回归，零改动不抢占，merge+push 由父链/deploy 相位统一出账

<!-- doc-supplement: rule-gap · core/trigger-run=739;core/trigger-event=evt-ServiceSessionCompleted-1797457800960631343;core/trigger-issue=Repository/global/core_system_workservice#512 -->

### 补充条款（rule-gap 自动提案）

- #512 修复链（39df3411+8264368b6）在 agent/issue-512 父=main 68d0ac2a4 重验全绿：merge-tree 零冲突、build/vet 绿、双锚 10/10、web 全量 wt13⊂main15、gofmt 74⊂75、vet 10 行与基线逐行同——零改动不抢占，merge+push+dist 重建+pin bump 由父链/deploy 相位统一出账（repeat=1）

<!-- doc-supplement: rule-gap · core/trigger-run=1166;core/trigger-event=evt-ServiceSessionCompleted-1797572217870029720;core/trigger-issue=Repository/global/core_system_workservice#516 -->

### 补充条款（rule-gap 自动提案）

- A/B 基线 worktree 必须建在 worktrees/ 同级并带 deploy 子模块实体（git submodule clone 走 ssh 不通，cp -a issue-516/deploy 兜底）
