---
name: rule-eng
docType: Rule
scope: core_system
ownerRefs: [{kind: ServiceDesc, name: core_system}]
---
# Rule — 工程规则（R-ENG）

> 所属：[rule.md](rule.md) 规则目录。规则 ID 全局稳定，拆分不改号。

## R-ENG-1 默认代码语言

默认用 **Go / TS** 写代码：

| 层 | 语言 | 说明 |
|---|---|---|
| 控制面服务（cored/igniter/驱动/后台） | Go | workservice 仓默认 |
| dsh 插件 / 前端 / 脚本胶水 | TS（或 JS ESM） | dsh 生态是 ESM+JS；插件用 JS/TS 直写 |

其他语言只在该生态强约束时使用（如 dsh 插件生态内不用 Go）。

## R-ENG-2 数据库初始化幂等

涉及数据库（ops DB SQLite 等）的实现必须带**幂等初始化脚本**：建表/迁移随代码版本走，重复执行无副作用，冷启动时自动补齐（对齐 P4 幂等硬契约）。

## R-ENG-3 Connector 驱动仓库归属

**代码承载的部署能力按小概念归 deploy-system 的 git 仓库**：

| 项 | 口径 |
|---|---|
| 归属 | 凡以代码承载的部署能力（ConnectorOps 驱动、通道适配、工具型 skill 实现等）一律归 **deploy-system**（默认实现=default-deploy-system）管理的 git 仓库 |
| 命名 | 按小概念建仓 `connectops-<concept>`：如 `connectops-chrome`、`connectops-dsh`、`connectops-opencode`、`connectops-gh`（builtin 系统默认使用 github → 该仓） |
| 生命周期 | 声明（docs/scheme）→ 仓库代码 → **build 生效** → 运行时；**每次变更必定提交**（override 亦同，github 等远端一样走提交，不存在"运行时改代码"） |
| 构建产物 | digest 入账（幂等，P4）；未 build 生效的实现不得被运行态引用（缺口可见=`execution=unbound`） |
| 豁免 | core_system 引擎本体（workservice/plugin）不在此列；随引擎打包的最小驱动（gitfs/dsh 等）保留在 `core_system_workservice/connectors/` 并注明理由 |

- 依赖方向恒为：deploy-system 仓 → workservice 契约层（connectors 五方法接口），反向禁止。
- 旧口径的"用法型/通用型"分类由本模型吸收：分仓判据=是否属于**部署能力代码**，不以跨部署复用性区分。
- 已迁移：common_connector→connectops-mail（common_connector 按模块逐个拆分、邮件模块首拆独立成仓；后续模块各自独立 connectops-* 仓；新代码一律 `connectops-*`）。
- **宿主工具面贡献不算 connector 驱动**（E5b 归属裁决）：agent-comm 四 op 工具是 core_system_dsh_plugin 对 dsh 宿主 `ctx.tools.register` 的贡献——进程内通道、无独立通信栈，工具宿主=plugin 仓本体，不建新仓；声明集种子（ConnectorOps/WorkService 对象）是文档库数据，非代码。

## R-ENG-4 Scheme 值修改 vs 触发代码改动的判定边界

1. **只改已支持的 Scheme 值与行为描述 → 免改代码、声明即生效**：
   - 当用户或 Agent 编排新流程/调整系统行为时，若现有代码驱动与 `aspect` 契约已支持该能力，**只需修改 Scheme / TaskScheme 的值、参数组合或行为描述**；
   - 经 Apply 写入 SQLite `docs DB` 后即时生效，**不新建/修改代码仓库，不触发重编译**（彻底保留 TaskScheme 声明式编排的敏捷性）。
2. **Scheme 值不被现有代码支持或 Scheme 契约本身改动 → 必触发代码改动**：
   - 当改动引入了现有代码不支持的枚举值/驱动 `op`/新参数，或修改/新增了某 `aspect` 的 Scheme 结构契约（`scheme 改动`）时，系统将其判定为 `execution=unbound / scheme-contract-changed`；
   - **必须自动触发对应的代码改动任务**（按 `aspect` 路由至 `core_system_workservice` 或 `connectops-<concept>` 仓库修改代码、build 生效并提交 git）。

## R-ENG-5 多任务并发调度

