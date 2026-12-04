# Session — 会话（双轨：Chat 三段式 / Worker 执行体）

| 项 | 值 |
|---|---|
| K8s 对照 | —（类比 kubectl exec 的交互面：会话只装配上下文与改声明，绝不直接动运行实体） |
| 形态 | 机制概念（Session 落 dsh 宿主会话；产物 SessionLog/ContextNotes/draft；Worker Session 另产 session_writeback 结构账） |
| 作用域 | Global / System |
| 状态 | 定稿（本文档=双轨 Session 的落地权威描述；机制层 Relevance/CtxCache/Importance 见 concepts/context.md） |

## 1. 定义（双轨 Session：Chat 三段式 + Worker 执行体）

Session 有且只有两条轨，机制层（背景装配/CtxCache）共用，产出与询问词形分轨：

**轨一·Chat Session（人与文档，三段式）**：

| 段 | 名称 | 一句话 | 触发/结束 |
|---|---|---|---|
| **第一段** | **背景装配** | LLM 描述命令→tag 分析与缓存命中→三路注入→builtin RAG→类似 session→developer_system 仓库发现→层层整理→产出**背景**（≤5k 字，逐块溯源可点击） | 意图进入即开始；背景就绪即结束 |
| **第二段** | **预更新草稿** | 反复 ask 询问；**会话没有命令**——产出永远是**文档预更新（draft）**，命令都到 workflow 的 agent 节点执行 | 用户 apply 草稿即结束 |
| **第三段** | **属性回整** | LLM 判断过程中哪些文档的 ref/tag/重要程度/metainfo 属性要改，**默认自动更新**（`DocApplied` 触发；Judge 闸只闸内容类 Proposals） | apply 事件触发；回整完成即闭环 |

**轨二·Worker Session（Workflow unit:service 执行体）**：run 落到 service 节点时，引擎为该系统的 agent 开的执行会话——

- **只读装配**：沿用第一段背景装配管线（CtxCache/RAG/contextPassing 上一轮上下文注入），**没有 draft 流程**（它是执行体不是咨询面，"会话没有命令"铁律不适用于它——它的命令就是 service ops）；
- **结束写 `session_writeback`**：会话终结时落一份**结构账**（运行态数据，非文档）：`{filesTouched: []（本会话触碰的文件/对象）, verdict: pass|fail|partial（结论）, lessons: []（本次学到的可复用经验条目）}`——跨任务经验账，供下轮同类任务装配注入（经验延续的载体），不进文档面、可丢弃可重建。

**两条铁律**：
1. **会话没有命令**：第二段的会话（chat 面，挂人）**不具备任何命令执行能力**——一切命令执行都由 **workflow 的 agent 节点**（headless agent，agent.md 两类形态）承担。会话的产出物只有一种：**文档预更新（draft）**。
2. **属性自动、内容人审**：第三段的**属性类**（ref/tag/重要程度/metainfo）apply 后**默认自动更新**（LLM 判断，无需逐条审）；**文档内容类**变更永远走第二段 draft→用户 apply 人审，不自动。

## 2. 边界

**是**：背景装配面（上下文获取与整理）；预更新面（draft 生成+ask 循环）；属性回整面（apply 后元数据自动维护）。

**不是**：
- 不是命令执行器（会话零执行；执行=workflow agent 节点）；
- 不是文档内容直改器（内容变更只有 draft→apply 一条路）；
- 不是记忆系统本体（记忆=**CtxCache（热上下文缓存）+ session_writeback（运行时跨任务经验账，运行态非文档）**，concepts/context.md）。

## 3. 第一段·背景装配

**工具面铁律（2026-11-29 用户澄清「会话只有不停的read只读。不能修改系统」）**：
- **会话零执行 ≠ 会话零工具**：chat 会话注入 **global 只读工具集**——查 ServiceDesc 货架（每个系统提供什么能力、能做什么）、`context.find/pack/expand` 读文档、读 Status/事件/run 状态——**全是 read 类**；
- **执行类能力（git clone、跑构建、改代码、发请求写外部）只在 workflow 的 headless agent 节点**——会话工具面不含任何写/执行型 ops，由 profile 权限档机械强制（chat profile 无执行权限），不靠提示词自觉；
- 用户在会话里问「service 能做什么」→ 走只读工具查 ServiceDesc/Interface 货架回答，不能替用户执行。

**管线（顺序即声明）**：

