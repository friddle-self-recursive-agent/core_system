# Workflow — 交付闭环不变量

| 项 | 值 |
|---|---|
| 形态 | 规则文档：workflow 的**交付闭环不变量**与闸位设计 |
| 作用域 | Global（内置 workflow 与用户自有 workflow 同规） |

## 0. 一句话

> **修复（fix）与交付（deliver）是两张账，关闭（close）只能由「交付账」触发，且证据必须来自基线分支本身。**

workflow 引擎的相位机只保证「流程走到了哪」，不保证「外部世界真的变了」。本文把外部世界的一致性要求，写成可机检的闸位。

## 1. 八条不变量

每条都可机检——违反即 run 失败或显式上报，不许静默。

### I1 交付账与修复账分离
- **修复账**：子流程 converged + 审计通过（代码/文档真的改了）。
- **交付账**：变更已在基线分支（`origin/main`）可见。
- 关闭只读**交付账**；修复账只决定「要不要进合并」。

### I2 关闭证据 = 基线分支上的提交
判据唯一：`git log origin/main` 里存在锚定该 issue 的非 merge 提交（subject 含 `#N` 且以 fix/feat/docs 起头）。
- worktree 有 commit ≠ 交付；
- 回帖写 commit ≠ 交付。

### I3 合并后必须回头对账
父流程 `repo-push` 成功后，对每个子流程 issue 重跑 I2 判定 → 真关；不通过则保持 open 并留 `[delivery-gap]` 日志。
> 关闭发生在合并之前是**结构必然**（子流程先收敛），所以「推送后补关」不是补丁，是流程的一半。

### I4 审计对象必须是被改的那个工作树
- 子流程 fix 项 → 审计 `worktrees/issue-<N>`；
- worktree 缺席 → **审计失败**（不得回落基线）；
- defer 项不进 Verifying，直接回帖。

### I5 门闸无变更面 = 无风险，自判放行并报告
审批闸若没有待批稿（对象本身无草稿），风险不成立 → `granted/risk=low/SelfJudged`，判决文档写 `decision=grant`。反面是 escalate 转人工后无人可见 → run 永久挂起。

### I6 判决幂等必须带代次
判决文档的幂等键纳入**策略指纹**（autoCriteria/maxRiskLevel/judge 版本）或给 escalate 判决设 TTL；否则策略修好了，旧判决仍把 run 钉死。

### I7 交付类节点 fail-closed
`issue-comment` / `issue-close` / `repo-push` / `release-publish` 在通道未装配（connectops=off 等）时 → run **显式失败** + 启动自检发 `Escalate`。「零翻转」只允许用于观测类节点，不允许用于交付类节点。

### I8 事件去重必须区分「批事件」与「issue 事件」
- issue 事件：`dedup = gh-issue:<repo>:<n>`，可按 issue 分组。
- 批事件：`dedup = <调用方唯一键>`，**按 dedupKey 分桶**，不进 `group.by: issue`。
- 父 run 另需**批指纹**（issue 集合 hash）去重，防双父派发。

## 2. 相位机形态（gh-issue-trigger 型）

```
父流程：Idle(拉取批次) → Analyzing(研判) → AwaitingApproval(自动审批)
      → Planning(fanout) → Reporting(聚合汇总)
      → Releasing(repo-push：逐支 rebase → 合并 → push)
      → 【推送后对账】按 I2 逐 issue close   ← 恒定动作
      → Feedback(父汇总回帖：关了几条/留了几条及原因)

子流程：Planning(doc-apply) ──defer──→ Feedback(只回帖，留 open)
      └─advance→ Executing(dev 会话：建 worktree + 分支 + commit)
                → Verifying(审计 worktree；缺席=失败)
                → Feedback(回帖 + 尝试关闭；未合并=跳过，由父流程补关)
```

**关键点**：子流程的 `issue-close` 是**乐观尝试**（合并前多半会跳过），真正的关闭责任在父流程 Releasing 之后的对账。两处共用同一证据函数，避免双源漂移。

## 3. 落地检查清单（新 workflow 自查）

- [ ] 关闭动作只在「交付账」为真时触发（I1/I2）
- [ ] 合并步骤之后有对账关闭（I3）
- [ ] 验收对象=被改工作树，缺席即失败（I4）
- [ ] 审批无草稿时自判放行且判决文档与动作同源（I5）
- [ ] 判决幂等键含策略代次或 escalate 有 TTL（I6）
- [ ] 交付类节点未装配即失败 + 启动自检上报（I7）
- [ ] 批事件按 dedupKey 分桶，父 run 有批指纹（I8）
- [ ] 版本注入（`-X main.buildVersion/Commit/Time`）+ 前端 dist 与后端同源发布
- [ ] run 卡可自证：谁改的、改了哪几个文件、commit、合并到哪、为什么关/为什么没关

## 4. 观测面（与闸同源）

| 观测 | 落点 |
|---|---|
| 交付缺口 | run note `[delivery-gap]` + `deliveryStatus=local-only` |
| 关闭跳过原因 | 日志 `issue-close 跳过（…）：未并入 origin/main / 无落地 commit` |
| 闸判决 | `DocumentDiff/inneragent-approval-run<N>`（含 decision/risk/判据） |
| 批次关闭账 | 父流程 Feedback 回帖正文（关 N 条 / 留 M 条 + 原因） |

> 原则：**闸的判据、日志的形态、回帖的正文、页面的读面**必须是同一份事实的四种投影，不许各自成账。

## 5. 反例（机制层，勿重犯）

1. 「先关再合」——子流程关闭时分支还没并（I3）。
2. 「worktree 有 commit 就算交付」——分支停在本地（I2）。
3. 「回帖说有 commit 就当已处理」——文本可伪造/过期（I2）。
4. 「没 worktree 就审基线」——假验收（I4）。
5. 「没稿就 escalate」——转人工后无人可见 → 永久挂起（I5）。
6. 「未装配就零翻转」——交付面静默关掉（I7）。
7. 「按 issue 分组去重批事件」——点火无效（I8）。
8. 「父 run 无指纹」——双父重复派发（I8）。

## 6. 待决问题

见 open-questions.md。