1. **无关才并发**：无依赖 + `touches` 写集不相交 + `exclusive` 不冲突，才允许同时开 agent；任一不满足=串行/blocked。
2. **默认保守、可调**：`scheme.runtime.taskScheduler` 的 `maxConcurrent/perService/perRepo/leaseTtl` 可经 Apply 调整；单任务 `limits` 只收紧不放宽。
3. **隔离工作区**：代码任务用 worktree/branch；落地走合并队列；不得并发写 main。
4. **每任务一 session**：宿主 spawn 桥固定命令/参数，载荷不进 shell；单飞 + 租约 + 幂等。
5. **失败隔离**：失败只阻塞依赖者，无关任务继续；重试上限后 failed+Escalate，不静默重试。
6. **可观测**：Task.status + `TaskStateChanged` + 任务中心；会话/工作流/节点可互跳。

判据：两个无依赖且写集不相交的任务并发 running；同 repo 默认串行；调整上限后生效且留痕；失败任务不拖垮无关任务；任务中心可见阻塞原因。

## R-ENG-6 并发工作分支与 worktree 规约

1. **分支命名**：一切并发/agent 工作分支一律 `agent/<name>` 前缀（`agent/scheduler`、`agent/console`…）；不得裸用 `docs/*`、`feat/*` 等散名；`main` 只收合并结果（根目录=main 不留未合并工作）。
2. **worktree 位置**：worktree 一律放项目根下的 `worktrees/<repo>/<branch-slug>`（如 `self-recursive-agent/worktrees/core_system_workservice/agent-scheduler`），**不放系统临时目录根（/tmp 等）与仓库工作树内**——临时目录会被清理、散放会与其他会话互撞。
3. **生命周期**：合并进 main 后立即 `git worktree remove`；分支保留至确认无回滚需要再删；未合并的 worktree 不得强删。
4. **判据（机读）**：`git worktree list` 每仓只剩主线；`git branch` 无 `docs/*|feat/*` 类散名；`worktrees/` 下每个子目录对应在册 agent 分支。

## R-ENG-7 单文件行数硬上限（dist 不入库）

一切代码文件（`.go`/`.ts`/`.js`/`.jsx`/`.tsx`/`.css`/`.html`/`.sh`/`.py`/`.mjs`/`.cjs` 等一切代码与标记语言）**不允许超过 800 行**（含注释与空行）。

1. **超限必须拆分**：Go 按职责拆文件/子包；TS/JS 按模块/屏拆；CSS 按组件域拆。拆分原则=**单一职责、命名可寻址、不改行为**（重构零语义变化）。
2. **构建产物不入库**：`dist/` 等构建产物**不再豁免而是禁止入库**——tracked dist 文件=违规；产物本地构建（`npm run build`）或 env 指路（如 `CORE_CONSOLE_WEB_DIST`）供运行面解析；`.gitignore` 必须含 `dist/` 形态。
3. **checker**：[core_system_instance:tools/docs-lint/max-file-lines.sh](core_system_instance:tools/docs-lint/max-file-lines.sh)（type=lint，机械可判）：`git ls-files` 遍历 tracked 代码文件，awk 数行，>800 即红并输出文件名与行数；tracked `dist/` 构建产物=违规红行；豁免仅剩 lockfile 形态（`*.lock`、`pnpm-lock.yaml`、`package-lock.json`、`go.sum`）。
4. **判据（机读）**：① lint 脚本 exit 0；② 超限文件清单与 tracked dist 清单均为空；③ 新增文件默认受检（受检集合=git ls-files，无需登记）；④ 豁免仅限 lockfile（dist 已从豁免转为禁入）。

## R-ENG-8 临时/验证文件规约

1. **位置**：一切临时文件与验证产物（截图、探针脚本、一次性 fixture、构建旁产物）默认放**仓库内 `tmp/` 目录**——不放仓库根、不放系统 /tmp（会被清理且跨会话互撞，理由同 R-ENG-6 worktree 规约）。
2. **永不入库**：`tmp/` 与常见临时产物形态（根级 `*.jpeg`/`*.png` 等）必须进 `.gitignore`；验证截图等验收证据若需长期留存，改放 `acceptance/<主题>/` 走正式文档入库（instance 仓分层例外），不谎称临时文件。
3. **checker**：mode=agent——agent 侧自查：产生临时文件即落 `tmp/`；`git status` 出现根级临时形态即移入；提交前 `git status --short` 零意外 untracked。
4. **判据（机读）**：① 各仓 `.gitignore` 含 `tmp/`；② `git status --short` 无根级截图/临时产物；③ 临时文件唯一合法仓库内位置=`tmp/`。

