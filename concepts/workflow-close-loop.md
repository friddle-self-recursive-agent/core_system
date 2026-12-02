# Workflow — 交付闭环最佳设计（gh-issue-trigger 实证版）

| 项 | 值 |
|---|---|
| 形态 | 设计文档（Concepts 级）：workflow 的**交付闭环不变量**与闸位设计 |
| 作用域 | Global（内置 workflow 与用户自有 workflow 同规） |
| 源起 | 2026-12-01 一整天「issue 修了但关不掉 / 关了但没修」的实战纠正（68 → 0） |
| 状态 | 定稿（终态制，rule/rule.md）；后续新 workflow 按本文自查 |

## 0. 一句话

> **修复（fix）与交付（deliver）是两张账，关闭（close）只能由「交付账」触发，且证据必须来自基线分支本身。**

workflow 引擎的相位机只保证「流程走到了哪」，不保证「外部世界真的变了」。本文把外部世界的一致性要求，写成可机检的闸位。

## 1. 问题总账（全部有 run/commit 实证）

| # | 现象 | 证据 | 根因 | 修复 |
|---|---|---|---|---|
| P1 | issue 修完永远不关，open 只增不减 | 12-01 早 open=68，当日仅 1 条被人工关 | Workflow 文档明文写死「修完不自动关闭（保持 open）」——**政策错误** | `60cf212` 改为 fix 项验收通过即 `issue-close` |
| P2 | 关闭依据只有「验收轨迹」，没有落地 | #206/#207/#211/#215/#220/#222 被标 completed 但 main 上零 commit | 关闭闸只看 `Verifying→Feedback` 轨迹 | `c5e7a4c` 加 **worktree commit 证据闸** |
| P3 | 分支自嗨也算关 | #192/#199/#224 的 commit 只在 `agent/issue-N`，main 没有 | 证据闸只查 worktree，不查是否并入基线 | `0fb09c6` 要求 **commit 已在 `origin/main`** |
| P4 | 「已处理」判据被文本骗过，issue 永久 defer | #185 回评写 `commit=7f0c1cf`，该提交不在 main | handled 判据只认回评词形 | `9fb027c` 回评 commit 必须在 main，否则按失败链 |
| P5 | dev 会话没建 worktree，审计在干净基线上「通过」 | run 1052/1054：无 worktree 却 Verifying 通过 | 审计 target 缺席时回落声明值=基线 | `6c4e5e5` fix 项无 worktree → **审计显式失败** |
| P6 | 合并完成后没人回头关 | #146/#158/#172/#185/#224/#230 均已 merge 进 main 却全 open | 子链 Feedback 关闭早于父链 Releasing 合并（时序错位） | `45f8357`+`3f4e35b` **推送后对账关闭**（取证走 main 日志，挂进批量路径） |
| P7 | 父链 Releasing 空跑，分支留本地 | run 1079：父 converged@Releasing，`agent/issue-137/156` 未并 | 批量分诊的分支集来自 `run.SubRuns`（装配层投影滞后=空） | `447e399` 空集时按 `agent/issue-*` 前缀兜底 |
| P8 | 批处理闸无稿 → escalate → 永久挂起 | run 1026/1034/1035 挂 9h、inbox 无卡 | 六判据全「人审待判」→ 超险转人工，且判决文档同名幂等不重判 | `bef7e78`/`c33b4ee` **无稿=无风险自判放行**；`c13d477` 判决文档写 `decision=grant` |
| P9 | connectops 静默 off，回评/关闭整天空转 | 129 个 Feedback-converged run 零 `connectops-run` 行 | 交付类节点「零翻转」设计：未装配=纯查表推进且不报错 | `3f318e8`（loop 自修）+ 配置落盘 `cored.env` |
| P10 | 点火无效（孵化事件被吞） | dedupKey 唯一但零 run | `ingest.group.by: issue` 对无 issue 锚的批事件同组去重 | 已提 #230（待修） |
| P11 | 同一批双父扇出，修复做两遍 | run 945/946 各扇一套，#221 出现两个子 run | 父 run 无批指纹去重 | 已提 #227（待修） |
| P12 | dsh 重启后合判恒无回执 | run 1082/1083 failed，`inner enter` 后无 `http-do` | inner 直调缺独立超时/自检，卡死在 enter→start 之间 | loop 自修 `2f29a60`（trace+超时+重启自检） |
| P13 | 页面看不到版本 | `/v1/version` → `injected:false` | 构建未注入 ldflags | `e5918a7` 起带 `-X main.buildVersion/Commit/Time` 构建 |

**共同模式（三类）**
1. **证据面太浅**：用「流程走过的痕迹」代替「外部世界的状态」（P2/P3/P4/P5）。
2. **时序错位**：在合并前要求关闭，或合并后无人补账（P6/P7）。
3. **静默失能**：配置/依赖缺席时选择「零翻转不报错」，等于交付面悄悄关掉（P8/P9/P10）。

## 2. 最佳设计：八条不变量

每条都可机检——违反即 run 失败或显式上报，不许静默。

### I1 交付账与修复账分离
- **修复账**：子链 converged + 审计通过（代码/文档真的改了）。
- **交付账**：变更已在基线分支（`origin/main`）可见。
- 关闭只读**交付账**；修复账只决定「要不要进合并」。