```
意图输入
 ① LLM 描述：把命令改写/描述清楚 → 上下文需求整理
 ② tag 分析：分析这段命令的 tag 与 tag 相关 → 先查 CtxCache 有没有满足要求的缓存上下文
   （命中=直接切片取用，TagCtxShard/ComboCache 机制不变，context.md）
 ③ 三路注入：
   - 工具使用（基础命令规范/默认查询 Skill）
   - service 描述及其 tag（ServiceDesc 货架）
   - global 的 index 及其 tag（DocIndex 顶层目录）
 ④ LLM 描述、获得相应上下文整理
 ⑤ builtin RAG 查询相关文档（context.find/pack/expand）——**核心约束：尽量使用系统查找上下文**，不靠记忆猜
 ⑥ 查找类似 session（导入 session 描述——SessionLog/ContextNotes 近期相关会话）
 ⑦ 经 developer_system 定位相应代码仓库 → 找到仓库（impl/docs 引用链）
 ⑧ 一层层整理，提取出基础的上下文
 ⑨ 产出【背景】
```

**背景（背景块）格式**：
- **默认最多 5k 字**（预算可配，ContextPolicy 域）；
- **每一块有明确标识：哪个资源、哪个文件**（`[ServiceDesc/systems/x/system.yaml]`、`[Doc rule/rule_eng.md]`、`[Repo developer_system→<repo>#<path>]`…）；
- **点击可对应上下文**：控制台会话 ctx 面逐块可点，跳转到对应资源/文档/文件的完整上下文（溯源不是装饰，是日常操作）。

## 4. 第二段·预更新执行

- 会话内**反复沟通/ask 询问**（chat 面，可直接问人——与 headless 询问分轨，agent.md）；
- **先答后改**：会话必须**先回答用户问题**（只读工具查询+人话答复），有 PLAN（改哪些文档、为什么）并经用户确认后才产 draft——禁止不问答、无 PLAN 直接改文档的词形；
- 执行的唯一形态：**把要做的事落成文档预更新（draft）**——`POST /v1/design-docs/draft` 管线（已实现），永远不直接改权威文档；
- **draft 可见+可改+中文小结**：
  1. **draft diff 必须在会话/文档面可见**——改了哪些文档、每处改动可查；
  2. **每个 draft 附 LLM 中文小结**（提示词中文/华夏语境——小结说人话：改了什么、为什么改、影响什么），不是裸 diff 甩给用户；
  3. **用户可继续编辑 draft**（draft 是工作副本不是终稿——改完再 apply），编辑器面已支持 draft 工作副本双视图，会话面入口对齐；
- **【没有命令】**：用户在会话里说"改代码/跑构建"→ 会话把它落成对应文档的预更新（如 WorkflowDesign/ImplDoc 修订），真执行走 doc apply → workflow 的 agent 节点（headless）——**命令都到 workflow 的 agent 节点执行的 agent**；
- 需要时**让用户 apply**（人审闸，唯一写权威入口）；**apply 后进入第三段**。

### 4.1 回答≠直接落库：ref 冲突判定闸（R-SESSION-1）

用户在 ask 询问里的**回答不是可直接写进文档的事实**——它是输入，不是决策。会话拿到回答后，必须先做 ref 冲突判定，再决定要不要落稿：

1. **取 ref**：本次要改文档的 `ref/refs`（frontmatter、metadatainfo.trace）与正文引用；
2. **比对**：读被引用的规则文档（`rule/**`）与相关现有设计文档（`concepts/**`、`systems/**/docs/**`），逐条比对回答——与明文条款相反、覆盖或删改其约束=**冲突**；只补充未规定处且与条款相容=**不冲突**；
3. **冲突则拦下**：**不产 draft、不 apply**；把「ref + 条款原文 + 回答中的冲突点」列给用户，请其裁决或改答（不静默合并、不自行解释成不冲突）；
4. **无冲突才落稿/落库**：落稿与落库同一口径——`POST /v1/design-docs/draft` 与 `/v1/design-docs/apply` 都携 `fromAnswer=true` 与 `refCheck={checked:true, conflicts:[]}`，中文小结写明比对了哪些 ref。写面机械闸：带冲突条款=409（`ref-conflict`，回 `refConflicts`），未声明已比对=409（`ref-check-missing`）。

**为什么不能只靠代码硬编码**：冲突判定是语义活（条款 vs 回答），代码只能校验「声明齐不齐、有没有把冲突交上来」；规则原文必须随 **LLM 提示词**下发（chat 会话 prefix 与 headless/service 执行体 ContextPack 同一段原文，单一真相源），否则模型不知道要先比对，会直接把回答落库。

## 5. 第三段·属性回整

**触发**：`DocApplied`（第二段的预更新被 apply）即拉起——不再是异步 SessionClosed。

**做什么（还是 LLM 判断）**：回看整个过程，判断哪些文档的哪些属性需要更改：
- **ref 属性**（过程中解析/新产生的引用——顺手入册）；
- **tag 属性**（tags/tagRelevance——新主题该打的 tag、相关性升降）；
- **重要程度**（importance 0-100——含防刷分多样性折扣，context.md 算法不变）；
- **metainfo**（metadatainfo 侧车：trace{requires/implements/verifies/…}、digest 等元数据）。