## R-ENG-9 数据零编造

**默认就是不编造数据**——一切展示/投影/统计/报告/产物面，缺省=只呈现真实存在的数据；没有数据就诚实显示没有。

1. **展示面**：无数据=诚实空态（「暂无 / 0 / —」显式缺席形态），禁止一切假数据（假模板卡、假历史账、幽灵词条、占位假数字、写死的示例值）；空态不得谎称有内容。
2. **投影/统计面**：count/列表/时间线一律来自真实账目源（事件账/run 账/会话账/对象库），不推算、不脑补、不编造默认值；投影缺席=显式 null/「缺席」标注（「不谎称空对象」口径），缺口如实可见。
3. **Agent/LLM 产物**：判决、摘要、报告只依据真实输入（被审物原文/账目/对象当前）；输入不可得=显式「（被审物不可读 / 缺席）」占位，不编造内容谎称真实判断（审批判决 subject 占位即先例）。
4. **修复方向**：数据缺失的修复=修数据链（投影注册/心跳回写/快照字段补全），**不是展示侧造数兜底**——「core-headless 相关任务/会话恒空」类问题修投影断链，不在前端造卡充数。
5. **判据（机读）**：① 任一展示数值可溯源到真实账目源；② 展示层零硬编码示例数据/零 mock 充数（fixtures 仅限测试）；③ 空态语义=真实缺席且可见；④ LLM 产物含显式不可得占位而非虚构。

## R-ENG-10 实现对账六判据

文档↔实现交叉对账与文档更新审批的**判定规则**，六项逐项过（尤其文档更新审批时）：

1. **完善**——覆盖该面全场景不缺角，边界与异常路径有形态；
2. **解耦**——不新增耦合与双源（同一语义单一权威源，引用不复制）；
3. **可自动化运行**——引擎/巡检/测试能自动执行与机械验收（grep 清零、回归锚、机读判据）；
4. **可用**——当前链路真能跑通（实际可验，不以声明面谎称）；
5. **可扩展**——留扩展位（枚举/adapter/配置面），增量不破既有（零翻转范式）；
6. **界面设计以人为本**——用户语言、可达、可恢复；要能用，且要好用。

用法：文档更新与审批时逐项判定（DocumentDiff 判决文档逐项给判定形态，权威源=本条）；对账裁决「实现更完善→更新文档 / 文档更完善→提 issue 触发实现」同一把尺。

## R-ENG-11 仓库外补丁目录禁止（最终一致性）

**一切代码/文档修改直接落各自主仓**——禁止在仓库外建「补丁/暂存/待合并」目录（`_fixNNN/`、`patch-work/`、`stash-dir/` 等形态）作为工作概念，再倒灌回仓。

1. **最终一致性**：仓库工作树=唯一事实源（single source of truth）；仓库外的修改副本没有投影、没有 run 账、没有 approval 留痕，天然分叉——「改了但没提交」对系统等于不存在。
2. **历史面**：一切变更历史只住两处——**git 历史**（commit/分支/tag）与 **sqlite 账**（apply_log/run 账/审批账）；临时探针若确需存在，走 R-ENG-8 `tmp/` 且不入库、用完即删。
3. **checker**：mode=agent——agent 侧自查：修改任何仓内容前先确认工作目录在仓内（`git rev-parse --show-toplevel`）；`ls` 出现仓库外补丁形态目录即迁移进仓或删除。
4. **判据（机读）**：① 仓外零补丁形态目录（`_fix*`/`patch*` 等）；② 每笔落仓修改有 git commit 锚；③ 历史可由 git log / sqlite 账双面回查。

## R-ENG-12 功能拆解按模块归属（实现落在所属模块的实现面）

做功能拆解时先回答一个问题：**这块实现属于哪个模块**（哪个 ServiceDesc / plugin / builtin 系统）——
然后实现就落在该模块自己的实现面，**不落进调用方模块**。

| 层 | 归属位置 | 不允许 |
|---|---|---|
| Go 逻辑 | `internal/<module>/` 自持口径、进程内状态（如单例采集器）、错误形态；模块自带 `Face`/handler | 业务语义散落在通用路由/调用方包里 |
| 路由 | 通用读路由只做**注册一行**（`mux.Handle("GET /v1/x", mod.NewFace())`） | 在通用路由里持有插件的状态与换算 |
| 前端 | `web/src/screens/<module>.js` 自持渲染、单位换算、刷新定时器；页面只**挂载**（调 block + hydrate） | 把别的模块的读数/单位/定时器写进本页屏文件 |
| 声明 | `systems/**/<module>.yaml`：`pages.mount` / `pages.zone` 指路真实挂载位 | 声明一个没有路由的独立页，与实现不一致 |