### I2 关闭证据 = 基线分支上的提交
判据唯一：`git log origin/main` 里存在锚定该 issue 的非 merge 提交（subject 含 `#N` 且以 fix/feat/docs 起头）。
- worktree 有 commit ≠ 交付（P3）
- 回评写 commit ≠ 交付（P4）

### I3 合并后必须回头对账
父链 `repo-push` 成功后，对每个子链 issue 重跑 I2 判定 → 真关；不通过则保持 open 并留 `[delivery-gap]` 日志。
> 依据：关闭发生在合并之前是**结构必然**（子链先收敛），所以「补关」不是补丁，是流程的一半。

### I4 审计对象必须是被改的那个工作树
- 子链 fix 项 → 审计 `worktrees/issue-<N>`；
- worktree 缺席 → **审计失败**（不得回落基线）；
- defer 项不进 Verifying，直接回评。

### I5 门闸无变更面 = 无风险，自判放行并报告
审批闸若没有待批稿（对象本身无草稿），风险不成立 → `granted/risk=low/SelfJudged`，判决文档写 `decision=grant`。
> 反面：escalate 转人工后没人看见（inbox 无卡）→ run 永久挂起（P8）。

### I6 判决幂等必须带代次
判决文档的幂等键纳入**策略指纹**（autoCriteria/maxRiskLevel/judge 版本）或给 escalate 判决设 TTL；否则策略修好了，旧判决仍把 run 钉死（P8 的 1026/1034/1035）。

### I7 交付类节点 fail-closed
`issue-comment` / `issue-close` / `repo-push` / `release-publish` 在通道未装配（connectops=off 等）时 → run **显式失败** + 启动自检发 `Escalate`。
> 「零翻转」只允许用于观测类节点，不允许用于交付类节点（P9）。

### I8 事件去重必须区分「批事件」与「issue 事件」
- issue 事件：`dedup = gh-issue:<repo>:<n>`，可按 issue 分组。
- 批事件：`dedup = <调用方唯一键>`，**按 dedupKey 分桶**，不进 `group.by: issue`。
- 父 run 另需**批指纹**（issue 集合 hash）去重，防双父（P10/P11）。

## 3. 修订后的相位机（gh-issue-trigger）

```
父链：Idle(拉批) → Analyzing(合判) → AwaitingApproval(自审批)
      → Planning(fanout) → Reporting(交叉汇总)
      → Releasing(repo-push：逐支 rebase → 合并 → push)
      → 【推送后对账】按 I2 逐 issue close   ← 新增，恒定动作
      → Feedback(父汇总回评：关了几条/留了几条及原因)

子链：Planning(doc-apply) ──defer──→ Feedback(只回评，留 open)
      └─advance→ Executing(dev 会话：建 worktree + 分支 + commit)
                → Verifying(审计 worktree；缺席=失败)
                → Feedback(回评 + 尝试关闭；未合并=跳过，由父链补关)
```

**关键点**：子链的 `issue-close` 是**乐观尝试**（合并前多半会跳过），真正的关闭责任在父链 Releasing 之后的对账。两处共用同一证据函数，避免双源漂移。

## 4. 落地检查清单（新 workflow 自查）

- [ ] 关闭动作只在「交付账」为真时触发（I1/I2）
- [ ] 合并步骤之后有对账关闭（I3）
- [ ] 验收对象=被改工作树，缺席即失败（I4）
- [ ] 审批无稿时自判放行且判决文档与动作同源（I5）
- [ ] 判决幂等键含策略代次或 escalate 有 TTL（I6）
- [ ] 交付类节点未装配即失败 + 启动自检上报（I7）
- [ ] 批事件按 dedupKey 分桶，父 run 有批指纹（I8）
- [ ] 版本注入（`-X main.buildVersion/Commit/Time`）+ 前端 dist 与后端同源发布（P13）
- [ ] run 卡可自证：谁改的、改了哪几个文件、commit、合并到哪、为什么关/为什么没关

## 5. 观测面（与闸同源）

| 观测 | 落点 |
|---|---|
| 交付缺口 | run note `[delivery-gap]` + `deliveryStatus=local-only` |
| 关闭跳过原因 | 日志 `issue-close 跳过（…）：未并入 origin/main / 无落地 commit` |
| 闸判决 | `DocumentDiff/inneragent-approval-run<N>`（含 decision/risk/六判据） |
| 批次关闭账 | 父链 Feedback 回评正文（关 N 条 / 留 M 条 + 原因） |

> 原则：**闸的判据、日志的词形、回评的正文、页面的读面**必须是同一份事实的四种投影，不许各自成账。

## 6. 反例清单（历史踩坑，勿重犯）

1. 「先关再合」——子链关闭时分支还没并（P6）
2. 「worktree 有 commit 就算交付」——分支停在本地（P3）
3. 「回评说有 commit 就当已处理」——文本可伪造/过期（P4）
4. 「没 worktree 就审基线」——假验收（P5）
5. 「没稿就 escalate」——转人工后无人可见 → 永久挂起（P8）
6. 「未装配就零翻转」——交付面静默关掉（P9）
7. 「按 issue 分组去重批事件」——点火无效（P10）
8. 「父 run 无指纹」——双父重复扇出（P11）