**然后默认自动更新这些属性**（写 metadatainfo 侧车+索引投影，不经人审）。

**自动但不隐身**：属性类回整**免人审**但**必须可见**——每次自动回整落一条属性变更账（哪个文档、哪些属性、改前→改后、由哪次 apply 触发），控制台属性回整账面可查；人看到改错了可以手动改回（属性可逆），但不需要逐条批。

**闸门口径**：
| 产出 | 规则 |
|---|---|
| 属性类（ref/tag/importance/metainfo） | **默认自动更新**（免审） |
| 缓存补全（TagCtxShard 归因裁剪） | 随属性回整自动（缓存=派生物可丢弃可重建，本无风险） |
| 内容级 Proposal | 查重+人审闸保留（内容不是属性；判定裁决只落在内容类） |

## 6. 与旧设计的机制衔接（保留不变）

- **Relevance(A,B) 0-100 全局相关性、Importance 防刷分算法、TagCtxShard 按Tag分片缓存、takeBudget 可调**：全部保留（context.md）——第一段②的缓存命中、第三段的 importance/tagRelevance 回整就是用这套机制；
- **第二段前缀稳定**：反复询问仍在同一会话（保 Prefix KV Cache）——变的只是会话不做执行，不是会话被切碎；
- **DocApplied 相关性阈值重建**（≥75 标 stale）：不变，第三段属性回整后照常触发；
- **归因轨迹记录**（used_effective/queried_irrelevant/missed_in_phase1）：保留，供第三段回整与缓存补全用。

## 7. 与其他概念的关系

- **Agent（两类形态）**：会话挂 chat agent（人的交互面）；执行走 workflow 的 headless agent 节点——本设计彻底贯彻两类形态的边界；
- **Workflow service 节点**：service 内部 agent 的执行载体=**本文档同一 session 机制层**（workflow.md §1.3）——run 落 unit=service 节点 → 引擎为 service 的 agent（`ServiceDesc.instances.agentRefs`）开一个执行 session，`contextPassing` 上一轮上下文（判断结论/plan 与 diff/验收 findings/审批记录）作为**首轮输入注入**，run 挂起在该节点等 session 心跳终结 → 沿表续行且 `history.sessionId` 回填真实会话锚。与三段式的关系：三段式=「人与文档」的会话形态（第二段只产 draft），service 执行 session=「引擎与系统」的会话形态（工具面=该系统 ops，产出=op 执行结果）——机制层（背景装配/CtxCache）共用，第二段「会话没有命令」铁律对它不适用（它是执行体不是咨询面）；执行结束写 `session_writeback` 结构账（§1 轨二），`filesTouched/verdict/lessons` 随 run history 可查；
- **Workflow**：会话预更新 apply → DocApplied → workflow 引擎（developer-loop 主干或 default-task）接管执行；
- **developer_system**：第一段⑦仓库发现的通路（ServiceInstance impl/docs 引用链）；
- **Draft 管线**：第二段的唯一产出通道（design-docs/draft→apply）；
- **ContextPolicy 域**：背景 5k 预算、packLimits、缓存参数的配置面。

## 8. 设计规则

1. **会话零执行**（铁律 1）：控制台会话面不提供任何命令执行入口；会话 agent 的工具面不含执行型 ops。
2. **背景 ≤5k 字逐块溯源**：超预算按 RankScore 截断；块标识缺资源/文件=装配 bug（Lint 级要求）。
3. **属性回整只碰元数据**：第三段永不改文档正文/权威对象 spec——越界即回滚并记账。
4. **默认自动、例外人审**：属性自动更新如需关闭（`autoMeta: false`），ContextPolicy 域可配；内容类永远人审。
5. **第一段约束**：尽量使用系统查找上下文（RAG/缓存/索引优先）；类似 session 只导入描述不导入全文。
6. **回答先过 ref 冲突判定**（R-SESSION-1，回答≠直接落库）：agent 询问得到的回答不是可直接落库的事实；先按 ref 读规则/现有设计文档比对，冲突则拦下并给出冲突条款（ref+原文），无冲突才产 draft/apply。该规则必须随 LLM 提示词下发，代码闸门只做声明/冲突兜底，不得替代语义判断。

## 9. 会话内容契约：富类型展示与复杂 ask

### 9.1 富类型展示（两条会话形态共用同一渲染管线）

**Chat Session 与 Workflow/Worker Session 的转录共用同一渲染管线，零双源**：