**反例**：本机资源采集先塞进 `internal/apiserver` 的通用读路由、渲染塞进
`devops-sre.js`——改一个口径要跨三处改，且 SRE 屏替部署模块背口径。收口后：
`internal/hostmetrics`（含 `face.go` 自持读面）+ `web/src/screens/deploy-metric.js`
（自持块/单位/10s 定时器），SRE 页只剩两行挂载。

**与 R-ENG-3 的边界**：读本机 `/proc` 的**只读采样**（如 builtin-deploy-metric 的 hostmetrics）
属引擎内最小驱动（与 `metricsrc`/`metricsinfo` 同类），不是「以代码承载的部署能力」，不迁
`connectops-*` 仓；一旦要跨机采集/入库/告警（需要通道与凭据），即按 R-ENG-3 迁出。

**验收判据（机读）**：把模块文件搬走，调用方只应留下「一行挂载」与「一个挂载位断言」；
`grep` 调用方文件里不得出现该模块的单位换算、刷新周期、读面 URL 字面量。

终态制：本文档只展示最终结果，变更历史只在 git 历史（[rule.md](rule.md)）。


## R-ENG-13 代码禁止注释

交付代码（Go/TS/JS/Shell 等一切源文件）不得包含注释——行注释、块注释、doc comment 都不允许。说明靠自解释命名与 docs/ 设计文档承载；确需解释设计意图写入设计文档，不在代码内留注释。lint：源文件出现注释即红。

## R-ENG-14 国际化默认英文

国际化默认语言为英文；所有报错兜底文案必须为英文（不得出现未翻译中文兜底）。国际化实现走 JSON 资源文件 + 稳定 key 引用（代码不得内联字面量文案，统一 i18n key 调用）；key 用小写点分路径；en 为 fallback 资源，缺失 key 回退 en。


## R-ENG-15 静默失败禁止

一切写操作（POST/PUT/DELETE/审批动作/草稿入库）失败必须同步回显：后端回结构化形态（状态码+对象名+原因码），前端 toast/inline 必现；异步失败（草稿入库、事件发布）同样必须产生可见错误。验收：任意写面故意 4xx/5xx，页面 2s 内出现含对象名的错误。零响应死点不得存在（#307 先例）。

## R-ENG-16 内部空值不得漏到 UI

undefined/null/空串禁止原样渲染进模板；模板层统一空值兜底（占位「—」或显式错误态）。业务计数为空=0 或「不可用」形态，不得出现字面 undefined（#12「undefined 处变更」先例）。

## R-ENG-17 事件类型发布前 scheme 注册校验

publish 未注册事件类型必须在启动期/编译期被 checker 拦截（扫描代码事件形态 vs scheme.eventTypes），不得运行时 404（#13 EscalateAnswered 先例）。

## R-ENG-18 闸门幂等：同 dedupKey 在途唯一

同 dedupKey 已有在途 run 时，重复触发必须合并（计数+1）或显式拒绝，禁止平行新建 run；重派场景沿用新生代幂等键约定（#298）。

## R-ENG-19 悬挂状态必须可操作

run 进入 Paused/AwaitingApproval/suspended 的同时，必须在审批屏或 run 详情页产生可操作的放行/终止入口；无入口=lint 红。卡相位超阈值必须写结构化原因（挂哪个节点、为何、预计），不写「不编造」式搪塞形态（#7/#13 先例）。

## R-ENG-20 业务计数单源

同一业务计数（待批数/待办数）全站只有一个权威接口；前端各页不得自行推算；badge、tab、顶部提示、API 字段必须同源同值（#6/#9 先例）。

## R-ENG-21 修复提交规约

fix 提交必须：①引用 issue 号；②附锚测（形态/回归各≥1）；③登记兼容形态（错误形态二分：凭据在账=权限不足 / 无凭据=未登录，此类形态变化写进提交与测试）。现状良好实践（#307/#308/#312）成文防退化。

## R-ENG-22 设计五律（scheme 驱动，任何设计必经）

任何设计（新功能/新产物/新连接）一律按以下五步落，缺一步=设计不完整（评审按此对照；五步展开与先例索引见 [design-five-laws.md](design-five-laws.md)）：