- **正文=Markdown，词形白名单**：标题（h1–h6）、代码块（pre+code，带语言标签）、表格（table/thead/tbody/th/td）、引用块（blockquote）、行内强调（em/strong/del/行内 code）、图片（img）、链接；白名单外词形不渲染原样转义；
- **工具调用=卡片词形**：工具名+时长+折叠步骤，**不裸吐 JSON**；
- **渲染落单一模块**：web `render/md.js` 词形白名单——Workflow 会话的节点产出区复用同一管线，**禁止第二套渲染器**。

### 9.2 复杂 ask（结构化提问）= 一等会话能力

工具词形 **`ask_user_question`**，载荷 `questions[]`，每题字段：

| 字段 | 形态 | 说明 |
|---|---|---|
| `id` | string | 稳定键（回答回指锚） |
| `question` | string | 题面 |
| `header` | ?string | 短标题 |
| `detail` | ?string | 补充说明 |
| `options[]` | ?[]{label, description} | 选项（label+一句描述）；**可空=自由输入** |
| `multiSelect` | ?bool（缺省 false） | 多选开关 |

语义：`options` 为空=开放回答；有 `options` 且 `multiSelect=false`=单选；`multiSelect=true`=多选；**用户跳过某题=该题不产生答案**（不得把跳过当默认选）。

### 9.3 作答通路（headless 与 console 同一契约）

- **console**：前端按 `callId` 渲染作答卡，走宿主 `chatFaces.answerQuestion`；宿主旧版未接线时**降级** `POST /core-console/chat-answer`（同载荷）；两条通路都缺席=显式错误词形，**绝不把「普通消息发送」冒充「已回答」**；
- **询问状态机**：`pending`（可迟答/continued）→ `settled`（答案批）→ `closed`（失败销账）；
- **「Agent 辅助」页**：按 `callId` 折叠展示全部未答题（跨会话扫最近 40 个会话的转录）。

### 9.4 Workflow agent 节点 / Worker Session 同样可发起 ask

审批闸、越权授权弹窗（permission.md 规则 6/7）、人工确认（危险动作）**都复用同一 `ask` 词形与作答通路**——ask 是会话层通用能力，不绑定 Chat Session 专属。

## 10. 可行性分析（含现状账）

| 环节 | 状态 |
|---|---|
| builtin RAG（contextidx：`/v1/context/index\|find\|relevance`） | **已实现部署** |
| draft 预更新→apply 管线（design-docs/draft + apply） | **已实现部署** |
| tag 池/metadatainfo 侧车/docrepo 元数据直出（#/tags 面已落地） | **已实现部署** |
| SessionLog/ContextNotes 近期 session 记录 | **已实现** |
| CtxCache/TagCtxShard 机制（context.md） | 设计定稿（部分随 contextidx 落地） |
| 第一段⑨背景块溯源点击（会话 ctx 面逐块跳转） | **未实现（UI 轮）** |
| 第一段⑥类似 session 检索面 | 部分（SessionLog 在，检索排序面未接） |
| 第一段⑦developer_system 仓库发现自动化 | **未实现（引用链在，自动定位未接）** |
| 第三段属性回整器（apply 触发+默认自动） | **未实现（declared-deferred）** |

| 风险 | 等级 | 说明 | 缓解 |
|---|---|---|---|
| 背景 5k 装不全 | ⚠️ 中 | 大任务上下文超预算 | 块化按 RankScore 截断+第二段 JIT 补拉（context.find 不变） |
| 属性自动改错 | ⚠️ 低 | LLM 误判 tag/importance | 只碰元数据可随时人工改回+归因轨迹可审计 |
| 会话被误当成执行器 | ⚠️ 中 | 用户在会话里要求直接跑 | 规则 1 工具面无执行 ops+话术引导落 draft |
| 第三段漏回整 | ⚠️ 低 | apply 后回整器未拉起 | DocApplied 事件驱动+漏回整=下轮第一段②缓存缺失可见 |

**结论：可行。三段中两段半的底座已实现（RAG/draft/tag 面）；本次改造主要是管线重排+闸门收窄+两个新面（背景溯源 UI、属性回整器）。**

## 11. 业务域层的 session 形态 + 对话回合规范

scope-service 的 agent 跑两种 session 形态（咨询态=三段式只产 draft / 执行态=workflow service 节点产出 op 结果），差异在 `sessionScheme`/`llmPrompt`/`docsPolicy.read`；软隔离=默认看多少≠能看到多少（onDemand 下钻）；对话回合规范（读→答→盘→问→PLAN→确认→draft+中文小结→可改→apply→属性回整→对账）——**权威=[scope-system.md](scope-system.md) §5**（本文只留指针）。

## 12. 待决问题

见 open-questions.md#session

## 13. 审阅标注区

| 标记 | 位置 | 说明 |
|---|---|---|
| | | |