1. **先有内置设计文档**：设计先落 builtin 设计文档（core_system 内 Doc/Concept），写清问题、判据、形态——没有文档的代码不带进主干。
2. **文档配 scheme**：设计文档必须有对应 scheme 描述（kind 注册 + 字段形态 + 校验形态），文档与 scheme 一一对应，改一必改二。
3. **代码=scheme 的翻译器**：实现层不发明第二形态——代码只是把 scheme 声明翻译成行为；形态冲突时 scheme 是唯一权威（对照 R-ENG-4 判定边界）。
4. **连接也走 scheme+固定机制**：模块间连接（事件/触发/产物引用/渲染分发）不用点对点硬编码——统一经 scheme 声明 + 固定机制（adapter registry、capability 矩阵、事件总线形态）完成，杜绝点对点私约（#394 RenderAdapter、#395 关闭判据面先例）。
5. **脚本也 ref**：凡是可执行件——哪怕是 builtin 自带脚本/内联命令——一律以 ref（对象引用/仓库路径+digest）声明与引用，禁止内联裸串；builtin 无豁免（对齐 R-ENG-3「每次变更必定提交」）。

## R-ENG-23 仓库分工与 publish 纪律（2026-12-09 用户裁决）

文档更新与 publish 必须**先判仓、再动手**——放错仓=返工重提，不是小事：

1. **三仓职能**（权威口径=core_system README「仓库分工」节）：
   - `core_system`：Goal/需要干啥 + 核心系统概念 + scheme 类型定义。不放实现规则、运行时数据、脚本。
   - `core_system_instance`：goal 怎么实现——具体规则文档、Workflow 全文（可展示可 publish）、scheme 模板与具体支持、ux/code 规则、工程规范、skill 与经验。
   - `core_system_workservice`：代码，instance 文档 scheme 的实现承载。
<<<<<<< HEAD
2. **改动落点判定**：讲「是什么/该是什么」→ core_system；讲「怎么做/做到没有」→ core_system_instance；「可执行」→ workservice。一句话跨两面时拆两份、各自进对应仓、互相留指针（形态同源）。
3. **publish 纪律**：声明面（core_system）与实现面（instance）分开提交；同形态跨仓改动同 commit 窗口内跟改；运行时数据（事件锚/实例绑定/巡检判例/缓存）不进公开仓——运行时由 cored 数据库管理，publish 只导出声明与文档。
4. **脚本不入概念仓**：checker/工具一律 core_system_instance `tools/docs-lint/`（概念仓零脚本，checker 路径形态=`core_system_instance:tools/docs-lint/<script>`）。
=======
2. **改动落点判定**：讲「是什么/该是什么」→ core_system；讲「怎么做/做到没有」→ core_system_instance；「可执行」→ workservice。一句话跨两面时拆两份、各自进对应仓、互相留指针（形态同源）。
3. **publish 纪律**：声明面（core_system）与实现面（instance）分开提交；同形态跨仓改动同 commit 窗口内跟改；运行时数据（事件锚/实例绑定/巡检判例/缓存）不进公开仓——运行时由 cored 数据库管理，publish 只导出声明与文档。
4. **脚本不入概念仓**：checker/工具一律 core_system_instance `tools/docs-lint/`（概念仓零脚本，checker 路径形态=`core_system_instance:tools/docs-lint/<script>`）。


## R-ENG-24 零冗余零兜底（2026-12-10 用户裁定）

配置与代码**不允许兜底通路**——同一件事只允许一条取值路径：

1. **配置单通路**：一项配置只从一个声明面读取（root scheme 的声明叶子/约定文件）。旧通路（env/flag/散点 fallback）在声明面生效后**即删**，不保留「兼容窗口」「末位兜底」——两套通路并存=真错误被旧通路掩盖，缺口永远不可见。
2. **失败显式**：读不到就是读不到，走 off/failed 形态显式暴露（stderr/投影留痕），不静默降级到「次优但能用」的旧值。静默兜底=故障延迟放大。
3. **缺省值进代码**：合理的默认值是代码常量（约定优于配置），不是「env 缺了再猜一个」的第二取值链。默认推导只允许一条，推导过程 stderr 可见。
4. **判定口径**：review 时问「这个值有几种来源？」——答案必须恰好是 1。多于 1=冗余罪，删到 1 为止；0=配置缺口，显式报错而不是编一个。
>>>>>>> origin/main
